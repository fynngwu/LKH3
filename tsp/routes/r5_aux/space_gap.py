"""How much is lost by fixing the internal block order (S1) versus keeping it
free (S2)?  Round-5, Lead probe; feeds A9's choice of compressed space.

For a partition of the vertices into path blocks and an incumbent tour T:
  S1(T)  = tours that traverse each block contiguously in T's internal order
           (`coarsen.solve_ports` over the blocks written in T's order)
  S2     = tours that visit each block contiguously in ANY internal order
           (brute force over all tours at n <= 10)
Reported: opt, min S1, min S2, and the two losses.

Run: .venv/bin/python -m tsp.routes.r5_aux.space_gap
"""
from __future__ import annotations
import itertools, random, statistics
import numpy as np
from tsp.mathtools.coarsen import (iter_tours, tour_edges, edges_cost, opt_ports,
                                   solve_ports, n_tours)


def fixed_partition(n, sizes):
    """A partition that does NOT depend on any tour: consecutive vertex indices."""
    blocks, pos = [], 0
    for s in sizes:
        blocks.append(list(range(pos, pos + s)))
        pos += s
    assert pos == n
    return blocks


def induced_order(tour, block):
    """The order in which `tour` visits `block`, walked from the block's first
    vertex in tour order (so S1's internal path is the incumbent's own path)."""
    n = len(tour)
    pos = {v: i for i, v in enumerate(tour)}
    start = min(block, key=lambda v: pos[v])
    k = pos[start]
    seq = [tour[(k + i) % n] for i in range(n)]
    return [v for v in seq if v in set(block)]


def is_contiguous(tour, blocks):
    """True iff every block occupies exactly one cyclic run of the tour.

    Counting runs is the only correct test: a run may wrap around position 0,
    so comparing sorted positions (the first version of this file did that) both
    accepts and rejects the wrong tours.
    """
    n = len(tour)
    owner = {}
    for bi, b in enumerate(blocks):
        for v in b:
            owner[v] = bi
    labels = [owner[v] for v in tour]
    runs = 0
    for i in range(n):
        if labels[i] != labels[i - 1]:
            runs += 1
    # one run per block, and the cyclic sequence must not start mid-run
    return runs == len(blocks)


def min_s2(C, blocks):
    best = None
    for t in iter_tours(len(C)):
        if is_contiguous(t, blocks):
            c = edges_cost(C, tour_edges(t))
            if best is None or c < best:
                best = c
    return best


def two_opt_optimum(C):
    """Deterministic 2-opt descent from the identity tour (a realistic incumbent)."""
    n = len(C)
    t = list(range(n))
    improved = True
    while improved:
        improved = False
        for i in range(n - 1):
            for j in range(i + 2, n):
                if i == 0 and j == n - 1:
                    continue
                a, b, c_, d = t[i], t[i + 1], t[j], t[(j + 1) % n]
                if C[a, c_] + C[b, d] < C[a, b] + C[c_, d]:
                    t[i + 1:j + 1] = reversed(t[i + 1:j + 1])
                    improved = True
    return t


def gen(n, rs, kind):
    if kind == "L1":
        pts = [(int(rs.randint(0, 100)), int(rs.randint(0, 100))) for _ in range(n)]
    elif kind == "clustered":
        pts = []
        for c in range(3):
            cx, cy = int(rs.randint(0, 100)), int(rs.randint(0, 100))
            for _ in range((n + 2) // 3):
                if len(pts) < n:
                    pts.append((cx + int(rs.randint(0, 6)), cy + int(rs.randint(0, 6))))
        pts = pts[:n]
    else:
        pts = [(int(rs.randint(0, 100)), int(rs.randint(0, 100))) for _ in range(n)]
    C = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        for j in range(n):
            if kind == "euclid":
                C[i, j] = int(round(((pts[i][0] - pts[j][0]) ** 2 + (pts[i][1] - pts[j][1]) ** 2) ** 0.5))
            else:
                C[i, j] = abs(pts[i][0] - pts[j][0]) + abs(pts[i][1] - pts[j][1])
    return C


def main():
    rng = random.Random(4)
    print("n  kind       opt   minS1(optT) minS1(2optT)  minS2   loss_S1_opt loss_S1_loc loss_S2")
    rows = {k: [] for k in ("l1o", "l1l", "l2")}
    for kind in ("L1", "clustered", "euclid"):
        for trial in range(4):
            n = 9
            C = gen(n, np.random.RandomState(100 + trial), kind)
            opt = opt_ports(C)
            best_t = min(iter_tours(n), key=lambda t: edges_cost(C, tour_edges(t)))
            loc_t = two_opt_optimum(C)
            P = fixed_partition(n, [3, 3, 3])
            s1_opt = solve_ports(C, [induced_order(best_t, b) for b in P])
            s1_loc = solve_ports(C, [induced_order(loc_t, b) for b in P])
            s2 = min_s2(C, P)              # S2 ignores the incumbent's internal order
            assert s2 <= s1_loc and s2 <= s1_opt, (s2, s1_opt, s1_loc)
            print("%d  %-9s %4d     %4d         %4d      %4d      %4d         %4d        %4d"
                  % (n, kind, opt, s1_opt, s1_loc, s2, s1_opt - opt, s1_loc - opt, s2 - opt))
            rows["l1o"].append(s1_opt - opt)
            rows["l1l"].append(s1_loc - opt)
            rows["l2"].append(s2 - opt)
    for k, v in rows.items():
        print("%s: mean %.2f  median %.1f  min %d  max %d"
              % (k, statistics.mean(v), statistics.median(v), min(v), max(v)))


if __name__ == "__main__":
    main()
