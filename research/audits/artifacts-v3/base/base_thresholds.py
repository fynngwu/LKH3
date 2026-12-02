"""Discover primal/dual vectors independently; accept only exact rational checks.

SciPy is a search engine, not trusted for either feasibility or optimality.
Uses positive and zero rows on K5/K6, all distinct competitors independently.
"""
import json
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

from base_common import connected, costs, edge, edges, simple, tours


def family(k, d, label):
    if label == 'cycle':
        return simple(d)
    if label == 'strict3':
        return k == 3 and simple(d)
    if label == 'trail3':
        return k <= 3 and connected(d)
    return k <= int(label[-1])


def solve(snap):
    # Only the requested lpmatrix companion verification imports author code.
    sys.path.insert(0, str(snap))
    from scipy.optimize import linprog
    from tsp.mathtools.lpmatrix import verify_witness

    out = []
    base = json.loads((snap / 'tsp/routes/ma_graph/exactlp.json').read_text())
    lookup = {(r['n'], r['family'], r['metric']): r for r in base}
    for n, label in [(5, 'dist2'), (5, 'dist3'), (6, 'dist2'), (6, 'dist3'),
                     (6, 'dist4'), (6, 'strict3'), (6, 'cycle'), (6, 'trail3')]:
        E = list(combinations(range(n), 2))
        T = edges(tuple(range(n)))
        masks = {t: edges(t) for t in tours(n)[1:]}
        diff = {t: tuple(int(e in T) - int(e in U) for e in E) for t, U in masks.items()}
        close = [t for t, U in masks.items() if family(len(T - U), T ^ U, label)]
        far = [t for t in diff if t not in close]
        near_rows = [diff[t] for t in close]
        tri = []
        for s in combinations(range(n), 3):
            abc = list(combinations(s, 2))
            for f in abc:
                tri.append(tuple(1 if e == f else -1 if e in abc else 0 for e in E))
        for metric in [False, True]:
            rows = near_rows + (tri if metric else []) + [(1,) * len(E)]
            bounds = [0] * (len(rows) - 1) + [1]
            best = None
            by_type = Counter()
            for t in far:
                v = diff[t]
                result = linprog([-x for x in v], A_ub=rows, b_ub=bounds, method='highs')
                assert result.success, (n, label, metric, t, result.message)
                p = [F(float(z)).limit_denominator(10_000) for z in result.x]
                y = [F(-float(z)).limit_denominator(10_000) for z in result.ineqlin.marginals]
                assert all(z >= 0 for z in p + y)
                assert all(sum(a * f for a, f in zip(row, p) if a) <= b for row, b in zip(rows, bounds))
                assert all(w <= sum(a * z for a, z in zip(col, y) if a and z)
                           for w, col in zip(v, zip(*rows)))
                val = sum(a * f for a, f in zip(v, p) if a)
                assert val == y[-1], (n, label, metric, t, val, y[-1])
                by_type[len(T - masks[t])] += 1
                if best is None or val > best[0]:
                    best = val, t, p
            val, t, p = best
            r = lookup.get((n, {'strict3': 'good3'}.get(label, label), metric))
            rec = {'n': n, 'family': label, 'metric': metric, 'near': len(close), 'far_by_k': dict(sorted(by_type.items())),
                   'exact_goal': str(val), 'target': t, 'baseline_claimed_goal': (r or {}).get('delta_star_rational'),
                   'baseline_integer_witness_goal': None}
            if r and 'c' in r:
                c = dict(zip(E, r['c']))
                old_t = tuple(r['far_tour'])
                assert old_t in far and all(costs(c, masks[s]) >= costs(c, T) for s in close)
                rec['baseline_integer_witness_goal'] = str(F(costs(c, T) - costs(c, masks[old_t]), sum(c.values())))
                rec['baseline_integer_witness_metric'] = all(sum(a * x for a, x in zip(row, r['c'])) <= 0 for row in tri)
            if val > 0:
                assert sum(p) == 1
                c = dict(zip(E, p))
                C = [[0 if a == b else float(c[edge(a, b)]) for b in range(n)] for a in range(n)]
                rec['primal'] = [str(x) for x in p]
                distance_cutoff = 2 if n == 5 else 3 if label in ('cycle', 'strict3', 'trail3') else int(label[-1])
                companion = verify_witness(C, distance_cutoff, metric=metric)
                rec['lpmatrix_at_distance_k'] = [distance_cutoff, *[companion[x] for x in ('local', 'optimal', 'metric_ok')]]
                rec['exact_family_local_nonoptimal'] = [all(costs(c, masks[s]) >= costs(c, T) for s in close), costs(c, T) > min(costs(c, U) for U in masks.values())]
                rec['exact_triangle_ok'] = all(sum(a * x for a, x in zip(row, p)) <= 0 for row in tri)
            out.append(rec)
    return out


if __name__ == '__main__':
    print('[\n' + ',\n'.join(json.dumps(r, sort_keys=True, separators=(',', ':'))
                               for r in solve(Path(sys.argv[1]).resolve())) + '\n]')
