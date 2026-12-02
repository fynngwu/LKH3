"""Small, independent undirected-tour primitives for AUD-V-001."""
from itertools import permutations


def edge(a, b):
    return (a, b) if a < b else (b, a)


def edges(t):
    return frozenset(edge(a, b) for a, b in zip(t, t[1:] + t[:1]))


def canonical(t):
    i = t.index(0)
    t = t[i:] + t[:i]
    return min(t, t[:1] + t[:0:-1])


def tours(n):
    return [(0, *u) for u in permutations(range(1, n)) if u[0] < u[-1]]


def connected(es):
    if not es:
        return False
    adj = {}
    for a, b in es:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    seen, todo = set(), [next(iter(adj))]
    while todo:
        v = todo.pop()
        if v not in seen:
            seen.add(v)
            todo.extend(adj[v])
    return len(seen) == len(adj)


def simple(es):
    return len({a for e in es for a in e}) == len(es) and connected(es)


def costs(xs, es):
    return sum(xs[e] for e in es)
