#!/usr/bin/env python3
"""Bounded integer controls; exhaustive bases/tours independent of the updater."""

from collections import Counter
from functools import cache
from itertools import combinations, permutations, product
import json
from random import Random

from joint_one_tree import RootedForcing


def components(vertices, edges):
    adj = {v: [] for v in vertices}
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    unseen = set(adj)
    nc = 0
    while unseen:
        nc += 1
        todo = [unseen.pop()]
        while todo:
            for v in adj[todo.pop()]:
                if v in unseen:
                    unseen.remove(v)
                    todo.append(v)
    return nc


def basis_minima(n, root, edges, weights, offset, max_size, *, omit=()):
    """Check all (n-2)-edge nonroot subgraphs by connectivity and all root pairs."""
    interior = [e for e in edges if root not in e and e not in omit]
    star = [e for e in edges if root in e and e not in omit]
    vertices = tuple(v for v in range(n) if v != root)
    ids = {e: 1 << i for i, e in enumerate(edges)}
    bases, minima = {}, {}
    for es in combinations(interior, n - 2):
        if components(vertices, es) != 1:
            continue
        for pair in combinations(star, 2):
            basis = es + pair
            mask = sum(ids[e] for e in basis)
            cost = sum(weights[e] for e in basis) - offset
            bases[mask] = cost
            sub = mask
            while sub:
                if sub.bit_count() <= max_size and (sub not in minima or cost < minima[sub]):
                    minima[sub] = cost
                sub = (sub - 1) & mask
            if 0 not in minima or cost < minima[0]:
                minima[0] = cost
    return bases, minima


def tour_edges(order):
    return [tuple(sorted(e)) for e in zip(order, order[1:] + order[:1])]


def tour_minima(n, edges, c):
    """Every undirected Hamilton cycle once, including all cost ties."""
    ids = {e: 1 << i for i, e in enumerate(edges)}
    tours, minima = {}, {}
    for order in permutations(range(1, n)):
        if order[0] > order[-1]:
            continue  # keep one reversal of each, starting at 0
        es = tour_edges((0,) + order)
        mask = sum(ids[e] for e in es)
        cost = sum(c[e] for e in es)
        tours[mask] = cost
        sub = mask
        while sub:
            if sub not in minima or cost < minima[sub]:
                minima[sub] = cost
            sub = (sub - 1) & mask
        if 0 not in minima or cost < minima[0]:
            minima[0] = cost
    return tours, minima


def rank_formula(n, root, edges, w, offset):
    """Evaluate rank layers by graph components, without greedy completion."""
    vertices = tuple(v for v in range(n) if v != root)
    star = sum(1 << i for i, e in enumerate(edges) if root in e)

    @cache
    def rank(mask):
        es = (e for i, e in enumerate(edges) if (mask & ~star) >> i & 1)
        return n - 1 - components(vertices, es) + min(2, (mask & star).bit_count())

    levels = sorted(set(w.values()))
    layers = []
    for low, high in zip(levels, levels[1:]):
        a = sum(1 << i for i, e in enumerate(edges) if w[e] <= low)
        layers.append((a, high - low, rank(a)))
    base = n * levels[-1] - offset - sum(width * r for _, width, r in layers)

    def bound(f):
        if rank(f) != f.bit_count():
            return None
        return base + sum(
            width * (r - rank(a | f) + (f & ~a).bit_count()) for a, width, r in layers
        )

    return bound


def check_instance(n, seed):
    rng = Random(seed)
    root = seed % n
    edges = tuple(combinations(range(n), 2))
    if seed % 2:
        c = {e: rng.randrange(1, 13) for e in edges}  # symmetric; not necessarily metric
        pi = [rng.randrange(-12, 5) for _ in range(n)]
    else:
        xy = rng.sample(list(product(range(5), repeat=2)), n)
        c = {(i, j): sum(abs(a - b) for a, b in zip(xy[i], xy[j])) for i, j in edges}
        pi = [0] * n  # L1 metric with ties
    w = {(i, j): c[i, j] + pi[i] + pi[j] for i, j in edges}
    offset = 2 * sum(pi)
    k = len(edges) if n <= 6 else 4
    bases, exhaustive = basis_minima(n, root, edges, w, offset, k)
    tours, true_forced = tour_minima(n, edges, c)
    formula = rank_formula(n, root, edges, w, offset)
    state = RootedForcing(n, root, w, offset)
    ids = {e: 1 << i for i, e in enumerate(edges)}
    base_selected = state.selected
    ub = sum(c[e] for e in tour_edges(tuple(range(n))))  # before testing; no optimum input
    count = Counter(
        cases=1, bases=len(bases), tours=len(tours), signed_cases=int(min(w.values()) < 0),
        negative_edges=sum(x < 0 for x in w.values()), tied_optimum_cases=int(
            sum(value == true_forced[0] for value in tours.values()) > 1
        ),
    )

    for size in range(k + 1):
        for force_edges in combinations(edges, size):
            f = sum(ids[e] for e in force_edges)
            exact = exhaustive.get(f)
            assert formula(f) == exact, (n, seed, force_edges, "rank formula")
            # Use both insertion orders and roll back every stack; the oracle
            # independently checks the actual selected basis, not just its value.
            for order in (force_edges, reversed(force_edges)):
                built = []
                prev = 0
                for e in order:
                    count["pushes"] += 1
                    before = (state.bound, state.selected, state.forced)
                    new = prev | ids[e]
                    if not state.push(e):
                        count["rejected_pushes"] += 1
                        assert new not in exhaustive and exact is None, (n, seed, e, force_edges)
                        assert (state.bound, state.selected, state.forced) == before
                        break
                    smask = sum(ids[g] for g in state.selected)
                    assert state.forced == frozenset(built + [e]) and smask & new == new
                    assert bases[smask] == exhaustive[new] == state.bound, (n, seed, new)
                    built.append(e)
                    prev = new
                else:
                    assert state.bound == exact and prev == f, (n, seed, f)
                    assert state.selected <= base_selected.union(force_edges)  # exact sparsifier
                for e in reversed(built):
                    assert state.pop() == e
                    prev ^= ids[e]
                    assert state.bound == exhaustive[prev]
                assert state.bound == exhaustive[0] and state.selected == base_selected and not state.forced

            count["queries"] += 1
            if exact is None:
                assert f not in true_forced
                continue
            count["admissible"] += 1
            if f in true_forced:
                count["tour_extendable"] += 1
                assert exact <= true_forced[f], (n, seed, force_edges, "false prune")
                if true_forced[f] == true_forced[0]:
                    count["optimum_extendable"] += 1
                    assert exact <= ub
            additive = exhaustive[0] + sum(exhaustive[ids[e]] - exhaustive[0] for e in force_edges)
            assert exact >= additive, (n, seed, force_edges, "singleton sum")
            count["strict_over_additive"] += exact > additive
            count["finite_joint_only_at_ub"] += additive <= ub < exact
            count["tour_extendable_joint_only_at_ub"] += f in true_forced and additive <= ub < exact
            for e, g in combinations(force_edges, 2):
                x, y = ids[e], ids[g]
                mixed = exact + exhaustive[f ^ x ^ y] - exhaustive[f ^ x] - exhaustive[f ^ y]
                assert mixed >= 0, (n, seed, force_edges, e, g, "second difference")
                count["finite_second_differences"] += 1
                count["positive_second_differences"] += mixed > 0
    return count


def witnesses():
    n = 4
    edges = tuple(combinations(range(n), 2))
    ids = {e: 1 << i for i, e in enumerate(edges)}
    e, f = (1, 3), (2, 3)
    ef = ids[e] | ids[f]
    c = dict(zip(edges, (3, 2, 3, 2, 4, 3)))  # 01,02,03,12,13,23
    _, lb = basis_minima(n, 0, edges, c, 0, n)
    _, tl = tour_minima(n, edges, c)
    ub = sum(c[g] for g in tour_edges((0, 1, 2, 3)))
    additive = lb[ids[e]] + lb[ids[f]] - lb[0]
    assert (lb[0], lb[ids[e]], lb[ids[f]], additive, lb[ef], tl[ef], ub) == (10, 11, 10, 11, 12, 12, 11)
    assert tl[ids[e]] == tl[ids[f]] == tl[0] == ub
    _, sparse = basis_minima(n, 0, edges, c, 0, n, omit=((0, 2),))
    assert sparse[ids[e]] == 12 > ub == tl[ids[e]]

    c2 = dict(zip(edges, (4, 2, 3, 2, 5, 4)))
    _, lb2 = basis_minima(n, 0, edges, c2, 0, n)
    incumbent, intermediate, final = map(tour_edges, ((0, 1, 2, 3), (0, 1, 3, 2), (0, 2, 1, 3)))
    assert e in intermediate and f in intermediate and e in final and f not in final
    assert len(set(incumbent) ^ set(intermediate)) == len(set(intermediate) ^ set(final)) == 4
    move_costs = [sum(c2[g] for g in es) for es in (incumbent, intermediate, final)]
    assert move_costs == [13, 15, 12] and lb2[ef] == 14

    star = {g: 1 if 0 in g else 2 for g in edges}
    v_lbs = [basis_minima(n, v, edges, star, 0, n)[1][0] for v in range(n)]
    assert v_lbs == [6, 5, 5, 5]
    # The full MST is the unique 3-edge hub star: every omitted hub edge
    # requires a length-2 replacement. Every leaf's cheapest non-tree edge is 2.
    leave_one_cost = basis_minima(n, 1, edges, star, 0, n)[1][ids[1, 2]]
    assert leave_one_cost == v_lbs[1] == 5
    return {
        "joint_k4": {"base": lb[0], "singletons": [lb[ids[e]], lb[ids[f]]], "sum_control": additive,
                     "joint": lb[ef], "forced_tour_min": tl[ef], "ub": ub},
        "arbitrary_candidate_k4": {"full_forced": lb[ids[e]], "candidate_forced": sparse[ids[e]],
                                    "forced_tour_min": tl[ids[e]], "ub": ub},
        "transient_k4": {"tours_in_order": move_costs, "forced_pair_bound": lb2[ef]},
        "dense_leaf_rule_k4": {"rooted_bounds_by_root": v_lbs, "dense_rule_bound": 3 + 2,
                               "chosen_leaf_alpha_12": leave_one_cost - v_lbs[1], "full_mst_gamma_12": 2 - 1},
    }


def main():
    by_n = {}
    total = Counter()
    for n in range(3, 8):
        rows = Counter()
        for seed in range(4):
            rows.update(check_instance(n, seed))
        by_n[n] = dict(rows)
        total.update(rows)
    print(json.dumps({"seeds_per_n": list(range(4)), "sizes": list(by_n), "by_n": by_n,
                      "totals": dict(total), "witnesses": witnesses()}, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
