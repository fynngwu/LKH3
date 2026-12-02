#!/usr/bin/env python3
"""Independent stdlib reproduction of the five-city EXT1-01 witness.

  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 8 \
    .venv/bin/python tsp/routes/ma_graph/repro_ext1.py --repro

No route transition or LP library is used. Add --write for the compact JSON.
"""
from collections import Counter
from itertools import permutations
import json
from pathlib import Path
import sys

C5 = [
    [0, 10, 10, 20, 20],
    [10, 0, 10, 10, 20],
    [10, 10, 0, 10, 10],
    [20, 10, 10, 0, 10],
    [20, 20, 10, 10, 0],
]
T5 = (0, 1, 2, 3, 4)
TS5 = (0, 1, 3, 4, 2)


def edges(t):
    return frozenset(tuple(sorted(e)) for e in zip(t, t[1:] + t[:1]))


def cost(c, t):
    return sum(c[a][b] for a, b in edges(t))


def cyclic_single_trails(t, s):
    """Walk all D-edges once; canonically quotient cyclic order by rotation/reversal."""
    red = edges(t)
    d = red ^ edges(s)
    if not d:
        return set()
    anchor = min(d)
    found = set()

    def visit(path, left, last_red):
        u = path[-1]
        if not left:
            if u == path[0] and last_red != (anchor in red):
                w = path[:-1]
                found.add(min(q[i:] + q[:i] for q in (w, w[::-1]) for i in range(len(q))))
            return
        for e in left:
            if u in e and (e in red) != last_red:
                nxt = e[1] if u == e[0] else e[0]
                visit(path + (nxt,), left - {e}, e in red)

    # Every cyclic trail can start with anchor in this orientation after reversal.
    visit(anchor, d - {anchor}, anchor in red)
    return found


def main():
    all5 = [(0, *p) for p in permutations(range(1, 5)) if p[0] < p[-1]]
    costs = {t: cost(C5, t) for t in all5}
    opt = min(costs.values())
    nb = {t: c for t, c in costs.items() if len(edges(T5) - edges(t)) == 2}
    d = edges(T5) ^ edges(TS5)
    deg = Counter(v for e in d for v in e)
    triangles = sum(C5[a][b] > C5[a][x] + C5[x][b] for a, b, x in permutations(range(5), 3))
    walks = cyclic_single_trails(T5, TS5)
    paths = {(0, 2, 1, 3, 2, 4), (0, 2, 3, 1, 2, 4)}
    support_count = len({edges(w) for w in walks})
    x = (-1, 1, 0, -1, 1)
    square_form = sum(x[i] * x[j] * C5[i][j] ** 2 for i in range(5) for j in range(5))
    assert len(all5) == 12 and len(nb) == 5 and sorted(nb.values()) == [60, 60, 60, 60, 80]
    assert triangles == 0 and costs[T5] == 60 and opt == 50
    optimum_tours = [list(t) for t in all5 if costs[t] == opt]
    assert optimum_tours == [list(TS5)] and walks == paths and support_count == 1
    assert len(d) == 6 and tuple(deg[i] for i in range(5)) == (2, 2, 4, 2, 2)
    assert sum(x) == 0 and square_form == 200
    out = {"matrix": C5, "T": T5, "S": TS5, "triangle_violations": triangles,
           "T_cost": costs[T5], "optimal_cost": opt, "optimal_tours": optimum_tours,
           "all_costs": {"".join(map(str, t)): c for t, c in costs.items()},
           "N2_costs": sorted(nb.values()), "D": sorted(d), "deg_D": [deg[i] for i in range(5)],
           "canonical_cyclic_trails": sorted(walks), "support_partitions": support_count,
           "gain_added_minus_removed": costs[TS5] - costs[T5],
           "non_euclidean_zero_sum_vector": x, "squared_distance_form": square_form}
    if "--write" in sys.argv:
        Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=1) + "\n")
    print("EXT1-01: costs 60 vs 50; two different cyclic trails, one support partition; exact non-Euclidean")


if __name__ == "__main__":
    main()
