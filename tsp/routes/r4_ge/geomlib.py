"""Round-4 GE lab: geometry instruments for candidate-edge feature discovery.

Self-contained (numpy + scipy).  Distances follow TSPLIB/LKH conventions exactly
as in ``tsp/harness.py`` (EUC_2D nint = floor(d+0.5); CEIL_2D; ATT psi).

All geometry used for *features* is computed in the plane of the instance
coordinates (float), while labels (tour edges, path edges, exact optima) use the
integer TSPLIB weights.  That separation is deliberate: the question is whether
plane geometry predicts integer-cost tour structure.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
GE_DATA = Path(__file__).resolve().parent / "data"

_GEO_RRR = 6378.388
_GEO_PI = 3.141592


# ------------------------------------------------------------------ parsing
def parse_tsp(path):
    """Return dict(name, n, xy (n,2) float, dist_type, matrix or None)."""
    path = Path(path)
    meta = {}
    coords = []
    mvals = []
    section = None
    with open(path) as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue
            if section is None:
                if line == "EOF":
                    break
                if line in ("NODE_COORD_SECTION", "DISPLAY_DATA_SECTION",
                            "EDGE_WEIGHT_SECTION", "DEPOT_SECTION", "DEMAND_SECTION",
                            "FIXED_EDGES_SECTION", "TOUR_SECTION", "EDGE_DATA_SECTION"):
                    section = line
                elif ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip().upper()] = v.strip()
            else:
                if line in ("EOF", "DISPLAY_DATA_SECTION", "NODE_COORD_SECTION",
                            "EDGE_WEIGHT_SECTION", "TOUR_SECTION"):
                    if line == "EOF":
                        break
                    section = line
                    continue
                parts = line.split()
                if section in ("NODE_COORD_SECTION", "DISPLAY_DATA_SECTION"):
                    if len(parts) >= 3:
                        coords.append((float(parts[1]), float(parts[2])))
                elif section == "EDGE_WEIGHT_SECTION":
                    mvals.extend(int(float(x)) for x in parts)
    n = int(meta["DIMENSION"])
    dt = meta.get("EDGE_WEIGHT_TYPE", "EUC_2D").strip().upper()
    name = meta.get("NAME", path.stem).strip()
    xy = np.asarray(coords, dtype=np.float64) if coords else None
    mat = None
    if dt == "EXPLICIT":
        fmt = meta.get("EDGE_WEIGHT_FORMAT", "FULL_MATRIX").strip().upper().replace("-", "_")
        mat = _explicit_matrix(mvals, fmt, n)
    return dict(name=name, n=n, xy=xy, dist_type=dt, matrix=mat, meta=meta)


def _explicit_matrix(vals, fmt, n):
    m = np.zeros((n, n), dtype=np.int64)
    if fmt == "FULL_MATRIX":
        a = np.asarray(vals[:n * n], dtype=np.int64).reshape(n, n)
        return np.maximum(a, a.T)
    k = 0
    diag = "DIAG" in fmt
    upper = fmt.startswith("UPPER")
    for i in range(n):
        if upper:
            rng = range(i if diag else i + 1, n)
        else:
            rng = range(0, i + 1 if diag else i)
        for j in rng:
            m[i, j] = m[j, i] = vals[k]
            k += 1
    return m


def _geo_rad(c):
    deg = np.trunc(c)
    return _GEO_PI * (deg + 5.0 * (c - deg) / 3.0) / 180.0


def dist_matrix(inst):
    """Full integer TSPLIB distance matrix (n x n int64), faithful to LKH/harness."""
    if inst["matrix"] is not None:
        return inst["matrix"]
    xy = inst["xy"]
    n = inst["n"]
    dt = inst["dist_type"]
    if dt == "GEO":
        out = np.zeros((n, n), dtype=np.int64)
        rad = _geo_rad(xy)
        for i in range(n):
            lati, loni = rad[i, 0], rad[i, 1]
            q1 = np.cos(loni - rad[:, 1])
            q2 = np.cos(lati - rad[:, 0])
            q3 = np.cos(lati + rad[:, 0])
            arg = np.clip(0.5 * ((1.0 + q1) * q2 - (1.0 - q1) * q3), -1.0, 1.0)
            out[i] = (_GEO_RRR * np.arccos(arg) + 1.0).astype(np.int64)
        return out
    d = np.hypot(xy[:, None, 0] - xy[None, :, 0], xy[:, None, 1] - xy[None, :, 1])
    if dt == "EUC_2D":
        return np.floor(d + 0.5).astype(np.int64)
    if dt == "CEIL_2D":
        return np.ceil(d).astype(np.int64)
    if dt == "ATT":
        r = np.sqrt(d * d / 10.0)
        t = np.floor(r + 0.5)
        return (t + (t < r)).astype(np.int64)
    raise ValueError(dt)


def tour_length(inst, tour):
    """Integer TSPLIB length of a 0-based tour (list or array)."""
    if inst["matrix"] is not None:
        t = np.asarray(tour)
        return int(inst["matrix"][t, np.roll(t, -1)].sum())
    xy = inst["xy"]
    t = np.asarray(tour)
    pts = xy[t]
    nxt = np.roll(pts, -1, axis=0)
    d = np.hypot(pts[:, 0] - nxt[:, 0], pts[:, 1] - nxt[:, 1])
    dt = inst["dist_type"]
    if dt == "EUC_2D":
        return int(np.floor(d + 0.5).sum())
    if dt == "CEIL_2D":
        return int(np.ceil(d).sum())
    if dt == "ATT":
        r = np.sqrt(d * d / 10.0)
        tt = np.floor(r + 0.5)
        return int((tt + (tt < r)).sum())
    raise ValueError(dt)


def read_tour(path, n=None):
    """Read a TSPLIB .tour file (1-based ids) -> 0-based numpy array."""
    vals = []
    sec = False
    with open(path) as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            if s.upper().startswith("TOUR_SECTION"):
                sec = True
                continue
            if not sec:
                continue
            if s in ("-1", "EOF"):
                break
            vals.extend(int(x) - 1 for x in s.split() if x not in ("-1", "EOF"))
    a = np.asarray(vals, dtype=np.int64)
    if n is not None and len(a) != n:
        raise ValueError(f"{path}: {len(a)} nodes != {n}")
    return a


def canon_tour(tour):
    """Canonical undirected representation of a cycle (for equality tests)."""
    t = list(int(x) for x in tour)
    n = len(t)
    i0 = t.index(min(t))
    fwd = t[i0:] + t[:i0]
    rev = [fwd[0]] + fwd[1:][::-1]
    return tuple(fwd) if fwd <= rev else tuple(rev)


def tour_edges(tour):
    t = np.asarray(tour)
    a = t
    b = np.roll(t, -1)
    return np.sort(np.stack([a, b], axis=1), axis=1)


# ----------------------------------------------------------------- graphs
def knn(xy, k):
    """k nearest neighbours by exact float distance (self excluded).

    Returns idx (n,k) int64 global ids, d2 (n,k) squared distances, sorted
    ascending.  Processed one point at a time (*not* chunked): a chunked version
    showed a column-offset corruption on a clustered instance in this sandbox
    (see REPORT.md, instrument hazard 2), so correctness beats speed here.

    NOTE: numpy 2.5.5 in this sandbox rejects fancy-index values >= len(1-D
    array) (hazard 1); every fancy-index store below uses row-shaped sources.
    """
    n = len(xy)
    k = min(k, n - 1)
    idx = np.zeros((n, k), dtype=np.int64)
    d2s = np.zeros((n, k), dtype=np.float64)
    for i in range(n):
        d2 = ((xy - xy[i]) ** 2).sum(1)
        d2[i] = np.inf
        part = np.argpartition(d2, k - 1)[:k]
        order = np.argsort(d2[part], kind="stable")
        part = part[order]
        idx[i] = part
        d2s[i] = d2[part]
    return idx, d2s


def delaunay_edges(xy):
    """Delaunay edges (u,v) u<v of scipy's triangulation (labels are position indices)."""
    from scipy.spatial import Delaunay, QhullError
    try:
        tri = Delaunay(xy)
    except QhullError:
        tri = Delaunay(xy, qhull_options="Qbb Qc Qz QJ")
    simp = tri.simplices
    e = np.vstack([simp[:, [0, 1]], simp[:, [1, 2]], simp[:, [2, 0]]])
    e = np.sort(e, axis=1)
    e = np.unique(e, axis=0)
    return e


def anti_alpha_matrix(xy, esub, alpha=1.0, chunk=512):
    """For edges esub (m,2) of subset esub: LKH alpha-value relative to the FULL set,
    but only over witness points in subset esub (internal-node dominance:
    external points are either far by convex-hull reasoning or near with larger alpha)."""
    n = len(xy)
    a = esub[:, 0]
    b = esub[:, 1]
    m = len(a)
    d_ab = np.hypot(xy[a, 0] - xy[b, 0], xy[a, 1] - xy[b, 1])
    best = np.full(m, np.inf)
    ids_sub = np.arange(n)
    for s in range(0, m, chunk):
        e = min(m, s + chunk)
        ai = a[s:e, None]
        bi = b[s:e, None]
        dx, dy = xy[ai, 0] - xy[bi, 0], xy[ai, 1] - xy[bi, 1]
        l2 = dx * dx + dy * dy
        wx = xy[None, :, 0] - xy[ai, 0]
        wy = xy[None, :, 1] - xy[ai, 1]
        t = (wx * dx + wy * dy) / np.where(l2 > 0, l2, 1.0)
        px = wx - t * dx
        py = wy - t * dy
        h = np.sqrt(px * px + py * py)
        d1 = np.hypot(wx, wy)
        d2 = np.hypot(xy[None, :, 0] - xy[bi, 0], xy[None, :, 1] - xy[bi, 1])
        dmax = np.maximum(d1, d2)
        # candidate-condition (LKH GenerateCandidates): h*t < alpha*d_ab
        cond = (h * t) < (alpha * d_ab[s:e, None]) * (1.0 + 1e-12)
        # exclude endpoints
        rows = np.arange(e - s)[:, None]
        cond[rows, ai] = False
        cond[rows, bi] = False
        r = np.where(cond, dmax, np.inf)
        bl = r.min(axis=1)
        best[s:e] = bl
    # symmetric max (LKH: alpha of (i,j) is max of the two node beta values)
    return best


def alpha_pairs(xy, pairs, chunk=256):
    """Symmetric LKH alpha for each undirected pair in `pairs` (pairwise, O(m n))."""
    n = len(xy)
    a = pairs[:, 0]
    b = pairs[:, 1]
    m = len(a)
    d_ab = np.hypot(xy[a, 0] - xy[b, 0], xy[a, 1] - xy[b, 1])
    beta_ab = np.full(m, np.inf)
    beta_ba = np.full(m, np.inf)
    for s in range(0, m, chunk):
        e = min(m, s + chunk)
        ai = a[s:e, None]
        bi = b[s:e, None]
        dx, dy = xy[ai, 0] - xy[bi, 0], xy[ai, 1] - xy[bi, 1]
        l2 = dx * dx + dy * dy
        wx = xy[None, :, 0] - xy[ai, 0]
        wy = xy[None, :, 1] - xy[ai, 1]
        t = (wx * dx + wy * dy) / np.where(l2 > 0, l2, 1.0)
        px = wx - t * dx
        py = wy - t * dy
        h = np.sqrt(px * px + py * py)
        d1 = np.hypot(wx, wy)
        d2 = np.hypot(xy[None, :, 0] - xy[bi, 0], xy[None, :, 1] - xy[bi, 1])
        rows = np.arange(e - s)[:, None]
        inf = np.inf
        # beta_ab: witnesses x with h*t <= d_ab (alpha>=1 candidates are the relevant ones)
        cond = (h * t) <= d_ab[s:e, None] * 1.000001
        cond[rows, ai] = False
        cond[rows, bi] = False
        r = np.where(cond, d1, inf).min(axis=1)
        r2 = np.where(cond, d2, inf).min(axis=1)
        beta_ab[s:e] = r
        beta_ba[s:e] = r2
    al = np.maximum(beta_ab, beta_ba) / np.where(d_ab > 0, d_ab, 1.0)
    return al


# ------------------------------------------------------------ exact optima
def held_karp(dmat):
    """Exact TSP optimum (integer weights) by Held-Karp DP, returning cost and ONE optimal tour.

    O(2^(n-1) * n^2).  Tested against brute-force enumeration by selftest.py.
    """
    n = len(dmat)
    if n <= 3:
        return int(dmat[0, 1] + dmat[1, 2] + dmat[2, 0]), list(range(n))
    m = n - 1
    D = dmat.astype(np.int64)
    sub = D[1:, 1:]
    N = 1 << m
    INF = np.int64(1 << 62)
    dp = np.full((N, m), INF, dtype=np.int64)
    par = np.full((N, m), -1, dtype=np.int8)
    for j in range(m):
        dp[1 << j, j] = D[0, j + 1]
    pop = np.zeros(N, dtype=np.int8)
    for S in range(1, N):
        pop[S] = pop[S >> 1] + (S & 1)
    order = np.argsort(pop, kind="stable")
    for S in order:
        S = int(S)
        row = dp[S]
        act = row < INF
        if not act.any():
            continue
        jl = np.nonzero(act)[0]
        free = np.nonzero(~((S >> np.arange(m)) & 1))[0]
        if len(free) == 0:
            continue
        vals = row[jl][:, None] + sub[np.ix_(jl, free)]
        bj = np.argmin(vals, axis=0)
        bv = vals[bj, np.arange(len(free))]
        for kk, k in enumerate(free):
            T = S | (1 << int(k))
            if bv[kk] < dp[T, k]:
                dp[T, k] = bv[kk]
                par[T, k] = jl[bj[kk]]
    full = N - 1
    last = dp[full] + D[1:, 0]
    j = int(np.argmin(last))
    cost = int(last[j])
    path = []
    S = full
    while True:
        path.append(j + 1)
        pj = int(par[S, j])
        S ^= (1 << j)
        if S == 0:
            break
        j = pj
    return cost, [0] + path[::-1]


def brute_force(dmat, n_max=9):
    """Exhaustive optimum over all (n-1)!/2 cycles: ground truth for tiny n."""
    import itertools
    n = len(dmat)
    best = None
    bestt = None
    for perm in itertools.permutations(range(1, n)):
        if perm[0] > perm[-1] and n > 3:
            continue
        c = dmat[0, perm[0]] + sum(dmat[perm[i], perm[i + 1]] for i in range(n - 2)) + dmat[perm[-1], 0]
        if best is None or c < best:
            best = c
            bestt = [0] + list(perm)
    return int(best), bestt
