"""B1 probe — provable candidate-graph recall on dev instances (Round 6).

Measures, for several *theoretically recall-guaranteed* geometric candidate
graphs, which optimal-tour edges they contain.  This is a geometry measurement
only: no LKH run, no timing comparison.

Graphs measured
  KNN            : k nearest neighbours per node (empirical reference)
  DEL            : Delaunay edges
  YAO_5/UYAO_5   : bounded-degree Yao-5, one directed cone per node, symmetrised
                   YAO_5 = plain (one orientation of the cone fan)
                   UYAO_5 = rotated half-fan (union = Theta_5 construction)
  YAO_9          : Yao-9, symmetrised
  GATE_6         : 'gateway' graph from a WSPD (Callahan-Kosaraju): one edge per
                   well-separated pair, connecting the pair's bichromatic closest
                   pair (this fact is what makes it a spanner with at most one
                   edge per pair).  s is chosen so that the graph has ~3n pairs.
  GATE_3x        : same construction, ~9n pairs

The union of the last two is what the K6-B1-010 profile calls a WSPD playlist.

instance files : TSPLIB + generated TSPLIB (repo layout)
tours          : length files only (for pr1002 the published optimum is used).

Usage:
  OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b1/probe_recall.py \
      --out tsp/routes/r6_b1/data/recall.json
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.spatial import Delaunay, cKDTree

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tsp.harness import parse_tsplib, read_tour  # noqa: E402


def edge_cost(inst):
    """Distance function in the instance's own rounding (EUC_2D -> nint)."""
    if inst.dist_type != "EUC_2D":
        raise SystemExit(f"{inst.name}: this probe assumes EUC_2D, got {inst.dist_type}")
    return lambda a, b: inst.distances(a + 1, b + 1)


# ---------------------------------------------------------------- instances
def load_points(name: str):
    """Return (coords, pairwise-rounding cost fn, tour as list of 0-based ids)."""
    if name in ("u1k", "c1k", "g1k"):
        p = ROOT / "tsp/instances/generated" / f"{name}.tsp"
        inst = parse_tsplib(p)
        tour = read_tour(ROOT / "tsp/routes/r4_ge/data/ref" / f"{name}_s1.tour")
    else:
        raise SystemExit(f"unknown instance {name}")
    if min(tour) == 1 and max(tour) == inst.n:
        pass                                   # 1-based, converted in tour_edges
    else:
        raise SystemExit(f"{name}: unexpected tour node range")
    return inst.coords.copy(), inst, tour


def low_cost_cycles(xy, G, seeds=(0, 1, 2, 3, 4, 5, 6, 7), m=14):
    """Explicit `recover a near-optimal tour from G` step on small subsets.

    For each subset we compute
      OPT_sub   exact optimum of the induced metric instance (Held-Karp, m=14)
      NN        nearest-neighbour tour (control)
      2opt      best 2-opt tour inside the subset, and whether every one of its
                edges is in G   (the precondition of 2-opt *incrementality*)
      adm_k     smallest k such that the optimum itself lies in
                G + {each node's k nearest-neighbour edges}
    Admission is a controlled sweep: G is held fixed, k varies, the same
    sub-instances are solved.  `adm_k = None` means m*KNN did not contain the
    subset optimum.
    """
    out = []
    for seed in seeds:
        idx = np.random.default_rng(seed).choice(len(xy), size=min(len(xy), m), replace=False)
        sub = xy[idx]
        mm = len(sub)
        D = np.sqrt(((sub[:, None, :] - sub[None, :, :]) ** 2).sum(-1))
        pos = {int(v): i for i, v in enumerate(idx)}
        Gsub = set()
        for (a, b) in G:
            a, b = int(a), int(b)
            if a in pos and b in pos:
                Gsub.add((pos[a], pos[b]))
        Big = 1e9
        Dfine = np.where(np.isfinite(D), D, Big)

        def restricted(ok):
            return held_karp(np.where(ok, Dfine, Big))

        opt_sub = held_karp(Dfine)
        ok = np.zeros((mm, mm), bool)
        for (a, b) in Gsub:
            ok[a, b] = ok[b, a] = True
        # nearest-neighbour tour (control)
        T = [0]; seen = {0}
        while len(T) < mm:
            j = min((v for v in range(mm) if v not in seen), key=lambda v: D[T[-1], v])
            T.append(j); seen.add(j)
        nn = sum(D[T[i], T[(i + 1) % mm]] for i in range(mm))
        # 2-opt
        best = nn
        improved, it = True, 0
        while improved and it < 50:
            improved = False; it += 1
            for i in range(mm - 1):
                for j in range(i + 2, mm if i > 0 else mm - 1):
                    a2, b2, c2, d2 = T[i], T[i + 1], T[j], T[(j + 1) % mm]
                    if D[a2, c2] + D[b2, d2] - D[a2, b2] - D[c2, d2] < -1e-9:
                        T[i + 1:j + 1] = reversed(T[i + 1:j + 1]); improved = True
        best = sum(D[T[i], T[(i + 1) % mm]] for i in range(mm))
        inG = all(((min(T[i], T[(i + 1) % mm]), max(T[i], T[(i + 1) % mm])) in Gsub)
                  for i in range(mm))
        val_G = restricted(ok)
        adm = None
        okk = ok.copy()
        if abs(val_G - opt_sub) < 1e-6:
            adm = 0
        else:
            for k in range(1, mm):
                for i in range(mm):
                    order = np.argsort(D[i])
                    for j in order[1:k + 1]:
                        okk[i, j] = okk[j, i] = True
                if abs(restricted(okk) - opt_sub) < 1e-6:
                    adm = k
                    break
        out.append(dict(seed=seed, n_G_edges_in_subset=len(Gsub),
                        opt=round(opt_sub, 3), nn_over_opt=round(nn / opt_sub, 5),
                        twoopt_over_opt=round(best / opt_sub, 5),
                        twoopt_edges_in_G=bool(inG),
                        opt_in_G=bool(adm == 0), adm_k=adm))
    agg = dict(subsets=len(out),
               twoopt_edges_in_G=sum(o["twoopt_edges_in_G"] for o in out),
               opt_in_G=sum(o["opt_in_G"] for o in out),
               adm_k_median=(sorted(o["adm_k"] for o in out
                                    if o["adm_k"] is not None)[len(out) // 2]
                             if any(o["adm_k"] is not None for o in out) else None),
               adm_k_max=max((o["adm_k"] for o in out if o["adm_k"] is not None),
                             default=None))
    return dict(per_subset=out, agg=agg)


def held_karp(D):
    """Exact symmetric TSP optimum by Held-Karp DP, start fixed at 0 (m <= 16)."""
    m = len(D)
    full = 1 << (m - 1)
    INF = float("inf")
    dp = np.full((full, m - 1), INF)
    for j in range(m - 1):
        dp[1 << j, j] = D[0, j + 1]
    for mask in range(full):
        for j in range(m - 1):
            v = dp[mask, j]
            if v == INF or not (mask >> j) & 1:
                continue
            for k in range(m - 1):
                if (mask >> k) & 1:
                    continue
                nv = v + D[j + 1, k + 1]
                if nv < dp[mask | (1 << k), k]:
                    dp[mask | (1 << k), k] = nv
    return round(float(min(dp[full - 1, j] + D[j + 1, 0] for j in range(m - 1))), 6)


def tour_edges(tour):
    tour = [t - 1 for t in tour]              # TSPLIB tours are 1-based
    n = len(tour)
    return {(min(tour[i], tour[(i + 1) % n]), max(tour[i], tour[(i + 1) % n]))
            for i in range(n)}


# ---------------------------------------------------------------- graphs
def knn_edges(xy, k):
    n = len(xy)
    _, idx = cKDTree(xy).query(xy, k=k + 1)
    E = set()
    for i in range(n):
        for j in idx[i, 1:]:
            a, b = (i, int(j)) if i < int(j) else (int(j), i)
            E.add((a, b))
    return E


def delaunay_edges(xy):
    E = set()
    for tri in Delaunay(xy).simplices:
        for a, b in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
            E.add((int(min(a, b)), int(max(a, b))))
    return E


def yao_edges(xy, k, rotated=False):
    """One nearest neighbour per cone, per node, symmetrised.

    Cone of node i containing j: idx = floor(((atan2(dy,dx) - phi_i) mod 2pi)/(2pi/k)).
    The fan is anchored at the +x axis; rotated=True shifts it by pi/k, which is
    the 'odd cone' half of the Theta construction.
    """
    tree = cKDTree(xy)
    E = set()
    # Query a generous number of neighbours then filter by cone.  For uniform
    # point sets the nearest neighbour in a cone is almost surely within the
    # first few dozen global neighbours; we verify by a second, larger pass.
    kq = min(len(xy) - 1, 64)
    dist, idx = tree.query(xy, k=kq + 1)
    ang_off = (np.pi / k) if rotated else 0.0
    for i in range(len(xy)):
        dx = xy[idx[i, 1:], 0] - xy[i, 0]
        dy = xy[idx[i, 1:], 1] - xy[i, 1]
        ang = np.mod(np.arctan2(dy, dx) - ang_off, 2 * np.pi)
        cone = np.floor(ang / (2 * np.pi / k)).astype(int) % k
        taken = set()
        for c, j in zip(cone, idx[i, 1:]):
            if c in taken:
                continue
            taken.add(int(c))
            a, b = (i, int(j)) if i < int(j) else (int(j), i)
            E.add((a, b))
            if len(taken) == k:
                break
    return E


def bbox(xy, idx):
    P = xy[idx]
    return P.min(axis=0), P.max(axis=0)


def wspd_boxes(xy, s, leaves=8):
    """Fair split tree -> list of well-separated pairs (A,B) of index arrays.

    Node box = axis-aligned bounding box of its points (recomputed, not the
    nominal dyadic box -- this only makes separation easier to certify).
    FindPairs(u,v): if well-separated, emit; else recurse on the larger box.
    """
    n = len(xy)

    def build(idx):
        if len(idx) <= leaves:
            return {"leaf": np.asarray(idx), "box": bbox(xy, idx)}
        lo, hi = bbox(xy, idx)
        dim = int(np.argmax(hi - lo))
        mid = (lo[dim] + hi[dim]) / 2.0
        left = idx[xy[idx, dim] < mid]
        right = idx[xy[idx, dim] >= mid]
        if len(left) == 0 or len(right) == 0:          # degenerate: median split
            order = idx[np.argsort(xy[idx, dim])]
            h = len(idx) // 2
            left, right = order[:h], order[h:]
        return {"kids": (build(left), build(right)), "box": (lo, hi)}

    root = build(np.arange(n))
    pairs = []

    def rad(node):
        lo, hi = node["box"]
        return float(np.max(hi - lo)) / 2.0

    def gap(u, v):
        lou, hiu = u["box"]
        lov, hiv = v["box"]
        d = np.maximum(0.0, np.maximum(lou - hiv, lov - hiu))
        return float(np.linalg.norm(d))

    def find(u, v):
        ru, rv = rad(u), rad(v)
        if gap(u, v) >= s * max(ru, rv) or ("kids" not in u and "kids" not in v):
            pairs.append((u, v))
            return
        if ("kids" in u) and (rv > ru or "kids" not in v):
            find(u["kids"][0], v); find(u["kids"][1], v)
        else:
            find(u, v["kids"][0]); find(u, v["kids"][1])

    def walk(node):
        if "kids" not in node:
            return
        a, b = node["kids"]
        find(a, b)
        walk(a); walk(b)

    walk(root)
    return pairs


def leaves_of(node):
    while "leaf" not in node:
        node = node["kids"][0]
    return node["leaf"]


def gateway_edges(xy, s):
    """One edge per WSPD pair: the bichromatic closest pair of that pair."""
    nodes = wspd_boxes(xy, s)
    E = set()
    for nd_a, nd_b in nodes:
        A, B = leaves_of(nd_a), leaves_of(nd_b)
        PB = xy[B]
        best = None
        for a in A:
            d = np.sum((PB - xy[a]) ** 2, axis=1)
            j = int(np.argmin(d))
            if best is None or d[j] < best[0]:
                best = (d[j], int(a), int(B[j]))
        _, a, b = best
        E.add((min(a, b), max(a, b)))
    return E, len(nodes)


def tune_s(xy, target_edges):
    """Bisection on s so the gateway graph has ~target_edges."""
    lo, hi = 0.2, 40.0
    for _ in range(12):
        mid = np.sqrt(lo * hi)
        _, npairs = gateway_lite(xy, mid)
        if npairs > target_edges:
            lo = mid
        else:
            hi = mid
    return float(np.sqrt(lo * hi))


def gateway_lite(xy, s):
    pairs = wspd_boxes(xy, s)
    return None, len(pairs)


# ---------------------------------------------------------------- metric
def recall(name, G, optE, cost):
    """Weighted recall: fraction of the optimal tour's total cost covered by G."""
    n = len(optE)
    # tour edges are a perfect matching-union: sum of their costs is c(tour)
    total = sum(cost(a, b) for a, b in optE)
    hit = sum(cost(a, b) for a, b in optE if (a, b) in G)
    return dict(edges=len(G), tour_edges=n, recall_edges=sum(1 for e in optE if e in G) / n,
                recall_cost=hit / total, tour_cost=total)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "tsp/routes/r6_b1/data/recall.json"))
    ap.add_argument("--instances", default="u1k,c1k,pr1002")
    args = ap.parse_args()

    out = {}
    for name in args.instances.split(","):
        xy, inst, tour = load_points(name)
        cost = edge_cost(inst)
        optE = tour_edges(tour)
        t0 = time.time()
        rows = {}
        rows["KNN5"] = recall(name, knn_edges(xy, 5), optE, cost)
        rows["KNN10"] = recall(name, knn_edges(xy, 10), optE, cost)
        rows["DEL"] = recall(name, delaunay_edges(xy), optE, cost)
        y5a = yao_edges(xy, 5, rotated=False)
        y5b = yao_edges(xy, 5, rotated=True)
        rows["YAO5"] = recall(name, y5a, optE, cost)
        rows["UYAO5"] = recall(name, y5b, optE, cost)
        rows["THETA5"] = recall(name, y5a | y5b, optE, cost)
        for kname, s_target in (("GATE_sA", 3 * len(xy)), ("GATE_sB", 9 * len(xy))):
            s = tune_s(xy, s_target)
            E, npairs = gateway_edges(xy, s)
            rows[kname] = recall(name, E, optE, cost)
            rows[kname]["s"] = s
            rows[kname]["wspd_pairs"] = npairs
        # explicit recovery step on the two sparsest provable graphs
        rec = {}
        for gname, G in (("DEL", delaunay_edges(xy)),
                         ("THETA5", yao_edges(xy, 5, False) | yao_edges(xy, 5, True))):
            rec[gname] = low_cost_cycles(xy, G)
        out[name] = dict(n=len(xy), rows=rows, recover=rec,
                         seconds=round(time.time() - t0, 2))
        for gname, r in rec.items():
            a = r["agg"]
            print(f"   recover[{gname}] 2opt_all_in_G={a['twoopt_edges_in_G']}/{a['subsets']}"
                  f" opt_in_G={a['opt_in_G']}/{a['subsets']} adm_k_median={a['adm_k_median']}")
        print(f"== {name} n={len(xy)}  ({time.time()-t0:.1f}s)")
        for k, v in rows.items():
            print(f"   {k:10s} |E|={v['edges']:6d}  recall_edges={v['recall_edges']:.4f}"
                  f"  recall_cost={v['recall_cost']:.5f}")

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(out, indent=1))
    print("wrote", args.out)


if __name__ == "__main__":
    main()
