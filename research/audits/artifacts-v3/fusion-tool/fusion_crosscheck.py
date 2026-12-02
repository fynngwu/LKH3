"""Compare production updates against independent Prim after deriving the fixture."""
import json

from fusion_oracle import enc, rounded, rooted_prim
from oracle_common import all_edges, components, cycle, named
from tsp.routes.fusion.micro import search
from tsp.routes.r6_dual.joint_one_tree import RootedForcing


def main():
    old = cycle(tuple(range(8)))
    shared = {(0, 7), (1, 2), (3, 4), (5, 6)}
    extra = {(0, 5), (1, 4), (2, 7), (3, 6)}
    c8 = {e: 11 if e in shared else 16 if e in old else 15 if e in extra else 21 for e in all_edges(8)}
    orders = []
    for root, pi in ((0, (0,)*8), (4, (-16, 6, 4, -21, 1, 6, 0, 7))):
        offs = set(range(8)) - {root}
        model = rooted_prim(8, c8, root, pi)
        w = {e: c8[e] + sum(pi[v] for v in e) for e in c8}
        for suffix in (((1, 4), (2, 3)), ((2, 3), (1, 4))):
            tree = RootedForcing(8, root, w, 2*sum(pi))
            snapshots, bounds = [], []
            order = ((0, 7), (5, 6)) + suffix
            for i in range(5):
                m = frozenset(order[:i])
                assert tree.forced == m <= tree.selected
                rim = {e for e in tree.selected if root in e}
                interior = tree.selected - rim
                assert len(rim) == 2 and len(interior) == 6 and len(components(offs, interior)) == 1
                assert tree.bound == model(m)[0] == sum(w[e] for e in tree.selected) - 2*sum(pi)
                snapshots.append((tree.selected, tree.bound, tree.forced))
                bounds.append(tree.bound)
                if i < len(order):
                    assert tree.push(order[i])
            for e, state in zip(order[::-1], snapshots[-2::-1], strict=True):
                assert tree.pop() == e and (tree.selected, tree.bound, tree.forced) == state
            orders.append({'root': root, 'order': [named(e) for e in order], 'bounds_including_empty': bounds})
    points = ((0, 0), (0, 2), (0, 4), (1, 4), (4, 1))
    incumbent = (0, 1, 3, 2, 4)
    support = cycle(incumbent) | cycle((0, 3, 2, 1, 4))
    forces = ((0, 3), (1, 4))
    ub, accepted, trace, _ = search(rounded(points), incumbent, frozenset(), support, forces,
                                    mode='joint+geometry', points=points)
    hit = [(why, val) for why, m, dropped, val in trace if m == frozenset(forces) and not dropped]
    assert ub == 14 and not accepted and hit == [('geometry', 15)]
    print(json.dumps({'rollback_probes': orders, 'sparse_K5_support': enc(support),
                      'sparse_K5_named_cutoff': hit}, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
