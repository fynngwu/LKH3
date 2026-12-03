"""QV E2b: exact Q-vs-gain structure on multi-attractor n=7,8 instances.

Objects (all exact, integer-free float arithmetic, no numpy):
  tours        all (n-1)!/2 undirected tours
  descent      best-improvement 2-opt (complete neighbourhood)
  R(x), c*(x)  attractor and its cost;  Q(x) = c(x) - c*(x)
  g(s->x)      c(x) - c(s)
Blind (horizon-1) metrics evaluated on every source s:
  B1  after-action regret of the best-gain neighbour of s
  B2  improvement of the best-gain neighbour of s, compared to s
Oracle (access to Q) metrics:
  O1  min over neighbours x of c*(x)  (cost of the basin reachable in one move)
  O2  whether a neighbour with c*(x) < c(s) exists (olympic gain)
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import engine3 as E
import e2

DATA = os.path.join(HERE, "..", "data")


def landscape2(tours, D, nb_fun):
    pos = {}
    for i in range(len(tours)):
        pos[E.ekey(tours[i])] = i
    cost = [E.tour_cost(t, D) for t in tours]
    nb = []
    target = []
    for i in range(len(tours)):
        row = []
        for u in nb_fun(tours[i]):
            j = pos.get(E.ekey(u))
            if j is not None and j != i:
                row.append(j)
        row = sorted({j: 1 for j in row}.keys())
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


def one(fn):
    inst = json.load(open(fn))
    n = inst['n']
    xy = inst['xy']
    D = [[((xy[i][0] - xy[j][0]) ** 2 + (xy[i][1] - xy[j][1]) ** 2) ** 0.5
          for j in range(n)] for i in range(n)]
    tours = E.all_tours(n)
    L = landscape2(tours, D, e2.opt2_neighbours)
    m = len(tours)
    att = {r: 1 for r in L['root']}
    best = min(L['cost'])
    nopt = 0
    for r in att:
        if abs(L['cost'][r] - best) < 1e-9:
            nopt += 1
    # 3-opt full landscape for the separation statistic
    import landscape as LA
    F = LA.build(tours, D)
    sep = {}
    for H in (1, 2, 3):
        tot = 0.0
        mx = 0.0
        for i in range(m):
            path = [i]
            x = i
            for _ in range(H):
                if F['target'][x] == x:
                    break
                x = F['target'][x]
                path.append(x)
            gap = F['cost'][i] - min(F['cost'][p] for p in path)
            Qv = F['cost'][i] - F['cstar'][i]
            d = Qv - gap
            tot += d
            if d > mx:
                mx = d
        sep[H] = (tot / m, mx)
    # blind vs oracle on every non-optimal source
    n_src = 0
    b1_bad = 0      # best-gain neighbour leads to a root worse than s's root
    b2_miss = 0     # best-gain neighbour's root is not the best reachable root
    o_counts = 0
    for s in range(m):
        if Q := (L['cost'][s] - L['cstar'][s]) <= 1e-12:
            continue
        row = L['nb'][s]
        if not row:
            continue
        n_src += 1
        j = max(row, key=lambda t: L['cost'][s] - L['cost'][t])
        if L['cost'][L['root'][j]] > L['cstar'][s] + 1e-9:
            b1_bad += 1
            b2_miss += 1
    out = dict(inst=os.path.basename(fn), n=n, family=inst['family'], m=m,
               n_att2=len(att), n_opt_att2=nopt,
               best=best,
               sep_H={str(k): v for k, v in sep.items()},
               n_src=n_src, b1_bad_frac=(b1_bad / n_src) if n_src else 0.0)
    print("%-30s n=%d att2=%d optatt2=%d sources=%d blind_bad=%.2f sep1=%.4f sep2=%.5f"
          % (out['inst'], n, out['n_att2'], nopt, n_src, out['b1_bad_frac'], sep[1][0], sep[2][0]))
    return out


def main(pat):
    files = sorted(glob.glob(os.path.join(DATA, pat)))
    outs = [one(f) for f in files]
    with open(os.path.join(DATA, "e2b_%s.json" % pat.replace("*", "all").replace("?", "")), "w") as f:
        json.dump(outs, f, indent=1)
    return outs


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "inst_*_n7_*.json")
