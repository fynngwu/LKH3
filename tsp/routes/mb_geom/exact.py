"""Exact integer-arithmetic geometry predicates for M-B.

All decisions are made by comparing Python ints computed from integral
coordinates.  Conventions:
  D(p,q)  squared distance;  cr/ orient(a,b,c) = (b-a) x (c-a)
  Lens(a,b)      = closed D(a,|ab|) cap D(b,|ab|)                (Gabriel)
  Lune_b(a,b)    = closed D(A,b|ab|) cap D(B,b|ab|), A = (1-b/2)a+(b/2)b,
                   B = (b/2)a+(1-b/2)b,  b = bn/bd exact rational.

A point c is in Lune_b(a,b) iff  |c-A|^2 <= b^2|ab|^2 (outward test 1)
                           and   |c-B|^2 <= b^2|ab|^2 (outward test 2).
Expanded with u=b-a, d=|u|^2, w=c-a, e=|w|^2, r=w.u and multiplied by
(2 bd)^2, test 1 becomes   4 bd^2 (d e - bn d r) + bn^2 d^2 <= 4 bn^2 d^2
i.e.          4 bd^2 d e - 4 bn bd d r - 3 bn^2 d^2 <= 0            (f1)
and test 2 (with m = 2 bd - bn)  f2 = same with m in place of bn.
Both f1, f2 <= 0  <=>  c in the lune (numpy int64 is NOT used: overflow-free).
"""
from __future__ import annotations

import math


def _pt(p):
    return int(p[0]), int(p[1])


def d2(p, q):
    px, py = _pt(p)
    qx, qy = _pt(q)
    return (px - qx) * (px - qx) + (py - qy) * (py - qy)


def orient(a, b, c):
    ax, ay = _pt(a)
    bx, by = _pt(b)
    cx, cy = _pt(c)
    return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)


def lens(pa, pb, pc):
    """c in closed lens(a,b)."""
    return d2(pa, pc) + d2(pc, pb) <= d2(pa, pb)


def lune_forms(pa, pb, pc, bn, bd):
    ax, ay = _pt(pa)
    bx, by = _pt(pb)
    cx, cy = _pt(pc)
    ux = bx - ax
    uy = by - ay
    d = ux * ux + uy * uy
    wx = cx - ax
    wy = cy - ay
    e = wx * wx + wy * wy
    r = wx * ux + wy * uy
    base = 4 * bd * bd * d * e
    f1 = base - 4 * bn * bd * d * r - 3 * bn * bn * d * d
    m = 2 * bd - bn
    f2 = base - 4 * m * bd * d * r - 3 * m * m * d * d
    return f1, f2


def lune(pa, pb, pc, bn, bd):
    f1, f2 = lune_forms(pa, pb, pc, bn, bd)
    if f1 > 0:
        return False
    if f2 > 0:
        return False
    return True


def beta_frac(beta, den=10 ** 6):
    """beta -> (num, den) with num/den >= beta (round up)."""
    return int(math.ceil(beta * den)), den
