#!/usr/bin/env python3
"""EXT1-02 artifact: exact minimal-scale thresholds for k-opt local optimality.

Question: for which (n, k) does there exist a symmetric cost matrix and a tour T
that is k-opt-local (no tour at k-opt distance <= k is cheaper) but not globally
optimal?

Method. All tours on n vertices are relabelling-equivalent, and costs are
homogeneous of degree 1, so for T = (0,1,...,n-1) the question is a SINGLE linear
program per (n, k):

    maximise delta
    s.t.  c >= 0,  sum_e c_e <= 1,                       (normalisation)
          c(T') - c(T) >= 0   for every tour T' with |T\\T'| <= k,
          c(T) - c(T*) >= delta  for one tour T* with |T\\T*| > k.

delta* > 0  <=>  a counterexample exists.
max over T* of the LP value gives the largest achievable relative gap.
Infeasible for every T* <=> no such matrix exists.

Also computed: the triangle-inequality (metric) variant, and the
single-simple-alternating-cycle (CE) variant.

Run:  .venv/bin/python research/audits/artifacts-v2/ext1-lp-thresholds.py
Writes: ext1-lp-thresholds.json next to this file.
"""
import itertools
import json
import os

import numpy as np
from scipy.optimize import linprog


def tours(n):
    return [(0,) + p for p in itertools.permutations(range(1, n)) if p[0] < p[-1]]


def eset(t):
    n = len(t)
    return frozenset(frozenset((t[i], t[(i + 1) % n])) for i in range(n))


def is_simple_cycle(edge_set):
    if len(edge_set) < 3:
        return False
    deg = {}
    adj = {}
    for e in edge_set:
        a, b = tuple(e)
        deg[a] = deg.get(a, 0) + 1
        deg[b] = deg.get(b, 0) + 1
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    if any(d != 2 for d in deg.values()):
        return False
    start = next(iter(deg))
    seen, stack = {start}, [start]
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y not in seen:
                seen.add(y)
                stack.append(y)
    return len(seen) == len(deg)


def build(n):
    idx = {}
    for i in range(n):
        for j in range(i + 1, n):
            idx[(i, j)] = len(idx)
    m = len(idx)

    def vec(t):
        v = np.zeros(m)
        for i in range(n):
            a, b = t[i], t[(i + 1) % n]
            v[idx[(min(a, b), max(a, b))]] += 1
        return v

    triples = [((idx[(min(a, b), max(a, b))], idx[(min(a, c), max(a, c))],
                 idx[(min(b, c), max(b, c))]), (a, b, c))
               for a in range(n) for b in range(n) for c in range(n)
               if len({a, b, c}) == 3]
    return idx, m, vec, triples


def solve(n, k, mode="distance", metric=False):
    T = tuple(range(n))
    allT = tours(n)
    E = eset(T)
    idx, m, vec, triples = build(n)
    vT = vec(T)
    ET = {t: eset(t) for t in allT}
    if mode == "distance":
        close = [t for t in allT if 0 < len(E - ET[t]) <= k]
        far = [t for t in allT if len(E - ET[t]) > k]
    elif mode == "single_cycle":
        close = [t for t in allT if t != T and is_simple_cycle(E ^ ET[t])]
        far = [t for t in allT if not is_simple_cycle(E ^ ET[t])]
    else:
        raise ValueError(mode)
    if not far:
        return {"mode": mode, "metric": metric, "n": n, "k": k,
                "verdict": "vacuously exact (no far tour)"}
    A = np.array([vT - vec(t) for t in close])          # c(T') >= c(T)
    b = np.zeros(len(close))
    A0 = np.hstack([A, np.zeros((A.shape[0], 1))])
    rows = [A0]
    bub = [b]
    # metric constraints: c_ab - c_ac - c_bc <= 0 for all triples
    if metric:
        M = np.zeros((len(triples), m + 1))
        for r, ((p, q, s), _) in enumerate(triples):
            M[r, p] = 1.0
            M[r, q] = -1.0
            M[r, s] = -1.0
        rows.append(M)
        bub.append(np.zeros(len(triples)))
    rows.append(np.concatenate([np.ones(m), [0.0]])[None, :])
    bub.append(np.array([1.0]))
    obj = np.concatenate([np.zeros(m), [-1.0]])
    best = {"delta": -np.inf}
    for ts in far:
        row = np.concatenate([-(vT - vec(ts)), [1.0]])[None, :]
        Aub = np.vstack(rows + [row])
        bb = np.concatenate(bub + [np.array([0.0])])
        r = linprog(obj, A_ub=Aub, b_ub=bb,
                    bounds=[(0, None)] * m + [(None, None)], method="highs")
        if not r.success:
            continue
        if r.x[m] > best["delta"]:
            best = {"delta": float(r.x[m]), "far_tour": list(ts), "c": r.x[:m].tolist()}
    if best["delta"] == -np.inf:
        return {"mode": mode, "metric": metric, "n": n, "k": k,
                "verdict": "infeasible for every far tour -> exact"}
    return {"mode": mode, "metric": metric, "n": n, "k": k,
            "n_close": len(close), "n_far": len(far),
            "verdict": "FAILS" if best["delta"] > 1e-9 else "exact (sup = 0, not attained)",
            "delta": best["delta"], "far_tour": best["far_tour"],
            "c": best["c"]}


if __name__ == "__main__":
    out = []
    grid = [(4, 2), (5, 2), (5, 3), (6, 2), (6, 3), (7, 2), (7, 3),
            (8, 2), (8, 3)]
    for n, k in grid:
        for metric in (False, True):
            r = solve(n, k, "distance", metric)
            out.append(r)
            print(f"n={n} k={k} metric={metric}: {r['verdict']}"
                  + (f" delta={r['delta']:.4f}" if "delta" in r else ""))
    for n in (5, 6, 7, 8):
        r = solve(n, 0, "single_cycle", False)
        out.append(r)
        print(f"n={n} CE: {r['verdict']}"
              + (f" delta={r['delta']:.4f} far={r['far_tour']}" if "delta" in r else ""))
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ext1-lp-thresholds.json")
    with open(p, "w") as f:
        json.dump(out, f, indent=1)
    print("written", p)
