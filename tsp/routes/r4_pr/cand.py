"""R4-PR: search-side probability test — the geometric candidate score.

Question: can a candidate ORDER built from cheap geometry predict which edges
lie in the optimum better than LKH's own candidate construction, and does the
order change what LKH finds at a fixed budget?

The score is the calibrated Gaussian model of an optimal-tour edge

    s(e) = a(u) + a(v) + b * ln(d(u,v) / (nn1(u)+nn1(v)))
            + c * [covered(e)]

with a, b, c integers (so s is an integer score, exactly the form a solver can
use).  a(x) depends only on the vertex's nearest-neighbour distance
(`a(x) = alpha * ln(nn1(x)/nn1_mean)`); b and c are fitted on the small exact
ensembles (E4-PR-001/002) by a log-linear model for q_e = P(e in opt) with the
two control terms (rank is used only as an output statistic, never as input).

This file evaluates the score on real instances with a reference tour
(**offline analysis only — never inside a solver**): recall of the reference
tour's edges at candidate-set sizes 5/10/20, compared with LKH's alpha-nearness
candidate set at the same size (parsed from a `CANDIDATE_FILE` dump).
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                '..', '..', 'analysis', 'struct'))
import tspio as T  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))


def geometry(P, dmat):
    n = len(P)
    Pf = P.astype(float)
    diff = Pf[:, None, :] - Pf[None, :, :]
    dm = np.rint(np.sqrt((diff ** 2).sum(-1))).astype(np.int64)
    np.fill_diagonal(dm, 1 << 40)
    nn1 = dm.min(axis=1)
    rank = np.empty((n, n), dtype=np.int64)
    order = np.argsort(dm, axis=1, kind='stable')
    for u in range(n):
        rank[u, order[u]] = np.arange(n)
    cover = np.zeros((n, n), dtype=bool)
    for a in range(n):
        for b in range(a + 1, n):
            dot = ((Pf[a] - Pf) * (Pf[b] - Pf)).sum(axis=1)
            idx = np.arange(n)
            ok = (idx != a) & (idx != b)
            cover[a, b] = cover[b, a] = bool((dot < 0)[ok].any())
    return dict(d=dm, nn1=nn1, rank=rank, cover=cover)


def score_matrix(g, alpha=1.0, beta=1.0, gamma=-3.0):
    d = g['d'].astype(float)
    nn = g['nn1'].astype(float)
    nn1m = nn.mean()
    a = alpha * np.log(np.maximum(nn, 1) / nn1m)
    s = a[:, None] + a[None, :] + beta * np.log(np.maximum(d, 1) / (nn[:, None] + nn[None, :]))
    s = s + gamma * g['cover'].astype(float)
    np.fill_diagonal(s, np.inf)
    return s


def candidate_recall(s, k, n, tour):
    """fraction of the tour's edges that pass an OR-symmetric k-NN rule."""
    keep = np.zeros((n, n), dtype=bool)
    for u in range(n):
        idx = np.argsort(s[u], kind='stable')[:k]
        keep[u, idx] = True
        keep[idx, u] = True
    hit = 0
    for i in range(n):
        a, b = tour[i], tour[(i + 1) % n]
        if keep[a, b]:
            hit += 1
    return hit / n


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else 'att532'
    inst = T.parse_instance(name, os.path.join(ROOT, 'data', 'raw', 'tsplib', 'instances', name + '.tsp'))
    tour = T.read_lkh_tour(os.path.join(ROOT, 'data', 'raw', 'tsplib', 'tours', name + '.tour'), inst.n)
    P = np.array(inst.coords, float)
    g = geometry(P, None)
    print(f'{name}: n={inst.n} reference length={inst.tour_length(tour)}')
    for alpha, beta, gamma in [(0.0, 1.0, 0.0), (1.0, 1.0, 0.0), (0.0, 2.0, 0.0),
                               (0.0, 4.0, 0.0), (0.0, 1.0, 0.2), (0.0, 2.0, 0.5)]:
        s = score_matrix(g, alpha, beta, gamma)
        r = {k: candidate_recall(s, k, inst.n, tour) for k in (5, 10, 20)}
        print(f'  alpha={alpha:<4} beta={beta:<4} gamma={gamma:<5}  '
              + '  '.join(f'k={k}: {v:.3f}' for k, v in r.items()))
    # LKH's own candidate set, if a dump is available
    dump = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'cand', name)
    if os.path.exists(dump):
        import graphs
        cands = graphs.load_candidates(dump)
        hit = 0
        for i in range(inst.n):
            a, b = tour[i], tour[(i + 1) % inst.n]
            if any(v == b for v, _ in cands.get(a, [])) or any(v == a for v, _ in cands.get(b, [])):
                hit += 1
        print(f'  LKH candidate file recall: {hit/inst.n:.3f}')


if __name__ == '__main__':
    main()
