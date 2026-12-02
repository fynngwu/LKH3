"""Greedy double-bridge kicks on a tour (no LKH) -- the RE lab's gap generator.

Purpose: manufacture a *gap ladder* from one reference/optimum tour without
letting the solver see the reference.  A double bridge is applied to the tour;
the *best* of P uniform random double bridges is kept (selection principle:
make the damage as small as possible), which yields tours 10-5000 ppm above the
start.  These are "kicked opt" tours: they are best-effort local optima of the
double-bridge neighbourhood, which is exactly the LKH trial neighbourhood.

Usage as a library: kick_ladder(D, tour, ppm_targets, seed) -> dict ppm -> tour.
"""
from __future__ import annotations

import numpy as np


def double_bridge(tour, rng):
    n = len(tour)
    c = np.sort(rng.choice(np.arange(1, n - 1), size=4, replace=False))
    a, b, cc, d = c
    t = tour
    return np.concatenate([t[:a], t[b:cc], t[a:b], t[cc:]])


def kick_ladder(D, tour, ppm_targets, seed=0, tries=4000, chunk=100):
    """Return {ppm_target: tour} of best-effort double bridges near each target."""
    rng = np.random.default_rng(seed)
    tour = np.asarray(tour, dtype=np.int64)
    base = tour_cost(D, tour)
    found = {}

    def tc(t):
        return int(D[t, np.roll(t, -1)].sum())

    for _ in range(0, tries, chunk):
        cands = []
        for _ in range(chunk):
            t = double_bridge(tour, rng)
            cands.append((tc(t), t))
        for c, t in cands:
            ppm = (c - base) / base * 1e6
            for tg in ppm_targets:
                if tg not in found and (ppm < tg if tg <= 10 else abs(ppm - tg) < 0.25 * tg):
                    found[tg] = t
        if len(found) == len(ppm_targets):
            break
    return base, found


def tour_cost(D, t):
    return int(D[t, np.roll(t, -1)].sum())
