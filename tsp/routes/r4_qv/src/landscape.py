"""Landscape construction on top of engine3 (numpy-free)."""
import engine3 as E


def build(tours, D):
    n = len(tours[0])
    m = len(tours)
    pos = {}
    for i in range(m):
        pos[E.ekey(tours[i])] = i
    if len(pos) != m:
        raise RuntimeError("tour set has duplicates (key collision)")
    cost = [E.tour_cost(t, D) for t in tours]
    nb = []
    for i in range(m):
        row = {}
        for k in E.neighbour_keys(tours[i]):
            j = pos.get(k)
            if j is None:
                raise RuntimeError("neighbour outside the tour set")
            if j != i:
                row[j] = 1
        nb.append(sorted(row.keys()))
    target = []
    bestcost = []
    for i in range(m):
        bi = i
        bg = E.TIE_EPS
        bc = cost[i]
        for j in nb[i]:
            g = cost[i] - cost[j]
            if g > bg:
                bi = j
                bg = g
                bc = cost[j]
        if bi != i and not (cost[bi] < cost[i] - E.TIE_EPS):
            raise RuntimeError("non-improving best move")
        target.append(bi)
        bestcost.append(bc)
    root = []
    for i in range(m):
        x = i
        cnt = 0
        while target[x] != x:
            x = target[x]
            cnt += 1
            if cnt > m:
                raise RuntimeError("descent does not converge")
        root.append(x)
    cstar = [cost[root[i]] for i in range(m)]
    return dict(n=n, tours=tours, cost=cost, nb=nb, target=target, root=root,
                cstar=cstar, D=D)


def excess(L, i):
    q = L['cost'][i] - L['cstar'][i]
    if q < -1e-12:
        raise RuntimeError("negative excess")
    return q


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


def gen_instance(family, n, seed):
    """Deterministic instances (pure Python RNG -> reproducible everywhere)."""
    import random
    rng = random.Random(seed * 1000003 + n)
    if family == "uniform":
        xy = [(rng.random(), rng.random()) for _ in range(n)]
    elif family == "cluster":
        cs = [(rng.random(), rng.random()) for _ in range(3)]
        xy = []
        for _ in range(n):
            c = cs[rng.randrange(3)]
            xy.append((c[0] + 0.12 * rng.gauss(0, 1), c[1] + 0.12 * rng.gauss(0, 1)))
    elif family == "circle":
        import math
        off = rng.random()
        xy = [(math.cos(2 * math.pi * (q + off) / n), math.sin(2 * math.pi * (q + off) / n))
              for q in range(n)]
    else:
        raise ValueError(family)
    D = [[((xy[i][0] - xy[j][0]) ** 2 + (xy[i][1] - xy[j][1]) ** 2) ** 0.5
          for j in range(n)] for i in range(n)]
    return xy, D
