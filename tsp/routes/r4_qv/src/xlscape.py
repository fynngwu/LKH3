"""Landscape with a restricted candidate move set (k-nearest, LKH-style).

R(x) = attractor under best-improvement over the *allowed* 3-opt moves;
c*(x) = c(R(x)); Q(x) = c(x) - c*(x)  (numpy-free).
"""
import engine3 as E
import epsl


def build(tours, D, k):
    n = len(tours[0])
    klist = epsl.knn_lists(D, k)
    m = len(tours)
    pos = {}
    for i in range(m):
        pos[E.ekey(tours[i])] = i
    if len(pos) != m:
        raise RuntimeError("duplicate tours")
    cost = [E.tour_cost(t, D) for t in tours]
    nb = []
    for i in range(m):
        allow = epsl.allowed_keys(tours[i], klist, k)
        row = {}
        for key in allow:
            j = pos.get(key)
            if j is None:
                raise RuntimeError("neighbour outside tour set")
            if j != i:
                row[j] = 1
        nb.append(sorted(row.keys()))
    target = []
    for i in range(m):
        bi = i
        bg = E.TIE_EPS
        for j in nb[i]:
            g = cost[i] - cost[j]
            if g > bg:
                bi = j
                bg = g
        target.append(bi)
    root = []
    for i in range(m):
        x = i
        cnt = 0
        while target[x] != x:
            x = target[x]
            cnt += 1
            if cnt > m:
                raise RuntimeError("no convergence")
        root.append(x)
    cstar = [cost[root[i]] for i in range(m)]
    return dict(n=n, tours=tours, cost=cost, nb=nb, target=target, root=root,
                cstar=cstar, D=D, k=k, klist=klist)


def excess(L, i):
    return L['cost'][i] - L['cstar'][i]


def descend(L, i):
    path = [i]
    cnt = 0
    while L['target'][i] != i:
        i = L['target'][i]
        path.append(i)
        cnt += 1
        if cnt > len(L['tours']):
            raise RuntimeError("no termination")
    return path, i
