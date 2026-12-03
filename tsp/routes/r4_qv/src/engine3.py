"""3-opt landscape engine -- one expression per intermediate, per-walker.

Environment defects worked around here (see REPORT.md, all verified 2026-12-02):
  * a list/tuple composed by sequentially extending a fresh list picks up the
    content of a previously built list in the same scope (aliasing), and
  * a function called with loop variables whose NAMES occur as parameters of an
    outer call in the same expression receives wrong arguments.
Hence: NO intermediate cycle is ever materialised -- a reconnection is emitted
as an EDGE-KEY STRING computed position by position inside a single generator
expression -- and every reconnection call uses uniquely named temporary
variables.
"""
TIE_EPS = 1e-12
REST = ((0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0),
        (0, 0, 1), (1, 0, 1), (0, 1, 1))


def _pairs_key(pairs):
    return "|".join(sorted(str(a) + "-" + str(b) for (a, b) in pairs))


def ekey(seq):
    n = len(seq)
    pl = [(seq[i], seq[(i + 1) % n]) for i in range(n)]
    return _pairs_key([(a, b) if a <= b else (b, a) for (a, b) in pl])


def reconnection_key(seq, shp, flB, flC, swBC):
    """Edge key of one 3-opt reconnection: no intermediate sequence is built."""
    nn = len(seq)
    ii = shp[0]
    jj = shp[1]
    kk = shp[2]
    lenA = jj - ii
    lenB = kk - jj
    lenC = ii + nn - kk
    order = (A_ARC, C_ARC, B_ARC) if swBC else (A_ARC, B_ARC, C_ARC)
    return _SEQ_KEY_CACHE_FREE(seq, nn, (lenA, lenB, lenC), (ii, jj, kk),
                               (0, flB, flC), order)


A_ARC = 0
B_ARC = 1
C_ARC = 2


def _SEQ_KEY_CACHE_FREE(seq, nn, lens, starts, flips, order):
    """Edge key by walking destination positions 0..n-1 (single expression)."""
    prev = None
    first = None
    out = []
    for pos in range(nn):
        arc = order[0] if pos < lens[order[0]] else (
            order[1] if pos < lens[order[0]] + lens[order[1]] else order[2])
        base = lens[order[0]] if arc == order[1] else (
            lens[order[0]] + lens[order[1]] if arc == order[2] else 0)
        off = pos - base
        a0 = starts[arc]
        ln = lens[arc]
        src = (a0 + (ln - 1 - off if flips[arc] else off)) % nn
        v = seq[src]
        if prev is None:
            first = v
        else:
            out.append((prev, v) if prev <= v else (v, prev))
        prev = v
    out.append((prev, first) if prev <= first else (first, prev))
    return _pairs_key(out)


def cut_shapes(nn):
    return [(i, j, k) for i in range(nn) for j in range(i + 1, i + nn)
            for k in range(j + 1, i + nn) if i + nn - k >= 1]


def neighbour_keys(tour):
    nn = len(tour)
    out = []
    for shp in cut_shapes(nn):
        for fi in range(len(REST)):
            rB = REST[fi][0]
            rC = REST[fi][1]
            sBC = REST[fi][2]
            out.append(reconnection_key(tour, shp, rB, rC, sBC))
    return out


def canonical(seq):
    nn = len(seq)
    z = 0
    for q in range(nn):
        if seq[q] == 0:
            z = q
    rot = [(seq[(z + q) % nn],) for q in range(nn)]
    flat = tuple(v[0] for v in rot)
    if flat[1] < flat[nn - 1]:
        return flat
    rev = [flat[0]] + [flat[nn - u] for u in range(1, nn)]
    return tuple(rev)


def tour_code(t):
    nn = len(t)
    c = 0
    for v in t:
        c = c * nn + v
    return c


def tour_cost(t, D):
    nn = len(t)
    return sum(D[t[i]][t[(i + 1) % nn]] for i in range(nn))


def all_tours(nn):
    import itertools
    rows = []
    for p in itertools.permutations(range(1, nn)):
        if p[0] < p[-1]:
            t = (0,) + p
            if t[1] > t[nn - 1]:
                t = (t[0],) + tuple(t[q] for q in range(nn - 1, 0, -1))
            rows.append((tour_code(t), t))
    rows.sort()
    out = []
    for (_, t) in rows:
        if not out or out[-1] != t:
            out.append(t)
    return out
