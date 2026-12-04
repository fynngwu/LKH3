"""coarsezero — is "coarse correction is empty" a property of the 2-opt move set or of
local optimality in general?  (Route B4 Round 6 probe; single process, <=2 min.)

Design (see research/empirical-findings/E6-B4-001 and K6-B4-004):
  L2  = tours with no improving 2-opt move
  L3  = tours with no improving tour at 2-opt distance exactly 3 (exhaustive delete-3/add-3)
  L2o = tours with no improving 2-opt or Or-opt (segment <= 3) move
  coarse   = reorder clusters only (cluster occurrences permuted, directions free,
             internal sequences fixed)               -- the E5-A5-001 move set
  anchor_k1= swap the vertex sets of two equal-size runs of a *geometric* anchor
             partition (the partition the tour does not respect)
  anchor_k2= re-decide, inside one anchor run, two of its cut edges (a coarse chunk
             with a private connection decision: the outside "reshuffle" the
             tour-derived partition cannot express)
For each family the exact share p0 over ALL tours with g >= 0 and the exact
binomial tail P(X >= nonneg | Binomial(K, p0)) are reported -- the E5-A5-003 null.

Run:
    OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b4.coarsezero --json data/analysis/r6_b4_coarsezero.json
Selftest:
    OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b4.coarsezero --selftest
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import sys
import time

import numpy as np


# ---------------------------------------------------------------------------
# costs and tours
# ---------------------------------------------------------------------------

def cost(D, U):
    t = np.asarray(U, dtype=np.int64)
    return int(D[t, np.roll(t, -1)].sum())


def tour_from_edges(edges, n):
    adj = {}
    for a, b in edges:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    if len(adj) != n or any(len(v) != 2 for v in adj.values()):
        return None
    start = next(iter(adj))
    path, prev, cur = [start], None, start
    while True:
        nxt = [w for w in adj[cur] if w != prev]
        if not nxt:
            return None
        prev, cur = cur, nxt[0]
        if cur == start:
            break
        path.append(cur)
    return path if len(path) == n else None


def edge_set(T):
    n = len(T)
    return {(min(T[i], T[(i + 1) % n]), max(T[i], T[(i + 1) % n])) for i in range(n)}


def neigh_dist(D, T, d, n):
    ET = edge_set(T)
    allE = [(a, b) for a in range(n) for b in range(a + 1, n)]
    nonT = [e for e in allE if e not in ET]
    out = []
    for rem in itertools.combinations(sorted(ET), d):
        keep = ET - set(rem)
        for add in itertools.combinations(nonT, d):
            U = tour_from_edges(keep | set(add), n)
            if U is not None:
                out.append((cost(D, U), U))
    return out


def best(D, T, tours, c0):
    """min(0, min_U c(U) - c(T)) over a list of tours (vectorised)."""
    if not tours:
        return 0
    A = np.asarray(tours, dtype=np.int64)
    if A.ndim != 2 or A.shape[1] != len(T):
        return 0
    c = D[A, np.roll(A, -1, axis=1)].sum(axis=1)
    return int(min(0, c.min() - c0))


def best_slow(D, T, tours, c0):
    b = 0
    for U in tours:
        if U is None or len(U) != len(T) or len(set(U)) != len(T):
            continue
        d = cost(D, U) - c0
        if d < b:
            b = d
    return b


# ---------------------------------------------------------------------------
# move families
# ---------------------------------------------------------------------------

def runs(labels):
    out, i, n = [], 0, len(labels)
    while i < n:
        j = i
        while j + 1 < n and labels[j + 1] == labels[i]:
            j += 1
        out.append(list(range(i, j + 1)))
        i = j + 1
    return out


def coarse_moves(T, lab):
    rs = runs([lab[v] for v in T])
    if len(rs) < 2 or len(rs) > 7:
        return []
    blocks = [[T[i] for i in r] for r in rs]
    k = len(blocks)
    out = []
    for perm in itertools.permutations(range(k)):
        for m in range(1 << k):
            seq = []
            for p, pi in enumerate(perm):
                b = blocks[pi]
                seq += list(reversed(b)) if (m >> p) & 1 else b
            out.append(seq)
    return out


def clabel(T, lab):
    rs = runs([lab[v] for v in T])
    cid = [0] * len(T)
    for c, r in enumerate(rs):
        for i in r:
            cid[i] = c
    return cid, rs


def anchor_swap_k1(T, lab):
    cid, rs = clabel(T, lab)
    out = []
    for a, b in itertools.combinations(range(len(rs)), 2):
        if len(rs[a]) != len(rs[b]):
            continue
        U = list(T)
        va = [T[i] for i in rs[a]]
        vb = [T[i] for i in rs[b]]
        for s, v in zip(rs[a], vb):
            U[s] = v
        for s, v in zip(rs[b], va):
            U[s] = v
        out.append(U)
    return out


def anchor_swap_k2(T, lab):
    cid, rs = clabel(T, lab)
    n = len(T)
    out = []
    for c, r in enumerate(rs):
        if len(r) < 2 or len(r) > 4:
            continue
        s = set()
        for a, b in zip(r, r[1:]):
            s.add((min(T[a], T[b]), max(T[a], T[b])))
        lo, hi = r[0], r[-1]
        s.add((min(T[lo], T[(lo - 1) % n]), max(T[lo], T[(lo - 1) % n])))
        s.add((min(T[hi], T[(hi + 1) % n]), max(T[hi], T[(hi + 1) % n])))
        for a, b in itertools.combinations(sorted(s), 2):
            ET = edge_set(T)
            keep = ET - {a, b}
            verts = set(a) | set(b)
            cand = [(x, y) for x in verts for y in range(n) if x < y and (x, y) not in ET]
            for add in itertools.combinations(cand, 2):
                U = tour_from_edges(keep | set(add), n)
                if U is not None:
                    out.append(U)
    return out


def share_fn(n, mk, D):
    from tsp.mathtools.enumerate import iter_tours
    tot = ok = 0
    for T in iter_tours(n):
        tot += 1
        if best(D, T, mk(T), cost(D, T)) >= 0:
            ok += 1
    return ok / tot, tot


# ---------------------------------------------------------------------------
# one instance
# ---------------------------------------------------------------------------

def run(n, kind, seed, ncl, nanch):
    from tsp.harness import generate_coords
    from tsp.mathtools import local as L
    from tsp.mathtools.enumerate import iter_tours
    xy = generate_coords(kind, n, seed)
    D = np.rint(np.linalg.norm(xy[:, None, :] - xy[None, :, :], axis=2)).astype(np.int64)
    cl = np.arange(n) * ncl // n
    cen = xy.mean(0)
    ang = np.arctan2(xy[:, 1] - cen[1], xy[:, 0] - cen[0])
    order = np.argsort(ang)
    an = np.zeros(n, int)
    for rank, v in enumerate(order):
        an[v] = rank * nanch // n
    lab_c = {v: int(cl[v]) for v in range(n)}
    lab_a = {v: int(an[v]) for v in range(n)}
    mk = {
        "coarse": lambda T: coarse_moves(T, lab_c),
        "anchor_k1": lambda T: anchor_swap_k1(T, lab_a),
        "anchor_k2": lambda T: anchor_swap_k2(T, lab_a),
    }
    shares = {k: share_fn(n, f, D) for k, f in mk.items()}
    fam = {"L2": [], "L3": [], "L2o": []}
    for T in iter_tours(n):
        if L.best_improving_move(D, T, families=("2opt",)) is not None:
            continue
        c0 = cost(D, T)
        fam["L2"].append((T, c0))
        if L.best_improving_move(D, T, families=("oropt",)) is None:
            fam["L2o"].append((T, c0))
        if all(c >= c0 for c, _ in neigh_dist(D, T, 3, n)):
            fam["L3"].append((T, c0))
    out = {"inst": f"{kind}-n{n}-s{seed}", "n": n,
           "shares": {k: v[0] for k, v in shares.items()},
           "tours": shares["coarse"][1], "families": {}}
    for fname, tours in fam.items():
        row = {"size": len(tours)}
        for k, f in mk.items():
            gs = [best(D, T, f(T), c0) for T, c0 in tours]
            K, p0 = len(gs), out["shares"][k]
            hits = sum(1 for g in gs if g >= 0)
            p = sum(math.comb(K, j) * p0 ** j * (1 - p0) ** (K - j) for j in range(hits, K + 1))
            row[k] = {"K": K, "p0": round(p0, 4), "nonneg": hits,
                      "worst": min(gs) if gs else None,
                      "mean": round(float(np.mean(gs)), 3) if gs else None,
                      "p": float("%.3g" % p)}
        out["families"][fname] = row
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=None)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        T = [0, 1, 2, 3, 4, 5]
        D = np.abs(np.arange(6)[:, None] - np.arange(6)[None, :]).astype(np.int64)
        lab = {v: v // 2 for v in range(6)}
        mv = coarse_moves(T, lab)
        assert len(mv) == 48 and any(u == T for u in mv)
        assert min(cost(D, u) for u in mv) == 10
        rng = np.random.default_rng(0)
        for _ in range(20):
            U = list(rng.permutation(6))
            A = coarse_moves(U, lab)
            assert best(D, U, A, cost(D, U)) == best_slow(D, U, A, cost(D, U))
        print("selftest ok")
        return 0
    t0 = time.time()
    res = []
    for spec in ((9, "clustered", 101, 3, 3), (9, "uniform", 101, 3, 3)):
        if time.time() - t0 > 95:
            break
        res.append(run(*spec))
    if a.json:
        with open(a.json, "w") as f:
            json.dump(res, f, indent=1)
    for o in res:
        print(json.dumps(o))
    print("elapsed %.1fs" % (time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
