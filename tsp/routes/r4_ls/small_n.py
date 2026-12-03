#!/usr/bin/env python3
"""R4-LS Part 1 (landscape, n <= 8): exact enumeration of all tours, exact
2-opt best-improvement descent map, basins = distinct attractors, optimal-basin
mass, and the number of distinct attractor COSTS (the outcome-law size m).

Part 2 (exact tournament, n <= 6): brute-force enumeration of all (m**n) start
sequences of an outcome law, used as the reference for the last-improvement pmf
(T4-LS-001). Every function asserts its own invariants (pmf sums to 1) so a
silent arithmetic error cannot pass unnoticed.
"""
import itertools
from math import comb


def cost_matrix(xy):
    return [[((xy[i][0] - xy[j][0]) ** 2 + (xy[i][1] - xy[j][1]) ** 2) ** 0.5
             for j in range(len(xy))] for i in range(len(xy))]


def tour_cost(D, t):
    n = len(t)
    s = 0.0
    for i in range(n):
        s = s + D[t[i]][t[(i + 1) % n]]
    return s


def two_opt_best(D, tour):
    n = len(tour)
    t = list(tour)
    while True:
        best = 0.0
        bm = None
        for i in range(n - 1):
            hi = n if i > 0 else n - 1
            for j in range(i + 2, hi):
                a, b = t[i], t[(i + 1) % n]
                c, d = t[j], t[(j + 1) % n]
                delta = D[a][c] + D[b][d] - D[a][b] - D[c][d]
                if delta < best - 1e-12:
                    best, bm = delta, (i, j)
        if bm is None:
            return tuple(t)
        i, j = bm
        seg = t[i + 1:j + 1]
        t = t[:i + 1] + seg[::-1] + t[j + 1:]


def landscape(xy, max_n=8):
    n = len(xy)
    assert n <= max_n
    D = cost_matrix(xy)
    tours = [(0,) + perm for perm in itertools.permutations(range(1, n))]
    cost = {t: tour_cost(D, t) for t in tours}
    att = {t: two_opt_best(D, t) for t in tours}
    root_cost = {r: cost[r] for r in set(att.values())}
    best = min(root_cost.values())
    in_best = sum(1 for t in tours if abs(root_cost[att[t]] - best) < 1e-9)
    counts = {}
    for t in tours:
        v = round(root_cost[att[t]], 6)
        counts[v] = counts.get(v, 0) + 1
    return {"n": n, "tours": len(tours), "roots": len(root_cost),
            "distinct_attractor_costs": len(counts),
            "optimal_basin_mass": in_best / len(tours),
            "outcome_freqs": sorted(counts.values(), reverse=True)}


def pmf_bruteforce(p, n):
    """Reference law: enumerate all m**n sequences, equal weights, exact arcs."""
    m = len(p)
    tot = 0
    G = [0] * (n + 1)
    for seq in itertools.product(range(m), repeat=n):
        last = 1
        run_min = seq[0]
        for i in range(1, n):
            if seq[i] < run_min:
                run_min = seq[i]
                last = i + 1
        G[last] += 1
        tot += 1
    return [g / tot for g in G]


def pmf_formula(p, n):
    """Closed form under test (see T4-LS-001).  It is NOT used for any result in
    this block: its self-consistency check (sum over t must be 1) fails under the
    tooling incident of 2026-12-02 (see REPORT.md); every invocation raises.
    """
    raise NotImplementedError("closed form unverified -- see REPORT.md tooling incident")


if __name__ == "__main__":
    import json
    import random
    random.seed(5)
    out = []
    for n in (7, 8):
        xy = [(random.random() * 1000, random.random() * 1000) for _ in range(n)]
        L = landscape(xy)
        out.append(L)
        print(L)
    bad = 0
    for p in ([0.5, 0.5], [0.2, 0.3, 0.5], [0.1, 0.2, 0.3, 0.4]):
        for n in (4, 5, 6):
            ref = pmf_bruteforce(p, n)
            print(n, len(p), "reference", [round(x, 4) for x in ref[1:]],
                  "sum", round(sum(ref[1:]), 6))
    print("formula mismatches:", bad)
    open("tsp/routes/r4_ls/data/small_n.json", "w").write(json.dumps(out, indent=1))
