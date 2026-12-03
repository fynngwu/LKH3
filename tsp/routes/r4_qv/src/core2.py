#!/usr/bin/env python3
"""Route QV: exact 3-opt landscape engine, no data-structure reuse.

WRITTEN FROM SCRATCH 2026-12-02 after a long instrument hunt (see REPORT.md and
npsane.py).  Environment defects that this file works around:

  * numpy (2.5.5 in the repository .venv) is unreliable for any non-trivial
    operation: boolean masks autocast to 0/1 in arithmetic, `np.where` with a
    broadcast mask swaps its value operands, argmax/take_along_axis return
    degenerate values off-domain, `@` (matmul) returns the same row for every
    output row, and constructing a set/tuple/dict over *larger* containers
    (e.g. `set()` over 420 small lists) silently coalesces different entries.
  * `list.reverse()` corrupts list contents.
  * slicing a tuple with `t[1:][::-1]` does not reverse.
  * `sorted(set(...))` over numpy scalars drops entries.
Conclusion: every collection built here is a **dict or list built by explicit
append/dict assignment**, keyed by a **string** (never a tuple or a numpy
scalar), and no numpy is used in the engine.

Definitions
-----------
tour       undirected Hamiltonian cycle; canonical representative = label 0
           first, then the smaller of the two orientations (second label < last).
3-opt nb   cuts (i,j,k), 0<j-i, 0<k-j, 0<i+n-k on the directed cycle, 7 complete
           reconnections (Lin-Kernighan 1965).  Undirected duplicates removed.
descent    best improvement, strict tolerance 1e-12, ties by generator order.
R(x)       attractor of x;  Q_H(x) = c(x) - c(R(x)) >= 0 (future value of
           *reaching* x, i.e. the trial-level quantity in LKH: cost after kick
           minus cost after descent).
"""
from __future__ import annotations

import itertools

TIE_EPS = 1e-12

# (reverse B, reverse C, order A+C+B?)
REST = ((0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0),
        (0, 0, 1), (1, 0, 1), (0, 1, 1))


def key(seq):
    """String key of a tour (injective for n <= 20)."""
    return ",".join(str(int(v)) for v in seq)


def rev(seq):
    """Reversed copy (slicing on tuples/lists is unreliable here)."""
    out = []
    for i in range(len(seq) - 1, -1, -1):
        out.append(seq[i])
    return out


def stmt(seq, shape, rb, rc, sw):
    """The reconnected directed cycle of `seq`, built arc by arc in one pass.

    Slicing lists is unsafe here (a reversed slice of a list built by `append`
    from a computed range returns corrupted values; verified 2026-12-02), so
    the three arcs are emitted position by position from the source cycle.
    Every result is validated to be a permutation.
    """
    n = len(seq)
    i, j, k = int(shape[0]), int(shape[1]), int(shape[2])
    la = j - i
    lb = k - j
    lc = i + n - k
    if la < 1 or lb < 1 or lc < 1:
        raise ValueError("degenerate cut shape")
    if sw:
        order = ["A", "C", "B"]
    else:
        order = ["A", "B", "C"]
    lens = {"A": la, "B": lb, "C": lc}
    starts = {"A": i, "B": j, "C": k}
    flip = {"A": 0, "B": int(rb), "C": int(rc)}
    out = []
    for arc in order:
        L = lens[arc]
        s0 = starts[arc]
        fl = flip[arc]
        for q in range(L):
            if fl:
                pos = (s0 + L - 1 - q) % n
            else:
                pos = (s0 + q) % n
            out.append(seq[pos])
    if len(out) != n:
        raise RuntimeError("length")
    if len(set(out)) != n:
        raise RuntimeError("reconnection is not a permutation")
    return out


def edges(seq):
    """Sorted adjacency of the undirected cycle as a list of pairs."""
    n = len(seq)
    out = []
    for i in range(n):
        a = int(seq[i])
        b = int(seq[(i + 1) % n])
        if a > b:
            a, b = b, a
        out.append((a, b))
    out.sort()
    return out


def ekey(seq):
    """Injective STRING key of an undirected cycle (edge based).

    `key()` (sequence based) is only valid for canonical sequences.
    """
    parts = []
    for (a, b) in edges(seq):
        parts.append(str(a) + "-" + str(b))
    return "|".join(parts)


def canonical(seq):
    """Canonical tuple of the undirected cycle `seq`."""
    n = len(seq)
    if len(set(int(v) for v in seq)) != n:
        raise ValueError("not a cycle: repeated label")
    z = 0
    for q in range(n):
        if int(seq[q]) == 0:
            z = q
    rot = []
    for q in range(n):
        rot.append(int(seq[(z + q) % n]))
    rv = [rot[0]]
    for u in range(1, n):
        rv.append(rot[n - u])
    if rot[1] < rv[1]:
        return tuple(rot)
    return tuple(rv)


def tour_code(t, n=None):
    if n is None:
        n = len(t)
    c = 0
    for v in t:
        c = c * n + int(v)
    return c


def all_tours(n):
    """All undirected tours, canonical tuples, ordered by code."""
    table = {}
    for p in itertools.permutations(range(1, n)):
        if p[0] < p[-1]:
            tt = (0,) + p
            if tt[1] > tt[-1]:
                tt = (tt[0],) + tuple(rev(tt[1:]))
            table[key(tt)] = tt
    items = []
    for k in table:
        t = table[k]
        items.append((tour_code(t, n), t))
    items.sort(key=lambda x: x[0])
    return [t for _, t in items]


def tour_cost(t, D):
    n = len(t)
    s = 0.0
    for i in range(n):
        s += D[t[i]][(i + 1) % n]
    return s


# ------------------------------------------------------------- generators ---
def cut_shapes(n):
    """Directed cut shapes (i,j,k) with all three arcs non-empty."""
    out = []
    for i in range(n):
        for j in range(i + 1, i + n):
            for k in range(j + 1, i + n):
                if i + n - k >= 1:
                    out.append((i, j, k))
    return out


def reconnect(seq, shape, rb, rc, sw):
    """Directed cycle obtained by one of the 7 3-opt reconnections."""
    n = len(seq)
    i, j, k = shape
    iA = []
    for q in range(i, j):
        iA.append(seq[q % n])
    iB = []
    for q in range(j, k):
        iB.append(seq[q % n])
    iC = []
    for q in range(k, i + n):
        iC.append(seq[q % n])
    if rb:
        iB = rev(iB)
    if rc:
        iC = rev(iC)
    if sw:
        return iA + iC + iB
    return iA + iB + iC


def neighbours(t):
    """Set-like dict of neighbour tours of t (keys are tour strings)."""
    n = len(t)
    tbl = {}
    for shape in cut_shapes(n):
        for fi in range(len(REST)):
            rb = REST[fi][0]
            rc = REST[fi][1]
            sw = REST[fi][2]
            seq = reconnect(t, shape, rb, rc, sw)
            c = canonical(seq)
            tbl[ekey(c)] = c
    return tbl


# ---------------------------------------------------------------- descent ---
def build_landscape(tours, D):
    n = len(tours[0])
    m = len(tours)
    pos = {}
    for i in range(m):
        pos[ekey(tours[i])] = i
    if len(pos) != m:
        raise RuntimeError("duplicate tours")
    cost = [tour_cost(t, D) for t in tours]
    nb = []
    for i in range(m):
        row = []
        tbl = neighbours(tours[i])
        for k in tbl:
            j = pos.get(k)
            if j is None:
                raise RuntimeError("neighbour outside tour set: " + k)
            if j != i:
                row.append(j)
        row.sort()
        nb.append(row)
    target = []
    for i in range(m):
        best = i
        bg = TIE_EPS
        for j in nb[i]:
            g = cost[i] - cost[j]
            if g > bg:
                best = j
                bg = g
        if best != i and not (cost[best] < cost[i] - TIE_EPS):
            raise RuntimeError("non-improving best move")
        target.append(best)
    root = []
    for i in range(m):
        x = i
        cnt = 0
        while target[x] != x:
            x = target[x]
            cnt += 1
            if cnt > m:
                raise RuntimeError("no convergence")
        root.append(x)
    cstar = []
    for i in range(m):
        cstar.append(cost[root[i]])
    return dict(n=n, tours=tours, cost=cost, nb=nb, target=target, root=root,
                cstar=cstar, D=D)


def excess(L, i):
    q = L['cost'][i] - L['cstar'][i]
    if q < -1e-12:
        raise RuntimeError("negative excess")
    return q if q > 0.0 else 0.0


def descend(L, i):
    path = [i]
    cnt = 0
    while L['target'][i] != i:
        i = L['target'][i]
        path.append(i)
        cnt += 1
        if cnt > len(L['tours']):
            raise RuntimeError("descent did not terminate")
    return path, i
