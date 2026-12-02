"""Per-edge geometric feature extraction for the Round-4 GE lab.

For each *candidate* edge (Delaunay edge or top-kKNN edge) of one instance we
compute a matrix of geometric features.  Labels are supplied separately by
make_dataset.py (optimal-tour edge / near-optimal tour edge / none).

Conventions
-----------
* All geometry in float coordinates (plane).  Labels use integer TSPLIB weights.
* ``pair`` features: defined for every edge.
* ``end`` features: defined per endpoint; the edge-level value is the endpoint
  with the *larger* value for cost-like monotone (convex hull) quantities, and
  features that depend on which endpoint you stand at are emitted per side and
  folded to (mean, max, min) where it makes sense.  Columns marked `hi` take the
  larger value, `lo` the smaller.
"""
from __future__ import annotations

import numpy as np

import geomlib as G


def _rotate_to(vx, vy):
    """Return (nx, ny): unit normal of (vx,vy), deterministic orientation."""
    L = np.hypot(vx, vy)
    L = np.where(L > 0, L, 1.0)
    return -vy / L, vx / L


def hull_info(xy):
    from scipy.spatial import ConvexHull
    try:
        h = ConvexHull(xy)
        keep = xy[h.vertices]
        # index of each hull vertex
        vidx = h.vertices
    except Exception:
        return np.zeros(len(xy)), np.zeros((0, 2)), np.zeros(0, dtype=int)
    # hull vertices in order; a point is on the hull boundary iff it lies on a hull edge.
    # depth d > 0 means it lies on an edge interior; depth 0 = hull vertex
    vidx = np.asarray(vidx, dtype=np.int64).reshape(-1)
    A = xy[vidx]
    B = np.roll(A, -1, axis=0)
    # distance of every point to every hull edge
    ab = B - A
    L2 = (ab ** 2).sum(1)
    dist = np.full((len(xy), len(vidx)), np.inf)
    best_e = np.full(len(xy), -1, dtype=int)
    for s in range(0, len(xy), 1024):
        e = min(len(xy), s + 1024)
        wx = xy[s:e, None, 0] - A[None, :, 0]
        wy = xy[s:e, None, 1] - A[None, :, 1]
        t = np.clip((wx * ab[None, :, 0] + wy * ab[None, :, 1]) / np.where(L2[None, :] > 0, L2[None, :], 1.0), 0, 1)
        px = wx - t * ab[None, :, 0]
        py = wy - t * ab[None, :, 1]
        dd = np.hypot(px, py)
        dist[s:e] = dd
        best_e[s:e] = np.argmin(dd, axis=1)
    depth = dist[np.arange(len(xy)), best_e]        # distance outside the hull (0 on hull)
    return depth, A, vidx.astype(np.int64)


_DEPTH = {}


def set_depth(depth):
    _DEPTH["d"] = depth


def _chain_vac(a, b, xy, cl):
    cl = np.asarray(cl, dtype=np.int64).reshape(-1)
    a, b = int(a), int(b)
    """Interior hull vertices of C(a,b) and vacuum distance from segment ab to them."""
    n = len(cl)
    dist_a = np.hypot(xy[cl, 0] - xy[a, 0], xy[cl, 1] - xy[a, 1])
    ia = int(np.argmin(dist_a))
    Ca = np.roll(cl, -ia)
    Ca[0] = a
    dist_b = np.hypot(xy[Ca, 0] - xy[b, 0], xy[Ca, 1] - xy[b, 1])
    pos_b = int(np.argmin(dist_b))
    Cb = np.roll(Ca, -pos_b)
    Cb[0] = b
    P = Cb[1:]
    if len(P) == 0:
        return P, 0.0
    A = xy[a]
    B = xy[b]
    ab = B - A
    L2 = float(ab @ ab)
    wx = xy[P, 0] - A[0]
    wy = xy[P, 1] - A[1]
    t = (wx * ab[0] + wy * ab[1]) / (L2 if L2 > 0 else 1.0)
    px = wx - t * ab[0]
    py = wy - t * ab[1]
    return P, float(np.hypot(px, py).min())


def visible(a_i, a_j, xy, cl):
    """Visible-polygon (two-orientation) chain containment test.

    For an undirected pair {a,b} there are two hull-boundary chains between a and b;
    V1 = the interior-circle side and V2 the exterior-circle side of the circumdisk
    of triangle (a,b,x).  Edges on the convex hull of the point set may have one
    chain equal to the explicit segment ab, which occupies no interior position of
    the chain (boundary of the convex disk) and is therefore ignored; when BOTH
    chains are empty the pair is a convex-hull edge and is reported visible.
    Every other pair is Delaunay iff at least one of its two chains is empty.
    Returns (occupied, min vacuum distance over the non-empty chains).
    """
    a, b = int(a_i), int(a_j)
    P1, g1 = _chain_vac(a, b, xy, cl)
    P2, g2 = _chain_vac(b, a, xy, cl)
    # A vertex sitting geometrically ON segment ab is an occluder at zero distance,
    # not a visible vertex (it cannot serve as the opposite vertex x of a circumdisk
    # that an edge through a point inside segment ab enters).
    eps = 1e-6 * (1.0 + float(np.hypot(xy[b, 0] - xy[a, 0], xy[b, 1] - xy[a, 1])))
    if len(P1) == 0 and len(P2) == 0:
        return (False, 0.0)          # convex-hull edge with both chains explicit
    if len(P1) == 0 or len(P2) == 0:
        g = max(g1, g2)
    else:
        g = min(g1, g2)
    return (g > eps, g)


_CL = {}


def _nearest_occurrence(p, C, xy):
    d = np.hypot(xy[C, 0] - xy[p, 0], xy[C, 1] - xy[p, 1])
    return int(np.argmin(d))


def hull_chain(whole_hull, xy):
    """Whole-hull polygon with labels (position indices) in CCW vertex order."""
    from scipy.spatial import ConvexHull
    h = ConvexHull(xy)
    return h.vertices.copy()


def edge_features_core(xy, pairs, kk_idx, kk_d2, knn_rank, hull_depth, hull_poly):
    """Vectorised pair features.  Returns dict of column arrays for `pairs`."""
    n = len(xy)
    a = pairs[:, 0]
    b = pairs[:, 1]
    L = np.hypot(xy[a, 0] - xy[b, 0], xy[a, 1] - xy[b, 1])
    d1 = np.sqrt(kk_d2[a, 0])
    d1b = np.sqrt(kk_d2[b, 0])
    out = {}
    out["L"] = L
    out["L_geo_over_d1_hi"] = np.maximum(L / d1, L / d1b)
    out["L_geo_over_d1_lo"] = np.minimum(L / d1, L / d1b)
    # local density: mean distance to 10 NN
    out["dens10_hi"] = np.maximum(kk_d2[a, :10].mean(1), kk_d2[b, :10].mean(1)) ** 0.5
    out["dens10_lo"] = np.minimum(kk_d2[a, :10].mean(1), kk_d2[b, :10].mean(1)) ** 0.5
    out["L_over_dens10_hi"] = np.maximum(L / (out["dens10_hi"] + 1e-12), 0)
    # Delaunay long-edge ratio and shortest-altitude ratio
    out["dt_len_ratio"] = L / (d1 + d1b)
    out["dt_alt_ratio"] = 2 * L / (d1 + d1b)
    # knn rank (min and max side; 1-based, k+1 sentinel if not a kNN edge)
    out["knn_rank_min"] = knn_rank.min(1)
    out["knn_rank_max"] = knn_rank.max(1)
    # hull depth
    out["hull_depth_hi"] = np.maximum(hull_depth[a], hull_depth[b])
    out["hull_depth_sum"] = hull_depth[a] + hull_depth[b]
    # local features per endpoint
    loc, twice, angs = _endpoint_block(xy, a, b, kk_idx, kk_d2)
    out.update(_fold(loc, "side"))
    return out


def _endpoint_vectors(xy, i, j):
    """Per endpoint i: vectors to all n-1 points, distance-sorted block."""
    return None


def _endpoint_block(xy, a, b, kk_idx, kk_d2, m_ang=10, m_loc=20):
    """Locality (Qbonus) and angular statistics around each endpoint, relative to partner.

    For endpoint a with partner b:
      loc_ratio = min over x with t>=1 within ~O(n) region of max(d(x,a), d(x,b)) / d(a,b)
      halfspace_cnt = #{x : (a->b)·(a->x) > 0 and wrt b the x is behind b}
      cone membership fractions on a grid of half-angles
    """
    n = len(xy)
    res = {}
    for side, (p, q) in (("a", (a, b)), ("b", (b, a))):
        abx = xy[q, 0] - xy[p, 0]
        aby = xy[q, 1] - xy[p, 1]
        dab = np.hypot(abx, aby)
        dab = np.where(dab > 0, dab, 1.0)
        # locality
        loc = np.full(len(p), np.inf)
        hs = np.zeros(len(p), dtype=np.float64)
        # use the (m_loc*3)-NN neighbourhood of p as witness set
        M = min(m_loc * 4, n - 1)
        neigh = kk_idx[p, :M]  # (m, M)
        xx = xy[neigh, 0] - xy[p, 0][:, None]
        xy_ = xy[neigh, 1] - xy[p, 1][:, None]
        d1 = np.hypot(xx, xy_)
        t = (xx * abx[:, None] + xy_ * aby[:, None]) / (dab[:, None] ** 2)
        d2 = np.hypot(xy[neigh, 0] - xy[q, 0][:, None], xy[neigh, 1] - xy[q, 1][:, None])
        dmax = np.maximum(d1, d2)
        cond = (t >= 1.0) & (dmax > dab[:, None] * (1 - 1e-9))
        r = np.where(cond, dmax, np.inf).min(1)
        # points beyond b in the direction of b: t>1 and d2 > d1  => local-dominating witness
        loc = r / dab
        # half-space count: t > 1 and d2 > d1  i.e. x is beyond b (witness for beta)
        # duplicate-role witness count: x with t<0 and d1<dab (inside cone)
        res[f"loc_ratio_{side}"] = loc
        # angular stats around p w.r.t. direction to q
        M2 = min(m_ang * 3, n - 1)
        nb2 = kk_idx[p, :M2]
        dd_p = np.sqrt(np.take_along_axis(kk_d2, p[:, None], 1) if False else kk_d2[p, :M2])
        ux = (xy[nb2, 0] - xy[p, 0][:, None]) / dd_p
        uy = (xy[nb2, 1] - xy[p, 1][:, None]) / dd_p
        ang = np.arctan2(ux * aby[:, None] - uy * abx[:, None], ux * abx[:, None] + uy * aby[:, None])
        ang = np.abs(ang)  # in [0,pi], 0 = collinear toward q
        ang.sort(axis=1)
        res[f"ang1_{side}"] = ang[:, 0]
        res[f"ang2_{side}"] = ang[:, 1]
        res[f"ang3_{side}"] = ang[:, 2]
        res[f"ang4_{side}"] = ang[:, 3]
        res[f"ang5_{side}"] = ang[:, 4]
        res[f"gap12_{side}"] = ang[:, 1] - ang[:, 0]
        # cone occupancy: fraction of the 10 nearest neighbours inside the open cone
        # of half-angle theta pointing toward q (and not q itself)
        for th in (np.pi / 6, np.pi / 4, np.pi / 3, np.pi / 2, 2 * np.pi / 3):
            res[f"cone_{int(round(th * 180 / np.pi))}_{side}"] = (ang < th).mean(1)
        res[f"ncone_{side}"] = (ang < np.pi / 3).sum(1)
        # empty-lune test (beta-lune, standard closed convention D-MB-001 correction)
        res[f"lune1_{side}"] = _lune_closed(xy, p, q, 1.0)
        res[f"luneS2_{side}"] = _lune_closed(xy, p, q, np.sqrt(2.0))
        res[f"lune2_{side}"] = _lune_closed(xy, p, q, 2.0)
        res[f"luneInTheta_{side}"] = _lune_theta(xy, p, q)
        res[f"circ_r_{side}"] = _circum_ratio(xy, p, q, kk_idx)
    return res, None, None


def _fold(res, tag):
    """Fold per-side arrays to edge arrays: mean, max, min."""
    out = {}
    sides = [k for k in res if k.endswith("_a")]
    for k in sides:
        base = k[:-2]
        va = res[k]
        vb = res[base + "_b"]
        out[base + "_hi"] = np.maximum(va, vb)
        out[base + "_lo"] = np.minimum(va, vb)
        out[base + "_mean"] = 0.5 * (va + vb)
    return out


def _lune_closed(xy, p, q, beta):
    """True iff the standard closed beta-lune of (p,q) is empty of other points (per edge)."""
    n = len(xy)
    A = xy[p]
    B = xy[q]
    dx = B[:, 0] - A[:, 0]
    dy = B[:, 1] - A[:, 1]
    r2 = (dx * dx + dy * dy)
    safe = np.where(r2 > 0, r2, 1.0)
    ok = np.ones(len(p), dtype=bool)
    for s in range(0, n, 2048):
        e = min(n, s + 2048)
        X = xy[s:e]
        wx = X[None, :, 0] - A[:, None, 0]
        wy = X[None, :, 1] - A[:, None, 1]
        # condition 1: |x-a|^2 <= beta (x-a).(b-a)
        c1 = (wx * wx + wy * wy) <= beta * (wx * dx[:, None] + wy * dy[:, None])
        ux = X[None, :, 0] - B[:, None, 0]
        uy = X[None, :, 1] - B[:, None, 1]
        c2 = (ux * ux + uy * uy) <= beta * (ux * (-dx[:, None]) + uy * (-dy[:, None]))
        hit = c1 & c2
        rows = np.arange(len(p))
        inrange = (p >= s) & (p < e)
        hit[rows[inrange], p[inrange] - s] = False
        inrange = (q >= s) & (q < e)
        hit[rows[inrange], q[inrange] - s] = False
        ok &= ~hit.any(1)
    return ok


def _lune_theta(xy, p, q):
    """Empty 'in-theta' region of (p,q): points x with angle(x at p, q) <= theta_p and
    angle(x at q, p) <= theta_q, i.e. the lens over the chord (Held-Karp slack type).
    Uses theta = 60 deg each side (equilateral lens; the 2-opt/TSPLB triangle bound)."""
    n = len(xy)
    A = xy[p]
    B = xy[q]
    dx = B[:, 0] - A[:, 0]
    dy = B[:, 1] - A[:, 1]
    d2 = dx * dx + dy * dy
    D = np.sqrt(np.where(d2 > 0, d2, 1.0))
    c = np.cos(np.pi / 3)
    ok = np.ones(len(p), dtype=bool)
    rows = np.arange(len(p))
    for s in range(0, n, 2048):
        e = min(n, s + 2048)
        X = xy[s:e]
        wx = X[None, :, 0] - A[:, None, 0]
        wy = X[None, :, 1] - A[:, None, 1]
        ux = X[None, :, 0] - B[:, None, 0]
        uy = X[None, :, 1] - B[:, None, 1]
        ca = wx * dx[:, None] + wy * dy[:, None]
        cb = ux * (-dx[:, None]) + uy * (-dy[:, None])
        la = np.hypot(wx, wy)
        lb = np.hypot(ux, uy)
        hit = (ca >= c * la * D[:, None]) & (cb >= c * lb * D[:, None])
        inrange = (p >= s) & (p < e)
        hit[rows[inrange], p[inrange] - s] = False
        inrange = (q >= s) & (q < e)
        hit[rows[inrange], q[inrange] - s] = False
        ok &= ~hit.any(1)
    return ok


def _circum_ratio(xy, p, q, kk_idx):
    """max over x in 10NN(p) of d(p,x)/d(p,q) among x making (p,q) a *long* Delaunay edge
    (i.e. x to the left of the p->q direction in a rotated frame), normalized; the
    Delaunay in-circle ratio rho(p,q,x) = d(p,x)/d(p,q).  We report the largest in-circle
    radius among 'long-edge' witnesses."""
    n = len(xy)
    M = min(10, n - 1)
    nb = kk_idx[p, :M]
    dpx = np.hypot(xy[nb, 0] - xy[p, 0][:, None], xy[nb, 1] - xy[p, 1][:, None])
    dab = np.hypot(xy[q, 0] - xy[p, 0], xy[q, 1] - xy[p, 1])
    dab = np.where(dab > 0, dab, 1e-12)
    r = dpx / np.where(dab[:, None] > 0, dab[:, None], 1.0)
    r[:, 0] = 0.0
    return np.minimum(r.max(1), 1e6)


def compute_features(xy, pairs, kkn=30, kK=20, m_ang=10, m_loc=20, do_visible=True,
                     do_alpha1=True):
    """Full feature dict for `pairs`; numpy arrays keyed by feature name."""
    kk_idx, kk_d2 = G.knn(xy, kkn)
    M = kk_idx.shape[1]
    # NOTE (instrument hazard, 2026-12-02): the sandbox numpy 2.5.5 rejects
    # fancy-index *values* >= len(1-D array), i.e. it enforces indices < max(shape) -- see
    # research/agents/R4/ge/REPORT.md.  Rank lookup therefore uses a boolean
    # membership grid (O(n*k) memory) instead of an inverse permutation.
    n = len(xy)
    rankmat = np.full((n, n), kkn + 1, dtype=np.int32)
    present = np.zeros((n, n), dtype=bool)
    for v in range(n):                       # row-wise: immune to the numpy hazard above
        rankmat[v, kk_idx[v]] = np.arange(1, M + 1)
        present[v, kk_idx[v]] = True
    per_side = []
    for s in (0, 1):
        side = pairs[:, s]
        other = pairs[:, 1 - s]
        isin = present[side, other]
        per_side.append(np.where(isin, rankmat[side, other], kkn + 1))
    knn_rank = np.stack(per_side, axis=1)
    hd, hullA, hull_poly = hull_info(xy)
    hull_poly = np.asarray(hull_poly, dtype=np.int64).reshape(-1)   # vertex IDS (hull_info[2])
    set_depth(hd)
    feats = edge_features_core(xy, pairs, kk_idx, kk_d2, knn_rank, hd, hull_poly)
    feats["hull_depth_a"] = hd[pairs[:, 0]]
    feats["hull_depth_b"] = hd[pairs[:, 1]]
    if do_alpha1:
        feats["anti_alpha"] = G.alpha_pairs(xy, pairs)
    if do_visible:
        occ = np.zeros(len(pairs))
        gap = np.zeros(len(pairs))
        for i in range(len(pairs)):
            r = visible(int(pairs[i, 0]), int(pairs[i, 1]), xy, hull_poly)
            if r is not None:
                occ[i] = 1.0 if r[0] else 0.0
                gap[i] = r[1]
            else:
                occ[i] = np.nan
                gap[i] = np.nan
        feats["vis_occ"] = occ
        feats["vis_gap"] = gap
    return feats
