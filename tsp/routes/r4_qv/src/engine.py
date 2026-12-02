#!/usr/bin/env python3
"""Route QV: exact small-n engine for future-value (Q_H) ground truth.

Objects (all EXACT and exhaustive at the sizes used, n <= 10 for all tours):

  state      undirected Hamiltonian cycle on 1..n-1, canonical form
             (0, p1..p_{n-1}) with p1 < p_{n-1}; sorted by base-n code so that
             index = canonical rank.
  action     a) an elementary 3-opt move (tour -> tour), or
             b) a double-bridge kick (tour -> kick tour U), or
             c) a trial start point (the post-kick tour, from which LK descends).
  descent    D = deterministic best-improvement descent on the 3-opt
             neighbourhood (n-opt neighbourhood when n <= 7), strict tolerance
             TIE_EPS, fixed move order, ties by first move in that order.
             R(x) = attractor of x (root); c* = c(R(x)).
  Q_H(x)     future value of *reaching* state x, in the LKH sense:
                 Q_H(x) = c(x) - c(R(x))     [>= 0, excess over own root]
             (trial-level Q includes direct-candidate descent, see `trial_q`).
  g(s,a)     immediate gain = c(s) - c(a) (can be negative for kicks).

The python implementation here is a *reference*; the fast path used by the
experiments is `e1_exhaustive.py` (same definitions, vectorised, cross-checked
against this module by `selftest.py`).

Conventions that matter (charter rule on conventions):
  * undirected tours, n-opt neighbourhood enumerated as "remove k edges, reconnect
    the k paths with a permutation whose cycle is a single cycle";
  * improvements are strict: cost must drop by more than TIE_EPS = 1e-12, so
    equal-cost moves never count (D-MD-002).
"""
from __future__ import annotations

import itertools
from functools import lru_cache

import numpy as np

TIE_EPS = 1e-12


# ------------------------------------------------------------------ tours ----
def canonical(t):
    """Rotate to start at 0, orient so t[1] < t[-1]."""
    t = list(t)
    z = t.index(0)
    if z:
        t = t[z:] + t[:z]
    if t[1] > t[-1]:
        t = [t[0]] + t[1:][::-1]
    return tuple(t)


def encode(t, n):
    k = 0
    for v in t:
        k = k * n + v
    return k


def all_tours(n):
    """All (n-1)!/2 undirected tours, canonical, sorted by code."""
    out = []
    for p in itertools.permutations(range(1, n)):
        if p[0] < p[-1]:
            out.append((0,) + p)
    out.sort(key=lambda t: encode(t, n))
    return out


def tour_cost(t, D):
    n = len(t)
    return sum(D[t[i], t[(i + 1) % n]] for i in range(n))


# ------------------------------------------------------------- 3-opt neighbours
def _segments(t, cuts):
    n = len(t)
    segs, prev = [], 0
    for c in cuts:
        segs.append(t[prev:c])
        prev = c
    segs.append(t[prev:])
    return segs  # segs[j] = t[cuts[j-1]:cuts[j]]


def kopt_neighbours(t, D, k=3):
    """All tours one *elementary* k-opt move from t, with their costs.

    Implementation: choose k cut positions c1<...<ck in 1..n-1 (cut c is between
    positions c-1 and c).  The tour splits into paths P0..P{k-1}.  A reconnection
    is a permutation sigma of the paths, each used in forward or reversed
    direction (P0 fixes the rotation, so 2^(k-1) direction choices are needed;
    the overall reversal of a directed cycle is the identity on the undirected
    tour, hence orientation of the *visited cycle* is identified when
    canonicalised).  Every permutation applied to the path list yields a valid
    Hamiltonian cycle; connecting paths whose endpoints coincide is a no-op and
    is dropped as a non-move.  Deduplicated by canonical form.
    """
    n = len(t)
    seen = {}
    for cuts in itertools.combinations(range(1, n), k):
        segs = _segments(t, cuts)
        m = len(segs)
        for sigma in itertools.permutations(range(m)):
            for dirs in itertools.product((1, -1), repeat=m):
                cyc = []
                for j in sigma:
                    sc = segs[j]
                    cyc.extend(sc if dirs[j] == 1 else sc[::-1])
                # a genuine k-opt reconnection is a Hamiltonian cycle; skip
                # concatenations that repeat a vertex (e.g. an arc placed next
                # to itself, whose shared endpoint coincides).  Without this
                # filter `canonical()` silently *closes the gap* by relabelling
                # and fabricates "neighbours" -- the bug found 2026-12-02.
                if len(set(cyc)) != n:
                    continue
                ct = canonical(cyc)
                if ct in seen:
                    continue
                seen[ct] = None
    out = {}
    for ct in seen:
        out[ct] = tour_cost(ct, D)
    return out


# ---------------------------------------------------------------- descents ---
class Landscape:
    """Lazy 3-opt descent landscape on a full tour space (n <= 10)."""

    def __init__(self, D, tours=None, k=3):
        self.D = D
        self.n = D.shape[0]
        self.k = min(k, self.n) if self.n < 8 else k
        self.tours = tours if tours is not None else all_tours(self.n)
        self.index = {t: i for i, t in enumerate(self.tours)}
        self.cost = np.array([tour_cost(t, D) for t in self.tours])
        self._nb = {}

    def neighbours(self, i):
        if i not in self._nb:
            nb = []
            for t, c in kopt_neighbours(self.tours[i], self.D, self.k).items():
                j = self.index.get(t)
                if j is not None and j != i:
                    nb.append((j, c))
            self._nb[i] = nb
        return self._nb[i]

    def step(self, i):
        """Best-improvement step: neighbour with max gain (> TIE_EPS), ties by
        first in `neighbours` order (which is the enumeration order above,
        deterministic given the tour)."""
        best, bg = i, TIE_EPS
        ci = self.cost[i]
        for j, c in self.neighbours(i):
            g = ci - c
            if g > bg:
                best, bg = j, g
        return best

    def root(self, i):
        seen = 0
        while True:
            j = self.step(i)
            if j == i:
                return i
            i = j
            seen += 1
            if seen > len(self.tours):
                raise RuntimeError("descent did not terminate")


# ------------------------------------------------------------- stats helpers -
def spearman(x, y):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    if x.size < 3:
        return float("nan")
    rx = _rank(x)
    ry = _rank(y)
    return float(np.corrcoef(rx, ry)[0, 1])


def _rank(x):
    order = np.argsort(x, kind="stable")
    r = np.empty(x.size, float)
    r[order] = np.arange(x.size, float)
    # average ties
    vals, inv, cnt = np.unique(x, return_inverse=True, return_counts=True)
    sums = np.zeros(vals.size)
    np.add.at(sums, inv, r)
    return (sums / cnt)[inv]


def gen_instance(family, n, seed):
    rng = np.random.default_rng(seed)
    if family == "uniform":
        xy = rng.random((n, 2))
    elif family == "cluster":
        c = rng.random((3, 2))
        xy = c[rng.integers(0, 3, n)] + 0.15 * rng.standard_normal((n, 2))
    elif family == "circle":
        a = 2 * np.pi * (np.arange(n) + rng.random() * 0.3) / n
        xy = np.c_[np.cos(a), np.sin(a)]
    elif family == "grid":
        m = int(np.ceil(np.sqrt(n)))
        xy = np.array([[i, j] for i in range(m) for j in range(m)][:n], float)
        xy = xy / xy.max()
    elif family == "line":
        xy = np.c_[np.arange(n, dtype=float) + 0.01 * rng.random(n), np.zeros(n)]
    else:
        raise ValueError(family)
    d = xy[:, None, :] - xy[None, :, :]
    return xy, np.sqrt((d * d).sum(axis=2))


if __name__ == "__main__":
    # tiny smoke test
    _, D = gen_instance("uniform", 6, 1)
    L = Landscape(D)
    print(len(L.tours), L.cost.min(), L.cost.max())
