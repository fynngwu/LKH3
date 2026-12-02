#!/usr/bin/env python3
"""Verify five designed integer metrics with exact LP certificates and enumeration.

No LP solve, reference input, randomness, or timing/quality comparison. The
fractional points and multipliers are explicit; binary objects are independently
scored by their original costs. Stdout is a deterministic JSON summary.
"""
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import combinations, permutations
from math import factorial
import json

Edge = tuple[int, int]
Cut = frozenset[int]
Number = int | Q
Point = dict[Edge, Number]


@dataclass(frozen=True)
class Dual:
    y: tuple[Number, ...]
    cuts: tuple[tuple[Cut, Number], ...] = ()


@dataclass(frozen=True)
class Face:
    mandatory: frozenset[Edge]
    forbidden: frozenset[Edge]
    cuts: tuple[Cut, ...]

    def accepts(self, edges):
        return (self.mandatory <= edges and not self.forbidden & edges
                and all(sum(crosses(e, s) for e in edges) == 2 for s in self.cuts))


def edge(u, v):
    return (u, v) if u < v else (v, u)


def crosses(e, s):
    return (e[0] in s) != (e[1] in s)


def degrees(n, x):
    result = [0] * n
    for (u, v), mult in x.items():
        result[u] += mult
        result[v] += mult
    return result


def all_cuts(n):
    # One side per undirected cut (the side excluding vertex 0).
    for size in range(1, n):
        for s in combinations(range(1, n), size):
            yield frozenset(s)


def residuals(c, dual):
    return {e: c[e] - dual.y[e[0]] - dual.y[e[1]]
            - sum(price for s, price in dual.cuts if crosses(e, s)) for e in c}


def certify(n, c, x, dual, *, capped, sec=False, complete=True):
    assert len(dual.y) == n and set(x) <= set(c)
    assert degrees(n, x) == [2] * n and all(t >= 0 for t in x.values())
    assert sec or not dual.cuts
    if capped:
        assert all(t <= 1 for t in x.values())
    if sec:
        assert capped
        assert all(0 < len(s) < n and s <= set(range(n)) and price >= 0
                   for s, price in dual.cuts)
        assert all(sum(t for e, t in x.items() if crosses(e, s)) >= 2
                   for s in all_cuts(n))

    r = residuals(c, dual)
    lower_bound = 2 * sum(dual.y) + 2 * sum(p for _, p in dual.cuts)
    if capped:
        lower_bound += sum(min(t, 0) for t in r.values())
    else:
        assert all(t >= 0 for t in r.values())
    primal_value = sum(c[e] * t for e, t in x.items())
    assert primal_value == lower_bound

    face = Face(frozenset(e for e in c if r[e] < 0),
                frozenset(e for e in c if r[e] > 0),
                tuple(s for s, price in dual.cuts if price > 0))
    assert all(x.get(e, 0) == 1 for e in face.mandatory)
    assert all(x.get(e, 0) == 0 for e in face.forbidden)
    assert all(sum(t for e, t in x.items() if crosses(e, s)) == 2 for s in face.cuts)
    if capped and complete:
        # Opposite pinch: every edge not exposed by the dual has a strictly
        # interior value in this exact primal optimum, hence is not fixed.
        assert face.mandatory == {e for e in c if x.get(e, 0) == 1}
        assert face.forbidden == {e for e in c if x.get(e, 0) == 0}
    assert primal_value == int(primal_value)  # This is a fixture property only.
    return int(primal_value), face


def cycles(vertices):
    start, *tail = vertices
    for perm in permutations(tail):
        if perm[0] < perm[-1]:
            tour = (start,) + perm
            yield frozenset(edge(u, v) for u, v in zip(tour, perm + (start,)))


def factors(vertices):
    """Every binary 2-factor once: the next cycle contains the least vertex."""
    if not vertices:
        yield frozenset(), 0
        return
    for size in range(3, len(vertices) + 1):
        if len(vertices) - size in (1, 2):
            continue  # Cannot cover these vertices with simple cycles.
        for block in combinations(vertices[1:], size - 1):
            rest = tuple(v for v in vertices[1:] if v not in block)
            for tail, count in factors(rest):
                for ring in cycles((vertices[0],) + block):
                    yield ring | tail, count + 1


def exhaustive_binary(n, c, capped_value, capped_face, sec_value, sec_face, weaker):
    best_tour = best_factor = float('inf')
    optimal_tours = optimal_factors = n_factors = n_tours = cap_hits = sec_hits = 0
    may = must = frozenset()
    for edges, components in factors(tuple(range(n))):
        value = sum(c[e] for e in edges)
        n_factors += 1
        if value < best_factor:
            best_factor, optimal_factors = value, 0
        if value == best_factor:
            optimal_factors += 1
        assert capped_face.accepts(edges) == (value == capped_value)
        if weaker is not None:
            assert weaker.accepts(edges) == (value == capped_value)
        if components != 1:
            continue
        n_tours += 1
        cap_hits += (value == capped_value)
        sec_hits += (value == sec_value)
        assert sec_face.accepts(edges) == (value == sec_value)
        if value < best_tour:
            best_tour, optimal_tours, may, must = value, 0, frozenset(), edges
        if value == best_tour:
            optimal_tours += 1
            may |= edges
            must &= edges
    assert n_tours == factorial(n - 1) // 2
    assert n_factors == {4: 3, 6: 70, 10: 286884}[n]
    assert cap_hits == (optimal_tours if capped_value == best_tour else 0)
    assert sec_hits == (optimal_tours if sec_value == best_tour else 0)
    return best_factor, best_tour, {
        'binary_2factors': n_factors, 'tours': n_tours,
        'optimal_2factors': optimal_factors, 'optimal_tours': optimal_tours,
        'optimal_tour_mandatory': len(must), 'optimal_tour_forbidden': len(c) - len(may),
        'capped_certified_tours': cap_hits, 'sec_certified_tours': sec_hits,
    }


def connected(n, edges):
    seen = {0}
    while True:
        nxt = seen | {v for e in edges if crosses(e, seen) for v in e}
        if nxt == seen:
            return len(seen) == n
        seen = nxt


def summary(name, n, c, uncapped, capped, sec=None, weak_capped=None):
    # Positive integer metric with no triangle-inequality tolerance.
    assert set(c) == set(combinations(range(n), 2)) and min(c.values()) > 0
    for u, v, w in permutations(range(n), 3):
        assert c[edge(u, w)] <= c[edge(u, v)] + c[edge(v, w)]

    u_value, _ = certify(n, c, *uncapped, capped=False)
    c_value, c_face = certify(n, c, *capped, capped=True)
    s_value, s_face = certify(n, c, *(sec or capped), capped=True, sec=True)
    weak_face = None
    if weak_capped is not None:
        weak_val, weak_face = certify(n, c, capped[0], weak_capped, capped=True, complete=False)
        assert weak_val == c_value
    i_value, t_value, counts = exhaustive_binary(
        n, c, c_value, c_face, s_value, s_face, weak_face)
    assert u_value <= c_value <= min(s_value, i_value) <= max(s_value, i_value) <= t_value

    def flags(face):
        return {'mandatory': len(face.mandatory), 'forbidden': len(face.forbidden),
                'allowed_connected': connected(n, set(c) - face.forbidden)}

    result = {'case': name, 'n': n, 'values_U_C_I_S_T': [u_value, c_value, i_value, s_value, t_value],
              'capped_face': flags(c_face), 'sec_face': flags(s_face), **counts}
    if weak_face is not None:
        result['weak_capped_dual'] = {
            **flags(weak_face),
            'unexposed_mandatory': sorted(c_face.mandatory - weak_face.mandatory),
            'unexposed_forbidden': sorted(c_face.forbidden - weak_face.forbidden),
        }
    return result


def uniform_dual(n, y):
    return Dual((y,) * n)


def main():
    e4 = list(combinations(range(4), 2))
    e6 = list(combinations(range(6), 2))
    e10 = list(combinations(range(10), 2))
    m4 = {(0, 1), (2, 3)}
    doubled4 = {e: 2 for e in m4}
    half4, half6, half10 = (uniform_dual(n, Q(1, 2)) for n in (4, 6, 10))
    rows = [summary('uniform4', 4, dict.fromkeys(e4, 1), (doubled4, half4),
                    (dict.fromkeys(e4, Q(2, 3)), half4))]
    rows.append(summary('matching4', 4, {e: 1 if e in m4 else 2 for e in e4},
                        (doubled4, half4),
                        ({e: 1 if e in m4 else Q(1, 2) for e in e4}, uniform_dual(4, 1))))

    triangles = {(u, v) for u, v in e6 if u // 3 == v // 3}
    a = frozenset(range(3))
    bridge = (0, 3)
    bridge_costs = {e: 1 if e == bridge or e in triangles else 2 for e in e6}
    two_triangles = dict.fromkeys(triangles, 1)
    bridge_capped_dual = Dual(tuple(Q(3, 8) if v in bridge else Q(3, 4) for v in range(6)))
    bridge_sec_dual = Dual(tuple(Q(3, 8) if v in bridge else Q(5, 8) for v in range(6)),
                           ((a, Q(3, 4)),))
    bridge_sec_x = {bridge: 1, (1, 2): 1, (4, 5): 1,
                    **dict.fromkeys([(0, 1), (0, 2), (3, 4), (3, 5)], Q(1, 2)),
                    **dict.fromkeys([(1, 4), (1, 5), (2, 4), (2, 5)], Q(1, 4))}
    rows.append(summary('bridged_triangles6', 6, bridge_costs, (two_triangles, half6),
                        (two_triangles, bridge_capped_dual),
                        (bridge_sec_x, bridge_sec_dual), weak_capped=half6))

    m6 = {(i, i + 3) for i in range(3)}
    prism_costs = {e: 1 if e in m6 else 2 if e in triangles else 3 for e in e6}
    prism_x = {**dict.fromkeys(m6, 1), **dict.fromkeys(triangles, Q(1, 2))}
    rows.append(summary('prism6', 6, prism_costs, (dict.fromkeys(m6, 2), half6),
                        (prism_x, uniform_dual(6, 1))))

    petersen = ({edge(i, (i + 1) % 5) for i in range(5)}
                | {edge(i + 5, (i + 2) % 5 + 5) for i in range(5)}
                | {(i, i + 5) for i in range(5)})
    petersen_costs = {e: 1 if e in petersen else 2 for e in e10}
    petersen_x = dict.fromkeys(petersen, Q(2, 3))
    rows.append(summary('petersen10', 10, petersen_costs, (petersen_x, half10),
                        (petersen_x, half10)))

    print('[\n' + ',\n'.join('  ' + json.dumps(row) for row in rows) + '\n]')


if __name__ == '__main__':
    main()
