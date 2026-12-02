import sys, numpy as np
sys.path.insert(0, 'tsp/routes/r4_ge')
import geomlib as G

rng = np.random.default_rng(0)
bad = 0
for trial in range(40):
    n = rng.integers(4, 9)
    xy = rng.integers(0, 50, size=(n, 2)).astype(float)
    inst = dict(name='t', n=int(n), xy=xy, dist_type='EUC_2D', matrix=None, meta={})
    D = G.dist_matrix(inst)
    c1, t1 = G.held_karp(D)
    c2, t2 = G.brute_force(D)
    l1 = G.tour_length(inst, t1)
    if c1 != c2 or l1 != c1:
        bad += 1
        print('MISMATCH', n, c1, c2, l1)
print('held-karp vs brute force mismatches:', bad)

# independent check of distance matrix vs harness
from tsp.harness import parse_tsplib
for nm in ['pr1002', 'att532', 'ali535']:
    p = f'data/raw/tsplib/instances/{nm}.tsp'
    hi = parse_tsplib(p)
    gi = G.parse_tsp(p)
    Dg = G.dist_matrix(gi)
    if gi['dist_type'] == 'EXPLICIT':
        Dg = np.asarray(Dg)
        ok = np.array_equal(Dg, hi.matrix)
    else:
        n = gi['n']
        idx = rng.choice(n, size=min(n, 300), replace=False)
        ok = all(Dg[i, j] == hi.distances(i + 1, j + 1) for i in idx for j in idx)
    print(nm, gi['dist_type'], 'dist match', ok)
