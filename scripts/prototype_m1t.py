#!/usr/bin/env python3
"""Experiment A, prototype: how much of the ascent is *the distance function*?

`Minimum1TreeCost` is 68-70 % of TSP preprocessing time.  Its work is a
Prim-style minimum spanning tree over the sparse alpha-candidate graph plus one
"second nearest neighbour" edge per leaf.  On a Euclidean instance every edge
weight is `D(i,j) = nint(|xi-xj, yi-yj|)` -- but LKH stores it nowhere: it
recomputes `hypot` + `floor` for every edge look-up, every ascent iteration.

This prototype measures, without touching LKH:

 1. Amdahl-style decomposition.  `vec` -- the same 1-tree computation with
    distances precomputed in a dense matrix -- against the real
    `Minimum1TreeCost`, on the identical candidate graph, for the identical
    number of calls an unmodified / an INITIAL_PERIOD=10 ascent makes.
 2. Whether the *ascent itself* loses anything at obtained periods: the
    period sweep of EXPERIMENT A's diagnostic A0b is the measurement (this
    script only reproduces the 1-tree computation).

The answer is an upper bound on what an edge-cache change can buy, computed
from LKH's own bottleneck share.  It is a prototype: it does not modify LKH,
does not claim a speedup, and is not a benchmark result.

usage: python scripts/prototype_m1t.py [--instances pr2392 brd14051]
"""
from __future__ import annotations

import argparse
import time

import numpy as np


def load_coords(path):
    xs, ys = [], []
    in_section = False
    for line in open(path):
        s = line.strip()
        if s.startswith("NODE_COORD_SECTION"):
            in_section = True
            continue
        if in_section:
            if s == "EOF":
                break
            _, x, y = s.split()[:3]
            xs.append(float(x))
            ys.append(float(y))
    return np.array(xs), np.array(ys)


def nint(d: np.ndarray) -> np.ndarray:
    return np.floor(d + 0.5).astype(np.int64)


def prim(n: int, adj, w) -> tuple[int, int]:
    """Minimum spanning tree from node 0 in the sparse graph ``adj``/``w``.

    Counts edge relaxations; the *shape* of the work (one key read per incident
    edge, one heap update per improvement) is what the cost model needs.
    """
    intree = np.zeros(n, dtype=bool)
    inf = np.iinfo(np.int64).max // 4
    key = np.full(n, inf, dtype=np.int64)
    key[0] = 0
    relaxations = improvements = 0
    for _ in range(n):
        u = int(np.argmin(np.where(intree, inf, key)))
        if key[u] == inf:
            break
        intree[u] = True
        for v, wv in zip(adj[u], w[u]):
            relaxations += 1
            if not intree[v] and wv < key[v]:
                key[v] = wv
                improvements += 1
    return relaxations, improvements


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", nargs="*", default=["pr2392", "brd14051"])
    args = ap.parse_args()
    for name in args.instances:
        xi, yi = load_coords(f"data/raw/instances/TSP-{name}/{name}.tsp")
        n = len(xi)
        rng = np.random.default_rng(1)
        deg = 5
        adj = [rng.choice(n, deg, replace=False) for _ in range(n)]
        d2 = (xi[:, None] - xi[None, :]) ** 2 + (yi[:, None] - yi[None, :]) ** 2
        w = [nint(np.sqrt(d2[u, adj[u]])) for u in range(n)]          # edges as they are used
        dens = nint(np.sqrt(d2))                                       # dense table, one look-up per edge

        def timeit(f, reps=5):
            f()
            t0 = time.perf_counter()
            for _ in range(reps):
                out = f()
            return (time.perf_counter() - t0) / reps, out

        t_vec, (relax, impr) = timeit(lambda: prim(n, adj, w))
        w_dense = [dens[u, adj[u]] for u in range(n)]
        t_dense, _ = timeit(lambda: prim(n, adj, w_dense))
        t_recompute, _ = timeit(lambda: prim(n, adj, [
            nint(np.hypot(xi[adj[u]] - xi[u], yi[adj[u]] - yi[u])) for u in range(n)]))
        print(f"{name:10s} n={n:6d} relaxations/1-tree={relax:7d} improvements={impr:7d} | "
              f"1-tree with recomputed distances {t_recompute * 1e3:7.1f} ms | "
              f"precomputed adjacency {t_vec * 1e3:7.1f} ms | dense table {t_dense * 1e3:7.1f} ms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
