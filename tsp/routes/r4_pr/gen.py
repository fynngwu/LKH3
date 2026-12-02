"""R4-PR: instance generator for the Round-4 point processes.

Coordinates are INTEGER points in [0,1000]^2 (the instance of record); the
distance matrix is round(EUCLID*1000) (see inst.int_matrix).  Coordinates are
drawn first and rounded afterwards, so every process lives on the same
integer lattice but keeps its continuous character (except `grid`, which is a
perfect lattice on purpose, and `circle`).

Processes:
  uniform   : iid U[0,1]^2
  cluster   : K=4 uniform cluster centres, sigma=0.03, balanced labels
  grid      : perfect ceil(sqrt n) x ceil(sqrt n) lattice (exact ties)
  gmm       : 3..6 Gaussian components, Dirichlet weights, per-component sigma
  circle    : regular n-gon (convex position)
"""
from __future__ import annotations

import math

import numpy as np

SIDE = 1000.0


def gen_int(kind: str, n: int, seed: int) -> np.ndarray:
    """Integer coordinates, shape (n, 2)."""
    rng = np.random.default_rng(seed)
    if kind == "uniform":
        P = rng.random((n, 2))
    elif kind == "cluster":
        K = 4
        cen = rng.random((K, 2))
        lab = np.arange(n) % K
        lab = lab[rng.permutation(n)]
        P = cen[lab] + 0.03 * rng.standard_normal((n, 2))
    elif kind == "grid":
        g = int(math.ceil(math.sqrt(n)))
        pts = np.array([(i, j) for i in range(g) for j in range(g)], dtype=float)
        pts = pts[rng.permutation(len(pts))][:n]
        P = pts / (g - 1)
    elif kind == "gmm":
        K = int(rng.integers(3, 7))
        cen = rng.random((K, 2))
        w = rng.dirichlet(np.ones(K))
        lab = rng.choice(K, n, p=w)
        sd = 0.01 + 0.09 * rng.random(K)
        P = cen[lab] + sd[lab][:, None] * rng.standard_normal((n, 2))
    elif kind == "circle":
        t = 2 * np.pi * np.arange(n) / n
        P = np.stack([0.5 + 0.5 * np.cos(t), 0.5 + 0.5 * np.sin(t)], 1)
    else:
        raise ValueError(kind)
    P = np.clip(P, 0.0, 1.0)
    Q = np.rint(P * SIDE).astype(np.int64)
    # break accidental coincident points (cluster/gmm tails) deterministically
    seen = set()
    for i in range(n):
        key = (int(Q[i, 0]), int(Q[i, 1]))
        while key in seen:
            Q[i, 0] += 1
            key = (int(Q[i, 0]), int(Q[i, 1]))
        seen.add(key)
    return Q
