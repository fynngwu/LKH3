"""Generate small instances whose 2-opt (and 2-opt+single-bridge) landscapes
have several attractors: the regime in which Q differs from immediate gain.

Outputs data/inst_<fam>_n<n>_s<seed>.json
"""
import itertools
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import engine3 as E

OUT = os.path.join(HERE, "..", "data")
os.makedirs(OUT, exist_ok=True)


def D_of(xy):
    n = len(xy)
    return [[((xy[i][0] - xy[j][0]) ** 2 + (xy[i][1] - xy[j][1]) ** 2) ** 0.5
             for j in range(n)] for i in range(n)]


def allt(n):
    return [(0,) + p for p in itertools.permutations(range(1, n)) if p[0] < p[-1]]


def cst(t, D):
    n = len(t)
    return sum(D[t[i]][t[(i + 1) % n]] for i in range(n))


def opt2(t, D):
    n = len(t)
    t = list(t)
    while True:
        best = None
        bg = 1e-12
        for i in range(n - 1):
            for j in range(i + 2, n):
                if i == 0 and j == n - 1:
                    continue
                u, v, w, x = t[i], t[(i + 1) % n], t[j], t[(j + 1) % n]
                g = D[u][v] + D[w][x] - D[u][w] - D[v][x]
                if g > bg:
                    bg = g
                    best = (i, j)
        if best is None:
            return tuple(t)
        i, j = best
        seg = t[i + 1:j + 1]
        mid = [seg[q] for q in range(len(seg) - 1, -1, -1)]
        t[i + 1:j + 1] = mid


def analyse(n, xy):
    D = D_of(xy)
    ts = allt(n)
    best = min(cst(t, D) for t in ts)
    ends = {}
    for t in ts:
        e = opt2(t, D)
        ends[e] = ends.get(e, 0) + 1
    sub = [e for e in ends if cst(e, D) > best + 1e-9]
    return D, ends, sub, best


def main(n, per_family, seed0):
    out = []
    for fam in ("uniform", "cluster"):
        keep = []
        k = 0
        tries = 0
        while len(keep) < per_family and tries < 4000:
            rng = random.Random(seed0 * 7919 + tries)
            if fam == "uniform":
                xy = [(rng.random(), rng.random()) for _ in range(n)]
            else:
                cs = [(rng.random(), rng.random()) for _ in range(2)]
                xy = []
                for _ in range(n):
                    c = cs[rng.randrange(2)]
                    xy.append((c[0] + 0.15 * rng.gauss(0, 1), c[1] + 0.15 * rng.gauss(0, 1)))
            tries += 1
            D, ends, sub, best = analyse(n, xy)
            if len(sub) >= 1:
                rec = dict(n=n, family=fam, seed=tries, xy=[[x, y] for (x, y) in xy],
                           n_opt2_attractors=len(ends), n_suboptimal=len(sub), best=best)
                fn = os.path.join(OUT, "inst_%s_n%d_s%d.json" % (fam, n, tries))
                with open(fn, "w") as f:
                    json.dump(rec, f)
                keep.append(fn)
                print("saved", fn, "attractors", len(ends), "suboptimal", len(sub))
        out.extend(keep)
    return out


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    per = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    s0 = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    main(n, per, s0)
