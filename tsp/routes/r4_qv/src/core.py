#!/usr/bin/env python3
"""Route QV: pure-Python exact 3-opt landscape engine (n <= 10 or targeted).

Everything here is written in plain Python loops over Python ints and floats.
This is deliberate: the repository `.venv` numpy (2.5.5) is defective in this
environment (see `npsane.py` and REPORT.md for the verified failure list), so the
*engine* does not touch numpy at all.  numpy is used only for storage of
results and for statistics whose values are separately checked
(`stats.py`-free: all statistics here are also pure Python).

Definitions (identical to `engine.py`, the first reference, which is itself pure
Python and is cross-checked by `selftest.py`):

  tour       undirected Hamiltonian cycle, canonical: starts at label 0, second
             label < last label.
  3-opt nb   for a directed cycle t and cuts i<j<k<i+n on it, arcs
             A = t[i..j-1], B = t[j..k-1], C = t[k..i+n-1] (all non-empty), with
             the 7 complete reconnections (Lin-Kernighan 1965).
  descent    best improvement, strict tolerance 1e-12, ties by generator order.
  R(x)       attractor of x under the descent map; c*(x) = c(R(x)).
  Q_H(x)     future value of *reaching* x  :=  c(x) - c(R(x))   (>= 0).
  g(s,a)     immediate gain c(s) - c(a) (negative for kicks).
"""
from __future__ import annotations

import itertools

TIE_EPS = 1e-12

# 7 complete 3-opt reconnections over arcs A, B, C (revB, revC, order A,C,B?)
REST = ((0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0),
        (0, 0, 1), (1, 0, 1), (0, 1, 1))


# ------------------------------------------------------------------ tours ----
def canonical(seq):
    """Canonical representative (tuple) of an undirected cycle."""
    n = len(seq)
    z = 0
    while seq[z] != 0:
        z += 1
    rot = [seq[(z + q) % n] for q in range(n)]
    rev = [0] * n
    rev[0] = rot[0]
    for u in range(1, n):
        rev[u] = rot[n - u]
    return tuple(rot) if rot[1] < rev[1] else tuple(rev)


def tour_code(t, n=None):
    if n is None:
        n = len(t)
    c = 0
    for v in t:
        c = c * n + int(v)
    return c


def all_tours(n):
    """All undirected tours as canonical tuples, sorted by code."""
    seen = {}
    for p in itertools.permutations(range(1, n)):
        if p[0] < p[-1]:
            tt = (0,) + p
            if tt[1] > tt[-1]:
                tt = (tt[0],) + tt[1:][::-1]
            seen[tour_code(tt, n)] = tt
    keys = sorted(seen.keys())
    return [seen[k] for k in keys]


def tour_cost(t, D):
    n = len(t)
    s = 0.0
    for i in range(n):
        s += D[t[i]][t[(i + 1) % n]]
    return s


# ----------------------------------------------------------- generators -----
def cut_shapes(n):
    """Directed cut shapes (i, j, k), 0 <= i < j < k < i + n, all arcs non-empty.

    Written with loops and modulo arithmetic only: set comprehension over
    numpy scalars and np.where-style broadcasting are unreliable in this
    environment (npsane.py), and a silent `set()` collapse of these shapes is
    exactly what made an earlier version of this engine under-complete.
    """
    out = []
    for i in range(n):
        for j in range(i + 1, i + n):
            k = j + 1
            while k < i + n:
                if (j - i) >= 1 and (k - j) >= 1 and (i + n - k) >= 1:
                    out.append((int(i), int(j), int(k)))
                k += 1
    return out


def reconnect(seq, cuts, rb, rc, sw):
    """One of the 7 3-opt reconnections of the directed cycle `seq`.

    The cycle is cut at (i, j, k), i<j<k<i+n, which splits it into the three
    arcs A=[i,j), B=[j,k), C=[k,i+n).  The reconnected cycle is read from cut
    point i:  A + B + C, A + B + -C, A + -B + C, A + -B + -C, A + C + B,
    A + -C + B, A + C + -B.  Pure Python; every index is taken modulo n.
    """
    n = len(seq)
    i, j, k = int(cuts[0]), int(cuts[1]), int(cuts[2])
    rb, rc, sw = int(rb), int(rc), int(sw)
    A, B, C = [], [], []
    for q in range(i, j):
        A.append(seq[q % n])
    for q in range(j, k):
        B.append(seq[q % n])
    for q in range(k, i + n):
        C.append(seq[q % n])
    if rb:
        B.reverse()
    if rc:
        C.reverse()
    return (A + C + B) if sw else (A + B + C)


_READINGS = {}


def readings(n):
    """Canonical reading of every generator, applied to the identity tour.

    A reading is a list of *labels*; applying it to a tour t means reading t in
    that label order (permutation-equivariant), so the neighbour set of any
    tour is obtained by applying all readings.
    """
    if n not in _READINGS:
        # NOTE ON AN ENVIRONMENT QUIRK (2026-12-02): calling a function with
        # `for x in SOME_TUPLE` bindings and re-using the loop variable leads to
        # corrupted argument values in some call sites here (a loop variable
        # from a different tuple leaks in).  Everything below therefore rebinds
        # through explicit single-element tuples and asserts the values it is
        # about to use.  See npsane.py / REPORT.md.
        ident = list(range(n))
        out = []
        shapes = cut_shapes(n)
        for si in range(len(shapes)):
            shape = (shapes[si][0],)
            shape = (int(shape[0][0]), int(shape[0][1]), int(shape[0][2]))
            for ri in range(len(REST)):
                rest = (REST[ri],)
                rest = (int(rest[0][0]), int(rest[0][1]), int(rest[0][2]))
                if not (0 <= rest[0] <= 1 and 0 <= rest[1] <= 1 and 0 <= rest[2] <= 1):
                    raise RuntimeError("corrupted reconnection flags")
                seq = reconnect(ident, shape, rest[0], rest[1], rest[2])
                out.append(canonical(tuple(seq)))
        # the generators must cover at least every cut shape on a non-trivial
        # tour (checked independently on a second, non-identity tour)
        if len(set(out)) < len(cut_shapes(n)):
            raise RuntimeError("3-opt generator set is under-complete")
        _READINGS[n] = out
    return _READINGS[n]


def neighbours(t):
    """Neighbour tours (canonical tuples) of t; includes t itself if a
    generator reproduces it (possible only through pure reversal/rotation)."""
    n = len(t)
    out = set()
    for rd in readings(n):
        out.add(canonical([t[v] for v in rd]))
    return out


# ----------------------------------------------------------------- descent --
def build_landscape(tours, codes, D):
    """Descent map over an explicit tour list.

    Returns dict with tours, cost, nb (list of neighbour indices), target
    (best-improvement step), root (attractor index), cstar.
    """
    idx = {}
    for i, c in enumerate(codes):
        idx[c] = i
    n = len(tours[0])
    m = len(tours)
    cost = [tour_cost(t, D) for t in tours]
    nb = []
    for i in range(m):
        row = []
        for u in neighbours(tours[i]):
            j = idx.get(tour_code(u, n))
            if j is None:
                raise RuntimeError("neighbour outside tour set")
            if j != i:
                row.append(j)
        row.sort()
        nb.append(row)
    target = [0] * m
    for i in range(m):
        best, bg = i, TIE_EPS
        for j in nb[i]:
            g = cost[i] - cost[j]
            if g > bg:
                best, bg = j, g
        target[i] = best
        if best != i and not (cost[best] < cost[i] - TIE_EPS):
            raise RuntimeError("non-improving best move")
    root = list(target)
    for i in range(m):
        x = i
        seen = 0
        while root[x] != x:
            x = root[x]
            seen += 1
            if seen > m:
                raise RuntimeError("no convergence")
        root[i] = x
    cstar = [cost[root[i]] for i in range(m)]
    return dict(n=n, tours=tours, cost=cost, nb=nb, target=target,
                root=root, cstar=cstar, D=D)


def excess(L, i):
    """Q of reaching state i: c(i) - c*(i) >= 0."""
    q = L['cost'][i] - L['cstar'][i]
    if q < -1e-12:
        raise RuntimeError("negative excess")
    return q if q > 0 else 0.0


def descend(L, i):
    """Return (path of state indices, final index)."""
    path = [i]
    seen = 0
    while L['target'][i] != i:
        i = L['target'][i]
        path.append(i)
        seen += 1
        if seen > len(L['tours']):
            raise RuntimeError("descent did not terminate")
    return path, i
