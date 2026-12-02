"""Undirected labeled edge-set conventions for the Round 3 V controls."""
from collections import defaultdict
from itertools import permutations
from math import factorial


def edge(a, b):
    return (a, b) if a < b else (b, a)


def edges(seq):
    return frozenset(edge(a, b) for a, b in zip(seq, seq[1:] + seq[:1]))


def tours(n):
    result = {}
    for path in permutations(range(1, n)):
        seq = (0,) + path
        result.setdefault(edges(seq), seq)
    assert len(result) == factorial(n-1)//2
    return result


def components(vertices, es):
    pool = set(vertices)
    adj = defaultdict(set)
    for a, b in es:
        adj[a].add(b)
        adj[b].add(a)
    out = []
    while pool:
        first = pool.pop()
        found = {first}
        stack = [first]
        while stack:
            new = adj[stack.pop()] & pool
            pool.difference_update(new)
            found.update(new)
            stack.extend(new)
        out.append(frozenset(found))
    return out


def active_parts(es):
    return components({v for e in es for v in e}, es)


def label(seq):
    return ''.join(map(str, seq))


def readtour(s):
    return edges(tuple(map(int, s)))


def cost(c, tour):
    return sum(c[e] for e in tour)


def neighbors(T, U, mode):
    D = T ^ U
    if not D:
        return False
    k = len(D)//2
    if mode[0] == '<':
        return k <= int(mode[1:])
    if mode[0] == '=':
        return k == int(mode[1:])
    if mode == 'simple':
        active = {v for e in D for v in e}
        return len(active) == len(D) and len(active_parts(D)) == 1
    if mode == 'trail':
        return len(active_parts(D)) == 1
    raise ValueError(mode)
