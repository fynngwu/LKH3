"""Independent integer geometry, exact root intervals and overlap checks."""
import json
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import exp, isqrt, log
from random import Random

from base_common import edges, tours


SCALE = 1 << 100


def d2(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


def d_round(sq):
    r = isqrt(sq)
    return r + int(4 * sq >= (2 * r + 1) ** 2)


def orient(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def crossings(P, E, proper=True):
    hits = []
    for (a, b), (c, d) in combinations(sorted(E), 2):
        if len({a, b, c, d}) != 4:
            continue
        A, B, C, D = [P[i] for i in (a, b, c, d)]
        x, y, z, w = orient(A, B, C), orient(A, B, D), orient(C, D, A), orient(C, D, B)
        if x * y < 0 and z * w < 0:
            hits.append(((a, b), (c, d)))
        elif not proper and x == y == z == w == 0:
            k = int(A[0] == B[0])
            if max(min(A[k], B[k]), min(C[k], D[k])) < min(max(A[k], B[k]), max(C[k], D[k])):
                hits.append(((a, b), (c, d)))
    return hits


def length_table(P, states, root=False):
    sq = {(i, j): d2(P[i], P[j]) for i, j in combinations(range(len(P)), 2)}
    w = {e: isqrt(v * SCALE ** 2) if root else d_round(v) for e, v in sq.items()}
    # If root, [L,L+n] / SCALE is a certified interval; use strict disjointness.
    return {t: sum(w[e] for e in es) for t, es in states.items()}


def weak_delaunay_bounds(P, a, b):
    A, B = P[a], P[b]
    v = [y - x for x, y in zip(A, B)]
    normal = -v[1], v[0]
    lo, hi = None, None
    for i, x in enumerate(P):
        if i in (a, b):
            continue
        u = [s - t for s, t in zip(x, A)]
        k = 2 * sum(s * t for s, t in zip(u, normal))
        c = d2(x, A) - sum(s * t for s, t in zip(u, v))
        if k == 0 and c < 0:
            return [None, str(c), i, i]
        if k > 0 and (hi is None or F(c, k) < hi[0]):
            hi = F(c, k), i
        if k < 0 and (lo is None or F(c, k) > lo[0]):
            lo = F(c, k), i
    return [str(lo[0]), str(hi[0]), lo[1], hi[1]]


def geometry():
    A = [(100, 100), (700, 100), (800, 600), (400, 700), (100, 600), (400, 300), (220, 180), (580, 180)]
    T, U = (0, 1, 2, 3, 4, 7, 6, 5), tuple(range(8))
    states = {t: edges(t) for t in tours(8)}
    LA = length_table(A, states, root=True)
    near = [t for t, es in states.items() if len(states[T] - es) == 2]
    best = min(near, key=LA.get)
    assert not crossings(A, states[T], proper=False)
    assert LA[U] + 8 < LA[T] and len(near) == 20
    assert all(LA[best] + 8 < LA[t] for t in near if t != best)
    B = [(101, 281), (584, 801), (461, 702), (800, 643), (819, 950), (218, 433), (226, 415), (2, 692)]
    LB = length_table(B, states, root=True)
    RB = length_table(B, states)
    opt = min(LB, key=LB.get)
    runnerup = min(LB[t] for t in LB if t != opt)
    assert LB[opt] + 8 < runnerup
    assert [t for t in RB if RB[t] == min(RB.values())] == [opt]
    a, b = 3, 5
    conflict = weak_delaunay_bounds(B, a, b)
    assert F(conflict[0]) > F(conflict[1]) and (a, b) in states[opt]
    # Standard beta-lune (1..2) has two disks of radius beta |ab| / 2.
    rn = d2(B[a], B[b])
    witness = {}
    for beta in [F(1), F(3, 2), F(2)]:
        centers = [[(1 - beta / 2) * x + beta / 2 * y for x, y in zip(B[i], B[j])]
                   for i, j in [(a, b), (b, a)]]
        witness[str(beta)] = [i for i, x in enumerate(B) if i not in (a, b)
                              and all(d2(x, c) < beta ** 2 * rn / 4 for c in centers)]
    assert all(witness.values())
    return {'TMB1c': {'tour_and_2opt_lengths': [LA[t] / SCALE for t in (T, U, best)],
                      'tour_and_best_2opt': [T, best], 'all_pairwise_open_crossings_in_T': 0},
            'XMC1': {'exact_opt_length_approx': LB[opt] / SCALE,
                     'exact_second_gap_approx': (runnerup - LB[opt]) / SCALE,
                     'rounded_opt': RB[opt], 'opt': opt, 'n_tours': len(LB),
                     'closed_empty_circle_impossible_lo_hi_and_witness_vertices': conflict,
                     'strict_lune_blockers': witness}}


def rounded_control():
    # Exhaustive n=4 on 5x5 integer lattice; bounded deterministic seeds otherwise.
    R = Random(261202)
    tied, unique = None, None
    tested = {}
    for n in (4, 5, 6):
        ts = {t: edges(t) for t in tours(n)}
        sq_grid = list(product(range(5 if n == 4 else 10), repeat=2))
        generator = combinations(sq_grid, n) if n == 4 else (sorted(R.sample(sq_grid, n)) for _ in range(8_000))
        tested[n] = 0
        for P in generator:
            tested[n] += 1
            vals = length_table(P, ts)
            best = min(vals.values())
            opts = [t for t in ts if vals[t] == best]
            for t in opts:
                cr = crossings(P, ts[t])
                if cr:
                    case = [P, t, cr, best, len(opts), list(sorted(Counter(vals.values()).items()))]
                    if len(opts) == 1:
                        unique = case
                    elif tied is None:
                        tied = case
            if n > 4 and unique is not None:
                break
        if unique is not None:
            break
    return {'tested': tested, 'first_tied_crossing_optimum': tied, 'first_unique_crossing_optimum': unique}


def overlap(st):
    m, n = len(st), len(st[0])
    ps = Counter(e for U in st for e in U)
    ef = Counter((e, f) for U in st for e in U for f in U)
    O = [len(U & V) for U in st for V in st]
    mu, nu = F(sum(O), m ** 2), F(sum(x * x for x in O), m ** 2)
    assert mu == sum(F(x, m) ** 2 for x in ps.values())
    assert nu == sum(F(x, m) ** 2 for x in ef.values())
    cov = {pair: F(ef[pair], m) - F(ps[pair[0]] * ps[pair[1]], m ** 2) for pair in product(ps, repeat=2)}
    assert sum(cov.values()) == 0
    occ = -sum(F(x, m) * log(F(x, m)) for x in ps.values())
    return {'m': m, 'n': n, 'E_O': str(mu), 'E_O2': str(nu), 'Var_O': str(nu - mu ** 2),
            'E_distinct_pair_O': str(F(sum(O) - n * m, m * (m - 1))),
            'p_count_histogram': dict(sorted(Counter(ps.values()).items())),
            'offdiag_covariance_histogram': dict(Counter(str(z) for (a, b), z in cov.items() if a != b)),
            'H_occ': occ, 'H_joint_uniform': log(m), 'N_eff': exp(occ / n)}


def overlap_control():
    es = [edges(t) for t in tours(4)]
    cheap = {(0, 1), (2, 3)}
    val = [2 * len(U) - len(U & cheap) for U in es]
    m2 = [U for U, c in zip(es, val) if c == min(val)]
    assert len(m2) == 2
    P = [(100 * i, 100 * j) for i, j in product(range(3), repeat=2)]
    st = {t: edges(t) for t in tours(9)}
    val = length_table(P, st)
    opt = min(val.values())
    m8 = [st[t] for t in st if val[t] == opt]
    assert len(m8) == 8 and opt == 941
    return {'K4_exact_two_optima': overlap(m2), 'rounded_square3x3': overlap(m8),
            'uniform_K4_exact_iid_null': overlap(es)}


if __name__ == '__main__':
    print(json.dumps({'geometry': geometry(), 'rounded_search': rounded_control(), 'overlap': overlap_control()},
                     sort_keys=True, separators=(',', ':')))
