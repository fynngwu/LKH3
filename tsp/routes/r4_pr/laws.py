"""R4-PR E-analyses: rank law, filter economics, concentration.

Prints the tables reported in the KB records (E4-PR-001/002).  All inputs are
the exact optimal-tour ensembles in data/ensembles/.
"""
import glob, json, math, os
from collections import defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = ['uniform', 'cluster', 'grid', 'gmm', 'circle']


def rows():
    for f in sorted(glob.glob(os.path.join(HERE, 'data', 'ensembles', '*.json'))):
        yield json.load(open(f))


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - h) / d, (c + h) / d


def rank_law():
    print('== P(edge in an optimal tour | rank of the edge), n in 10..14 ==')
    print('rank  pooled          95% CI           count')
    for rk in range(8):
        k = n = 0
        for r in rows():
            if r['n'] < 10:
                continue
            for e in r['edges']:
                if min(e['rank'], 20) == rk:
                    k += e['f'] > 0
                    n += 1
        if n:
            lo, hi = wilson(k, n)
            print(f'{rk:4d}  {k/n:.3f}   [{lo:.3f},{hi:.3f}]   {n}')
    print('\nper family (edges of an optimal tour only):  rank<=0  rank<=1  rank>3  non-covered  C')
    for kind in KINDS:
        v = defaultdict(list)
        for r in rows():
            if r['kind'] != kind or r['n'] < 10:
                continue
            opt = [e for e in r['edges'] if e['p'] > 0]
            if not opt:
                continue
            v['r0'].append(sum(e['rank'] <= 0 for e in opt) / len(opt))
            v['r1'].append(sum(e['rank'] <= 1 for e in opt) / len(opt))
            v['r3'].append(sum(e['rank'] > 3 for e in opt) / len(opt))
            v['cov'].append(sum(e['cover'] for e in opt) / len(opt))
            if r['tours']:
                P = np.array(r['coords'], float); t = r['tours'][0]; n = r['n']
                L = sum(math.dist(P[t[i]], P[t[(i + 1) % n]]) for i in range(n))
                v['C'].append(max(math.dist(P[t[i]], P[t[(i + 1) % n]]) for i in range(n)) / (L / n))
        print(f'{kind:8s}  {np.mean(v["r0"]):.3f}  {np.mean(v["r1"]):.3f}  {np.mean(v["r3"]):.3f}  '
              f'{np.mean(v["cov"]):.3f}  {np.mean(v["C"]):.2f}')


def filter_cost():
    print('\n== filter economics: optimal-tour edges forbidden / edges forbidden ==')
    tot = defaultdict(lambda: [0, 0])
    per = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for r in rows():
        for e in r['edges']:
            f = e['f'] > 0
            for name, hit in (('rank>3', e['rank'] > 3), ('covered', e['cover']),
                              ('both', e['rank'] > 3 and e['cover'])):
                if hit:
                    tot[name][0] += f
                    tot[name][1] += 1
                    per[r['kind']][name][0] += f
                    per[r['kind']][name][1] += 1
    for name, (h, t) in tot.items():
        print(f'  {name:8s} {h:5d} / {t:6d} = {h/t:.4f}')
    for kind in KINDS:
        print('  ', kind, {k: (v[0], v[1]) for k, v in per[kind].items()})


if __name__ == '__main__':
    rank_law()
    filter_cost()
