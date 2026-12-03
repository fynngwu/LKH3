"""QV experiment E2: exact Q vs immediate gain on multi-attractor instances.

For every instance (n, D) and every ordered pair (s -> U) where U is a tour:
  g_abs   = c(U) - c(s)        immediate cost change of "moving to U"
  Q(U)    = c(U) - c(R(U))     future value of reaching U (excess over its root)
  gate(U) = Q(U) - max_gain(U) whether arriving at U leaves slack for gains
A "kick from s to U" is worth it iff  c(s) > c*(U) = c(U) - Q(U).

Analyses
  A1  distribution of Q over tours and over reachable 2-opt neighbours
  A2  per source s: Spearman(Q, |g_abs|) and Spearman(Q, g_abs) over its
      neighbours, plus contrarian pairs (best-gain action whose root is worse
      than a worse-gain action's root)
  A3  stratify by exact cost of U: within a constant-cost stratum, the root cost
      spread (this is the exact "equal kick cost, different future" statistic)
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import engine3 as E

DATA = os.path.join(HERE, "..", "data")


def opt2_neighbours(t):
    n = len(t)
    out = []
    for i in range(n - 1):
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            u = list(t)
            seg = [t[q] for q in range(i + 1, j + 1)]
            mid = [seg[q] for q in range(len(seg) - 1, -1, -1)]
            u[i + 1:j + 1] = mid
            out.append(tuple(u))
    return out


def opt2_landscape(tours, D):
    pos = {}
    for i in range(len(tours)):
        pos[E.ekey(tours[i])] = i
    cost = [E.tour_cost(t, D) for t in tours]
    target = []
    nb = []
    for i in range(len(tours)):
        row = []
        for u in opt2_neighbours(tours[i]):
            j = pos[E.ekey(u)]
            if j != i:
                row.append(j)
        row.sort()
        nb.append(row)
        bi = i
        bg = 1e-12
        for j in row:
            g = cost[i] - cost[j]
            if g > bg:
                bi = j
                bg = g
        target.append(bi)
    root = []
    for i in range(len(tours)):
        x = i
        while target[x] != x:
            x = target[x]
        root.append(x)
    cstar = [cost[root[i]] for i in range(len(tours))]
    return dict(cost=cost, nb=nb, target=target, root=root, cstar=cstar, D=D)


def spearman(xs, ys):
    n = len(xs)
    if n < 3:
        return None
    def rk(v):
        idx = sorted(range(n), key=lambda i: v[i])
        r = [0.0] * n
        i = 0
        while i < n:
            j = i
            while j + 1 < n and v[idx[j + 1]] == v[idx[i]]:
                j += 1
            a = (i + j) / 2.0
            for q in range(i, j + 1):
                r[idx[q]] = a
            i = j + 1
        return r
    rx, ry = rk(xs), rk(ys)
    mx = sum(rx) / n
    my = sum(ry) / n
    sxy = sum((rx[i] - mx) * (ry[i] - my) for i in range(n))
    sxx = sum((rx[i] - mx) ** 2 for i in range(n))
    syy = sum((ry[i] - my) ** 2 for i in range(n))
    if sxx <= 0 or syy <= 0:
        return None
    return sxy / (sxx * syy) ** 0.5


def analyse(inst):
    n = inst['n']
    xy = [(a, b) for (a, b) in inst['xy']]
    D = [[((xy[i][0] - xy[j][0]) ** 2 + (xy[i][1] - xy[j][1]) ** 2) ** 0.5
          for j in range(n)] for i in range(n)]
    tours = E.all_tours(n)
    L = opt2_landscape(tours, D)
    m = len(tours)
    Q = [L['cost'][i] - L['cstar'][i] for i in range(m)]
    att = {}
    for r in L['root']:
        att[r] = 1
    best = min(L['cost'])
    res = dict(inst=os.path.basename(inst['path']), n=n, family=inst['family'], m=m,
               n_att=len(att),
               n_opt_att=sum(1 for r in att if abs(L['cost'][r] - best) < 1e-9),
               Q_mean=sum(Q) / m, Q_max=max(Q),
               frac_Q_positive=sum(1 for q in Q if q > 1e-12) / m)
    # A2: per-source rank correlation over reachable neighbours
    rhos = []
    contrarian = 0
    src_tested = 0
    for s in range(m):
        if Q[s] < 1e-12:
            continue          # only sources that are not already optimal
        nb = L['nb'][s]
        if len(nb) < 4:
            continue
        gains = [L['cost'][s] - L['cost'][j] for j in nb]
        qs = [Q[j] for j in nb]
        rho = spearman(qs, gains)
        if rho is not None:
            rhos.append(rho)
        src_tested += 1
        # does the best immediate gain lead to an optimal root?
        jbest = nb[max(range(len(nb)), key=lambda q: gains[q])]
        jworst = nb[min(range(len(nb)), key=lambda q: gains[q])]
        if L['cost'][L['root'][jbest]] > L['cost'][L['root'][jworst]] + 1e-9:
            contrarian += 1
    res['A2_sources'] = src_tested
    res['A2_contrarian'] = contrarian
    res['A2_contrarian_frac'] = (contrarian / src_tested) if src_tested else 0.0
    res['A2_mean_rho'] = (sum(rhos) / len(rhos)) if rhos else None
    res['A2_frac_rho_neg'] = (sum(1 for r in rhos if r < 0) / len(rhos)) if rhos else 0.0
    # A3: constant-cost strata over ALL tours: root cost spread
    strata = {}
    for i in range(m):
        strata[round(L['cost'][i], 9)] = 0
    cnt = {}
    spread = []
    bycost = {}
    for i in range(m):
        bycost.setdefault(round(L['cost'][i], 9), []).append(i)
    for c in bycost:
        mem = bycost[c]
        if len(mem) > 1:
            roots = [L['cost'][L['root'][j]] for j in mem]
            spread.append(max(roots) - min(roots))
    res['A3_strata'] = len(spread)
    res['A3_q_spread_frac'] = (sum(1 for v in spread if v > 1e-9) / len(spread)) if spread else 0.0
    res['A3_mean_spread'] = (sum(spread) / len(spread)) if spread else 0.0
    return res


def main(pattern):
    files = sorted(glob.glob(os.path.join(DATA, pattern)))
    outs = []
    for fn in files:
        with open(fn) as f:
            inst = json.load(f)
        inst['path'] = fn
        r = analyse(inst)
        outs.append(r)
        print("%-28s att=%d optatt=%d Qmax=%.4f contrarian=%.2f rho_mean=%s spread=%.3f"
              % (r['inst'], r['n_att'], r['n_opt_att'], r['Q_max'], r['A2_contrarian_frac'],
                 ("%.3f" % r['A2_mean_rho']) if r['A2_mean_rho'] is not None else "na",
                 r['A3_mean_spread']))
    with open(os.path.join(DATA, "e2_summary.json"), "w") as f:
        json.dump(outs, f, indent=1)
    return outs


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "inst_*_n7_*.json")
