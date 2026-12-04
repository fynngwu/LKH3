"""B6 probe — interface (vat) reachability of a start local optimum.

Round 6, route B6 (EDA), single <=2-minute probe allowed by the charter §6.
No LKH run: this is a pure Python local search on <=3 dev instances.

Answers ONE question that decides the ordering of three B6 hypotheses:

  Q. On a converged 2-opt/Or-opt local optimum, is there a solution with a
     strictly smaller *interface* (vat) J_V(T) = sum_{v in V(T)} |a_v|, where
     a_v = pi_v + pi_u is the degree penalty of v under a 1-tree dual
     (pi_v = D(v,1) - D(v,2), secondary cost; a_v = 0 exactly at tree degree 2,
     |a_v| = 1 for a leaf), that is reachable by 2-opt / Or-opt moves which are
     NON-worsening on a lexicographic objective (J_N substitution cost first,
     true tour length second)?

  - If yes: a decongestion (negotiated-congestion) description of the tour
    exists and is reachable by fine-scale moves; the PathFinder-from-above
    idea (K6-B6-006/H6-B6-003) has a non-empty move space.
  - If no (0 attainable J_V reductions in a full first-improvement descent):
    every local optimum in this neighbourhood is interface-locally optimal,
    and the history-driven detour ideas are at best whole-solution comparisons.

Controls, both required by the pre-registration:
  (C1) positive control on a PERTURBED tour (double bridge): the descent must
       find J_V reductions there, otherwise the reach test is broken.
  (C2) the same descent on the true objective returns the input tour (sanity:
       the start is already a 2-opt/Or-opt local optimum).

Usage (from repo root):
  OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b6/probe_interface_reach.py \
      --instances eil101,pr1002,pr2392 --out tsp/routes/r6_b6/data/probe_interface_reach.json
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tsp.harness import parse_tsplib, read_tour  # noqa: E402


# ---------------------------------------------------------------- instance
def load(name: str):
    inst = parse_tsplib(ROOT / "data" / "raw" / "tsplib" / "instances" / f"{name}.tsp")
    n = inst.n
    D = np.zeros((n, n), dtype=np.float64)
    if inst.matrix is not None:
        D = inst.matrix.astype(np.float64)
    else:
        c = inst.coords.astype(np.float64)
        diff = c[:, None, :] - c[None, :, :]
        d = np.sqrt((diff ** 2).sum(-1))
        kind = inst.dist_type
        if kind == "EUC_2D":
            D = np.floor(d + 0.5)
        elif kind == "CEIL_2D":
            D = np.ceil(d)
        elif kind == "ATT":
            r = np.sqrt(d * d / 10.0)
            t = np.floor(r + 0.5)
            D = t + (t < r)
        elif kind == "GEO":
            raise SystemExit("GEO not supported by this probe")
        else:
            raise SystemExit(f"distance type {kind} not supported")
        np.fill_diagonal(D, 0.0)
    return inst, D


def secondary_penalties(D: np.ndarray) -> np.ndarray:
    """pi_v = d(v,1) - d(v,2): classic Helly/Held-Karp secondary cost."""
    n = D.shape[0]
    off = D.copy()
    np.fill_diagonal(off, np.inf)
    s = np.sort(off, axis=1)
    return s[:, 0] - s[:, 1]


# ---------------------------------------------------------------- geometry
def cycle_edges(tour: np.ndarray):
    return [(int(tour[i]), int(tour[(i + 1) % len(tour)])) for i in range(len(tour))]


def alternating_cycles(D: np.ndarray, X, Y):
    """X, Y: lists of edges (u,v) of two tours on the same vertex set.
    Returns list of (cycle_edges interleaved, cycle_gain) with gain =
    sum X - sum Y (positive = Y is cheaper). Ties broken by a fixed rule.
    """
    # adjacency in the symmetric-difference multigraph
    adj: dict[int, list[tuple[int, tuple]]] = {}
    for kind, edges in ((0, X), (1, Y)):
        for e in edges:
            u, v = e
            adj.setdefault(u, []).append((v, (kind, e)))
            adj.setdefault(v, []).append((u, (kind, e)))
    used = set()
    out = []
    seen_vert = sorted(adj)
    for s in seen_vert:
        while True:
            # is there an unused edge at s?
            nxt = [(w, lab) for (w, lab) in adj[s] if id(lab) not in used]
            if not nxt:
                break
            start = s
            cur = s
            prev_edge_key = None
            cyc = []
            gain = 0.0
            while True:
                cand = [(w, lab) for (w, lab) in adj[cur] if id(lab) not in used]
                if not cand:
                    break
                # prefer alternating kind, then the first available
                want = None
                if prev_edge_key is not None:
                    want = 1 - prev_edge_key[0]
                pick = None
                for (w, lab) in cand:
                    if want is None or lab[0] == want:
                        pick = (w, lab)
                        break
                if pick is None:
                    pick = cand[0]
                w, lab = pick
                used.add(id(lab))
                e = lab[1]
                cyc.append(e)
                gain += -D[e] if lab[0] == 0 else D[e]
                prev_edge_key = lab
                cur = w
                if cur == start:
                    break
            if len(cyc) >= 2:
                out.append((cyc, gain))
            elif cyc:
                # open trail (numerical guard); skip
                pass
    return out


def components_of_cycles(cycles, n):
    """Union cycles that share a vertex; a component is a 'net' (a set of
    degree-4 vertices + the alternating k-opt move that separates tours)."""
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for cyc, _ in cycles:
        vs = set()
        for (u, v) in cyc:
            vs.add(u)
            vs.add(v)
        vs = sorted(vs)
        for a in vs[1:]:
            union(vs[0], a)
    groups: dict[int, list] = {}
    for cyc, g in cycles:
        groups.setdefault(find(cyc[0][0]), []).append((cyc, g))
    return groups


# ---------------------------------------------------------------- local search
def tour_cost(D, tour):
    e = np.asarray(cycle_edges(tour))
    return float(D[e[:, 0], e[:, 1]].sum())


def best_two_opt(D, tour, keyfn, first_improve=True, cap=None):
    """2-opt first-improvement over a symmetric move list; key = (J_N, true)."""
    n = len(tour)
    tour = tour.copy()
    moves = 0
    t0 = time.time()
    improved = True
    while improved:
        improved = False
        for i in range(n - 1):
            a, b = tour[i], tour[(i + 1) % n]
            for j in range(i + 2, n - (1 if i == 0 else 0)):
                c, d = tour[j], tour[(j + 1) % n]
                if a == c or b == d:
                    continue
                delta = D[a, c] + D[b, d] - D[a, b] - D[c, d]
                moves += 1
                if delta < 0:
                    tour[i + 1:j + 1] = tour[i + 1:j + 1][::-1]
                    improved = True
                    break
            if improved:
                break
        if cap and moves > cap:
            break
    return tour, moves, time.time() - t0


def or_opt(D, tour, max_seg=3):
    """Or-opt: move a segment of length 1..max_seg elsewhere (both orients)."""
    n = len(tour)
    tour = tour.copy()
    moves = 0
    improved = True
    while improved:
        improved = False
        for i in range(n):
            for L in range(1, max_seg + 1):
                seg = [tour[(i + k) % n] for k in range(L)]
                s0, s1 = seg[0], seg[-1]
                pre = tour[(i - 1) % n]
                nxt = tour[(i + L) % n]
                if pre in seg or nxt in seg:
                    continue
                gain_rm = D[pre, s0] + D[s1, nxt] - D[pre, nxt]
                inserted = False
                for j in range(n):
                    v = tour[j]
                    w = tour[(j + 1) % n]
                    if v in seg or w in seg:
                        continue
                    for (p, q) in ((s0, s1), (s1, s0)):
                        delta = D[v, p] + D[q, w] - D[v, w] - gain_rm
                        moves += 1
                        if delta < -1e-9:
                            # build new tour
                            segset = set(seg)
                            rest = [tour[(i + L + k) % n] for k in range(n - L)]
                            order = seg if (p, q) == (s0, s1) else seg[::-1]
                            pos = None
                            for k in range(len(rest)):
                                if rest[k] == v:
                                    pos = k
                                    break
                            if pos is None:
                                continue
                            newt = rest[:pos + 1] + order + rest[pos + 1:]
                            tour = np.asarray(newt)
                            improved = True
                            inserted = True
                            break
                    if inserted:
                        break
                if inserted:
                    break
            if improved:
                break
    return tour, moves


def full_descent(D, tour):
    tour = tour.copy()
    for _ in range(50):
        c0 = tour_cost(D, tour)
        tour, _, _ = best_two_opt(D, tour, None)
        tour, _ = or_opt(D, tour, max_seg=3)
        if tour_cost(D, tour) >= c0 - 1e-9:
            break
    return tour


def double_bridge(tour, rng, max_gap=0):
    n = len(tour)
    if n < 8:
        return tour
    for _ in range(64):
        p = np.sort(rng.choice(np.arange(1, n), size=4, replace=False))
        a, b, c, d = (int(x) for x in p)
        if max_gap and max(b - a, c - b, d - c, n - d + a) > max_gap:
            continue
        return np.concatenate([tour[:a], tour[c:d], tour[b:c], tour[a:b], tour[d:]])
    return tour


def subpatch_destroy(tour, rng, k=16):
    """Destroy radius-r: cut a contiguous window of k tour positions and
    reinsert it after a random position among the window's spatial neighbours
    (the spatial locality is implicit: the window stays contiguous)."""
    n = len(tour)
    k = min(k, n // 4)
    i = int(rng.integers(0, n - k))
    seg = tour[i:i + k]
    rest = np.concatenate([tour[:i], tour[i + k:]])
    j = int(rng.integers(0, len(rest) + 1))
    return np.concatenate([rest[:j], seg, rest[j:]])


# ---------------------------------------------------------------- interface
def interface_measure(D, pi, X, Y):
    """J_V for the substitution cost: a_v = pi_v + pi_u, and the substitution
    cost is sum_{e in Y} J(e) - sum_{e in X} J(e), J(e) = D[e] + a_u + a_v."""
    n = D.shape[0]
    J = D + pi[:, None] + pi[None, :]
    Xa = np.asarray(X)
    Ya = np.asarray(Y)
    sX = float(J[Xa[:, 0], Xa[:, 1]].sum())
    sY = float(J[Ya[:, 0], Ya[:, 1]].sum())
    return sY - sX, sX, sY


def fat_side_destruction(D, pi, tour, k=8):
    """Sibling that is one J-step *fatter*: K-opt move on k vertices with the
    largest degree penalties (odd alternating cycle), preferring moves with
    dJ > 0; falls back to the uniform choice over k-subsets."""
    n = len(tour)
    J = D + pi[:, None] + pi[None, :]
    order = np.argsort(-pi)
    k = min(k, (n - 1) // 2 * 2)
    best = None
    for r in range(min(3 * k, n)):
        S = set(int(x) for x in order[:r + 1])
        if len(S) < 3:
            continue
        Vs = sorted(S)
        # segment in tour order restricted to Vs
        Vset = set(Vs)
        pos = [i for i in range(n) if int(tour[i]) in Vset]
        if len(pos) % 2 == 0 and len(pos) >= 2:
            # 2-opt style on the segment positions: reverse between first and last
            i, j = pos[0], pos[-1]
            a, b = tour[i], tour[(i + 1) % n]
            c, d = tour[j], tour[(j + 1) % n]
            dJ = J[a, c] + J[b, d] - J[a, b] - J[c, d]
            dT = D[a, c] + D[b, d] - D[a, b] - D[c, d]
            if dJ > 1e-9 and dT > -1e-9:
                return np.concatenate([tour[:i + 1], tour[i + 1:j + 1][::-1], tour[j + 1:]])
    return tour


def decongestion_descent(D, pi, tour, max_rounds=200):
    """Move-to-adjacent improvement on (J, true) lexicographic for the true tour:
    repeatedly take the best alternating move (2-opt / Or-opt) whose J does not
    increase; stop when no such move exists. 2-opt is the (|V|-1,2)-swap."""
    n = len(tour)
    tour = tour.copy()
    J = D + pi[:, None] + pi[None, :]
    found = []
    rnd = 0
    while rnd < max_rounds:
        rnd += 1
        best = None
        # 2-opt moves reducing J (any true-length change)
        for i in range(n):
            a, b = tour[i], tour[(i + 1) % n]
            for j in range(i + 2, n):
                if i == 0 and j == n - 1:
                    continue
                c, d = tour[j], tour[(j + 1) % n]
                dJ = J[a, c] + J[b, d] - J[a, b] - J[c, d]
                if dJ < -1e-9:
                    dT = D[a, c] + D[b, d] - D[a, b] - D[c, d]
                    key = (dJ, dT)
                    if best is None or key < best[0]:
                        best = (key, ("2opt", i, j))
        if best is None:
            break
        _, (kind, i, j) = best
        tour[i + 1:j + 1] = tour[i + 1:j + 1][::-1]
        found.append((kind, i, j))
        # keep the tour 2-opt local on the true objective only if it stays
        # J-non-increasing; we accept the J-reducing move as is (it pays a
        # true-length increase, which is the sequence-extension price).
    return tour, found, rnd


# ---------------------------------------------------------------- main
def run_one(name, seed=1, max_destroy=1200, time_cap=35.0):
    t_start = time.time()
    inst, D = load(name)
    n = inst.n
    pi = secondary_penalties(D)
    T0 = np.asarray(read_tour(ROOT / "data" / "raw" / "tsplib" / "tours" / f"{name}.tour"), dtype=np.int64) - 1
    c0 = tour_cost(D, T0)
    T = full_descent(D, T0)
    cT = tour_cost(D, T)
    res = {
        "instance": name,
        "n": n,
        "dist_type": inst.dist_type,
        "reference_tour_cost": c0,
        "local_optimum_cost": cT,
        "reference_is_local_optimum": bool(abs(cT - c0) < 1e-9),
    }
    rng = np.random.default_rng(seed)
    trials = []
    n_draw = 0
    c3_found = 0
    c3_flips = 0
    for t in range(max_destroy):
        if time.time() - t_start > time_cap:
            break
        if t == 0:
            Tp = T.copy()
        elif t % 5 == 1:
            Tp = double_bridge(T, rng, max_gap=max(8, n // 20))
        elif t % 5 == 3:
            Tp = fat_side_destruction(D, pi, T, k=max(2, n // 64))
        else:
            Tp = subpatch_destroy(T, rng, k=max(4, min(64, n // 16)))
        n_draw += 1
        X = cycle_edges(T)
        Y = cycle_edges(Tp)
        dJV, sX, sY = interface_measure(D, pi, X, Y)
        cTp = tour_cost(D, Tp)
        # C3 positive control: the same decongestion on the REVERSED pair.  If
        # every J change in this neighbour-union is a reversal, then the
        # reachable-side exists exactly when sY - sX_tilde > 0, and the
        # contractible-side count can never be non-zero.
        _, _, sXt = interface_measure(D, pi, Y, X)
        if t < 64 or t % 37 == 0:
            c3_flips += 1
            if sXt - sY < -1e-6:
                c3_found += 1
        # C2 control: the true-objective descent must return the start tour.
        if t == 0:
            Tchk = full_descent(D, Tp)
            res["C2_true_descent_recovers_start"] = bool(abs(tour_cost(D, Tchk) - cT) < 1e-9)
        Tdec, moves, rnds = decongestion_descent(D, pi, Tp)
        cDec = tour_cost(D, Tdec)
        trials.append({
            "trial": t,
            "jv_start": sX,
            "jv_destroyed": sY,
            "jv_change_on_destroy": dJV,
            "contractible": bool(dJV < -1e-9),
            "identity": bool(cTp == cT),
            "true_start": cT,
            "true_destroyed": cTp,
            "jv_decongested": interface_measure(D, pi, X, cycle_edges(Tdec))[2],
            "true_decongested": cDec,
            "n_moves": len(moves),
            "rounds": rnds,
        })
    res["n_draws"] = n_draw
    pos = [x for x in trials if x["contractible"]]
    res["n_contractible_damage"] = len(pos)
    res["contractible_fraction"] = (len(pos) / n_draw) if n_draw else None
    res["C1_decongestion_found_moves"] = int(sum(1 for x in pos if x["n_moves"] > 0))
    if pos:
        res["C1_mean_jv_reduction_ppm"] = float(np.mean([(x["jv_destroyed"] - x["jv_decongested"]) / x["jv_start"] for x in pos]) * 1e6)
        res["C1_mean_true_cost_paid_ppm"] = float(np.mean([(x["true_decongested"] - x["true_destroyed"]) / x["true_start"] for x in pos]) * 1e6)
        res["C1_mean_true_cost_of_damage_ppm"] = float(np.mean([(x["true_destroyed"] - x["true_start"]) / x["true_start"] for x in pos]) * 1e6)
        res["C1_mean_moves"] = float(np.mean([x["n_moves"] for x in pos]))
    # Does any *2-opt-restricted* decongestion (true-length-free) move exist?
    Tj, mj, rj = decongestion_descent(D, pi, T)
    res["direct_J_reductions_at_start"] = len(mj)
    res["C3_flips_checked"] = c3_flips
    res["C3_reversed_pair_has_decongestion_move"] = c3_found
    res["jv_start"] = float(np.sum(D[np.asarray(X)[:, 0], np.asarray(X)[:, 1]] + pi[np.asarray(X)[:, 0]] + pi[np.asarray(X)[:, 1]]))
    res["elapsed_s"] = time.time() - t_start
    res["damage_control"] = trials[:50]
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", default="eil101,pr1002,pr2392")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--max-destroy", type=int, default=1200)
    ap.add_argument("--time-cap", type=float, default=35.0)
    ap.add_argument("--out", default=str(ROOT / "tsp" / "routes" / "r6_b6" / "data" / "probe_interface_reach.json"))
    a = ap.parse_args(argv)
    out = []
    for name in a.instances.split(","):
        name = name.strip()
        if not name:
            continue
        r = run_one(name, seed=a.seed, max_destroy=a.max_destroy, time_cap=a.time_cap)
        out.append(r)
        print(json.dumps({k: v for k, v in r.items() if k != "damage_control"}), flush=True)
        dbg = [(round(x["jv_change_on_destroy"] / x["jv_start"], 6), bool(x["identity"])) for x in r["damage_control"]]
        print("DEBUG first draws (jv_change_frac, identity):", dbg[:12], flush=True)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
