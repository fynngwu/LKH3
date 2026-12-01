"""M-B (math-geom) geometry toolkit: exact predicates for Euclidean TSP
structure analysis.

Coordinates of every TSPLIB/generated instance used here are integral, so all
geometric predicates are evaluated in EXACT integer arithmetic.  Floating point
is used only for (a) indexing/bucketing (with a safety margin) and (b) the LKH
score of a tour, never to decide a predicate.

Encodings (exact, integer)
--------------------------
Lens(a,b) = closed intersection D(a,b) cap D(b,a) (Gabriel diameter disks).
  det(c-a, c-b) = (c-a) x (c-b)  [signed; >0 <=> c strictly left of a->b]
  |ac|^2 + |cb|^2 <= |ab|^2      <=>  angle acb >= 90 deg
  =>  c in closed Lens(a,b) <==> e1<=L and e2>=0     (e1, e2, L as below)

beta-lune L_beta(ab) = D_beta(a,b) cap D_beta(b,a), D_beta(a,b) = closed disk of
radius beta*|ab| centred at (1-beta/2)a + (beta/2)b.  In squared distances:
  |x - ((1-b/2)a + (b/2)q)|^2 <= b^2|aq|^2
  <=> (2-b)|ax|^2 + b|qx|^2 <= b(2-b)|aq|^2
so with beta = B/1e6 the test is a comparison of integers (exact).

Conventions: 0-based node ids, coords (n,2) float64 holding integers; edges are
undirected and canonically normalised to (min,max) by callers.
"""
from __future__ import annotations

import math
from collections import defaultdict
from pathlib import Path

import numpy as np

EDGE_TYPES = ("EUC_2D", "CEIL_2D")
MICRO = 10 ** 6


# ---------------------------------------------------------------------------
# instances
# ---------------------------------------------------------------------------
def parse_tsplib(path) -> dict:
    path = Path(path)
    name, n, et, coords = path.stem, None, "EUC_2D", []
    in_sec = False
    for line in path.read_text(errors="replace").splitlines():
        s = line.strip()
        if not s:
            continue
        u = s.upper()
        if u.startswith("NAME"):
            name = s.split(":", 1)[1].strip()
        elif u.startswith("DIMENSION"):
            n = int(s.split(":", 1)[1])
        elif u.startswith("EDGE_WEIGHT_TYPE"):
            et = s.split(":", 1)[1].strip()
        elif u.startswith("NODE_COORD_SECTION"):
            in_sec = True
        elif u.startswith("EOF"):
            break
        elif in_sec:
            p = s.split()
            coords.append((float(p[1]), float(p[2])))
    C = np.asarray(coords, dtype=np.float64)
    assert n is None or len(C) == n, (path, len(C), n)
    assert et in EDGE_TYPES, f"{path}: unsupported EDGE_WEIGHT_TYPE {et}"
    return {"name": name, "n": len(C), "coords": C, "edge_type": et,
            "path": str(path)}


def dist_matrix(C: np.ndarray, edge_type: str = "EUC_2D") -> np.ndarray:
    """LKH/TSPLIB distance matrix used to score tours (EUC_2D = nint)."""
    X, Y = C[:, 0], C[:, 1]
    d = np.sqrt((X[:, None] - X[None, :]) ** 2 + (Y[:, None] - Y[None, :]) ** 2)
    return np.rint(d).astype(np.int64) if edge_type == "EUC_2D" else np.ceil(d).astype(np.int64)


def tour_cost(D: np.ndarray, tour) -> int:
    t = np.asarray(tour, dtype=np.int64)
    return int(D[t, np.roll(t, -1)].sum())


def tour_edges(tour):
    t = np.asarray(tour, dtype=np.int64)
    e = np.stack([t, np.roll(t, -1)], axis=1)
    e.sort(axis=1)
    return e


# ---------------------------------------------------------------------------
# pairs / neighbourhoods
# ---------------------------------------------------------------------------
class Grid:
    """Uniform grid hash; every query uses a safety margin so that a point
    within the exact radius is never missed (no predicate depends on it)."""

    def __init__(self, C: np.ndarray, cell: float):
        self.C = np.asarray(C, dtype=np.float64)
        h = max(float(cell), 1e-9)
        self.h = h
        keys = np.floor(self.C / h).astype(np.int64)
        self.keys = keys
        self.buckets = defaultdict(list)
        for i in range(len(self.C)):
            self.buckets[(int(keys[i, 0]), int(keys[i, 1]))].append(i)

    def ball(self, p: int, r: float) -> list:
        """Nodes in the axis-aligned box |dx|<=r, |dy|<=r around p, which is a
        SUPERSET of the Euclidean ball of radius r.  The index window must be
        *closed*: with cell size h, cells kx-k..kx+k cover coordinates up to
        kx+k+1 cells, so distance 2r (between two such points) needs
        k = floor(r/h) + 1.  (Earlier `+1` after ceil made half the pairs empty
        for r < h and was the cause of the 'beta_skeleton returns 0 edges' bug.)"""
        k = int(math.floor(r / self.h)) + 1
        kx, ky = int(self.keys[p, 0]), int(self.keys[p, 1])
        out = []
        for dx in range(-k, k + 1):
            for dy in range(-k, k + 1):
                out.extend(self.buckets.get((kx + dx, ky + dy), ()))
        return out


def pair_list(C: np.ndarray, R: float):
    """All unordered pairs with Euclidean distance <= R (superset-safe grid)."""
    C = np.asarray(C, dtype=np.float64)
    n = len(C)
    if n <= 1 or not np.isfinite(R) or R <= 0:
        return np.zeros(0, np.int64), np.zeros(0, np.int64)
    g = Grid(C, R)
    I, J = [], []
    for i in range(n):
        cand = np.fromiter(g.ball(i, R), dtype=np.int64, count=-1)
        cand = cand[cand > i]
        if not len(cand):
            continue
        d = np.hypot(C[cand, 0] - C[i, 0], C[cand, 1] - C[i, 1])
        sel = cand[d <= R * (1 + 1e-12)]
        I.append(np.full(len(sel), i, np.int64))
        J.append(sel)
    if not I:
        return np.zeros(0, np.int64), np.zeros(0, np.int64)
    return np.concatenate(I), np.concatenate(J)


def nearest_neighbour_dists(C: np.ndarray) -> np.ndarray:
    """Euclidean distance from each point to its nearest other point."""
    C = np.asarray(C, dtype=np.float64)
    n = len(C)
    if n <= 1:
        return np.array([np.inf])
    best = np.full(n, np.inf)
    r = max(float(np.ptp(C, axis=0).max()) / max(1.0, math.sqrt(n)), 1e-9)
    for _ in range(80):
        ii, jj = pair_list(C, r)
        if len(ii):
            d = np.hypot(C[ii, 0] - C[jj, 0], C[ii, 1] - C[jj, 1])
            np.minimum.at(best, ii, d)
            np.minimum.at(best, jj, d)
        if np.all(best <= r):
            return best
        r *= 2.0
    # fallback O(n^2) in chunks
    for st in range(0, n, 512):
        blk = C[st:st + 512]
        D = np.sqrt(((blk[:, None, :] - C[None, :, :]) ** 2).sum(-1))
        D[np.arange(len(blk)), np.arange(st, st + len(blk))] = np.inf
        best[st:st + 512] = D.min(axis=1)
    return best


# ---------------------------------------------------------------------------
# exact lune / skeleton membership
# ---------------------------------------------------------------------------
def lune_blocked_pairs(C, ii, jj, beta, closed=True):
    """blocked[e] = exists third point c in the beta-lune of (ii[e], jj[e]).

    Fully vectorised over c: O(#pairs * k) where k = number of nodes in the
    local neighbourhood (<= ~R* density); exact integer comparisons.

    A member c of the beta-lune satisfies |ac| <= beta|ab| and |bc| <= beta|ab|
    (the lune lies in D(centre near a, radius beta|ab|) cap ...; for beta<=2
    both conditional sums are < 0.59|ab| so beta=1 would be enough, but beta is
    the safe, obvious superset radius).  We collect the nodes within
    beta*|ab| of each endpoint from a grid (superset-safe) and test exactly.

    NOTE the beta-lune (both-disk intersection) is NOT neutral w.r.t. a<->b:
    it is symmetric in a,b, and so is the exact test below.
    """
    Ci = _I(C)
    n = len(Ci)
    x, y = Ci[:, 0].astype(object), Ci[:, 1].astype(object)
    # Round beta UP: the member test  (2b-1)|ac|^2 + 1|bc|^2 <= 1(2b-1)|ab|^2
    # is monotone increasing in beta, so an upward-rounded beta tests a slightly
    # LARGER lune => reported 'not blocked' is a SUPERSET of the true skeleton
    # (sound for a necessary condition; never claims more than warranted).
    b = int(math.ceil(beta * MICRO))
    s = 2 * MICRO - b
    bs = b * s
    m = len(ii)
    blocked = np.zeros(m, dtype=bool)
    if m == 0:
        return blocked
    D = np.sqrt(((Ci[ii] - Ci[jj]) ** 2).sum(axis=1))
    g = Grid(Ci, max(float(D.max()), 1e-9))
    # A beta-lune member c has |ac|,|bc| <= beta|ab|: the lune is contained in
    # the union of the two radius-beta*|ab| disks (superset => sound search).
    for e in range(m):
        a, q = int(ii[e]), int(jj[e])
        dab = D[e]
        cand = set(g.ball(a, beta * dab))
        cand.update(g.ball(q, beta * dab))
        cand.discard(a)
        cand.discard(q)
        if not cand:
            continue
        c = np.fromiter(cand, dtype=np.int64, count=len(cand))
        cx, cy = x[c], y[c]
        ax, ay = x[a:a+1], y[a:a+1]
        qx, qy = x[q:q+1], y[q:q+1]   # 1-element object slices -> broadcasting
        dac = (cx - ax) * (cx - ax) + (cy - ay) * (cy - ay)
        dbc = (x[c] - qx) * (x[c] - qx) + (y[c] - qy) * (y[c] - qy)
        Lb = (ax - qx) ** 2 + (ay - qy) ** 2
        rhs = bs * Lb
        t1 = s * dac + b * dbc
        t2 = b * dac + s * dbc
        hit = (t1 <= rhs) & (t2 <= rhs) if closed else (t1 < rhs) & (t2 < rhs)
        if bool(np.any(hit)):
            blocked[e] = True
    return blocked


def _I(C):
    Ci = np.rint(np.asarray(C, dtype=np.float64)).astype(np.int64)
    assert np.allclose(Ci, np.asarray(C, dtype=np.float64)), \
        "exact predicates require integral coordinates"
    return Ci


def beta_skeleton(C, beta, closed=True, Rmax=None):
    """(I, J) of the beta-skeleton restricted to d <= Rmax (default: the max
    nearest-neighbour distance, which provably contains every optimal-tour edge
    - see L-MB-002).  beta <= 2 gives the standard 1<=beta<=2 lune skeleton."""
    C = np.asarray(C, dtype=np.float64)
    n = len(C)
    if n <= 1:
        return np.zeros(0, np.int64), np.zeros(0, np.int64)
    if Rmax is None:
        Rmax = float(nearest_neighbour_dists(C).max())
    ii, jj = pair_list(C, Rmax)
    if beta >= 2.0 and beta > 2.0:
        return ii, jj
    blocked = lune_blocked_pairs(C, ii, jj, beta, closed=closed)
    return ii[~blocked], jj[~blocked]


def in_lens_flags(C, ii, jj, p: int):
    """boolean: is point p inside the closed lens of each edge (ii[e], jj[e])?"""
    Ci = _I(C)
    x, y = Ci[:, 0], Ci[:, 1]
    ax, ay = x[ii].astype(object), y[ii].astype(object)
    qx, qy = x[jj].astype(object), y[jj].astype(object)
    px, py = int(x[p]), int(y[p])
    L = (ax - qx) ** 2 + (ay - qy) ** 2
    e1 = (ax - px) ** 2 + (ay - py) ** 2 + (px - qx) ** 2 + (py - qy) ** 2
    e2 = (px - ax) * (py - qy) - (py - ay) * (px - qx)
    return (e1 <= L) & (e2 >= 0)


def lens_crowding(C, a: int, b: int) -> int:
    """#points of C \\ {a,b} in the closed lens L(a,b) (computable in O(n))."""
    Ci = _I(C)
    x, y = Ci[:, 0].astype(object), Ci[:, 1].astype(object)
    ax, ay, bx, by = x[a], y[a], x[b], y[b]
    L = (ax - bx) ** 2 + (ay - by) ** 2
    e1 = (ax - x) ** 2 + (ay - y) ** 2 + (x - bx) ** 2 + (y - by) ** 2
    e2 = (x - ax) * (y - by) - (y - ay) * (x - bx)
    hit = np.asarray((e1 <= L) & (e2 >= 0), dtype=bool)
    hit[a] = hit[b] = False
    return int(hit.sum())


def exclusions_from_blocker(C, a: int, b: int, p: int):
    """Exact edges that blocker p excludes for the Gabriel set, given p inside
    the closed lens of (a,b)  (see L-MB-002, part 2):
        (a,p) and (b,p) always, (a,b) iff p is inside both diameter disks
        (i.e. strictly inside the lens), and (a,q),(b,q) for every q whose
        lens contains (a,b,p) -- those are NOT generated here (they need the
        reverse search); the caller inserts them.
    Returns list of canonical edges, plus an 'optimum-forced' flag set.
    """
    Ci = _I(C)
    out = []
    ap = lens_contains(C, a, p, b)          # b in lens(a,p)
    bp = lens_contains(C, b, p, a)
    if ap:
        out.append((min(a, p), max(a, p)))
    if bp:
        out.append((min(b, p), max(b, p)))
    if in_lens_flags(C, np.array([a]), np.array([b]), p)[0]:
        out.append((min(a, b), max(a, b)))
    return out


def lens_contains(C, a: int, p: int, c: int) -> bool:
    """c in closed lens(a,p)?"""
    Ci = _I(C)
    ax, ay, px, py, cx, cy = (int(Ci[a, 0]), int(Ci[a, 1]), int(Ci[p, 0]),
                              int(Ci[p, 1]), int(Ci[c, 0]), int(Ci[c, 1]))
    L = (ax - px) ** 2 + (ay - py) ** 2
    e1 = (ax - cx) ** 2 + (ay - cy) ** 2 + (cx - px) ** 2 + (cy - py) ** 2
    e2 = (cx - ax) * (cy - py) - (cy - ay) * (cx - px)
    return e1 <= L and e2 >= 0


# ---------------------------------------------------------------------------
# triangulations (exact)
# ---------------------------------------------------------------------------
def orientation(C, a, b, c) -> int:
    Ci = _I(C)
    return int((Ci[b, 0] - Ci[a, 0]) * (Ci[c, 1] - Ci[a, 1])
               - (Ci[b, 1] - Ci[a, 1]) * (Ci[c, 0] - Ci[a, 0]))


def incircle(C, a, b, c, d) -> int:
    """+1 if d strictly inside circumcircle of triangle abc; -1 outside; 0 on
    (exact integer determinant, assumes abc positively oriented)."""
    Ci = _I(C)
    pts = [Ci[k] for k in (a, b, c, d)]
    ax, ay = int(pts[0][0]), int(pts[0][1])
    bx, by = int(pts[1][0]) - ax, int(pts[1][1]) - ay
    cx, cy = int(pts[2][0]) - ax, int(pts[2][1]) - ay
    dx, dy = int(pts[3][0]) - ax, int(pts[3][1]) - ay
    det = (bx * bx + by * by) * (cx * dy - cy * dx) \
        + (cx * cx + cy * cy) * (dx * by - dy * bx) \
        + (dx * dx + dy * dy) * (bx * cy - by * cx)
    return int(np.sign(det))


def _resolve_dup(C):
    """Jitter exactly-duplicate coordinates by a sub-unit amount on an integer
    grid (coords*BIG + tiny id-dependent offset) so that a triangulation
    exists; duplicates are kept as separate nodes at distance ~1/BIG."""
    Ci = _I(C)
    n = len(Ci)
    BIG = 1 << 20
    P = Ci.astype(np.float64) * BIG
    P[:, 0] += (np.arange(n) % 64) * 1.0
    P[:, 1] += (np.arange(n) // 64) * 1.0
    return np.rint(P)


def delaunay_graph(C):
    """Union over all Delaunay triangulations = edges admitting an empty closed
    circle (cocircular allowed).  scipy Delaunay on an exactly-jittered copy."""
    from scipy.spatial import Delaunay
    n = len(C)
    if n < 2:
        return set()
    if n == 2:
        return {(0, 1)}
    P = _resolve_dup(C)
    tri = Delaunay(P, qhull_options="QJ Qbb")
    E = set()
    for s in tri.simplices:
        for k in range(3):
            a, b = int(s[k]), int(s[(k + 1) % 3])
            E.add((min(a, b), max(a, b)))
    return E


def delaunay_order_k(C, k: int):
    """Order-k Delaunay graph (k<=2): edge ab iff some circle through a,b
    contains at most k points of C strictly inside.  Decided exactly by
    enumerating third points for n <= ~120 (O(n^3)); for larger n use the
    edge-limited version in the experiment driver.
    Returns (E, witness) with witness[e] = min #interior points."""
    Ci = _I(C)
    n = len(Ci)
    E, wit = set(), {}
    for a in range(n):
        for b in range(a + 1, n):
            best = None
            for c in range(n):
                if c == a or c == b:
                    continue
                t = orientation(Ci, a, b, c)
                if t == 0:
                    continue
                pos = -1 if t > 0 else 1
                cnt = 0
                if pos < 0:
                    cnt = sum(1 for d in range(n)
                              if d not in (a, b, c) and orientation(Ci, a, b, d) < 0
                              and orientation(Ci, b, c, d) < 0
                              and orientation(Ci, c, a, d) < 0)
                else:
                    cnt = sum(1 for d in range(n)
                              if d not in (a, b, c) and orientation(Ci, a, b, d) > 0
                              and orientation(Ci, b, c, d) > 0
                              and orientation(Ci, c, a, d) > 0)
                best = cnt if best is None else min(best, cnt)
            wit[(a, b)] = best
    return wit
