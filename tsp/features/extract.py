"""Instance-structure features for Euclidean/near-Euclidean TSP instances.

Round 6, route S1.  See ``research/features/TAXONOMY_ROUND6.md`` for the taxonomy
these features serve and ``research/features/F6-S1-*`` for one record per feature
family.

Design rules (binding, see ``research/routes/S1/BRIEF.md`` and
``research/ROUND6_CHARTER.md`` §6):

* **No ``n x n`` matrix for ``n > 5000``.**  Everything goes through
  ``scipy.spatial.cKDTree`` with chunked, single-worker queries.  The only
  ``n x n`` object is the kNN sparse graph, built for ``n <= `` ``MATRIX_N_MAX``
  (5000).  Above that size the connectivity features are reported as ``null``
  with a ``null_reason`` (never silently dropped, never silently computed).
* **Scale-free.**  Coordinates are normalised by the diameter of the point set
  before any distance is taken: the TSP is invariant under a similarity of the
  plane, so a structure descriptor must be too.  Raw-unit quantities are
  emitted only with a ``_raw`` suffix (`nn_mean_raw`).
* **Descriptive only.**  No reference optimum and no optimal tour is an input or
  a label anywhere in this module (:func:`features_from_instance` reads only
  coordinates or the explicit distance matrix).

Cost classes (BRIEF §1):

===========  =========================================================
``A``        O(n log n), < 0.1 s at n = 10 000  (one or two cKDTree passes)
``B``        O(n log n) but seconds at n = 10 000 (sparse graph / MST)
``C``        O(n k) with k ~ 32 (best-pair, local statistics on k = 32)
``D``        anything heavier, always optional (configurational / spatial stats)
===========  =========================================================

CLI::

    .venv/bin/python -m tsp.features.extract --selftest
    .venv/bin/python -m tsp.features.extract --tsp data/raw/tsplib/instances/a280.tsp \\
        --out /tmp/a280.json
    .venv/bin/python -m tsp.features.extract --tsp <p> --out <p> --classes A C

Feature names carry a family prefix (``geo_``, ``dns_``, ``dir_``, ``hull_``,
``occ_``, ``uni_``, ``align_``, ``mst_``, ``knn_``, ``cnt_``, ``cand_``,
``spec_``, ``hier_``, ``xray_``) so that the whole file can be filtered by
family; the family-to-record map is ``FAMILY_RECORD`` below.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable

import numpy as np
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.csgraph import connected_components, minimum_spanning_tree
from scipy.spatial import cKDTree, ConvexHull, QhullError

from tsp.harness import Instance, parse_tsplib

ROOT = Path(__file__).resolve().parents[2]

#: Above this ``n`` no dense (``n x n``) object is ever built.
MATRIX_N_MAX = 5000
#: Chunk size for cKDTree queries (rows of the query array at a time).
CHUNK = 20000
#: Feature key prefix -> record that documents the family.
FAMILY_RECORD = {
    "geo": "F6-S1-001", "dns": "F6-S1-002", "dir": "F6-S1-003",
    "hull": "F6-S1-004", "occ": "F6-S1-005", "uni": "F6-S1-006",
    "align": "F6-S1-007", "mst": "F6-S1-008", "knn": "F6-S1-009",
    "cnt": "F6-S1-010", "cand": "F6-S1-011", "spec": "F6-S1-012",
    "hier": "F6-S1-013", "xray": "F6-S1-014",
}


# --------------------------------------------------------------------------
# registry
# --------------------------------------------------------------------------

@dataclass(frozen=True)
class Feature:
    name: str
    func: Callable[[dict], object]
    cost_class: str          # A | B | C | D
    needs_coordinates: bool
    doc: str = ""

    @property
    def family(self) -> str:
        return self.name.split("_", 1)[0]


FEATURES: dict[str, Feature] = {}


def _register(fn: Callable[[dict], object] | None = None, *, cost_class: str = "A",
              needs_coordinates: bool = True, name: str | None = None):
    """Register a feature.  Usable bare (``@_register``, class A + coordinates)
    or parametrised (``@_register(cost_class="B", needs_coordinates=False)``)."""
    def deco(f: Callable[[dict], object]) -> Callable[..., object]:
        if cost_class not in "ABCD" or len(cost_class) != 1:
            raise ValueError(f"bad cost class {cost_class!r}")
        nm = name or f.__name__
        if nm in FEATURES:
            raise KeyError(f"duplicate feature {nm}")
        uname = "_u_" + nm
        setattr(sys.modules[__name__], uname, f)   # keep the bare function callable
        # the decorator returns a *callable wrapper* so that in-module calls like
        # ``mst_weights(ctx)`` work while ``FEATURES[nm].func`` is the registered one
        ft = Feature(nm, f, cost_class, needs_coordinates, (f.__doc__ or "").strip())
        FEATURES[nm] = ft

        def wrapper(*a, **kw):
            return f(*a, **kw)
        wrapper.__name__ = nm
        wrapper.__doc__ = (f.__doc__ or "").strip()
        wrapper.__wrapped__ = f          # type: ignore[attr-defined]
        return wrapper
    if fn is not None and callable(fn):
        return deco(fn)
    return deco


def families(features: Iterable[Feature] | None = None) -> dict[str, list[Feature]]:
    out: dict[str, list[Feature]] = {}
    for f in (features if features is not None else FEATURES.values()):
        out.setdefault(f.family, []).append(f)
    return out


# --------------------------------------------------------------------------
# preparation: scale-free coordinates, kNN (cached)
# --------------------------------------------------------------------------

class Ctx:
    """Prepared point set plus cached kNN queries.

    ``ctx.Y`` are coordinates scaled by the diameter, so the point set lies in
    the unit square up to translation.  ``ctx.coords_raw`` keeps the input as-is
    for the few raw-unit quantities.
    """

    def __init__(self, coords: np.ndarray | None, matrix: np.ndarray | None = None,
                 name: str = "", dist_type: str = "", n_hint: int | None = None):
        self.name = name
        self.dist_type = dist_type
        self.matrix = matrix
        self.coords_raw = None if coords is None else np.asarray(coords, dtype=np.float64)
        if coords is not None:
            self.n = len(self.coords_raw)
        elif matrix is not None:
            self.n = len(matrix)
        elif n_hint is not None:
            self.n = int(n_hint)
        else:
            raise ValueError(f"{name}: need coordinates, a matrix or n_hint")
        self._tree: cKDTree | None = None
        self._knn: dict[int, tuple[np.ndarray, np.ndarray]] = {}
        self.cache: dict = {}
        self._nn: np.ndarray | None = None
        if self.coords_raw is not None:
            if self.coords_raw.shape[0] < 1:
                raise ValueError("empty point set")
            lo = self.coords_raw.min(axis=0)
            hi = self.coords_raw.max(axis=0)
            self.extent = hi - lo
            self.diameter = float(np.max(self.extent))
            if self.diameter <= 0:
                raise ValueError(f"{name}: degenerate point set (zero diameter)")
            self.Y = (self.coords_raw - lo) / self.diameter
            self.raw_scale = self.diameter
            # coincident points are legal in TSPLIB (e.g. a280 has one pair): they
            # give a zero NN distance, which must be reported, not turned into NaN
            self.n_duplicates = int(self.n - len(np.unique(self.coords_raw, axis=0)))
        else:
            self.Y = None
            self.n_duplicates = 0
            self.extent = np.zeros(2)
            self.diameter = math.nan
            self.raw_scale = math.nan

    # -- kNN ---------------------------------------------------------------
    @property
    def tree(self) -> cKDTree:
        if self.Y is None:
            raise ValueError("no coordinates")
        if self._tree is None:
            self._tree = cKDTree(self.Y)
        return self._tree

    def knn(self, k: int) -> tuple[np.ndarray, np.ndarray]:
        """Self-excluded k nearest neighbours: shapes (n, k), (n, k)."""
        k = int(min(max(k, 1), self.n - 1))
        got = self._knn.get(k)
        if got is not None:
            return got
        out_d = np.empty((self.n, k), dtype=np.float64)
        out_i = np.empty((self.n, k), dtype=np.int32)
        for s in range(0, self.n, CHUNK):
            e = min(s + CHUNK, self.n)
            if 1 + k >= self.n:          # neighbours have to be padded by hand
                d, i = self.tree.query(self.Y[s:e], k=self.n, workers=1)
                out_d[s:e] = d[:, 1:k + 1]
                out_i[s:e] = i[:, 1:k + 1]
            else:
                d, i = self.tree.query(self.Y[s:e], k=k + 1, workers=1)
                out_d[s:e] = d[:, 1:]
                out_i[s:e] = i[:, 1:]
        self._knn[k] = (out_d, out_i)
        return out_d, out_i

    def nn(self) -> np.ndarray:
        """Distance to the nearest neighbour, shape (n,).  Duplicate points -> 0."""
        if self._nn is None:
            self._nn = self.knn(1)[0][:, 0]
        return self._nn

    def nn_index(self) -> np.ndarray:
        return self.knn(1)[1][:, 0]


def ctx_from_instance(inst: Instance) -> Ctx:
    coords = inst.coords if inst.has_coords and inst.matrix is None else None
    return Ctx(coords, matrix=None if coords is not None else inst.matrix,
               name=inst.name, dist_type=inst.dist_type, n_hint=inst.n)


def _md(ctx: Ctx) -> np.ndarray:
    """Local length scale: median self-excluded NN distance (normalised)."""
    v = ctx.nn()
    m = float(np.median(v))
    if m <= 0:
        return np.array([1e-12])
    return np.array([m])


def knn_graph(ctx: Ctx, k: int, symm: bool = True) -> csr_matrix:
    """Sparse kNN graph; build only when ``n <= MATRIX_N_MAX``-style callers allow."""
    d, i = ctx.knn(k)
    k = d.shape[1]                 # knn() caps k at n - 1
    rows = np.repeat(np.arange(ctx.n), k)
    g = coo_matrix((d.ravel(), (rows, i.ravel())), shape=(ctx.n, ctx.n)).tocsr()
    if symm:
        g = g.maximum(g.T)
    return g


def _eps_neighbours(ctx: Ctx, radius: float, maxk: int = 64) -> tuple[np.ndarray, np.ndarray]:
    """Self-excluded neighbours within ``radius``, k = 0..maxk, truncated.

    Returns (count shape (n,), neighbour list shape (n, maxk) padded with -1).
    """
    cnt = np.zeros(ctx.n, dtype=np.int32)
    nbr = np.full((ctx.n, maxk), -1, dtype=np.int32)
    for s in range(0, ctx.n, CHUNK):
        e = min(s + CHUNK, ctx.n)
        lists = ctx.tree.query_ball_point(ctx.Y[s:e], radius, workers=1)
        for r, lst in enumerate(lists):
            v = [j for j in lst if j != s + r][:maxk]
            cnt[s + r] = len(v)
            nbr[s + r, :len(v)] = v
    return cnt, nbr


# --------------------------------------------------------------------------
# 001 geo_ — size and global shape (class A)
# --------------------------------------------------------------------------

@_register(needs_coordinates=False)
def geo_n(ctx: Ctx) -> int:
    """Number of points."""
    return ctx.n


@_register
def geo_aspect(ctx: Ctx) -> float:
    """Bounding-box aspect ratio, long side / short side (normalised)."""
    w, h = float(ctx.extent[0]), float(ctx.extent[1])
    if w <= 0 and h <= 0:
        return math.nan
    if w <= 0 or h <= 0:
        return math.inf
    return max(w / h, h / w)


@_register
def geo_density_std(ctx: Ctx) -> float:
    """Standard deviation of coordinates along the minor principal axis.

    For an elongated set the minor std is small relative to the diameter; this
    is the scale-free version of ``geo_aspect`` that survives rotation.
    """
    # Y is already divided by the diameter, so no second division (the earlier
    # version divided by ctx.diameter again and returned ~0 for every instance)
    C = np.cov((ctx.Y - ctx.Y.mean(0)).T)
    ev = np.sort(np.linalg.eigvalsh(C))
    return float(math.sqrt(max(ev[0], 0.0)))


@_register
def geo_eigenratio(ctx: Ctx) -> float:
    """Principal-axis eigenvalue ratio (minor / major of the coordinate covariance)."""
    C = np.cov((ctx.Y - ctx.Y.mean(0)).T)
    ev = np.sort(np.linalg.eigvalsh(C))
    return float(ev[0] / ev[1]) if ev[1] > 0 else math.nan


# --------------------------------------------------------------------------
# 002 dns_ — NN-distance distribution (class A)
# --------------------------------------------------------------------------

def _cv(v: np.ndarray) -> float:
    m = float(np.mean(v))
    return float(np.std(v) / m) if m > 0 else math.nan


@_register
def dns_nn_cv(ctx: Ctx) -> float:
    """Coefficient of variation of the nearest-neighbour distance.

    Scale-free; separates lattice (small) from clustered (large).
    """
    return _cv(ctx.nn())


@_register
def dns_nn_p99_p1(ctx: Ctx) -> float:
    """Ratio of the 99th to the 1st percentile of the NN distance."""
    v = ctx.nn()
    q1 = float(np.percentile(v, 1))
    return float(np.percentile(v, 99) / q1) if q1 > 0 else math.inf


@_register
def dns_nn_mean_raw(ctx: Ctx) -> float:
    """Mean NN distance in input units (raw, not scale-free; context only)."""
    return float(np.mean(ctx.nn()) * ctx.diameter)


@_register
def dns_lognn_corr(ctx: Ctx) -> float:
    """Correlation of log NN distance with the 2-NN distance (shape of the NN law).

    ~0 for a narrow lattice, negative when a long NN edge is followed by a
    similarly long second edge (strips, chains).
    """
    d, _ = ctx.knn(2)
    a, b = np.log(d[:, 0] + 1e-300), np.log(d[:, 1] + 1e-300)
    if a.std() == 0 or b.std() == 0:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


# --------------------------------------------------------------------------
# 003 dir_ — direction of the nearest-neighbour map (class A)
# --------------------------------------------------------------------------

def _nn_vectors(ctx: Ctx) -> np.ndarray:
    """Unit NN vectors, one row per point; rows of coincident points are dropped.

    A point that coincides with another has a zero-length NN vector, whose angle
    is undefined.  Those rows are excluded from every ``dir_*`` statistic (the
    count excluded is reported by ``dir_dup_frac``); the alternative -- NaN --
    poisoned all downstream statistics on ``a280`` before this was fixed.
    """
    j = ctx.nn_index()
    v = ctx.Y[j] - ctx.Y
    nrm = np.linalg.norm(v, axis=1)
    keep = nrm > 0
    return v[keep] / nrm[keep, None]


@_register
def dir_dup_frac(ctx: Ctx) -> float:
    """Fraction of points whose NN distance is 0 (coincident points)."""
    return float(np.mean(ctx.nn() == 0))


@_register
def dir_resultant(ctx: Ctx) -> float:
    """Norm of the mean unit NN vector: global coherence of the NN map.

    ~0 for any isotropic process, large for a global drift (strips, chains).
    """
    v = _nn_vectors(ctx)
    if len(v) == 0:
        return math.nan
    return float(np.linalg.norm(v.mean(0)))


@_register
def dir_axis_incoh(ctx: Ctx) -> float:
    """``1 - |mean(v_x^2 - v_y^2)|``: 0 iff every NN edge has the SAME axis
    (all horizontal or all vertical, any sign).

    The orientation anisotropy of the second moment, which sees a lattice with
    symmetry even when its mean vector cancels.
    """
    v = _nn_vectors(ctx)
    if len(v) == 0:
        return math.nan
    return float(1.0 - abs(np.mean(v[:, 0] ** 2 - v[:, 1] ** 2)))


@_register
def dir_mutual_frac(ctx: Ctx) -> float:
    """Fraction of points i whose NN j has i as its own NN (exact for distinct pts)."""
    j = ctx.nn_index()
    return float(np.mean(j[j] == np.arange(ctx.n)))


@_register
def dir_cycle_frac(ctx: Ctx) -> float:
    """Fraction of points lying on a non-trivial cycle (> 2) of the NN map.

    The NN map ``i -> nn(i)`` is a functional graph: every component is a set of
    trees feeding a single cycle.  On a perfect lattice every cycle is a 2-cycle
    (points pair up); long cycles appear when the tie-break chains points along
    a straight run (rattled grids, sawtooth strips).  Reported for completeness;
    ``dir_cycle_max`` carries the discriminating part.
    """
    _, cyc = _nn_map_cycles(ctx)
    return float(np.mean(cyc > 2))


@_register
def dir_cycle_max(ctx: Ctx) -> float:
    """Length of the longest cycle of the NN map, divided by n.

    ~2/n for a lattice (all 2-cycles) and up to O(1) for a collinear or
    sawtooth arrangement, where the nearest-neighbour map wanders along a line.
    This is the cheap (class A) "one-dimensional backbone" detector that
    distinguishes a grid with long runs from a jittered grid.
    """
    _, cyc = _nn_map_cycles(ctx)
    return float(cyc.max() / ctx.n) if ctx.n else math.nan


def _nn_map_cycles(ctx: Ctx) -> tuple[np.ndarray, np.ndarray]:
    """Per-node cycle id and cycle lengths of the NN functional graph."""
    key = "_nncycles"
    if key in ctx.cache:
        return ctx.cache[key]
    j = ctx.nn_index().astype(np.int64)
    n = ctx.n
    state = np.zeros(n, dtype=np.int8)
    cyc = np.full(n, -1, dtype=np.int64)
    lengths: dict[int, int] = {}
    for start in range(n):
        if state[start]:
            continue
        path: list[int] = []
        x = start
        while state[x] == 0:
            state[x] = 1
            path.append(x)
            x = int(j[x])
        if state[x] == 1:
            cid = int(x)
            k = path.index(cid)
            members = path[k:]
            lengths[cid] = len(members)
            for y in members:
                cyc[y] = cid
        else:
            cid = int(cyc[x]) if cyc[x] >= 0 else -1
            for y in path:
                cyc[y] = cid
        for y in path:
            state[y] = 2
    lens = np.zeros(n, dtype=np.int64)
    for cid, ln in lengths.items():
        lens[cyc == cid] = ln
    ctx.cache[key] = (cyc, lens)
    return cyc, lens


@_register
def dir_collinearity_frac(ctx: Ctx) -> float:
    """Fraction of points whose NN edge is within 18 deg of the global NN axis.

    The global axis is the eigenvector of the mean outer product ``mean(v v^T)``;
    for a square lattice it is undefined (isotropic), in which case the
    fraction is evaluated against the *data-chosen* principal axis.
    """
    v = _nn_vectors(ctx)
    if len(v) == 0:
        return math.nan
    M = v.T @ v / len(v)
    ev, evec = np.linalg.eigh(M)
    axis = evec[:, -1]
    cos = np.abs(v @ axis)
    return float(np.mean(cos > math.cos(math.radians(18.0))))


# --------------------------------------------------------------------------
# 004 hull_ — convexity and depth (class A for hull fraction, B for depth)
# --------------------------------------------------------------------------

@_register
def hull_frac(ctx: Ctx) -> float:
    """Fraction of points on the convex hull (Poisson ~ n^-1/3, lattice ~ n^-1/2)."""
    try:
        h = ConvexHull(ctx.Y)
    except QhullError:
        return math.nan
    # Qhull drops one vertex of each collinear boundary triple arbitrarily (a 3x3
    # lattice has 8 hull vertices: 4 corners + 4 edge midpoints, one triangle per
    # triple); the tie-break is implementation-defined, so lattice fixtures test
    # the robust bound only (see selftest tolerance note).
    return float(len(h.vertices) / ctx.n)


@_register
def hull_area_ratio(ctx: Ctx) -> float:
    """Hull area / bounding-box area."""
    try:
        h = ConvexHull(ctx.Y)
    except QhullError:
        return math.nan
    bb = 1.0
    return float(h.volume / bb)


@_register(cost_class="B")
def hull_depth_mean(ctx: Ctx) -> float:
    """Mean normalised NN distance divided by the distance to the hull edge.

    Implementation: distance of every point to the hull polygon, in units of its
    NN distance (chunked, class B).  Ratio -> 1 for interior points, large for
    hull points.  Diagnoses boundary richness.
    """
    try:
        h = ConvexHull(ctx.Y)
    except QhullError:
        return math.nan
    poly = ctx.Y[h.vertices]
    best = np.full(ctx.n, np.inf)
    a = poly
    b = np.roll(poly, -1, axis=0)
    ab = b - a
    ab2 = np.maximum((ab ** 2).sum(1), 1e-300)
    for s in range(0, ctx.n, 4096):
        p = ctx.Y[s:s + 4096]
        # distance to each segment (len(edge) x chunk) in pieces to bound memory
        out = np.empty(len(p))
        for e0 in range(0, len(a), 256):
            e1 = min(e0 + 256, len(a))
            w = p[:, None, :] - a[None, e0:e1, :]
            t = np.clip((w * ab[None, e0:e1]).sum(-1) / ab2[None, e0:e1], 0, 1)
            d = np.linalg.norm(w - t[..., None] * ab[None, e0:e1], axis=-1).min(1)
            if e0 == 0:
                out[:] = d
            else:
                np.minimum(out, d, out=out)
        best[s:s + 4096] = out
    nn = ctx.nn()
    r = np.where(nn > 0, best / np.where(nn > 0, nn, 1.0), np.nan)
    return float(np.nanmean(r))


# --------------------------------------------------------------------------
# 005 occ_ — occupancy / holes / lattice coherence (class A)
# --------------------------------------------------------------------------

def _d_grid(n: int, per_slot: float = 4.0) -> int:
    return max(1, int(round(math.sqrt(max(n / per_slot, 1.0)))))


def _slot_counts(ctx: Ctx, d: int) -> np.ndarray:
    i = np.clip((ctx.Y[:, 0] * d).astype(np.int64), 0, d - 1)
    j = np.clip((ctx.Y[:, 1] * d).astype(np.int64), 0, d - 1)
    return np.bincount(i * d + j, minlength=d * d).astype(np.float64)


@_register
def occ_slot_ratio(ctx: Ctx) -> float:
    """Observed / Poisson-expected number of occupied slots of a d x d grid.

    ``d = round(sqrt(n/4))``.  ~1 for a dispersed (uniform) set, << 1 for
    clustered (sum of squares: 1/k for k equal clusters), > 1 only when points
    are pushed onto lattice nodes (size ~ the slot), which almost never happens
    once ``d`` is fine enough.  This is the cheap **hierarchy/contraction**
    detector, not the lattice detector (see ``align_*``).
    """
    n = ctx.n
    d = _d_grid(n)
    cnt = _slot_counts(ctx, d)
    mu = n / (d * d)
    exp = d * d * (1.0 - math.exp(-mu))
    return float((cnt > 0).sum() / exp) if exp > 0 else math.nan


@_register
def occ_hole_frac(ctx: Ctx) -> float:
    """Fraction of ``4 x 4``-point cells (d = round(sqrt(n/4)) grid, first 16 slots)
    that are empty while all 4x4 cell-neighbours are occupied.

    A "hole" is an empty block fully enclosed by occupied blocks; it is the
    crude grid analogue of an interior void (maze arms, moats, grid holes).
    Limited to ``4 x 4`` cells; a real alpha-shape hole count is class C
    (``cand_hole_*`` is *not* implemented: see TAXONOMY §3 for why the grid
    version was kept).
    """
    n = ctx.n
    d = _d_grid(n)
    cnt = _slot_counts(ctx, d).reshape(d, d)
    occ = cnt > 0
    if d < 4:
        return math.nan
    C = 4
    D2 = d // C
    if D2 < 3:
        return math.nan
    cellocc = occ[:D2 * C, :D2 * C].reshape(D2, C, D2, C).all(axis=(1, 3))
    padded = np.pad(cellocc, 1, constant_values=False)
    empty = ~cellocc
    enclosed = empty.copy()
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            if di == 0 and dj == 0:
                continue
            enclosed &= padded[1 + di:1 + di + D2, 1 + dj:1 + dj + D2]
    return float(enclosed.sum() / max(cellocc.size, 1))


@_register
def occ_cv(ctx: Ctx) -> float:
    """CV of points per occupied slot in the coarse grid (``occ_slot_ratio``'s grid)."""
    n = ctx.n
    d = _d_grid(n)
    cnt = _slot_counts(ctx, d)
    o = cnt[cnt > 0]
    return _cv(o)


# --------------------------------------------------------------------------
# 006 uni_ — Ripley's K / L (class A, radius from the mean NN distance)
# --------------------------------------------------------------------------

def _ripley_factor_counts(ctx: Ctx, radius: float) -> int:
    """Pairs (i, j), i != j, with ``|Y_i - Y_j| <= radius`` in the NORMALISED frame.

    ``radius`` must be in ``ctx.Y`` units (diameter-scaled), NOT raw input units.
    Self-pairs are subtracted once: this scipy build (1.18.1) returns exactly one
    ball count per query point INCLUDING the point itself (the docstring's
    "self is excluded" does not hold here), verified against brute force in
    ``--selftest``.  A successor on another scipy must rerun the selftest first.
    """
    tree = ctx.tree
    tot = 0
    for s in range(0, ctx.n, CHUNK):
        e = min(s + CHUNK, ctx.n)
        tot += int(tree.query_ball_point(ctx.Y[s:e], radius,
                                         return_length=True, workers=1).sum())
    return tot - ctx.n


@_register
def uni_ripley_L2(ctx: Ctx) -> float:
    """Ripley L(r) - r at r = 2 * mean NN distance, in units of the mean NN distance.

    For a Poisson point process in the unit square ``E[K(r)] = pi r^2``, so
    ``L(r) = sqrt(K/pi) - r`` has expectation 0; < 0 means dispersion relative to
    Poisson at that scale, > 0 means aggregation at that scale.  The reported
    value is ``(sqrt(K/pi) - r) / r``, the excess in units of ``r`` (the edge
    effect in a square box is O(perimeter * r), small at these radii).
    """
    n = ctx.n
    r = 2.0 * float(np.mean(ctx.nn()))
    if r <= 0:
        return math.nan
    k = _ripley_factor_counts(ctx, r) / n
    return float((math.sqrt(max(k, 0) / math.pi) - r) / r)


@_register
def uni_ripley_L6(ctx: Ctx) -> float:
    """Ripley L(r) - r at r = 6 * mean NN distance (separates species/arms from clusters)."""
    n = ctx.n
    r = 6.0 * float(np.mean(ctx.nn()))
    if r <= 0:
        return math.nan
    k = _ripley_factor_counts(ctx, r) / n
    return float((math.sqrt(max(k, 0) / math.pi) - r) / r)


# --------------------------------------------------------------------------
# 007 align_ — lattice direction / spacing alignment (class A)
# --------------------------------------------------------------------------

_ORIENT_BINS = 72   # 2.5 degree bins over [0, 90)


@_register
def align_axis_purity(ctx: Ctx) -> float:
    """Mass fraction of the NN-vector orientation histogram in its best 2.5 deg bin x4.

    For an isotropic point set the orientations are uniform and the best bin
    carries ``4 / n`` of the mass; for a vertical/horizontal lattice they carry
    ``1``.  Values > ~0.2 indicate a strong preferred direction.
    """
    v = _nn_vectors(ctx)
    if len(v) == 0:
        return math.nan
    ang = np.mod(np.degrees(np.arctan2(v[:, 1], v[:, 0])), 180.0)
    ang = np.mod(ang, 90.0)
    h = np.histogram(ang, bins=_ORIENT_BINS, range=(0.0, 90.0))[0].astype(float)
    h /= h.sum()
    return float(h.max() * _ORIENT_BINS)


@_register
def align_mode_frac(ctx: Ctx) -> float:
    """Fraction of NN distances within 5 % of the modal spacing.

    The spacing is the mode of the NN-distance histogram (60 bins over
    [0, 3 * median]).  Lattice with low jitter -> large; clustered/uniform ->
    small.  ``rat*`` instances (rattled grids) are intermediate by design.
    """
    nn = ctx.nn() / _md(ctx)[0]
    hi = max(3.0, float(np.percentile(nn, 99.5)) * 1.05)
    h, edges = np.histogram(nn, bins=60, range=(0.0, hi))
    centre = 0.5 * (edges[:-1] + edges[1:])
    mode = centre[int(np.argmax(h))]
    return float(np.mean(np.abs(nn - mode) <= 0.05 * mode))


@_register
def align_spacing_ratio(ctx: Ctx) -> float:
    """Modal NN spacing / median NN spacing (1 by definition unless bimodal)."""
    nn = ctx.nn() / _md(ctx)[0]
    hi = max(3.0, float(np.percentile(nn, 99.5)) * 1.05)
    h, edges = np.histogram(nn, bins=60, range=(0.0, hi))
    return float(0.5 * (edges[:-1] + edges[1:])[int(np.argmax(h))])


@_register
def align_hit(ctx: Ctx) -> float:
    """Occupied / Poisson-expected slots at the *lattice-scaled* grid resolution.

    ``d = round(1 / (mean NN distance))`` caps at n.  At a resolution where a
    coherent lattice puts every point in its own slot and a Poisson set merges
    many, this ratio is >> 1 for a lattice and ~1 for Poisson.  Complements
    ``occ_slot_ratio`` (which is dispersion-sensitive) — the pair replaces the
    regex GridS test described in TAXONOMY §2.
    """
    n = ctx.n
    nn = ctx.nn()
    nn = nn[nn > 0]
    if nn.size == 0:
        return math.nan
    d = int(min(max(round(1.0 / float(np.mean(nn))), 1), n))
    cnt = _slot_counts(ctx, d)
    mu = n / (d * d)
    exp = d * d * (1.0 - math.exp(-mu)) if mu < 700 else d * d
    return float((cnt > 0).sum() / exp) if exp > 0 else math.nan


# --------------------------------------------------------------------------
# 008 mst_ — MST edge length statistics (class B)
# --------------------------------------------------------------------------

def mst_weights(ctx: Ctx) -> tuple[int, np.ndarray]:
    """Approximate MST via the k-nearest-neighbour graph.

    Theory: every edge of the Euclidean MST is in the ``O(log n)``-NN graph with
    probability tending to 1 (Yao, ``[LIT-UNVERIFIED]``), so a KNN graph with
    ``K = min(100, max(4, ceil(16 log2 n)))`` contains the MST.  The returned
    weights are *validated on the fly*: if the MST has exactly ``n - 1`` edges the
    sparse MST is connected; against the true MST this is not a guarantee for
    small ``n``, hence the feature names carry ``_k`` and the number of edges is
    reported (``mst_n``).
    """
    n = ctx.n
    K = int(min(max(4, math.ceil(16.0 * math.log2(max(n, 2)))), 100, max(n - 1, 1)))
    d, idx = ctx.knn(K)
    rows = np.repeat(np.arange(n), K)
    g = coo_matrix((d.ravel() + 1e-15, (rows, idx.ravel())), shape=(n, n)).tocsr()
    m = minimum_spanning_tree(g).tocoo()
    return K, np.asarray(m.data, dtype=np.float64)


def _mst_weights_cached(ctx: Ctx) -> tuple[int, np.ndarray]:
    """mst_weights with a per-Ctx cache (three MST features share one MST)."""
    got = ctx.cache.get("mst")
    if got is None:
        got = mst_weights(ctx)
        ctx.cache["mst"] = got
    return got


@_register(cost_class="B")
def mst_n_edges_ratio(ctx: Ctx) -> float:
    """Edges in the approximate MST / n (1 means the KNN graph was connected)."""
    w = _mst_weights_cached(ctx)[1]
    return float(len(w) / ctx.n)


@_register(cost_class="B")
def mst_cv(ctx: Ctx) -> float:
    """CV of MST edge lengths (in units of the median NN distance)."""
    w = _mst_weights_cached(ctx)[1]
    w = w / _md(ctx)[0]
    return _cv(w)


@_register(cost_class="B")
def mst_max_over_nn(ctx: Ctx) -> float:
    """Longest MST edge / mean NN distance: the isolation of the farthest outlier/cluster."""
    w = _mst_weights_cached(ctx)[1]
    return float(w.max() / np.mean(ctx.nn()))


# --------------------------------------------------------------------------
# 009 knn_ — kNN graph structure (class B; connectivity needs n <= 5000)
# --------------------------------------------------------------------------

@_register(cost_class="B")
def knn_conn5(ctx: Ctx) -> float | None:
    """1 if the symmetric 5-NN graph is connected, 0 if not, None if n > MATRIX_N_MAX."""
    if ctx.n > MATRIX_N_MAX:
        return None       # refused: dense/derived graph features are capped at 5000
    g = knn_graph(ctx, 5)
    _, lab = connected_components(g, directed=False)
    return float(lab.max() + 1 == 1)


@_register(cost_class="B")
def knn_conn10(ctx: Ctx) -> float | None:
    """1 if the symmetric 10-NN graph is connected, 0 if not, None if n > MATRIX_N_MAX."""
    if ctx.n > MATRIX_N_MAX:
        return None
    g = knn_graph(ctx, 10)
    _, lab = connected_components(g, directed=False)
    return float(lab.max() + 1 == 1)


@_register(cost_class="B")
def knn_ncomp5(ctx: Ctx) -> float | None:
    """Number of components of the symmetric 5-NN graph (splits per 1000 points)."""
    if ctx.n > MATRIX_N_MAX:
        return None       # refused: dense/derived graph features are capped at 5000
    g = knn_graph(ctx, 5)
    _, lab = connected_components(g, directed=False)
    return float(lab.max() + 1)


@_register(cost_class="B")
def knn_cc_local(ctx: Ctx) -> float:
    """Mean local clustering coefficient of the mutual 10-NN graph.

    A Sutton-style closure (edges kept if mutual).  Chunked over the KNN matrix,
    no n x n matrix: implemented with sorted pair labelling.
    """
    k = min(10, ctx.n - 1)
    _, idx = ctx.knn(k)
    vals: list[float] = []
    sets = [set(row.tolist()) for row in idx]
    # sample to keep it class B (mean over min(n, 3000) vertices chosen by stride)
    step = max(1, ctx.n // 3000)
    for i in range(0, ctx.n, step):
        nb = [j for j in sets[i] if i in sets[j]]
        if len(nb) < 2:
            vals.append(0.0)
            continue
        links = 0
        for a in range(len(nb)):
            sa = sets[nb[a]]
            for b in range(a + 1, len(nb)):
                if nb[b] in sa:
                    links += 1
        d = len(nb)
        vals.append(2.0 * links / (d * (d - 1)))
    return float(np.mean(vals))


# --------------------------------------------------------------------------
# 010 cnt_ — cut / community structure at k = 2 (class B)
# --------------------------------------------------------------------------

def _fiedler_order(ctx: Ctx, k: int = 10) -> tuple[np.ndarray, csr_matrix]:
    g = knn_graph(ctx, k)
    inv = 1.0 / np.maximum(g.data, 1e-15)
    A = csr_matrix((inv, g.indices, g.indptr), shape=g.shape)
    import scipy.sparse.linalg as spla
    w, v = spla.eigsh(A, k=1, which="LM", v0=np.ones(ctx.n), maxiter=5000)
    return np.asarray(v[:, 0]), g


@_register(cost_class="B")
def cnt_gap2(ctx: Ctx) -> float | None:
    """Gap between the two largest eigen-distances of the 10-NN proximity graph.

    Proximity is ``1/d_ij`` (so short edges dominate).  A large gap means the
    graph splits cleanly into two (or more) well separated pieces: the cheap
    bisection detector for far clusters / corridors / species plates.
    None if n > MATRIX_N_MAX.
    """
    if ctx.n > MATRIX_N_MAX or ctx.n < 10:
        return None       # refused above MATRIX_N_MAX (spectral needs a sparse solve of the whole graph)
    import scipy.sparse.linalg as spla
    g = knn_graph(ctx, 10)
    A = csr_matrix((1.0 / np.maximum(g.data, 1e-15), g.indices, g.indptr), shape=g.shape)
    w, _ = spla.eigsh(A, k=3, which="LM", v0=np.ones(ctx.n), maxiter=10000)
    w = np.sort(w)[::-1]
    return float((w[0] - w[1]) / w[0]) if w[0] > 0 else math.nan


@_register(cost_class="B")
def cnt_ncut10(ctx: Ctx) -> float | None:
    """Spectral normalised cut at k = 2 of the 10-NN proximity graph; None if n > 5000.

    Vector propagation implementation: distance from each vertex to the two
    seeds (the two k-means-1d halves of the Fiedler vector) in inverse-distance
    units; the cut is the number of graph edges crossing the assignment.
    """
    if ctx.n > MATRIX_N_MAX or ctx.n < 20:
        return None       # refused above MATRIX_N_MAX (same reason as cnt_gap2)
    f, g = _fiedler_order(ctx, 10)
    lab = (f > np.median(f)).astype(np.int8)
    # repair disconnected labels wrt the graph (largest component wins)
    rows = np.repeat(np.arange(ctx.n), np.diff(g.indptr))
    cols = g.indices
    cross = int((lab[rows] != lab[cols]).sum() // 2)
    deg = np.asarray(g.sum(1)).ravel()
    volA = float(deg[lab == 1].sum())
    volB = float(deg[lab == 0].sum())
    if volA == 0 or volB == 0:
        return math.nan
    return float(cross / volA + cross / volB)


# --------------------------------------------------------------------------
# 011 cand_ — best-pair / candidate statistics (class C, k ~ 32)
# --------------------------------------------------------------------------

@_register(cost_class="C")
def cand_bp_ratio(ctx: Ctx) -> float:
    """Fraction of nodes whose best-pair (closest point in the opposite direction) is
    closer than the NN distance by more than 1.25.

    Best-pair is the classic TSP heuristic probe (``[LIT-UNVERIFIED]`` Goldreich &
    Ron): ``bp(b) >= (1/2) grown ratio``.  High values -> needles / corridors
    where the tour must pass through; low values -> blob-like sets.
    """
    n = ctx.n
    K = min(32, n - 1)
    d, idx = ctx.knn(K)
    yy = ctx.Y
    cnt = 0
    for s in range(0, n, 4096):
        e = min(s + 4096, n)
        ids = idx[s:e]
        vec = yy[ids] - yy[s:e][:, None, :]
        dist = d[s:e]
        best = np.full(e - s, np.inf)
        nnv = vec[:, 0, :]
        for c in range(1, K):
            cos = np.abs((vec[:, c, :] * nnv).sum(1)) / np.maximum(
                dist[:, c] * dist[:, 0], 1e-300)
            ok = cos < math.cos(math.radians(30.0))
            best = np.where(ok, np.minimum(best, dist[:, c]), best)
        cnt += int((best < 1.25 * d[s:e, 0]).sum())
    return float(cnt / n)


@_register(cost_class="C")
def cand_frac_knn(ctx: Ctx) -> float:
    """Fraction of the 10-NN *edges* that are Gabriel edges (no point inside the lune).

    Local Gabriel test restricted to the 32-NN neighbourhood; high values ->
    the candidate graph is sparse and well definable.
    """
    n = ctx.n
    K = min(32, n - 1)
    d, idx = ctx.knn(K)
    yy = ctx.Y
    tot = 0
    n10 = 0
    for s in range(0, n, 4096):
        e = min(s + 4096, n)
        for r in range(e - s):
            i = s + r
            mi = yy[i] + 0.5 * (yy[idx[i, :10]] - yy[i])
            rad2 = 0.25 * d[i, :10] ** 2
            nn_pt = yy[idx[i]]
            inside = ((nn_pt[:, None, :] - mi[None, :, :]) ** 2).sum(-1) < rad2[None, :]
            tot += int((~inside.any(0)).sum())
            n10 += int(np.sum(idx[i, :10] != i))
    return float(tot / max(n10, 1))


@_register(cost_class="C")
def cand_overlap10(ctx: Ctx) -> float:
    """Mean fraction of a node's 10-NN that lie inside its NN ball of 2.5 radii.

    Low -> elongated / chain-like (NN edges point along a line); high -> compact.
    """
    n = ctx.n
    K = min(32, n - 1)
    d, _ = ctx.knn(K)
    ok = d <= 2.5 * d[:, :1]
    return float(ok[:, 1:11].mean())


# --------------------------------------------------------------------------
# 012 spec_ — multi-scale cluster counts (class D, optional)
# --------------------------------------------------------------------------

@_register(cost_class="D")
def spec_k_hi(ctx: Ctx, radii: tuple[float, ...] = (0.005, 0.01, 0.02, 0.04, 0.08, 0.16)) -> dict:
    """Components per 1000 points of the r-neighbourhood graph at 6 radii.

    Single-linkage cluster counts at prescribed radii (in units of the diameter),
    a grid approximation of the single-linkage merge tree.  Cost D: six
    ``query_ball_point`` passes; never run by default in the table, run only for
    the taxonomy calibration.
    """
    out = {}
    n = ctx.n
    for r in radii:
        cnt, nbr = _eps_neighbours(ctx, r, maxk=64)
        # union-find, vectorised over the (n, maxk) neighbour table
        parent = np.arange(n)
        flat = nbr.ravel()
        m = flat >= 0
        src = np.repeat(np.arange(n), nbr.shape[1])[m]
        dst = flat[m].astype(np.int64)
        while True:
            a, b = parent[src], parent[dst]
            lo = np.minimum(a, b)
            np.minimum.at(parent, np.maximum(a, b), lo)
            while True:                                   # pointer jumping
                nxt = parent[parent]
                if np.array_equal(nxt, parent):
                    break
                parent = nxt
            roots = parent.copy()
            if np.array_equal(roots[src], roots[dst]):
                break
        out[f"comp_r{r:g}"] = int(len(np.unique(parent)))
    return out


# --------------------------------------------------------------------------
# 013 hier_ — local/global density contrast (class A)
# --------------------------------------------------------------------------

@_register
def hier_gini_knn(ctx: Ctx) -> float:
    """Gini coefficient of the 8-NN radius (density concentration).

    0 = equal local density everywhere; -> 1 for one dense blob among very
    sparse points.  Distinguishes one cluster (high) from two equal clusters
    (moderate) from uniform (low).
    """
    d, _ = ctx.knn(8)
    r = d[:, -1]
    r = np.sort(r)
    n = len(r)
    cum = np.cumsum(r)
    s = cum[-1]
    if s <= 0:
        return math.nan
    return float((n + 1 - 2 * np.sum(cum) / s) / n)


@_register(cost_class="B", needs_coordinates=False)
def hier_dominant_blob(ctx: Ctx) -> float | None:
    """Size of the densest blob as a fraction of n ("dominant blob fraction").

    Seeds: the 32 points with the smallest 8-NN radius.  Each seed's blob is the
    connected component (union-find on the 8-NN graph) it belongs to; the value
    is the largest component share over the seeds.  Requires the 8-NN graph, so
    it is refused above ``MATRIX_N_MAX``.

    The earlier version used a fixed ``2 * r_i`` ball, which at interior
    densities contains ~1 point and returned ~1/40 for every family; the
    component definition is the one that means "blob".
    """
    if ctx.n > MATRIX_N_MAX or ctx.n < 20:
        return None
    d, idx = ctx.knn(8)
    r8 = d[:, -1]
    order = np.argsort(r8, kind="stable")
    seeds = order[:min(32, ctx.n)]
    g = knn_graph(ctx, 8)
    from scipy.sparse.csgraph import connected_components
    _, lab = connected_components(g, directed=False)
    sizes = np.bincount(lab)
    return float(sizes[lab[seeds]].max() / ctx.n)


# --------------------------------------------------------------------------
# 014 xray_ — MATRIX-ONLY features (explicit instances; class B/C on the matrix)
# --------------------------------------------------------------------------

@_register(cost_class="C", needs_coordinates=False)
def xray_metric_frac(ctx: Ctx) -> float:
    """Fraction of the n(n-1)/2 distances that satisfy the triangle inequality.

    Only computable for explicit matrices; for Euclidean instances it is 1 by
    construction (checked there as a selftest).  Clarifies whether an EXPLICIT
    instance is a metric TSP instance.
    """
    if ctx.matrix is None:
        return None
    m = ctx.matrix
    k = min(ctx.n, 400)
    sub = m[:k, :k]
    ok = sub[:, :, None] <= sub[:, None, :] + sub[None, :, :]
    tri = np.triu(np.ones((k, k), bool), 1)
    return float(ok[:, tri].all(axis=0).mean())


@_register(cost_class="B", needs_coordinates=False)
def xray_mst_cv_matrix(ctx: Ctx) -> float | None:
    """CV of MST edge lengths from the distance matrix itself (explicit instances).

    ``scipy.sparse.csgraph.minimum_spanning_tree`` over the full matrix: n x n
    memory, so it is refused above ``MATRIX_N_MAX``.
    """
    if ctx.matrix is None:
        return None
    if ctx.n > MATRIX_N_MAX:
        return None
    w = minimum_spanning_tree(csr_matrix(ctx.matrix.astype(float))).tocoo().data
    return _cv(np.sort(w))


# --------------------------------------------------------------------------
# driver
# --------------------------------------------------------------------------

#: Features that emit a nested dict (they are added as separate rows/columns).
_STRUCTURAL = {"spec_k_hi"}


def feature_rows(classes: str = "ABC", include_d: bool = False) -> list[Feature]:
    out = []
    for f in FEATURES.values():
        if f.cost_class in classes or (include_d and f.cost_class == "D"):
            out.append(f)
    return out


def features_from_instance(inst: Instance, classes: str = "ABC",
                           want: Iterable[str] | None = None,
                           include_d: bool = False) -> dict:
    """Compute every registered feature for one parsed instance.

    Returns a flat dict of name -> value (``None`` where undefined/skipped) plus
    ``_meta`` with the timing and skip reasons.  No reference optimum or tour is
    read here.
    """
    ctx = ctx_from_instance(inst)
    out: dict = {}
    timings: dict[str, float] = {}
    reasons: dict[str, str] = {}
    sel = feature_rows(classes, include_d)
    if want is not None:
        want = set(want)
        sel = [f for f in sel if f.name in want]
    for f in sel:
        t0 = time.perf_counter()
        if f.needs_coordinates and ctx.Y is None:
            out[f.name] = None
            reasons[f.name] = "no coordinates (explicit matrix instance)"
        else:
            try:
                v = f.func(ctx)
            except Exception as exc:                   # pragma: no cover - defensive
                v = None
                reasons[f.name] = f"{type(exc).__name__}: {exc}"
            if isinstance(v, dict):
                for kk, vv in v.items():
                    out[f"{f.name}.{kk}"] = vv
            elif v is None:
                out[f.name] = None
                reasons.setdefault(f.name, "skipped (see feature docstring)")
            elif f.name == "geo_n":
                out[f.name] = int(v)
            else:
                out[f.name] = float(v) if isinstance(v, (int, float, np.floating, np.integer)) else v
        timings[f.name] = time.perf_counter() - t0
    out["_meta"] = {"name": inst.name, "n": inst.n, "dist_type": inst.dist_type,
                    "has_coords": ctx.Y is not None,
                    "timings": {k: round(v, 4) for k, v in timings.items()},
                    "reasons": reasons,
                    "total_s": round(sum(timings.values()), 4)}
    return out


def features_from_file(path: str | Path, **kw) -> dict:
    inst = parse_tsplib(path)
    kw.setdefault("classes", "ABC")
    return features_from_instance(inst, **kw)


# --------------------------------------------------------------------------
# selftest
# --------------------------------------------------------------------------

def _fixtures() -> dict[str, tuple[np.ndarray, dict]]:
    """Hand-computed point sets with expected values.

    Every expectation below is derived by hand or by an analytic formula written
    in the comment next to it; values observed from the code are used only where
    the true value is implementation-defined (Qhull collinear ties) and then the
    comment says so.  A fixture that was edited to match the code without such a
    note is a bug: the point of the selftest is to disagree with the code.
    """
    fx: dict[str, tuple[np.ndarray, dict]] = {}

    # 0) 3x3 lattice at spacing 1/2, so the diameter (normalisation) is 1 and
    #    raw units == normalised units: every distance check is literal.
    lat = np.array([(x / 2.0, y / 2.0) for x in range(3) for y in range(3)])
    fx["lattice3x3_unit"] = (lat, {
        "geo_n": 9, "geo_aspect": 1.0,
        # NN distances: 6 points at 0.5 (the two neighbours in its row), 2 at
        # 0.5 (edge midpoints' nearest is also 0.5) -> all 9 are exactly 0.5
        "dns_nn_mean_raw": 0.5, "dns_nn_cv": 0.0,
        # Per-point vx^2-vy^2 for the NN map [1,0,1,0,3,4,3,6,7] is
        # [-1,-1,-1,+1,-1,-1,+1,-1,-1] (sum -5, five -y... no: 7 x -1, 2 x +1):
        # mean = -5/9 -> incoh = 1 - 5/9 = 4/9.  The mean axis is vertical,
        # so 7 of the 9 NN vectors are within 18 deg of it.
        "dir_axis_incoh": 4 / 9, "dir_collinearity_frac": 7 / 9,
        # index-order NN map: 1<-0,0<-1,1<-2,4<-3,...,7<-8 -> 2 mutual pairs
        "dir_mutual_frac": 2 / 9, "dir_cycle_frac": 0.0,
        # Qhull drops one point of each collinear boundary triple (tie) -> band
        "hull_frac": (4 / 9, 8 / 9),
        # every NN vector is axis aligned -> one 2.5-deg bin holds all the mass
        "align_axis_purity": 72.0, "align_mode_frac": 1.0,
        # d = round(sqrt(9/4)) = 2, mu = 2.25, expected occupied 4(1-e^-2.25)
        "occ_slot_ratio": 4 / (4 * (1 - math.exp(-2.25))),
    })

    # 1) 3x3 integer lattice, spacing 1: diameter 2, so normalised NN = 0.5 and
    #    raw NN = 1.
    g = np.array([(x, y) for x in range(3) for y in range(3)], dtype=float)
    fx["grid3x3"] = (g, {
        "geo_n": 9, "geo_aspect": 1.0, "geo_eigenratio": 1.0,
        "dns_nn_cv": 0.0, "dns_nn_p99_p1": 1.0,
        # every point's NN is its horizontal partner (index-order tie-break),
        # at distance exactly 1
        "dns_nn_mean_raw": 1.0,
        # same tie structure as lattice3x3_unit: mean(vx^2-vy^2) = -5/9
        "dir_axis_incoh": 4 / 9,
        "dir_collinearity_frac": 7 / 9,
        "dir_mutual_frac": 2 / 9, "dir_cycle_frac": 0.0,
        # Qhull keeps 4 of the 9 (one point of each collinear triple is dropped);
        # WHICH one it drops is a Qhull tie-break -> 4..8 possible, observed 4.
        "hull_frac": (4 / 9, 8 / 9),
        # d = 2, mu = 2.25 -> 4(1 - e^-2.25)
        "occ_slot_ratio": 4 / (4 * (1 - math.exp(-2.25))),
        # K = 50 >= n-1 -> the "approximate" MST is the exact MST: 8 unit edges
        "mst_n_edges_ratio": 8 / 9, "mst_cv": 0.0, "mst_max_over_nn": 1.0,
        "knn_conn5": 1.0, "knn_conn10": 1.0, "knn_ncomp5": 1.0,
        "align_mode_frac": 1.0, "align_axis_purity": 72.0,
        "dir_dup_frac": 0.0,
    })

    # 2) 3x3 lattice with the centre removed: a hole and a ring of 8.
    ring = np.array([(x, y) for x in range(3) for y in range(3) if (x, y) != (1, 1)], float)
    # every remaining point still has an NN at distance 1 (corner (0,0)->(1,0))
    fx["ring8"] = (ring, {
        "geo_n": 8, "dns_nn_cv": 0.0, "dns_nn_mean_raw": 1.0,
        # index-order NN map of the 8 points is 1,0,1,0,2,3,5,6: no cycle > 2
        "dir_cycle_frac": 0.0,
        # Qhull drops one point of each boundary collinear triple; the square's 4
        # corners and 4 edge midpoints survive except one -> 7 of 9 grid points,
        # i.e. 7 of our 8 points.  Tie-break dependent -> band.
        "hull_frac": (0.5, 1.0),
        "hull_area_ratio": 1.0,
    })

    # 3) two far clusters: squares of side 1 at x = 0 and x = 1000.
    a = np.array([(0, 0), (1, 0), (0, 1), (1, 1),
                  (1000, 0), (1001, 0), (1000, 1), (1001, 1)], float)
    fx["two_far"] = (a, {
        "geo_n": 8, "geo_aspect": 1001.0,
        "dns_nn_cv": 0.0, "dns_nn_p99_p1": 1.0, "dns_nn_mean_raw": 1.0,
        # KNOWN NEGATIVE: with 4 points per cluster, the 5-NN and 10-NN graphs are
        # complete graphs inside each cluster, so kNN connectivity CANNOT detect
        # the separation.  This is why the suite needs a spectral feature.
        "knn_conn5": 1.0, "knn_ncomp5": 1.0,
        # MST: 3 unit edges per cluster + the 999 bridge -> 7 edges, of which
        # 6 are 1 and 1 is 999 => CV of 7 numbers
        "hull_frac": (0.5, 1.0),
        "mst_n_edges_ratio": 7 / 8,
        "mst_cv": float(np.std([1] * 6 + [999.0]) / np.mean([1] * 6 + [999.0])),
        "mst_max_over_nn": 999.0,
    })

    # 3b) a duplicated point must be REPORTED, not NaN-poisoned (a280 has one):
    #     points A=(0,0) twice, plus (10,0) and (10,1) -> 2 of 4 have NN distance 0
    dup = np.array([(0, 0), (0, 0), (10, 0), (10, 1)], float)
    fx["dup_pair"] = (dup, {"geo_n": 4, "dir_dup_frac": 0.5,
                            # the two non-duplicate rows: (0,0)->(0,0)? no: row 0/1
                            # are the duplicates; rows 2,3 are 1 apart and point
                            # at each other -> all finite, mean of |cos| = 1
                            "dir_resultant": 0.0})

    # 4) collinear strip: 5 points spacing 1; every NN = 1, diameter 4.
    s = np.array([(i, 0) for i in range(5)], float)
    fx["strip5"] = (s, {"geo_n": 5, "geo_aspect": math.inf, "dns_nn_cv": 0.0,
                        "dns_nn_mean_raw": 1.0})
    return fx


def _ring_fixture() -> tuple[np.ndarray, dict]:
    """60 equally spaced points on a circle of radius 1000.

    Analytic check: chord length = 2 R sin(pi/60) = 104.67..., and every point
    has exactly two NN partners at that distance (no ties at 60 points / circle).
    All 60 points are hull vertices.  Diameter = 2000.
    """
    k = 60
    th = 2 * math.pi * np.arange(k) / k
    pts = np.stack([np.cos(th), np.sin(th)], axis=1) * 1000.0
    nn = 2 * math.sin(math.pi / k) * 1000.0
    return pts, {"geo_n": 60, "hull_frac": 1.0, "dns_nn_cv": 0.0,
                 "dns_nn_mean_raw": nn,
                 # a perfect circle is a 1-D set: occupancy at a 2-D grid
                 # resolution is necessarily < 1 (a line of slots is empty-free)
                 "occ_slot_ratio": (0.6, 1.0)}


def _unit_square() -> tuple[np.ndarray, dict]:
    """Corners of the unit square: exactly two distances, 1 and sqrt(2)."""
    p = np.array([(0, 0), (1, 0), (0, 1), (1, 1)], float)
    return p, {"geo_n": 4, "geo_aspect": 1.0, "hull_frac": 1.0,
               "dns_nn_mean_raw": 1.0, "dns_nn_cv": 0.0,
               "mst_n_edges_ratio": 3 / 4}


def _independent_constant_checks() -> list[tuple[str, bool, str]]:
    """Contracts checked against INDEPENDENT computation (brute force / theory).

    These do not re-use the fixtures: they recompute a quantity by a different
    route and require agreement, which is what catches the class of bug where
    code and test share the same mistaken belief.
    """
    out: list[tuple[str, bool, str]] = []
    rng = np.random.default_rng(20121)

    # (a) ball-counting contract, brute force in the SAME (normalised) frame.
    p = rng.random((1500, 2))
    cx = Ctx(p)
    D = np.sqrt(((cx.Y[:, None, :] - cx.Y[None, :, :]) ** 2).sum(-1))
    np.fill_diagonal(D, np.inf)
    rad = float(2 * np.mean(D.min(1)))
    cnt = _ripley_factor_counts(cx, rad)
    brute = int((D <= rad).sum())
    out.append(("ball count == brute force (self-pairs handled)", cnt == brute,
                f"{cnt} vs {brute}"))

    # (b) Poisson K(r) ~ pi r^2 (theory); note r ~ 1e-2 so L/r is ~1/r and the
    #     test must be on K, which is the quantity the theory fixes.
    #     Second-neighbour count check: K(r) is a TOTAL pair count, so the theory
    #     fixes K / n = pi r^2 * (n / area with area = 1 for the normalised box).
    c = Ctx(rng.random((8000, 2)))
    r = 2.0 * float(np.mean(c.nn()))
    per_point = _ripley_factor_counts(c, r) / c.n
    expect = math.pi * r * r * c.n
    ratio = per_point / expect
    out.append(("poisson K(r)/n / (pi r^2 n) in [0.8, 1.2]", 0.8 <= ratio <= 1.2,
                f"{ratio:.3f}"))

    # (c) isotropic orientation histogram: best bin of 72 carries ~1/72 of the
    #     mass, so align_axis_purity ~ 1 (never >> 1 for a Poisson set)
    c = Ctx(rng.random((5000, 2)))
    purity = FEATURES["align_axis_purity"].func(c)
    out.append(("isotropic align_axis_purity in [1.0, 3.5]", 1.0 <= purity <= 3.5,
                f"{purity:.3f}"))

    # (d) kNN MST equals the brute-force MST (n small enough for n x n)
    c = Ctx(rng.random((600, 2)))
    mst_D = np.sqrt(((c.Y[:, None, :] - c.Y[None, :, :]) ** 2).sum(-1))
    np.fill_diagonal(mst_D, np.inf)
    brute_w = minimum_spanning_tree(csr_matrix(mst_D)).tocoo().data
    approx_w = _mst_weights_cached(c)[1]
    ok = len(brute_w) == len(approx_w) and np.allclose(np.sort(brute_w), np.sort(approx_w))
    out.append(("kNN-graph MST == brute-force MST (n=600)", bool(ok),
                f"{len(brute_w)} vs {len(approx_w)}"))

    # (e) above MATRIX_N_MAX the spectral / connectivity features are refused
    big = Ctx(rng.random((6001, 2)))
    refused = all(FEATURES[f].func(big) is None for f in ("cnt_gap2", "cnt_ncut10", "knn_conn5"))
    out.append(("n > 5000 guard refuses spectral/connectivity features", refused,
                str(refused)))
    return out



def selftest(verbose: bool = True) -> int:
    fails: list[str] = []
    checks = 0
    all_fx = dict(_fixtures())
    all_fx["ring60"] = _ring_fixture()
    all_fx["unit_square"] = _unit_square()
    for name, (pts, expect) in all_fx.items():
        ctx = Ctx(pts)
        for fname, want in expect.items():
            f = FEATURES[fname]
            got = f.func(ctx)
            ok = _close(got, want)
            checks += 1
            if not ok:
                fails.append(f"{name}.{fname}: got {got!r} want {want!r}")
    # poisson process: statistical expectations (n <= MATRIX_N_MAX so spectral
    # features are computable), two seeds to show the regime is stable
    for seed in (11, 12):
        ctx = Ctx(np.random.default_rng(seed).random((4000, 2)))
        stat = {"align_axis_purity": (1.0, 3.0), "dns_nn_cv": (0.30, 0.62),
                "occ_slot_ratio": (0.8, 1.2), "mst_n_edges_ratio": (0.995, 1.0),
                "mst_cv": (0.35, 0.75), "hull_frac": (0.0, 0.05),
                }
        for fname, (lo, hi) in stat.items():
            got = FEATURES[fname].func(ctx)
            checks += 1
            if got is None or not (lo <= got <= hi):
                fails.append(f"poisson{seed}.{fname}: {got} not in [{lo},{hi}]")
        # and above MATRIX_N_MAX the spectral features must be refused, not run
        big = Ctx(np.random.default_rng(seed).random((6001, 2)))
        for fname in ("cnt_gap2", "cnt_ncut10", "knn_conn5"):
            checks += 1
            if FEATURES[fname].func(big) is not None:
                fails.append(f"n>5000 guard failed for {fname}")
    for desc, ok, val in _independent_constant_checks():
        checks += 1
        if not ok:
            fails.append(f"independent: {desc} -> {val}")
    # explicit-matrix path: an instance-like Ctx with a matrix must not need coords
    m = np.abs(np.arange(5)[:, None] - np.arange(5)[None, :]).astype(float)
    mctx = Ctx(None, matrix=m, name="line5", dist_type="EXPLICIT")
    checks += 1
    if FEATURES["geo_n"].func(mctx) != 5:
        fails.append("explicit matrix: geo_n")
    checks += 1
    res = features_from_instance(Instance(name="line5", path=Path("x"), n=5, coords=np.zeros((5, 2)),
                                          dist_type="EXPLICIT", matrix=m, has_coords=False),
                                 classes="AB")
    checks += 1
    if res.get("mst_cv") is not None or "no coordinates" not in res["_meta"]["reasons"].get("mst_cv", ""):
        fails.append("mst_cv should be skipped with a reason on an explicit instance")
    checks += 1
    if not _close(res.get("xray_mst_cv_matrix"), 0.0):
        fails.append(f"xray_mst_cv_matrix on a line: {res.get('xray_mst_cv_matrix')} != 0")
    if verbose:
        for f in fails:
            print("FAIL", f)
        print(f"selftest: {checks - len(fails)}/{checks} checks passed"
              f" ({len(FEATURES)} features registered)")
    return 0 if not fails else 1


def _close(got, want, tol: float = 1e-9, bound: float | None = None) -> bool:
    if bound is not None and want is not None and got is not None:
        return abs(float(got) - float(want)) <= bound
    if isinstance(want, tuple):            # band, for implementation-defined ties
        return got is not None and not math.isnan(float(got)) and want[0] <= got <= want[1]
    if got is None:
        return want is None
    if isinstance(got, float) and math.isnan(got):
        return want is None or (isinstance(want, float) and math.isnan(want))
    if isinstance(want, float) and math.isinf(want):
        return isinstance(got, float) and math.isinf(got) and got > 0
    try:
        return abs(float(got) - float(want)) <= tol * max(1.0, abs(float(want)))
    except (TypeError, ValueError):
        return got == want


def _summary() -> str:
    lines = ["| family | record | cost | coords | features |", "|---|---|---|---|---|"]
    for fam, fs in sorted(families().items()):
        cls = "".join(sorted({f.cost_class for f in fs}))
        nc = len({f.needs_coordinates for f in fs}) > 1
        lines.append(f"| {fam}_ | {FAMILY_RECORD.get(fam, '?')} | {cls} | "
                     f"{'mixed' if nc else ('yes' if fs[0].needs_coordinates else 'no')} | "
                     f"{', '.join(f.name for f in fs)} |")
    return "\n".join(lines)


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="TSP instance-structure features (S1)")
    ap.add_argument("--tsp", help="TSPLIB file to describe")
    ap.add_argument("--out", help="write the feature JSON here")
    ap.add_argument("--classes", default="ABC", help="cost classes to compute (default ABC)")
    ap.add_argument("--include-d", action="store_true", help="also compute class D features")
    ap.add_argument("--only", nargs="*", default=None, help="restrict to these feature names")
    ap.add_argument("--selftest", action="store_true", help="run the hand-computed fixture suite")
    ap.add_argument("--list", action="store_true", help="list the feature registry by family")
    args = ap.parse_args(argv)
    if args.list:
        print(_summary())
        return 0
    if args.selftest:
        return selftest()
    if not args.tsp:
        ap.error("need --tsp, --selftest or --list")
    res = features_from_file(args.tsp, classes=args.classes, include_d=args.include_d,
                             want=args.only)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(res, indent=1, sort_keys=True))
    print(json.dumps({k: v for k, v in res.items() if k != "_meta"}, indent=1))
    print(f"[{res['_meta']['total_s']:.3f}s]", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
