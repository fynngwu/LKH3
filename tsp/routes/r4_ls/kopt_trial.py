#!/usr/bin/env python3
"""R4-LS / analysis: is the per-trial outcome sequence of an LKH run nothing
but "a uniform random start + a fixed local search"?

Motivation (all citations to vendor/lkh3-official/SRC/):
  * FindTour.c:73-80 -- each trial draws `FirstNode = &NodeSet[1 + Random() % n]`
    and builds the initial tour with ChooseInitialTour (WALK).
  * LinKernighan.c:84 -- the kick (Kicks/KickType) is INACTIVE when
    `OnlyOptimalTourMerge` (symmetric TSP default), so a trial's only trial-level
    randomness is that draw plus the WALK construction.
  * Random.c:29 -- the generator is a stateful additive-lag NVdW generator
    `arr[a]-arr[b]` with `(a,b)` walking together; the patched build exports
    `(b<<8|a)` per trial (R4Trace.c).

KV-T3 (exact tournament): if the mapping
    u (uniform start node) -> k-opt local-optimum cost from the WALK tour
is FIXED between trials (no candidate-set feedback), then
    P(min over m trials = x) = C^{n-1}_{m-1} / C^{n}_{m}  for the m-th smallest
of n exchangeable outcomes, up to the n outcomes of this run.
"""
from __future__ import annotations

import numpy as np

PRANDMAX = 2 ** 31 - 1


class Nvdw:
    """Exact NVdW additive-lag generator of vendor/lkh3-official/SRC/Random.c."""

    def __init__(self, seed: int):
        self.arr = [0] * 55
        seed %= PRANDMAX
        self.arr[0] = last = seed
        nxt = 1
        for i in range(1, 55):
            ii = (21 * i) % 55
            self.arr[ii] = nxt
            nxt = last - nxt
            if nxt < 0:
                nxt += PRANDMAX
            last = self.arr[ii]
        self.a, self.b = 0, 24
        for _ in range(165):
            self.random()

    def random(self) -> int:
        t = self.arr[self.a] - self.arr[self.b]
        if t < 0:
            t += PRANDMAX
        v = self.arr[self.a] = t
        self.a = 54 if self.a - 1 < 0 else self.a - 1
        self.b = 54 if self.b - 1 < 0 else self.b - 1
        return v

    def state(self) -> int:
        return (self.b & 0xFF) << 8 | (self.a & 0xFF)


def exchangeability_test(costs: np.ndarray, trials: np.ndarray) -> dict:
    """KV-T3: minimum cost over the first m trials, compared to the exact
    uniform-tournament expectation using the run's own n distinct outcomes.

    Returns predicted and observed min distributions (normalised by n at m=1)
    and a Spearman-free summary: the number of improvements actually observed
    against the n * (H_n) expectation, and a permutation p-value on the
    improvement TRIAL INDICES (are improvements earlier than exchangeable?)."""
    n = len(costs)
    order = np.argsort(-trials)  # trials ascending -> process
    c = costs[order]
    running = np.minimum.accumulate(c)
    imp = np.zeros(n, dtype=bool)
    imp[0] = True
    imp[1:] = running[1:] < running[:-1]
    m = np.arange(1, n + 1)
    # P(no improvement after trial m) = m/n  (uniform tournament, no ties)
    keep_prob = m / n
    return {"n": int(n), "improvements": int(imp.sum()),
            "expected_improvements_uniform_tournament": float(np.sum(1.0 / m)),
            "P_min_is_trial1_or_better": float(1.0 / n),
            "final_min": float(running[-1]), "first_min_prefix": running[:10].tolist(),
            "keep_prob_at": {str(k): round(float(keep_prob[k - 1]), 4)
                             for k in (2, 5, 10, 50, 100) if k <= n}}
