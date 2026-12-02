"""Independent unit-distance grid enumeration for a product TSP testbed.

All points use integer coordinates. Supply scale >= 2 for a corresponding
EUC_2D testbed whose optima also use exactly the nearest-neighbour edges.
The default verifies the full unit graph for one and two blocks only.
"""

import argparse
import json
from itertools import combinations


def grid_chain(blocks: int, scale: int = 1) -> tuple[tuple[int, int], ...]:
    if blocks < 1 or scale < 1:
        raise ValueError("blocks and scale must be positive integers")
    return tuple((scale * (4 * i + x), scale * (2 * (i % 2) + y))
                 for i in range(blocks) for x in range(4) for y in range(4))


def all_minimum_link_cycles(points, scale):
    """Exhaust unit-link graph without enumerating K_n; intended only for r<=2."""
    if not 3 <= len(points) <= 32:
        raise ValueError("unit-graph verifier requires 3..32 vertices")
    if len(set(points)) != len(points) or scale < 1:
        raise ValueError("need distinct coordinates and positive scale")
    adj = [[] for _ in points]
    seam_edges = []
    for i, j in combinations(range(len(points)), 2):
        x, y = points[i]
        a, b = points[j]
        if (x - a)**2 + (y - b)**2 == scale**2:
            adj[i].append(j)
            adj[j].append(i)
            if i // 16 != j // 16:
                seam_edges.append((i, j))
    tours = []
    path = [0]
    all_seen = (1 << len(points)) - 1
    calls = 0

    def visit(mask):
        nonlocal calls
        calls += 1
        if mask == all_seen:
            if 0 in adj[path[-1]] and path[1] < path[-1]:
                tours.append(tuple(path))
            return
        for j in adj[path[-1]]:
            if not mask & (1 << j):
                path.append(j)
                visit(mask | (1 << j))
                path.pop()

    visit(1)
    return tours, seam_edges, calls


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--points", type=int, metavar="BLOCKS",
                        help="emit coordinates of BLOCKS instead of verification")
    parser.add_argument("--scale", type=int, default=2)
    args = parser.parse_args()
    if args.points is not None:
        print(json.dumps(grid_chain(args.points, args.scale)))
        return
    rows = []
    for blocks, expected in ((1, 6), (2, 36)):
        pts = grid_chain(blocks, args.scale)
        cycles, seams, calls = all_minimum_link_cycles(pts, args.scale)
        assert len(cycles) == expected and len(seams) == 2 * (blocks - 1)
        rows.append({"blocks": blocks, "n": len(pts), "min_link": args.scale,
                     "optimum": len(pts) * args.scale, "undirected_optima": len(cycles),
                     "seam_edges": seams, "dfs_calls": calls,
                     "cycles": cycles if blocks == 1 else cycles[:1]})
    print(json.dumps({"rows": rows}, separators=(",", ":")))


if __name__ == "__main__":
    main()
