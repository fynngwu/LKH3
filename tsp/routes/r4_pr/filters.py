"""R4-PR: cost of geometric / rank filters on the exact optimal-tour ensembles.

Filter cost is measured in TOUR-EDGE MASS: sum over filtered-out edges of f_e
(how many optimal tours of the instance use that edge), relative to the total
mass n*m.  A filter is 'free' on an instance when its mass is 0, i.e. it keeps
every optimal tour intact.
"""
import glob, json, math, os
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = ['uniform', 'cluster', 'grid', 'gmm', 'circle']


def rows():
    for f in sorted(glob.glob(os.path.join(HERE, 'data', 'ensembles', '*.json'))):
        yield json.load(open(f))


def main():
    tot_mass = 0
    stats = defaultdict(lambda: [0, 0, 0])   # name -> [mass, n_edges, instances_touched]
    per = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for r in rows():
        n, m = r['n'], r['m']
        tot_mass += n * m
        for e in r['edges']:
            tests = {
                'covered': e['cover'],
                'rank>3': e['rank'] > 3,
                'rank>1': e['rank'] > 1,
                'rank>0': e['rank'] > 0,
            }
            for name, hit in tests.items():
                if hit:
                    stats[name][0] += e['f']
                    stats[name][1] += 1
                    per[r['kind']][name][0] += e['f']
                    per[r['kind']][name][1] += 1
        # per-instance 'free' test
        for name in stats:
            pass
    print(f'total tour-edge mass n*m summed = {tot_mass}')
    print('filter     optimal-tour mass killed   share   edges removed   mean mass/edge')
    for name, (mass, ne, _) in sorted(stats.items(), key=lambda kv: kv[1][0]):
        print(f'  {name:9s} {mass:6d}  {mass/tot_mass:.4f}  {ne:6d}  {mass/max(ne,1):.3f}')
    print('\nper family, share of optimal-tour-edge mass killed by each filter')
    for k in KINDS:
        n_inst = sum(1 for r in rows() if r['kind'] == k)
        m_mass = sum(r['n']*r['m'] for r in rows() if r['kind'] == k)
        s = '  '.join(f'{name}={per[k][name][0]/m_mass:.3f}'
                      for name in ('cover',) if False)
        s = '  '.join(f'{name}={per[k][name][0]/m_mass:.3f}'
                      for name in ('covered', 'rank>3', 'rank>1', 'rank>0'))
        print(f'  {k:8s} {s}')


if __name__ == '__main__':
    main()
