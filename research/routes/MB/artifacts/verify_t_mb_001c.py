"""Verify T-MB-001(c): a non-crossing 8-point tour that one 2-opt move improves.

All three claims are decided with exact integer / exact-rational arithmetic:
  1. T is a Hamiltonian cycle on the 8 points            (combinatorial)
  2. T has no properly crossing edge pair                (exact integer orientations)
  3. some 2-opt neighbour of T is strictly shorter       (exact Fraction bracketing
                                                          of every square root to width<1e-30,
                                                          then comparison of disjoint intervals)

Run:  taskset -c 13 .venv/bin/python research/routes/MB/artifacts/verify_t_mb_001c.py
"""
import itertools
from fractions import Fraction

P = [(100, 100), (700, 100), (800, 600), (400, 700),
     (100, 600), (400, 300), (220, 180), (580, 180)]
N = len(P)
T = (0, 1, 2, 3, 4, 7, 6, 5)


def d2(i, j):
    return (P[i][0] - P[j][0]) ** 2 + (P[i][1] - P[j][1]) ** 2


def orient(i, j, k):
    return (P[j][0] - P[i][0]) * (P[k][1] - P[i][1]) - (P[j][1] - P[i][1]) * (P[k][0] - P[i][0])


def proper_cross(i, j, k, l):
    if len({i, j, k, l}) != 4:
        return False
    d1, d2_, d3, d4 = orient(i, j, k), orient(i, j, l), orient(k, l, i), orient(k, l, j)
    return d1 * d2_ < 0 and d3 * d4 < 0          # exact integer test


def edges(t):
    return [(t[i], t[(i + 1) % len(t)]) for i in range(len(t))]


def sqrt_bracket(n):
    """Rational [lo,hi] with lo <= sqrt(n) <= hi and hi-lo <= 2^-100."""
    lo, hi = Fraction(0), Fraction(n) + 1
    for _ in range(120):
        mid = (lo + hi) / 2
        if mid * mid <= n:
            lo = mid
        else:
            hi = mid
    return lo, hi


def cost_interval(t):
    lo = hi = Fraction(0)
    for a, b in edges(t):
        l, h = sqrt_bracket(d2(a, b))
        lo += l
        hi += h
    return lo, hi


def two_opt_moves(t):
    n = len(t)
    for i, j in itertools.combinations(range(n), 2):
        if j == i + 1 or (i == 0 and j == n - 1):
            continue
        new = list(t[:i + 1]) + list(t[j:i:-1]) + list(t[j + 1:])
        if len(set(new)) == n:
            yield tuple(new)


# 1. Hamiltonian cycle
assert sorted(T) == list(range(N)), 'T is not a tour'

# 2. no proper crossings
cross = [(e, f) for e, f in itertools.combinations(edges(T), 2)
         if proper_cross(e[0], e[1], f[0], f[1])]
print('T =', T, ' edges:', edges(T))
print('proper crossings of T:', cross)
assert cross == [], 'T has a crossing'

# 3. strict 2-opt improvement, exact
lo_T, hi_T = cost_interval(T)
best = None
for t2 in two_opt_moves(T):
    lo, hi = cost_interval(t2)
    if best is None or lo < best[0]:
        best = (lo, hi, t2)
lo_b, hi_b, t2 = best
print('cost(T) in [%.12f, %.12f]' % (float(lo_T), float(hi_T)))
print('best 2-opt neighbour in [%.12f, %.12f]' % (float(lo_b), float(hi_b)), t2)
assert hi_b < lo_T, 'no strictly improving 2-opt neighbour (unexpected)'
print()
print('VERDICT: T is non-crossing and 2-opt-improvable by one move ->')
print('         non-crossing does NOT imply 2-opt optimality; T-MB-001(c) verified.')
