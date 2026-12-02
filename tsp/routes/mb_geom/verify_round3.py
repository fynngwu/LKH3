"""Independent exact checks of the M-B Round 3 fixtures (Python stdlib only).

Run from the repo root:
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 9 \
        python3 -B tsp/routes/mb_geom/verify_round3.py

No predecessor geometry, solver, tours file, or floating-point comparison is used.
"""

import json
from fractions import Fraction
from itertools import combinations, permutations, product
from math import isqrt

SCALE = 10**12


def delta(p, q):
    return p[0] - q[0], p[1] - q[1]


def det(u, v):
    return u[0] * v[1] - u[1] * v[0]


def contact(a, b, c, d):
    """Classify closed-segment contact by solving a + t*u = c + s*v."""
    u, v, w = delta(b, a), delta(d, c), delta(c, a)
    den = det(u, v)
    if den:
        ts = (Fraction(det(w, v), den), Fraction(det(w, u), den))
        if not all(0 <= t <= 1 for t in ts):
            return "none", None
        interior = sum(0 < t < 1 for t in ts)
        return ("endpoint", "t-junction", "proper")[interior], ts
    direction = u if any(u) else v
    if not any(direction):
        return ("zero-contact" if a == c else "none"), None
    if det(w, direction):
        return "none", None
    axis = 0 if direction[0] else 1
    l1, r1 = sorted((a[axis], b[axis]))
    l2, r2 = sorted((c[axis], d[axis]))
    lo, hi = max(l1, l2), min(r1, r2)
    if lo > hi:
        return "none", None
    if not (any(u) and any(v)):
        return "zero-contact", None
    return ("overlap" if lo < hi else "endpoint"), None


def tour_edges(tour):
    return frozenset(tuple(sorted(e)) for e in zip(tour, tour[1:] + tour[:1]))


def tours(n):
    """One representative per undirected cycle (fix 0, choose orientation)."""
    for rest in permutations(range(1, n)):
        if rest[0] < rest[-1]:
            yield (0, *rest)


def distances(points):
    return {(i, j): sum(x * x for x in delta(points[i], points[j]))
            for i, j in combinations(range(len(points)), 2)}


def sum_bounds(edges, squared):
    """Bounds for a sum of radicals, both in units of 10**-12."""
    lo = hi = 0
    for e in edges:
        radicand = squared[e] * SCALE**2
        r = isqrt(radicand)
        lo += r
        hi += r + int(r * r != radicand)
    return lo, hi


def gap_bounds(old, new, squared):
    lo, hi = sum_bounds(old - new, squared)
    nl, nh = sum_bounds(new - old, squared)
    return lo - nh, hi - nl


def nint(squared):
    root_floor = isqrt(squared)
    return root_floor + int(4 * squared >= (2 * root_floor + 1)**2)


def rounded(edges, squared):
    return sum(nint(squared[e]) for e in edges)


def intersections(points, edges):
    for (a, b), (c, d) in combinations(sorted(edges), 2):
        kind, _ = contact(*(points[i] for i in (a, b, c, d)))
        yield kind, len({a, b, c, d}) == 4


def verify_non_crossing():
    points = ((100, 100), (700, 100), (800, 600), (400, 700),
              (100, 600), (400, 300), (220, 180), (580, 180))
    t = (0, 1, 2, 3, 4, 7, 6, 5)
    splice = (0, 1, 2, 3, 4, 5, 6, 7)
    best = (0, 4, 3, 2, 1, 7, 6, 5)
    assert len(set(points)) == len(points) and sorted(t) == list(range(len(points)))
    squared = distances(points)
    base, simple, winner = map(tour_edges, (t, splice, best))
    seen = list(intersections(points, base))
    assert len(seen) == 28 and seen.count(("none", True)) == 19
    assert seen.count(("t-junction", True)) == 1
    assert seen.count(("endpoint", False)) == 7 and seen.count(("overlap", False)) == 1
    kind, ts = contact(points[0], points[5], points[6], points[7])
    assert kind == "t-junction" and ts == (Fraction(2, 5), 0)
    assert contact(points[0], points[5], points[5], points[6])[0] == "overlap"
    assert set(intersections(points, simple)) == {("none", True), ("endpoint", False)}
    perturbed = points[:6] + ((220, 179),) + points[7:]
    for edge_set in (base, simple):
        after = list(intersections(perturbed, edge_set))
        assert after.count(("none", True)) == 20 and after.count(("endpoint", False)) == 8
    all_cycles = [tour_edges(tour) for tour in tours(len(points))]
    assert len(set(all_cycles)) == len(all_cycles) == 2520
    neighbours = [edges for edges in all_cycles if len(base - edges) == 2]
    assert len(neighbours) == 20 and simple in neighbours and winner in neighbours
    costs = [sum_bounds(edges, squared) for edges in (base, simple, winner)]
    assert costs[1][1] < costs[0][0]
    assert all(costs[2][1] < sum_bounds(edges, squared)[0]
               for edges in neighbours if edges != winner)
    gain = gap_bounds(base, simple, squared)
    assert gain[0] > 0 and gap_bounds(base, simple, distances(perturbed)) == gain
    return {"all_cycles": len(all_cycles), "neighbours": len(neighbours),
            "proper_crossings": 0,
            "t_junction": {"edges": ((0, 5), (6, 7)), "parameters": tuple(map(str, ts))},
            "adjacent_overlap_edges": ((0, 5), (5, 6)),
            "tour": t, "splice": splice, "unique_best_neighbour": best,
            "exact_cost_bounds_scaled": costs, "splice_exact_gain_bounds_scaled": gain,
            "simple_after_moving_point_6_to": perturbed[6]}


def verify_quadrilateral(m, s, threshold, rounded_gain):
    points = ((0, m), (s, m), (m, 0), (m, s))
    squared = distances(points)
    crossing = tour_edges((0, 1, 2, 3))
    hull = tour_edges((0, 1, 3, 2))
    kind, ts = contact(points[0], points[3], points[1], points[2])
    assert kind == "proper"
    assert set(intersections(points, hull)) == {("none", True), ("endpoint", False)}
    assert len(crossing - hull) == 2
    cycles = list(tours(4))
    assert len(cycles) == 3
    costs = [(tour, rounded(tour_edges(tour), squared)) for tour in cycles]
    best = min(cost for _, cost in costs)
    winners = [tour for tour, cost in costs if cost == best]
    expected = [(0, 1, 2, 3)] if rounded_gain < 0 else [(0, 1, 2, 3), (0, 1, 3, 2)]
    assert winners == expected
    hull_hi = sum_bounds(hull, squared)[1]
    assert all(hull_hi < sum_bounds(tour_edges(t), squared)[0]
               for t in cycles if tour_edges(t) != hull)
    lo, hi = gap_bounds(crossing, hull, squared)
    assert 0 < lo <= hi < threshold * SCALE
    if (m, s) != (4, 2):
        assert lo > threshold * SCALE - SCALE // 50
    assert rounded(crossing, squared) - rounded(hull, squared) == rounded_gain
    r = {(i, j): nint(squared[tuple(sorted((i, j)))]) if i != j else 0
         for i, j in product(range(4), repeat=2)}
    return {"m": m, "s": s, "segment_parameters": tuple(map(str, ts)),
            "exact_gain_bounds_scaled": (lo, hi), "rounded_gain": rounded_gain,
            "rounded_tour_costs": costs,
            "rounded_triangle_violations": sum(r[i, j] > r[i, k] + r[k, j]
                                               for i, j, k in product(range(4), repeat=3))}


def verify_degeneracies():
    cases = [
        ("antipodal", ((-1, 0), (1, 0), (0, -1), (0, 1)), "proper", (1, 1)),
        ("collinear_overlap", ((0, 0), (3, 0), (2, 0), (1, 0)), "overlap", (0, 1)),
        ("collinear_contact", ((0, 0), (2, 0), (2, 0), (3, 0)), "endpoint", (0, 0)),
        ("t_junction", ((-2, 0), (2, 0), (0, 0), (0, 3)), "t-junction", (1, 1)),
        ("coincident_endpoints", ((0, 0), (1, 0), (0, 1), (0, 0)), "endpoint", (0, 1)),
        ("zero_length", ((1, 0), (1, 0), (0, 0), (2, 0)), "zero-contact", (0, 0)),
    ]
    old = frozenset(((0, 1), (2, 3)))
    new_matchings = (frozenset(((0, 2), (1, 3))), frozenset(((0, 3), (1, 2))))
    for name, points, kind, signs in cases:
        assert contact(*points)[0] == kind, name
        for new, sign in zip(new_matchings, signs):
            lo, hi = gap_bounds(old, new, distances(points))
            assert (lo > 0 if sign else (lo, hi) == (0, 0)), name
    return [name for name, *_ in cases]


def main():
    report = {
        "interval_scale": SCALE,
        "non_crossing_n8": verify_non_crossing(),
        "reversal_n4": verify_quadrilateral(4, 2, 1, -1),
        "near_reversal_threshold_n4": verify_quadrilateral(59584, 408, 1, -1),
        "near_strict_threshold_n4": verify_quadrilateral(10293, 239, 2, 0),
        "degeneracy_fixtures_checked": verify_degeneracies(),
    }
    assert report["reversal_n4"]["rounded_triangle_violations"] == 0
    print(json.dumps(report, separators=(",", ":")))


if __name__ == "__main__":
    main()
