"""ILS core for route QV, numpy-free, where every logged quantity is EXACT:
costs are integers (coordinate units scaled by 10), so equal-cost events are
exact and `Q >= g` is decided by the Frobenius identity rather than by float
luck.

Protocol per run:
  tour <- a fixed start (greedy nearest neighbour, ties broken canonically)
  descend (best 2-opt, integer costs)
  repeat `steps` times: kick (double bridge), descend, ACCEPT iff better.
Logged per trial: t, kick edge_loss (c(U)-c(s)), excess of U over final tour
(c(U)-c(s') where s' is the post-descent tour), final cost, and the intermediate
descent costs (for slack statistics).
"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")


def D_int(xy, scale=10000):
    n = len(xy)
    return [[int(round(scale * ((xy[i][0] - xy[j][0]) ** 2 + (xy[i][1] - xy[j][1]) ** 2) ** 0.5))
             for j in range(n)] for i in range(n)]


def cost(t, D):
    n = len(t)
    s = 0
    for i in range(n):
        s += D[t[i]][t[(i + 1) % n]]
    return s


def nn_tour(D, start=0):
    n = len(D)
    left = {}
    for q in range(n):
        if q != start:
            left[q] = 1
    t = [start]
    cur = start
    while left:
        best = None
        bd = None
        for q in sorted(left):
            d = D[cur][q]
            if bd is None or d < bd or (d == bd and q < best):
                bd = d
                best = q
        t.append(best)
        del left[best]
        cur = best
    return tuple(t)


def descent(t, D, log=None):
    """Best-improvement 2-opt on integer costs; ties by first (i,j) in order."""
    n = len(t)
    t = list(t)
    c = cost(t, D)
    while True:
        best = None
        bg = 0
        for i in range(n - 1):
            u = t[i]
            v = t[(i + 1) % n]
            for j in range(i + 2, n):
                if i == 0 and j == n - 1:
                    continue
                w = t[j]
                x = t[(j + 1) % n]
                g = D[u][v] + D[w][x] - D[u][w] - D[v][x]
                if g > bg:
                    bg = g
                    best = (i, j)
        if best is None:
            return tuple(t), c
        i, j = best
        seg = t[i + 1:j + 1]
        mid = [seg[q] for q in range(len(seg) - 1, -1, -1)]
        t[i + 1:j + 1] = mid
        c -= bg
        if log is not None:
            log.append(c)


def kick_double_bridge(t, rng):
    """Random double bridge: choose 3 distinct cut points on the linear list."""
    n = len(t)
    cuts = sorted(rng.sample(range(1, n), 3))
    a, b, c = cuts
    # seg1 = t[0:a], seg2 = t[a:b], seg3 = t[b:c], seg4 = t[c:]
    u = list(t[0:a]) + list(t[b:c]) + list(t[a:b]) + list(t[c:])
    return tuple(u)


def run_ils(xy, steps, seed, kick="db", accept="better", start="nn", scale=10000,
            rng_seed=None):
    D = D_int(xy, scale)
    rng = random.Random(seed if rng_seed is None else rng_seed)
    n = len(xy)
    t0 = nn_tour(D) if start == "nn" else tuple(range(n))
    cur, ccur = descent(t0, D)
    best, cbest = cur, ccur
    trials = []
    for step in range(steps):
        u = kick_double_bridge(cur, rng)
        cu = cost(u, D)
        dlog = []
        s2, cs2 = descent(u, D, log=dlog)
        trials.append(dict(t=step, n=n, c_src=ccur, c_kick=cu, c_dest=cs2,
                           kick_loss=cu - ccur, excess=cu - cs2,
                           slack=cs2 - ccur, improved=1 if cs2 < ccur else 0,
                           dlen=len(dlog) + 1))
        if accept == "better" and cs2 < ccur:
            cur, ccur = s2, cs2
        elif accept == "always":
            cur, ccur = s2, cs2
        if ccur < cbest:
            best, cbest = cur, ccur
    return dict(c0=cost(t0, D), cstart=trials[0]['c_src'] if trials else None,
                cbest=cbest, n_trials=len(trials), trials=trials)
