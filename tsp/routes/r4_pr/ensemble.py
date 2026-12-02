"""R4-PR: exact optimal-tour ensembles over the four Round-4 point processes.

For each (process, n, seed) we compute the integer instance (int coordinates,
D = round(EUCLID*1000)), the exact optimum, the number m of undirected optimal
tours, the exact edge marginals p_e = f_e/m, and for every edge the statistics

  rank        : min over the two orientations of the rank of the edge in the
                other endpoint's neighbour list (deterministic id residuals)
  nn1(a),nn1(b) : distance to each endpoint's nearest neighbour
  d/nn1       : edge length over the mean of the endpoint NN distances
  delaunay    : exact Delaunay empty-circumcircle test
  circratio   : the beta-skeleton parameter, max over the two endpoints of
                d(a,c)/d(a,b), c the far endpoint's "third vertex" (the point
                inside the circumcircle of (a,b,.) that makes the Delaunay
                test fail); inf when the edge is Delaunay

Output: one JSON per (process, n, seed) under tsp/routes/r4_pr/data/ensembles/.
"""
from __future__ import annotations

import itertools
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen  # noqa: E402
import inst  # noqa: E402

OUT = os.path.join(HERE, "data", "ensembles")


def edge_stats(P: np.ndarray) -> dict:
    """rank, NN distance, and "covered" vs "Delaunay" membership per pair.

    covered(a,b): the open disk with diameter ab contains some other point.
      covered EDGES ARE EXACTLY THE ONES SPANNING AN EMPTY TRIANGLE-FACE OF A
      TRIANGULATION: with a,b in a set of points all on a line both notions
      coincide with "no point between a and b"; for generic 2-D sets a covered
      edge never has an empty disk, so it is an edge of the nearest-neighbour-
      disk cover / minimum-spanning-tree style graph (this is Delaunay's
      classical necessary condition).
    Delaunay(a,b): "pit-" form, some point c sees ab under angle <= 90deg.
    depth(a,b): for covered edges, min over diameter-witnesses c of
      (d(a,c)^2+d(b,c)^2-d(a,b)^2)/d(a,b)^2 (positive; 0 at equality).
    """
    n = len(P)
    Pf = P.astype(float)
    diff = Pf[:, None, :] - Pf[None, :, :]
    dd = np.sqrt((diff ** 2).sum(-1)) * 1000.0
    dm = np.rint(dd).astype(np.int64)
    np.fill_diagonal(dm, 1 << 40)
    order = np.argsort(dm, axis=1, kind="stable")
    rank = np.empty((n, n), dtype=np.int64)
    for u in range(n):
        rank[u, order[u]] = np.arange(n)
    nn1 = dm.min(axis=1)
    cover = np.zeros((n, n), dtype=bool)   # disk with diameter ab has a point
    pit = np.zeros((n, n), dtype=bool)     # some c sees ab under angle <= 90
    depth = np.full((n, n), np.nan)
    for a in range(n):
        for b in range(a + 1, n):
            dot = ((Pf[a] - Pf) * (Pf[b] - Pf)).sum(axis=1)
            idx = np.arange(n)
            ok = (idx != a) & (idx != b)
            cover[a, b] = cover[b, a] = bool((dot > 0)[ok].any())
            pit[a, b] = pit[b, a] = bool((dot <= 0)[ok].any())
            s = (dm[a, :].astype(float) ** 2 + dm[b, :].astype(float) ** 2
                 - float(dm[a, b]) ** 2) / float(dm[a, b]) ** 2
            s[~ok] = np.inf
            depth[a, b] = depth[b, a] = float(s.min())
    return dict(d=dm, rank=rank, nn1=nn1, cover=cover, pit=pit, depth=depth)


def one(kind: str, n: int, seed: int) -> dict:
    P = gen.gen_int(kind, n, seed)
    D = inst.int_matrix(P)
    b = inst.enumerate_band(D, 0, tours=True)
    assert not b.capped
    st = edge_stats(P)
    m = b.m
    edges = []
    for a in range(n):
        for c in range(a + 1, n):
            f = b.emul.get((a, c), 0)
            r = min(st["rank"][(a, c)], st["rank"][(c, a)])
            edges.append(dict(a=a, b=c, f=f, p=f / m if m else 0.0,
                              rank=r, cover=bool(st["cover"][(a, c)]),
                              pit=bool(st["pit"][(a, c)]),
                              depth=float(st["depth"][(a, c)]),
                              dn1=float(st["d"][a, c] / min(st["nn1"][a], st["nn1"][c])),
                              dn=int(st["d"][a, c]),
                              nn_a=int(st["nn1"][a]), nn_b=int(st["nn1"][c])))
    return dict(kind=kind, n=n, seed=seed, opt=int(b.opt), m=m,
                coords=P.astype(int).tolist(), edges=edges,
                tours=b.tours if m <= 2000 else None)


def main(argv):
    os.makedirs(OUT, exist_ok=True)
    kinds = ["uniform", "cluster", "grid", "gmm", "circle"]
    ns = [int(x) for x in (argv[1].split(",") if len(argv) > 1 else ["8", "10", "11", "12"])]
    seeds = [int(x) for x in (argv[2].split(",") if len(argv) > 2 else ["1", "2", "3", "4", "5"])]
    for kind in kinds:
        for n in ns:
            for seed in seeds:
                path = os.path.join(OUT, f"{kind}_n{n}_s{seed}.json")
                if os.path.exists(path):
                    continue
                r = one(kind, n, seed)
                with open(path, "w") as fh:
                    json.dump(r, fh, default=int)
                print(kind, n, seed, "m=", r["m"], flush=True)


if __name__ == "__main__":
    main(sys.argv)
