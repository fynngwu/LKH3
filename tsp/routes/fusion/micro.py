"""Bounded Round 3 ablation; no references, solver runs, or timing measurements.

Run from the workspace root: taskset -c 17 python3 -B -m tsp.routes.fusion.micro
Search uses a fixed feasible threshold. Separate tour and Pruefer tree oracles
are not inputs to the search. Small research fixtures, not a solver.
"""

import json
from collections import Counter
from functools import cache
from itertools import combinations, permutations, product
from math import isqrt

from tsp.routes.r6_dual.joint_one_tree import RootedForcing


def edge(u, v):
    return (u, v) if u < v else (v, u)


def cycle(order):
    return frozenset(edge(u, v) for u, v in zip(order, order[1:] + order[:1]))


def parts(vertices, edges):
    """Component vertex sets, including any isolated vertices in vertices."""
    adj = {v: set() for v in vertices}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    remaining = set(adj)
    result = []
    while remaining:
        start = min(remaining)
        remaining.remove(start)
        todo, part = [start], {start}
        while todo:
            for v in adj[todo.pop()] & remaining:
                part.add(v)
                remaining.remove(v)
                todo.append(v)
        result.append(part)
    return result


def structural_failure(n, mandatory, allowed):
    dm = Counter(v for e in mandatory for v in e)
    da = Counter(v for e in allowed for v in e)
    if any(dm[v] > 2 or da[v] < 2 for v in range(n)):
        return "degree"
    if any(len(comp) < n and all(dm[v] == 2 for v in comp)
           for comp in parts(range(n), mandatory)):
        return "forced_subtour"
    if len(parts(range(n), allowed)) != 1:
        return "allowed_disconnected"
    return None


def cross_gains(c, points, allowed):
    """Compute the weaker of the two actual gains for each proper crossing."""
    if points is None:
        return {}

    def orient(a, b, d):
        x, y = points[a]
        u, v = points[b]
        s, t = points[d]
        return (u - x) * (t - y) - (v - y) * (s - x)

    gain = {}
    for e, f in combinations(sorted(allowed), 2):
        a, b = e
        u, v = f
        if orient(a, b, u) * orient(a, b, v) < 0 and orient(u, v, a) * orient(u, v, b) < 0:
            gain[e, f] = c[e] + c[f] - max(c[edge(a, u)] + c[edge(b, v)],
                                           c[edge(a, v)] + c[edge(b, u)])
    return gain


def search(c, incumbent, locks, support, prefix=(), mode="off", ties=False,
           points=None, root=0, pi=None):
    """Complete fixed-threshold search. `prefix` only specifies branch order."""
    n = len(incumbent)
    assert 3 <= n <= 8 and set(incumbent) == set(range(n))
    assert locks <= cycle(incumbent) <= support <= c.keys()
    optional = support - locks
    assert len(prefix) == len(set(prefix)) and set(prefix) <= optional
    order = tuple(prefix) + tuple(sorted(optional - set(prefix)))
    ub = sum(c[e] for e in cycle(incumbent))
    mandatory, dropped = set(locks), set()
    trace, accepted, joint_states = [], set(), {}
    pi = (0,) * n if pi is None else pi
    tree = None
    mode_joint = mode in {"joint", "joint+geometry"}

    def push(e):
        ok = tree.push(e)
        assert ok  # all calls follow a structural check or are a feasible lock

    if mode != "off":
        w = {(a, b): v + pi[a] + pi[b] for (a, b), v in c.items()}
        tree = RootedForcing(n, root, w, 2 * sum(pi))
        ambient_lb = tree.bound
        for e in sorted(locks):
            push(e)
        lock_lb = tree.bound
        increments = {}
        if mode == "additive":
            for e in order:
                if structural_failure(n, locks | {e}, support) is None:
                    push(e)
                    increments[e] = tree.bound - lock_lb
                    tree.pop()
    crossings = cross_gains(c, points, support) if mode == "joint+geometry" else {}

    def beyond(lb):
        return lb > ub if ties else lb >= ub

    def visit(i, new_edge=None):
        m, d = frozenset(mandatory), frozenset(dropped)
        reason = structural_failure(n, m, support - d)
        if reason:
            trace.append((reason, m, d, None))
            return
        if mode_joint and new_edge is not None:
            prior = tree.selected, tree.bound, tree.forced
            push(new_edge)
        try:
            if mode_joint:
                assert tree.forced == m
                lb = joint_states[m] = tree.bound
                if beyond(lb):
                    trace.append(("joint", m, d, lb))
                    return
                # Max of individual valid bounds, not a sum of gains.
                delta = max((g for pair, g in crossings.items() if set(pair) <= m), default=0)
                if delta > 0 and beyond(ambient_lb + delta):
                    trace.append(("geometry", m, d, ambient_lb + delta))
                    return
            elif mode == "additive":
                lb = lock_lb + sum(increments[e] for e in m - locks)
                if beyond(lb):
                    trace.append(("additive", m, d, lb))
                    return
            if len(m) == n:
                # At n mandatory edges, checked max degree 2 forces degree 2
                # everywhere; structural_failure rejected any proper cycle.
                assert len(parts(range(n), m)) == 1
                cost = sum(c[e] for e in m)
                trace.append(("tour_leaf", m, d, None))
                if not beyond(cost):
                    accepted.add(m)
                return
            if i == len(order):
                raise AssertionError("fully decided non-tour missed a structural check")
            trace.append(("split", m, d, None))
            e = order[i]
            mandatory.add(e)
            visit(i + 1, e)
            mandatory.remove(e)
            dropped.add(e)
            visit(i + 1)
            dropped.remove(e)
        finally:
            if mode_joint and new_edge is not None:
                undone = tree.pop()
                assert undone == new_edge and prior == (tree.selected, tree.bound, tree.forced)

    visit(0)
    return ub, accepted, trace, joint_states


def tour_oracle(n, c):
    """Independent exhaustive permutation list, one orientation per cycle."""
    tours = {}
    for middle in permutations(range(1, n)):
        if middle[0] >= middle[-1]:
            continue
        seq = (0,) + middle
        es = frozenset(edge(seq[i-1], seq[i]) for i in range(n))
        assert es not in tours
        tours[es] = (sum(c[e] for e in es), seq)
    return tours


def basis_oracle(n, c, root, pi):
    """Decode all labeled interior Pruefer trees and enumerate root pairs.

    Separate minima over the two factors give the exhaustive 1-tree minimum,
    independently of the updater's Kruskal/swap implementation.
    """
    off = tuple(i for i in range(n) if i != root)
    w = {(a, b): v + pi[a] + pi[b] for (a, b), v in c.items()}
    trees = []
    for seq in product(off, repeat=len(off) - 2):
        deg = Counter(seq)
        live = set(off)
        es = set()
        for u in seq:
            leaf = min(v for v in live if deg[v] == 0)
            es.add(edge(leaf, u))
            live.remove(leaf)
            deg[u] -= 1
        es.add(edge(*live))
        trees.append((sum(w[e] for e in es), frozenset(es)))
    trees.sort(key=lambda x: x[0])
    pairs = [(sum(w[e] for e in es), frozenset(es)) for es in
             combinations((edge(root, i) for i in off), 2)]
    pairs.sort(key=lambda x: x[0])

    @cache
    def lb(m):
        interior = frozenset(e for e in m if root not in e)
        exterior = m - interior
        a = next((cost for cost, es in trees if interior <= es), None)
        b = next((cost for cost, es in pairs if exterior <= es), None)
        return None if a is None or b is None else a + b - 2 * sum(pi)

    return lb, [len(trees), len(pairs)]


def rounded(points):
    out = {}
    for i, j in combinations(range(len(points)), 2):
        s = sum((a - b) ** 2 for a, b in zip(points[i], points[j]))
        k = isqrt(s)
        out[i, j] = k + (4 * s >= (2 * k + 1) ** 2)
    return out


def study(c, incumbent, locks, support, prefix, points=None, root=0, pi=None,
          ties=False, probe=()):
    n = len(incumbent)
    pi = (0,) * n if pi is None else pi
    modes = ["off", "additive", "joint"] + (["joint+geometry"] if points else [])
    # Finish all searches before supplying any information from the oracles.
    runs = {mode: search(c, incumbent, locks, support, prefix, mode, ties, points,
                         root, pi) for mode in modes}
    all_tours = tour_oracle(n, c)
    scope = {es: row for es, row in all_tours.items() if locks <= es <= support}
    lb, basis_counts = basis_oracle(n, c, root, pi)
    out = {"n": n, "root": root, "prices": pi, "incumbent": incumbent,
           "keep_ties": ties, "support": sorted(support), "locks": sorted(locks),
           "order_prefix": prefix, "ambient_lb": lb(frozenset()),
           "interior_trees_and_root_pairs": basis_counts,
           "full_undirected_tours": len(all_tours), "scoped_tours": len(scope),
           "scoped_min_cost_oracle": min(cost for cost, _ in scope.values()), "modes": {}}
    if points:
        gains = cross_gains(c, points, support)
        out["coordinates"] = points
        out["proper_crossing_pair_gains"] = [[e, f, g] for (e, f), g in gains.items()]
    for mode, (ub, accepted, trace, joint_states) in runs.items():
        viable = lambda cost: cost <= ub if ties else cost < ub
        assert accepted == {es for es, (cost, _) in scope.items() if viable(cost)}
        for m, got in joint_states.items():
            assert got == lb(m)
        feasible_prunes = Counter()
        events = []
        for reason, m, d, value in trace:
            if reason in {"split", "tour_leaf"}:
                continue
            matching = [row for es, row in scope.items() if m <= es and not es & d]
            assert not any(viable(cost) for cost, _ in matching)
            if reason in {"degree", "forced_subtour", "allowed_disconnected"}:
                assert not matching
            elif matching:
                assert all(value <= cost for cost, _ in matching)
                feasible_prunes[reason] += 1
                if reason == "geometry":
                    floor = lb(frozenset())
                    witness = next(pair for pair, gain in gains.items()
                                   if set(pair) <= m and floor + gain == value)
                    cuts = set(witness)
                    for es in scope:
                        if not m <= es or es & d:
                            continue
                        # Independent check of admissibility: enumerate full
                        # tours, not a decoding of the in-search orientation.
                        splices = [cost for z, (cost, _) in all_tours.items()
                                   if es - cuts <= z and not z & cuts]
                        assert len(splices) == 1
                        assert scope[es][0] - splices[0] >= value - floor
            if frozenset(probe) | locks == m and not d and probe:
                events.append([reason, value])
        out["ub_from_incumbent"] = ub
        out["accepted_cost_and_sequence"] = sorted(scope[es] for es in accepted)
        out["modes"][mode] = {"visited": len(trace), "counts": dict(Counter(row[0] for row in trace)),
                               "prunes_with_tour_completions": dict(feasible_prunes),
                               "exact_joint_states_checked": len(joint_states),
                               "cutoffs_at_named_probe_without_exclusions": events}
    if probe:
        f = locks | frozenset(probe)
        mins = sorted(row for es, row in scope.items() if f <= es)
        base = lb(locks)
        singletons = [lb(locks | {e}) for e in probe]
        assert all(x is not None for x in singletons)
        # Exhaust the scoped degree-2 relaxation separately, without connectivity.
        factor_costs = []
        for extra in combinations(sorted(support - f), n - len(f)):
            es = f | set(extra)
            degree = Counter(v for e in es for v in e)
            if all(degree[v] == 2 for v in range(n)):
                factor_costs.append(sum(c[e] for e in es))
        out["probe"] = {"forces_beyond_locks": probe, "conditioned_base": base,
                        "singleton_bounds": singletons, "additive": base + sum(x - base for x in singletons),
                        "joint": lb(f), "scoped_tours_through_forces": len(mins),
                        "scoped_2factor_costs_through_forces": sorted(factor_costs),
                        "best_through_forces_oracle": mins[0] if mins else None}
    return out


def main():
    # L-MA-005 metric, specified by edge classes, not an imported target tour.
    t = tuple(range(8))
    common = frozenset({(0, 7), (1, 2), (3, 4), (5, 6)})
    cheap = {(0, 5), (1, 4), (2, 7), (3, 6)}
    k8 = list(combinations(range(8), 2))
    old = cycle(t)
    c = {e: 11 if e in common else 16 if e in old else 15 if e in cheap else 21 for e in k8}
    bridge = (2, 7)
    core = old | (cheap - {bridge})
    support = core | {bridge}
    locks = frozenset({(0, 7), (5, 6)})
    probe = ((1, 4), (2, 3))
    p = {(0, 1), (1, 4), (4, 5), (0, 5)}
    q = {(2, 3), (3, 6), (6, 7), (2, 7)}
    rows = tour_oracle(8, c)
    trails = [cost for es, (cost, _) in rows.items() if es != old
              and len(parts({v for e in es ^ old for v in e}, es ^ old)) == 1]
    assert len(trails) == 2509 and min(trails) == 115
    assert len([cost for cost, _ in rows.values() if cost < 108]) == 1
    factors = [[sorted(component) for component in parts(range(8), old ^ flip)]
               for flip in (p, q, p | q)]
    assert [len(f) for f in factors] == [2, 2, 1]
    augmented = study(c, t, locks, support, probe, probe=probe)
    no_bridge = study(c, t, locks, core, probe)
    assert no_bridge["accepted_cost_and_sequence"] == []
    assert augmented["accepted_cost_and_sequence"] == [(104, (0, 5, 6, 3, 4, 1, 2, 7))]
    assert augmented["probe"]["additive"] == 105 and augmented["probe"]["joint"] == 109
    assert augmented["probe"]["best_through_forces_oracle"][0] == 115
    assert augmented["probe"]["scoped_2factor_costs_through_forces"] == [106, 115]
    assert augmented["modes"]["joint"]["cutoffs_at_named_probe_without_exclusions"] == [["joint", 109]]
    assert augmented["modes"]["additive"]["cutoffs_at_named_probe_without_exclusions"] == []
    signed = study(c, t, locks, support, probe, root=4, pi=(-16, 6, 4, -21, 1, 6, 0, 7), ties=True)
    strict_agreement = study(c, t, common, support, probe)
    assert strict_agreement["scoped_tours"] == 2

    g5 = ((0, 0), (0, 2), (0, 4), (1, 4), (4, 1))
    c5 = rounded(g5)
    crossing5 = ((0, 3), (1, 4))
    geometric = study(c5, (0, 1, 3, 2, 4), frozenset(), frozenset(c5), crossing5,
                      points=g5, probe=crossing5)
    assert geometric["modes"]["joint+geometry"]["cutoffs_at_named_probe_without_exclusions"] == [["geometry", 15]]
    assert geometric["modes"]["joint"]["cutoffs_at_named_probe_without_exclusions"] == []

    g4 = ((0, 0), (3, 0), (3, 4), (0, 4))
    c4 = rounded(g4)
    diagonals = frozenset({(0, 2), (1, 3)})
    crossing_only = study(c4, (0, 2, 1, 3), diagonals, frozenset(c4), (), points=g4)
    assert crossing_only["accepted_cost_and_sequence"] == [(16, (0, 1, 3, 2))]
    tie_strict = study(c4, (0, 1, 3, 2), diagonals, frozenset(c4), (), points=g4)
    tie_inclusive = study(c4, (0, 1, 3, 2), diagonals, frozenset(c4), (), points=g4, ties=True)
    assert not tie_strict["accepted_cost_and_sequence"] and tie_inclusive["accepted_cost_and_sequence"] == [(16, (0, 1, 3, 2))]

    reversal4 = ((2, 3), (2, 4), (4, 0), (4, 2))
    rc4 = rounded(reversal4)
    rounded_reversal = study(rc4, (0, 1, 3, 2), frozenset(), frozenset(rc4), (), points=reversal4)
    assert rounded_reversal["proper_crossing_pair_gains"] == [[(0, 3), (1, 2), -1]]
    assert rounded_reversal["accepted_cost_and_sequence"] == [(9, (0, 1, 2, 3))]

    print(json.dumps({
        "kind": "bounded research fixture and exact ablation; no wall-time measurement",
        "ma": {"cost_matrix": [[0 if i == j else c[edge(i, j)] for j in range(8)] for i in range(8)],
               "one_trail_count": len(trails), "one_trail_min": min(trails),
               "component_vertex_sets_after_p_q_p_union_q": factors,
               "bridge": bridge, "augmented": augmented, "no_bridge": no_bridge,
               "signed_prices_keep_ties": signed, "all_agreement_locked": strict_agreement},
        "proper_crossing_extra_cutoff": geometric, "crossing_only_domain": crossing_only,
        "cutoff_equality_strict": tie_strict, "cutoff_equality_inclusive": tie_inclusive,
        "rounded_reversal": rounded_reversal,
    }, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
