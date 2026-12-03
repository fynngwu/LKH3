"""QV experiment E1: distribution of Q (future excess) vs immediate gain, with
exact ground truth from full 3-opt landscapes at n = 7, 8, 9.

Pre-registered (REPORT.md, QV-E1 before running):
  P1  among tours with identical immediate excess (c(U)-c(s)), Q = c(U)-c(R(U))
      has non-zero spread on instances with more than one attractor;
  P2  rank correlation of Q with immediate excess is <= 0.5 on multi-attractor
      instances;
  P3  a non-trivial fraction of actions has Q and excess of opposite sign.

Output: data/e1_<n>_<family>_<seed>.json  (one file per landscape)
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import engine3 as E
import landscape as LA

OUT = os.path.join(HERE, "..", "data")
os.makedirs(OUT, exist_ok=True)


def spearman(xs, ys):
    n = len(xs)
    if n < 3:
        return 0.0
    def ranks(v):
        idx = sorted(range(n), key=lambda i: v[i])
        r = [0.0] * n
        i = 0
        while i < n:
            j = i
            while j + 1 < n and v[idx[j + 1]] == v[idx[i]]:
                j += 1
            avg = (i + j) / 2.0
            for q in range(i, j + 1):
                r[idx[q]] = avg
            i = j + 1
        return r
    rx = ranks(xs)
    ry = ranks(ys)
    mx = sum(rx) / n
    my = sum(ry) / n
    sxy = sum((rx[i] - mx) * (ry[i] - my) for i in range(n))
    sxx = sum((rx[i] - mx) ** 2 for i in range(n))
    syy = sum((ry[i] - my) ** 2 for i in range(n))
    if sxx <= 0 or syy <= 0:
        return 0.0
    return sxy / (sxx * syy) ** 0.5


def analyse(L):
    m = len(L['tours'])
    exc = [L['cost'][i] - L['cstar'][i] for i in range(m)]
    att = {}
    for r in L['root']:
        att[r] = 1
    res = dict(n=L['n'], m=m, nattr=len(att),
               q_mean=sum(exc) / m, q_max=max(exc), q_zero=sum(1 for q in exc if abs(q) < 1e-12) / m)
    # stratification by exact excess value (the "kick loss" of tour U relative to root)
    strata = {}
    for i in range(m):
        key = round(exc[i], 9)
        strata.setdefault(key, []).append(i)
    spreads = []
    for key in strata:
        mem = strata[key]
        if len(mem) < 2:
            continue
        qs = [L['cost'][j] - L['cstar'][j] for j in mem]
        spreads.append(dict(exc=key, k=len(mem), q_min=min(qs), q_max=max(qs),
                            root_spread=max(L['cost'][L['root'][j]] for j in mem) - min(L['cost'][L['root'][j]] for j in mem)))
    spreads.sort(key=lambda d: -d['k'])
    res['strata'] = spreads[:20]
    res['frac_strata_with_spread'] = (sum(1 for s in spreads if s['q_max'] - s['q_min'] > 1e-9) / len(spreads)) if spreads else 0.0
    res['frac_tours_in_spreading_strata'] = (
        sum(s['k'] for s in spreads if s['q_max'] - s['q_min'] > 1e-9) / m) if spreads else 0.0
    return res, exc


def main(ns, families, seeds):
    for n in ns:
        tours = E.all_tours(n)
        for fam in families:
            for sd in seeds:
                xy, D = LA.gen_instance(fam, n, sd)
                t0 = time.time()
                L = LA.build(tours, D)
                res, exc = analyse(L)
                res['family'] = fam
                res['seed'] = sd
                res['secs'] = round(time.time() - t0, 2)
                fn = os.path.join(OUT, "e1_n%d_%s_s%d.json" % (n, fam, sd))
                with open(fn, "w") as f:
                    json.dump(res, f, indent=1)
                print("n=%d %s s=%d m=%d nattr=%d q0=%.2f spread=%.2f secs=%.1f"
                      % (n, fam, sd, res['m'], res['nattr'], res['q_zero'],
                         res['frac_strata_with_spread'], res['secs']))


if __name__ == "__main__":
    ns = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else [7, 8]
    fams = sys.argv[2].split(",") if len(sys.argv) > 2 else ["uniform", "cluster"]
    seeds = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else [1, 2, 3]
    main(ns, fams, seeds)
