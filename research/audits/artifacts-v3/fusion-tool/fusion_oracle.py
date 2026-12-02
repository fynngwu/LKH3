"""Independent exact tour, 2-factor, contracted Prim and splice checks for AUD-V-004."""
import json
from fractions import Fraction
from functools import cache
from itertools import combinations
from math import factorial, isqrt

from oracle_common import all_edges, components, cycle, edge, named, tours, vertex_degrees


def enc(edges):
    return [named(e) for e in sorted(edges)]


def rooted_prim(n, cost, root, pi):
    off = set(range(n)) - {root}
    w = {(a, b): c + pi[a] + pi[b] for (a, b), c in cost.items()}
    spokes = [e for e in w if root in e]

    @cache
    def solve(forces):
        required = frozenset(e for e in forces if root not in e)
        blocks = sorted(tuple(sorted(b)) for b in components(off, required))
        if len(required) != len(off) - len(blocks):
            return None
        root_req = forces - required
        options = [(sum(w[e] for e in p), p) for p in combinations(spokes, 2) if root_req <= set(p)]
        if not options:
            return None
        root_cost, pair = min(options)
        owner = {v: i for i, b in enumerate(blocks) for v in b}
        reached, needed = {0}, set(range(1, len(blocks)))
        tree = set(required) | set(pair)
        weight = sum(w[e] for e in required) + root_cost
        while needed:
            frontier = [(w[e], e, j) for e in w if root not in e
                        for i, j in (tuple(owner[v] for v in e), tuple(owner[v] for v in e[::-1]))
                        if i in reached and j in needed]
            if not frontier:
                return None
            c, e, j = min(frontier)
            reached.add(j)
            needed.remove(j)
            tree.add(e)
            weight += c
        return weight - 2 * sum(pi), frozenset(tree)

    return solve


def rounded(points):
    result = {}
    for a, b in all_edges(len(points)):
        d2 = sum((x - y)**2 for x, y in zip(points[a], points[b]))
        k = isqrt(d2)
        result[a, b] = k + (d2 > k*k + k)  # d2 is integral; compare to (k+1/2)^2
    return result


def cross(p, q, r, s):
    # A proper intersection has both segment parameters strictly between 0 and 1.
    def sub(a, b):
        return (a[0] - b[0], a[1] - b[1])

    def det(a, b):
        return a[0]*b[1] - a[1]*b[0]

    u, v, z = sub(q, p), sub(s, r), sub(r, p)
    den = det(u, v)
    return den != 0 and 0 < Fraction(det(z, v), den) < 1 and 0 < Fraction(det(z, u), den) < 1


def pair_rows(cost, points, support):
    if points is None:
        return {}
    rows = {}
    for (a, b), (c, d) in combinations(sorted(support), 2):
        if cross(*(points[v] for v in (a, b, c, d))):
            cut = frozenset(((a, b), (c, d)))
            options = tuple(frozenset(p) for p in ((edge(a, c), edge(b, d)), (edge(a, d), edge(b, c))))
            gains = tuple(sum(cost[e] for e in cut) - sum(cost[e] for e in opt) for opt in options)
            rows[cut] = options, gains
    return rows


def run_case(cost, incumbent, locks, support, prefix=(), points=None, probe=(), root=0, pi=None, ties=False):
    n = len(incumbent)
    pi = pi or (0,) * n
    t = cycle(incumbent)
    V = range(n)
    price = lambda es: sum(cost[e] for e in es)
    table = tours(n)
    assert len(table) == factorial(n - 1) // 2
    scoped = {s: price(s) for s in table if locks <= s <= support}
    ub = price(t)
    strictness = (lambda p: p <= ub) if ties else (lambda p: p < ub)
    expected = {s for s, p in scoped.items() if strictness(p)}
    bound = rooted_prim(n, cost, root, pi)
    value = lambda m: bound(m)[0]
    base, lock_lb = value(frozenset()), value(locks)
    crossings = pair_rows(cost, points, support)

    @cache
    def spliced(s, pair):
        # Remove both, check both possible reconnections against the independently
        # enumerated tours; record whether the other one repeats a retained edge.
        options, gains = crossings[pair]
        residual = s - pair
        assert len(components(V, residual)) == 2
        candidates = [residual | add for add in options]
        flags = [es in table for es in candidates]
        assert sum(flags) == 1
        i = flags.index(True)
        z = candidates[i]
        assert price(s) - price(z) == gains[i]
        return {"tour": named(table[s]), "cost": price(s), "add": enc(options[i]),
                "splice": named(table[z]), "splice_cost": price(z), "gain": gains[i],
                "other_add": enc(options[1-i]), "other_gain": gains[1-i],
                "other_repeats_residual_edge": bool(options[1-i] & residual),
                "splice_in_scope": z in scoped, "splice_respects_locks": locks <= z,
                "splice_uses_only_support": z <= support}

    mode_rows = {}
    for mode in ("off", "additive", "joint", "geometry") if points else ("off", "additive", "joint"):
        pending = [(locks, frozenset(), tuple(prefix) + tuple(sorted(support - locks - set(prefix))))]
        visits = feasible_prunes = 0
        keep, named_cutoffs = set(), []
        while pending:
            m, d, undecided = pending.pop()
            visits += 1
            allowed = support - d
            through = {s for s in scoped if m <= s and not s & d}
            dm, da = vertex_degrees(n, m), vertex_degrees(n, allowed)
            reject = max(dm) > 2 or min(da) < 2 or len(components(V, allowed)) > 1
            reject |= any(len(block) < n and all(dm[v] == 2 for v in block)
                          for block in components(V, m))
            if reject:
                assert not through
                continue
            floor = None
            reason = mode
            if mode == "additive":
                floor = lock_lb + sum(value(locks | {e}) - lock_lb for e in sorted(m - locks))
                assert floor <= value(m)
            if mode in ("joint", "geometry"):
                floor = value(m)
                reason = "joint"
                if mode == "geometry" and strictness(floor):
                    for pair, (_, gains) in crossings.items():
                        delta = min(gains)
                        if pair <= m and delta > 0:
                            for s in through:
                                row = spliced(s, pair)
                                assert row["gain"] >= delta and row["splice_cost"] >= base
                                assert row["splice_cost"] >= value(m - pair)
                            if base + delta > floor:
                                floor, reason = base + delta, "geometry"
            if floor is not None:
                assert all(floor <= scoped[s] for s in through)
                if not strictness(floor):
                    assert not through & expected
                    feasible_prunes += bool(through)
                    if m == locks | set(probe) and not d and probe:
                        named_cutoffs.append([reason, floor])
                    continue
            if m in table:
                assert through == {m}
                if strictness(scoped[m]):
                    keep.add(m)
            else:
                e, *rest = undecided
                pending.append((m, d | {e}, rest))
                pending.append((m | {e}, d, rest))
        assert keep == expected
        mode_rows[mode] = {"visited": visits, "prunes_with_tour_completions": feasible_prunes,
                           "named_cutoffs": named_cutoffs}
    out = {"ambient": base, "root": root, "pi": pi, "full_tour_count": len(table),
           "scoped_tours": sorted([p, named(table[s])] for s, p in scoped.items()),
           "accepted": sorted([scoped[s], named(table[s])] for s in expected), "ub": ub,
           "modes": mode_rows}
    if probe:
        f = locks | set(probe)
        def witness(m):
            b, selected = bound(m)
            return {"forced": enc(m), "bound": b, "basis": enc(selected)}

        covers = []
        for extra in combinations(sorted(support - f), n - len(f)):
            es = f | set(extra)
            if vertex_degrees(n, es) == [2] * n:
                covers.append([price(es), sorted(named(sorted(b)) for b in components(V, es))])
        out["probe"] = {"force_values": [witness(m) for m in (frozenset(), locks,
                             *(locks | {e} for e in probe), f)],
                        "additive": sum(value(locks | {e}) for e in probe) - (len(probe)-1)*lock_lb,
                        "covers": sorted(covers), "completions": sorted([p, named(table[s])]
                                                                   for s, p in scoped.items() if f <= s)}
    if points:
        out["crossings"] = [{"pair": enc(pair), "matching_gains": gains,
                             "min_gain": min(gains), "splice_rows": sorted(
                                 (spliced(s, pair) for s in scoped if pair <= s), key=lambda r: r["tour"])}
                            for pair, (_, gains) in crossings.items()]
    return out


def main():
    t = tuple(range(8))
    old = cycle(t)
    agreement = frozenset(((0, 7), (1, 2), (3, 4), (5, 6)))
    new = frozenset(((0, 5), (1, 4), (2, 7), (3, 6)))
    support = old | new
    locks = frozenset(((0, 7), (5, 6)))
    probe = ((1, 4), (2, 3))
    c = {e: 11 if e in agreement else 16 if e in old else 15 if e in new else 21 for e in all_edges(8)}
    paths = tours(8)
    cts = {es: sum(c[e] for e in es) for es in paths}
    one_trail = [p for es, p in cts.items() if es != old and
                 len(components({v for e in es ^ old for v in e}, es ^ old)) == 1]
    flips = [frozenset(p) for p in (((0, 1), (1, 4), (4, 5), (0, 5)),
                                    ((2, 3), (3, 6), (6, 7), (2, 7)))]
    aug = run_case(c, t, locks, support, probe, probe=probe)
    assert [row["bound"] for row in aug["probe"]["force_values"]] == [104, 104, 104, 105, 109]
    assert aug["accepted"] == [[104, "05634127"]]
    assert [row["visited"] for row in aug["modes"].values()] == [73, 73, 47]
    no_bridge = run_case(c, t, locks, support - {(2, 7)}, probe)
    signed = run_case(c, t, locks, support, probe, root=4, pi=(-16, 6, 4, -21, 1, 6, 0, 7), ties=True)
    agrees = run_case(c, t, agreement, support, probe)
    g5 = ((0, 0), (0, 2), (0, 4), (1, 4), (4, 1))
    probe5 = ((0, 3), (1, 4))
    c5 = rounded(g5)
    k5 = run_case(c5, (0, 1, 3, 2, 4), frozenset(), frozenset(c5), probe5, g5, probe5)
    assert [k5["modes"][m]["visited"] for m in ("joint", "geometry")] == [103, 85]
    k5_inc = (0, 1, 3, 2, 4)
    k5_sparse = run_case(c5, k5_inc, frozenset(), cycle(k5_inc) | cycle((0, 3, 2, 1, 4)),
                         probe5, g5, probe5)
    assert k5_sparse["modes"]["geometry"]["named_cutoffs"] == [["geometry", 15]]
    assert any(row["tour"] == "03214" and not row["splice_uses_only_support"]
               for row in k5_sparse["crossings"][0]["splice_rows"])
    g4 = ((0, 0), (3, 0), (3, 4), (0, 4))
    c4 = rounded(g4)
    dia = frozenset({(0, 2), (1, 3)})
    rect = run_case(c4, (0, 2, 1, 3), dia, frozenset(c4), points=g4)
    eq_strict = run_case(c4, (0, 1, 3, 2), dia, frozenset(c4), points=g4)
    eq_weak = run_case(c4, (0, 1, 3, 2), dia, frozenset(c4), points=g4, ties=True)
    # Both diagonal tours together use every K4 edge. Keep just the cheaper
    # crossing incumbent so its hull splice leaves both support and locks.
    winner = (0, 1, 3, 2)
    rect_sparse = run_case(c4, winner, dia, cycle(winner), points=g4, ties=True)
    gr = ((2, 3), (2, 4), (4, 0), (4, 2))
    cr = rounded(gr)
    reversal = run_case(cr, (0, 1, 3, 2), frozenset(), frozenset(cr), points=gr)
    out = {"K8": {"one_trail": [len(one_trail), min(one_trail)],
                  "strict_improvers_full": sorted([p, named(paths[s])] for s, p in cts.items() if p < cts[old]),
                  "triangle_margin": min(c[edge(a, b)] + c[edge(b, d)] - c[edge(a, d)]
                                         for b in range(8) for a, d in combinations(set(t) - {b}, 2)),
                  "flip_components": [sorted(named(sorted(block)) for block in components(t, old ^ f))
                                      for f in (*flips, flips[0] | flips[1])],
                  "augmented": aug, "no_bridge": no_bridge, "signed": signed, "agreement": agrees},
           "rounded_K5": k5, "rounded_K5_outside_support": k5_sparse,
           "rectangle": rect, "rectangle_strict_at_16": eq_strict,
           "rectangle_inclusive_at_16": eq_weak, "rectangle_outside_support_inclusive": rect_sparse,
           "rectangle_joint_at_diagonals": rooted_prim(4, c4, 0, (0,)*4)(dia)[0],
           "rounding_reversal_K4": reversal}
    print(json.dumps(out, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
