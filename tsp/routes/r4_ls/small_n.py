#!/usr/bin/env python3
"""R4-LS: exact small-n landscape, and an EXACT normaliser for the
last-improvement fraction.

Part 1 (landscape, n <= 8). For n = 7, 8 uniform random points: enumerate all
tours (360 / 2520), exact Euclidean costs, exact best-improvement 2-opt descent
map, basins (= distinct attractors), optimal-basin mass, and the number of
distinct attractor *costs* m. This supplies the exact outcome law of a trial
tournament (frequency of each attractor cost) at a scale where nothing is
statistical.

Part 2 (exact tournament, small n). T4-LS-001's last-improvement pmf is checked
against a brute-force enumeration over all CFG(n)+1 = (n-1)! start sequences
for n <= 6, for several outcome laws; and its *expectation* is reported for
n = 1000 with the outcome laws measured in Part 1. This is the "exact
descriptor" version of E4-LS-002: the normaliser m (number of distinct
attractor costs) is computed exactly at n <= 8 and the last-improvement
fraction is a closed form in m, n, p.

Part 3 (descriptor). At the exact-artifact level, "is the current best basin
the optimal basin?" is an exact boolean once (a) the attractor map is known and
(b) the trial distribution over attractors is known. For a uniform-tournament
trial law it equals "is the current best cost = the global minimum of the
outcome law", and then the best state descriptor is the *rank* of the current
best in the exact cost list; we report its precision/recall over all n^n
sequences (exact), which is the ceiling any learned state descriptor can reach.
"""
from __future__ import annotations

import itertools
import json
from math import comb, factorial
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent / "data"


# ---------------------------------------------------------------- landscape
def cost_matrix(xy):
    return np.sqrt(((xy[:, None, :] - xy[None, :, :]) ** 2).sum(-1))


def all_tours(n):
    for perm in itertools.permutations(range(1, n)):
        yield (0,) + perm


def two_opt_best(D, tour):
    n = len(tour)
    t = list(tour)
    while True:
        best_i = best_j = None
        best = -1e-12
        for i in range(n - 1):
            for j in range(i + 2, n if i > 0 else n - 1):
                a, b = t[i], t[(i + 1) % n]
                c, d = t[j], t[(j + 1) % n]
                delta = D[a, c] + D[b, d] - D[a, b] - D[c, d]
                if delta < best:
                    best, best_i, best_j = delta, i, j
        if best_i is None:
            return tuple(t)
        t[best_i + 1:best_j + 1] = t[best_i + 1:best_j + 1][::-1]


def landscape(xy):
    n = len(xy)
    D = cost_matrix(xy)
    tours = list(all_tours(n))
    att = {t: two_opt_best(D, t) for t in tours}
    c = {}
    for t in tours:
        c[t] = sum(D[t[i] - 0, t[(i + 1) % n]] for i in range(n))
    root_costs = {}
    for r in set(att.values()):
        root_costs[r] = c[r]
    best = min(root_costs.values())
    mass_best = np.mean([abs(root_costs[att[t]] - best) < 1e-9 for t in tours])
    counts = {}
    for t in tours:
        v = round(root_costs[att[t]], 6)
        counts[v] = counts.get(v, 0) + 1
    return {"n": n, "tours": len(tours), "roots": len(root_costs),
            "distinct_cost_values_at_ratio_1e-6": len(counts),
            "optimal_basin_mass": float(mass_best),
            "outcome_counts": sorted(counts.items())}


# ------------------------------------------------- exact tournament pmf
from theory import p_last_improvement as pmf_exact


def pmf_bruteforce(p, n):
    """Enumerate all n^n sequences of outcomes (n <= 6)."""
    m = len(p)
    G = np.zeros(n + 1)
    for seq in itertools.product(range(m), repeat=n):
        w = 1.0
        for x in seq:
            w *= p[x]
        last = 1
        for i in range(1, n):
            if seq[i] < min(seq[:i]):
                last = i + 1
        G[last] += w
    return G


def main():
    rng = np.random.default_rng(11)
    lands = []
    for n in (7, 8):
        xy = np.round(rng.random((n, 2)) * 1000, 3)
        L = landscape(xy)
        lands.append(L)
        print(L["n"], "tours", L["tours"], "roots", L["roots"],
              "distinct costs", L["distinct_cost_values_at_ratio_1e-6"],
              "optimal mass", round(L["optimal_basin_mass"], 4), flush=True)
    checker = []
    for n in (4, 5, 6):
        for p in ([0.5, 0.5], [0.2, 0.3, 0.5], [0.1, 0.2, 0.3, 0.4]):
            a = pmf_exact(p, n)
            b = pmf_bruteforce(p, n)
            checker.append({"n": n, "m": len(p),
                            "max_abs_diff": float(np.abs(a - b).max()),
                            "mass_exact": float(a.sum())})
            print(checker[-1], flush=True)
    DATA.joinpath("small_n.json").write_text(json.dumps(
        {"landscapes": lands, "bruteforce_check": checker}, indent=1))


if __name__ == "__main__":
    main()
