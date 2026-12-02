"""Verify exact force-set price certificates on the metric K4 of the Lead note."""

import json
from itertools import combinations, permutations, product

EDGES = tuple(combinations(range(4), 2))
COST = dict(zip(EDGES, (3, 4, 2, 2, 4, 3), strict=True))
ROOT = 0
U, E, F = (0, 1), (0, 2), (1, 3)
CASES = (
    ((), (0, 0, 0, 0), 10),
    ((U,), (0, 0, 0, 0), 10),
    ((E,), (0, 0, 1, 0), 12),
    ((F,), (0, 0, -1, 0), 12),
    ((E, F), (0, 0, 0, 0), 12),
    ((U, E), (0, 0, 0, -2), 14),
)


def tour_edges(order):
    return frozenset(tuple(sorted((a, b))) for a, b in zip(order, order[1:] + order[:1]))


def main():
    cost = lambda edges: sum(COST[edge] for edge in edges)
    assert all(COST[tuple(sorted((a, b)))] < COST[tuple(sorted((a, d)))]
               + COST[tuple(sorted((d, b)))] for a, b, d in permutations(range(4), 3))
    tours = {tour_edges((0,) + path) for path in permutations(range(1, 4))}
    # On three nonroot vertices each pair of distinct edges forms a spanning tree.
    trees = [frozenset(on_root + off_root) for on_root, off_root in product(
        combinations([edge for edge in EDGES if ROOT in edge], 2),
        combinations([edge for edge in EDGES if ROOT not in edge], 2),
    )]
    assert len(tours) == 3 and len(trees) == 9 and tours <= set(trees)
    bounds = {}
    rows = []
    for forced, pi, expected in CASES:
        required = set(forced)
        primal = min(cost(tour) for tour in tours if required <= tour)
        dual = min(cost(tree) + sum(pi[a] + pi[b] for a, b in tree) - 2 * sum(pi)
                   for tree in trees if required <= tree)
        assert dual == primal == expected
        bounds[forced] = dual
        rows.append({"forced": forced, "price": pi, "lower_and_upper": dual})
    supermod_gap = bounds[(E, F)] + bounds[()] - bounds[(E,)] - bounds[(F,)]
    submod_gap = bounds[(U, E)] + bounds[()] - bounds[(U,)] - bounds[(E,)]
    assert supermod_gap < 0 < submod_gap
    print(json.dumps({"root": ROOT, "edge_order": EDGES, "weights": list(COST.values()),
                      "n_tours": len(tours), "n_rooted_1_trees": len(trees), "rows": rows,
                      "supermod_gap": supermod_gap, "submod_gap": submod_gap}, indent=2))


if __name__ == "__main__":
    main()
