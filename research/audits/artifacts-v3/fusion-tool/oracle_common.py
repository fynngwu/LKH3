"""Stdlib helpers for the independent AUD-V-004 oracles."""
from itertools import combinations, permutations


def edge(a, b):
    return (min(a, b), max(a, b))


def cycle(order):
    return frozenset(edge(a, b) for a, b in zip(order, order[1:] + order[:1]))


def tours(n):
    # Enumerate both orientations and deduplicate by unordered edge set.
    out = {}
    for p in permutations(range(1, n)):
        seq = (0,) + p
        out.setdefault(cycle(seq), seq)
    return out


def all_edges(n):
    return tuple(combinations(range(n), 2))


def named(order):
    return ''.join(str(v) for v in order)


def components(vertices, edges):
    # Simple label contraction, independent of both walk implementations.
    labels = {v: v for v in vertices}
    for a, b in edges:
        x, y = labels[a], labels[b]
        if x != y:
            labels = {v: x if q == y else q for v, q in labels.items()}
    return {frozenset(v for v, q in labels.items() if q == p) for p in set(labels.values())}


def vertex_degrees(n, edges):
    out = [0] * n
    for a, b in edges:
        out[a] += 1
        out[b] += 1
    return out
