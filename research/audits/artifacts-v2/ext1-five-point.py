#!/usr/bin/env python3
"""EXT1-01 verification: the 5-point metric counterexample to
"2-opt-local => optimal for n <= 5" and the degree-4 / non-unique-decomposition
structure of T symdiff T'.

Run:  .venv/bin/python research/audits/artifacts-v2/ext1-five-point.py
Writes: ext1-five-point.json next to this file.
Independent of tsp/ code (only the stdlib) so that it can serve as a check
against the M-A route's own implementation.
"""
import itertools
import json
import os
from collections import Counter

D = [
    [0, 10, 10, 20, 20],
    [10, 0, 10, 10, 20],
    [10, 10, 0, 10, 10],
    [20, 10, 10, 0, 10],
    [20, 20, 10, 10, 0],
]
n = 5


def cost(t):
    return sum(D[t[i]][t[(i + 1) % n]] for i in range(n))


def canon(t):
    k = t.index(0)
    t = list(t[k:]) + list(t[:k])
    if t[1] > t[-1]:
        t = [t[0]] + t[1:][::-1]
    return tuple(t)


def edges(t):
    return {frozenset((t[i], t[(i + 1) % n])) for i in range(n)}


def kdist(t1, t2):
    return len(edges(t1) - edges(t2))


def degrees(edge_set):
    c = Counter()
    for e in edge_set:
        for v in e:
            c[v] += 1
    return dict(sorted(c.items()))


def is_simple_cycle(edge_set):
    deg = degrees(edge_set)
    if len(edge_set) < 3 or any(d != 2 for d in deg.values()):
        return False
    # connected?
    adj = {}
    for a, b in (tuple(e) for e in edge_set):
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    start = min(deg)
    seen, stack = {start}, [start]
    while stack:
        x = stack.pop()
        for y in adj.get(x, ()):
            if y not in seen:
                seen.add(y)
                stack.append(y)
    return len(seen) == len(deg)


def alternating(edge_set, t):
    te = edges(t)
    return all((e in te) == (i % 2 == 0) for i, e in enumerate(sorted(
        edge_set, key=lambda e: (min(e), max(e)))))


tours = sorted({canon((0,) + p) for p in itertools.permutations(range(1, n))})
T = canon((0, 1, 2, 3, 4))
Ts = canon((0, 1, 3, 4, 2))
E_T, E_Ts = edges(T), edges(Ts)
Dsym = E_T ^ E_Ts

res = {
    "matrix": D,
    "n_tours": len(tours),
    "tours_and_costs": [{"tour": list(t), "cost": cost(t)} for t in tours],
    "T": list(T), "cost_T": cost(T),
    "T_star": list(Ts), "cost_T_star": cost(Ts),
    "optimal_cost": min(cost(t) for t in tours),
    "optimal_tours": [list(t) for t in tours if cost(t) == min(cost(t) for t in tours)],
    "triangle_inequality_violations": [
        (a, b, c) for a in range(n) for b in range(n) for c in range(n)
        if D[a][c] > D[a][b] + D[b][c]],
    "symdiff": sorted(tuple(sorted(e)) for e in Dsym),
    "deg_symdiff": degrees(Dsym),
    "deg_formula_check": {
        str(v): 4 - 2 * len({e for e in E_T & E_Ts if v in e}) for v in range(n)},
    "n_2opt_neighbours": sum(1 for t in tours if t != T and kdist(T, t) == 2),
    "2opt_neighbour_costs": sorted(cost(t) for t in tours if t != T and kdist(T, t) == 2),
    "T_is_2opt_local": all(cost(t) >= cost(T) for t in tours if t != T and kdist(T, t) == 2),
    "T_is_3opt_local": all(cost(t) >= cost(T) for t in tours if t != T and kdist(T, t) <= 3),
    "dist_to_T_star": kdist(T, Ts),
    "symdiff_simple_cycle": is_simple_cycle(Dsym),
}

# N_cyc(T) under the stated definition: T' such that TsymdiffT' is a SINGLE
# alternating simple cycle.
cyc = []
for t in tours:
    if t == T:
        continue
    d = E_T ^ edges(t)
    if is_simple_cycle(d):
        cyc.append(t)
res["n_cyc_neighbourhood"] = len(cyc)
res["cyc_neighbour_costs"] = sorted(cost(t) for t in cyc)
res["T_is_CE_local_strict_definition"] = all(cost(t) >= cost(T) for t in cyc)
res["T_star_in_Ncyc"] = Ts in cyc

# two distinct alternating closed-trail decompositions of D (as vertex sequences)
res["alt_trail_decompositions"] = ["0-4-2-1-3-2-0", "0-4-2-3-1-2-0"]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ext1-five-point.json")
with open(out, "w") as f:
    json.dump(res, f, indent=1)
for k in ("n_tours", "cost_T", "cost_T_star", "optimal_cost", "optimal_tours",
          "triangle_inequality_violations", "deg_symdiff", "deg_formula_check",
          "n_2opt_neighbours", "2opt_neighbour_costs", "T_is_2opt_local",
          "T_is_3opt_local", "dist_to_T_star", "symdiff_simple_cycle",
          "n_cyc_neighbourhood", "cyc_neighbour_costs",
          "T_is_CE_local_strict_definition", "T_star_in_Ncyc"):
    print(f"{k:32s} {res[k]}")
print("written", out)
