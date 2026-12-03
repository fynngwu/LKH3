"""instances — the three A7 route families (symmetric / clustered / generic).

All matrices are integer ``np.int64``, symmetric, zero diagonal, and are used
exactly as given: no floating comparison and no tolerance anywhere in this
route.

Why these three generators
--------------------------
An earlier design (uniform points, Gaussian clumps, a reflection-symmetric
layout) was surveyed with ``enumerate.all_local_optima`` at n = 5..9: it gave a
*single* local optimum on almost every seed (generic 20/20; clustered 18/20;
symmetric 14/15), and its reflection symmetry mapped the optimum to a 2-opt
neighbour, never to a distinct equal-cost tour.  A single-optimum landscape
cannot answer the BRIEF, so the generators below were selected from a survey of
eight candidate designs for *measured* multiplicity.

``symmetric`` — coincident clusters, exactly reflection-symmetric in the model.
    ``k`` cluster centres on a circle of radius ``R``; every centre receives an
    *even* number ``m >= 2`` of points inside a tiny integer disc, and the point
    set is closed under the integer reflection ``(x, y) -> (W - x, y)``.  Every
    vertex has a distinct ``y`` (heredity: distinct ``y`` implies a distinct
    distance matrix), so the reflection ``sigma`` is a fixed-point-free
    involutive isometry and maps every tour to a *distinct* equal-cost tour.
    Multiplicity of the optimum set is therefore guaranteed by symmetry; the
    plateau structure comes from coincident-cluster blocks (orientation and
    start inside a cluster are free).
``clustered`` — remoteness-tilted grid: clumps of 2-3 points on a small grid,
    each tilted *away* from the rectangle centre by a distinct rounded vector.
    Measured to give 2-6 distinct local minima per instance.
``generic`` — the control: points i.i.d. uniform in ``[0, SCALE)**2``, rounded
    Euclidean distances.

Determinism: an instance is a function of ``(family, n, seed)`` only; the RNG
seed is arithmetic (never Python's salted ``hash``).

Public API
----------
make(family, n, seed)      -> (n x n) int64 matrix
points(family, n, seed)    -> (n x 2) int64 coordinates
families()                 -> ("symmetric", "clustered", "generic")
SCALE                      -> coordinate scale
"""
from __future__ import annotations

import numpy as np

SCALE = 1000
FAMS = ("symmetric", "clustered", "generic")
_FAM_CODE = {"symmetric": 303, "clustered": 202, "generic": 101}
_R_CIRCLE = 5000

__all__ = ["make", "points", "families", "SCALE", "FAMS"]


def families():
    return FAMS


def _seed_of(family, n, seed):
    return _FAM_CODE[family] * 100000 + int(n) * 1000 + int(seed)


def _composition(n, k):
    """Split ``n`` into ``k`` parts as equal as possible."""
    return [n // k + (1 if i < n % k else 0) for i in range(k)]


def _dedupe(pts, n):
    """Deterministically drop repeated points (must not be needed; asserted by callers)."""
    seen, keep = set(), []
    for row in pts:
        t = (int(row[0]), int(row[1]))
        if t not in seen:
            seen.add(t)
            keep.append(t)
    out = np.array(keep, dtype=np.int64)
    assert len(out) == n, f"generator produced {len(out)} distinct points, wanted {n}"
    return out


# ---------------------------------------------------------------------------
# symmetric: coincident clusters + exact integer reflection
# ---------------------------------------------------------------------------

# the final symmetric generator keeps y uniqueness (heredity) and exact reflection
def _sym(n, rng):
    """Symmetric family: coincident clusters, exact integer reflection ``x -> S - x``.

    ``S`` is chosen so the line ``x = S/2`` is an **integer column**, so an odd
    ``n`` can add one point exactly on the line.  ``(n - n%2)/2`` cluster points
    are drawn on the left; their images sit on the right and are disjoint from
    them because ``S/2 < min(left x)``.  Every ``y`` is distinct (heredity).
    """
    k = max(2, n // 4)
    h = (n - n % 2) // 2
    ang = rng.permutation(k) * (2 * np.pi / k)
    xc = np.rint(_R_CIRCLE * np.cos(ang)).astype(np.int64)
    parts = _composition(h, k)
    ys = rng.permutation(n) * 37 + rng.integers(0, 5, size=n)
    A = []
    i = 0
    for cx, m in zip(xc, parts):
        for _ in range(m):
            A.append((int(cx + rng.integers(-2, 3)), int(ys[i])))
            i += 1
    A = np.array(A, dtype=np.int64)
    # Mirror column strictly between the two halves: the image of the rightmost
    # left point must not land on (or left of) the leftmost left point, i.e.
    # S - max(A) > min(A)  <=>  S > max + min.  S must also be even so that the
    # mirror column S/2 is an integer (odd n puts a point exactly there).
    # 2*max(A) + 2 always satisfies both, and is the smallest such choice.
    S = 2 * int(A[:, 0].max()) + 2
    B = np.stack([S - A[:, 0], A[:, 1]], axis=1)
    out = [A, B]
    if n % 2 == 1:
        out.append(np.array([[S // 2, int(ys[n - 1])]], dtype=np.int64))
    both = np.vstack(out)
    return _dedupe(both[rng.permutation(len(both))], n)


def _mirror_options(p):
    """Every mirror constant ``S`` (line ``x = S/2``) for which ``(x, y) -> (S - x, y)``
    is a symmetry of the point set.

    Independent of the generator's bookkeeping: it only looks at the coordinate
    multiset and the half sums ``x + x'`` (``S`` may be odd, the line then sits
    between two integer columns -- which is the far-reflection case).  Returns
    ``[S, ...]`` (may be empty).
    """
    xs = np.unique(p[:, 0])
    out = []
    for s in np.unique(xs[:, None] + xs[None, :]):
        q = np.stack([s - p[:, 0], p[:, 1]], axis=1)
        if sorted(map(tuple, q.tolist())) == sorted(map(tuple, p.tolist())):
            out.append(int(s))
    return out


def _add_centre_point(base):
    """Add one point on a mirror line of ``base`` at a fresh ``y`` (odd-``n`` case)."""
    for S in _mirror_options(base):
        y = int(base[:, 1].max()) + 300
        if S % 2 == 0:                     # integer-column mirror: point on the line
            x = S // 2
            if (x, y) not in set(map(tuple, base.tolist())):
                return np.vstack([base, [[x, y]]])
        else:                              # half-integer mirror: point on the line has
            # fractional x; instead add a mirrored PAIR at the (fresh) top y.
            x = int(np.rint(S / 2.0))
            if x == S - x:
                continue
            if (x, y) not in set(map(tuple, base.tolist())) and \
                    (S - x, y) not in set(map(tuple, base.tolist())):
                return np.vstack([base, [[x, y], [S - x, y]]])   # not used for odd n
    raise AssertionError("base set has no usable mirror line")


# ---------------------------------------------------------------------------
# clustered: remoteness-tilted grid
# ---------------------------------------------------------------------------

def _clustered(n, rng):
    k = (n + 1) // 2
    side = int(np.ceil(np.sqrt(k)))
    sp, off = 700, 2000
    cents = np.array([(off + (i % side) * sp, off + (i // side) * sp) for i in range(k)],
                     dtype=np.int64)
    c0 = cents.mean(axis=0)
    v = cents - c0
    nrm = np.linalg.norm(v, axis=1, keepdims=True)
    v = np.where(nrm > 0, np.rint(v / np.where(nrm > 0, nrm, 1) * 300), 0).astype(np.int64)
    pts = []
    ys = rng.permutation(n) * 41 + rng.integers(0, 7, size=n)
    i = 0
    for c, d, m in zip(cents, v, _composition(n, k)):
        for j in range(m):
            pts.append((int(c[0] + d[0] + rng.integers(-1, 2)), int(ys[i])))
            i += 1
    return _dedupe(np.array(pts, dtype=np.int64), n)


# ---------------------------------------------------------------------------
# generic: uniform
# ---------------------------------------------------------------------------

def _generic(n, rng):
    pts = set()
    while len(pts) < n:
        pts.add((int(rng.integers(0, SCALE)), int(rng.integers(0, SCALE))))
    return np.array(sorted(pts), dtype=np.int64)


# ---------------------------------------------------------------------------
# public
# ---------------------------------------------------------------------------

def points(family, n, seed):
    rng = np.random.default_rng(_seed_of(family, n, seed))
    if family == "symmetric":
        p = _sym(n, rng)
    elif family == "clustered":
        p = _clustered(n, rng)
    elif family == "generic":
        p = _generic(n, rng)
    else:
        raise ValueError(f"unknown family {family!r}")
    p = np.asarray(p, dtype=np.int64)
    assert len(p) == n and len(set(map(tuple, p.tolist()))) == n, "coincident vertices"
    return p[rng.permutation(n)]


def make(family, n, seed):
    p = points(family, n, seed)
    d = np.sqrt(((p[:, None, :] - p[None, :, :]) ** 2).sum(-1))
    D = np.rint(d).astype(np.int64)
    np.fill_diagonal(D, 0)
    return D


def reflection(family, n, seed):
    """The exact reflection permutation of the ``symmetric`` family, or ``None``.

    Returns ``sigma`` with ``D[sigma[v], sigma[w]] == D[v, w]`` for all
    ``v, w`` (asserted).  For even ``n`` it is fixed-point-free, so
    ``T -> sigma(T)`` is a map to *distinct* equal-cost tours.
    """
    if family != "symmetric":
        return None
    p = points(family, n, seed)
    D = make(family, n, seed)
    # recover the mirror centre W from the coordinate multiset alone
    opts = _mirror_options(p)
    if not opts:
        return None
    S = opts[0]
    lut = {tuple(row): i for i, row in enumerate(p.tolist())}
    sig = np.array([lut[(int(S - x), int(y))] for x, y in p.tolist()], dtype=int)
    assert np.array_equal(D[np.ix_(sig, sig)], D), "reflection is not an isometry"
    assert np.array_equal(sig[sig], np.arange(n)), "reflection is not an involution"
    return sig


def has_reflection_direct(family, n, seed):
    """Independent check: compare the distance matrix with the one built from the
    reflected coordinates (does not use :func:`reflection`'s permutation search)."""
    if family != "symmetric":
        return False
    p = points(family, n, seed)
    D = make(family, n, seed)
    for S in _mirror_options(p):
        if sorted(map(tuple, np.stack([S - p[:, 0], p[:, 1]], axis=1).tolist())) != \
                sorted(map(tuple, p.tolist())):
            continue                       # the optional symmetry is absent for this split
        q = np.stack([S - p[:, 0], p[:, 1]], axis=1)
        Dq = np.rint(np.sqrt(((q[:, None, :] - q[None, :, :]) ** 2).sum(-1))).astype(np.int64)
        np.fill_diagonal(Dq, 0)
        lut = {tuple(row): i for i, row in enumerate(p.tolist())}
        order = [lut[tuple(row)] for row in q.tolist()]
        if np.array_equal(D[np.ix_(order, order)], Dq):
            return True
    return False
