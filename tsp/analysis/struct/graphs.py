"""R3 (struct-stats): geometric graph / candidate-set primitives.

All membership tests are brute force with numpy (n <= 5000; 25M float ops per
test are cheap) - no scipy dependency (not installed in the programme venv).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

import tspio as T


# ---------------------------------------------------------------------------
# I/O for the instrumented LKH dumps (see /tmp/lkhdump patch)
# ---------------------------------------------------------------------------
def load_delaunay(path: Path) -> np.ndarray:
    """Return (m,2) int array of Delaunay edges (0-based, u<v)."""
    lines = Path(path).read_text().split()
    n = int(lines[0])
    vals = np.asarray(lines[1:], dtype=np.int64)
    assert vals.size % 2 == 0
    e = vals.reshape(-1, 2)
    assert e.min() >= 0 and e.max() < n
    e = np.sort(e, axis=1)
    return e


def load_candidates(path: Path) -> dict[int, list[tuple[int, int]]]:
    """Parse LKH candidate dump: line = 'from count to alpha to alpha ...'
    (ids 1-based, returned 0-based)."""
    out: dict[int, list[tuple[int, int]]] = {}
    for line in Path(path).read_text().splitlines():
        p = line.split()
        if not p:
            continue
        frm = int(p[0]) - 1
        cnt = int(p[1])
        row = []
        for i in range(cnt):
            row.append((int(p[2 + 2 * i]) - 1, int(p[3 + 2 * i])))
        out[frm] = row
    return out


def undirected_edge_set(cands: dict[int, list[tuple[int, int]]]) -> set[tuple[int, int]]:
    s: set[tuple[int, int]] = set()
    for u, row in cands.items():
        for v, _a in row:
            s.add((u, v) if u < v else (v, u))
    return s


# ---------------------------------------------------------------------------
# k-nearest-neighbour rank with deterministic tie-breaking
# ---------------------------------------------------------------------------
def knn_ranks(inst: T.Instance, edges: np.ndarray, chunk: int = 256) -> dict:
    """For each directed pair (u,v) in edges, rank of v among u's neighbours.

    Rank = #{r != u : (d(u,r), r) < (d(u,v), v)}  (0-based, lexicographic).
    Returns dict with arrays: rank_uv (rank of v at u), rank_vu, tie_uv / tie_vu
    (# of other points at exactly the same distance), n2 (rank of 2nd NN of u?).
    """
    n = inst.n
    m = len(edges)
    D = inst.dist_matrix_int()
    rank_uv = np.empty(m, dtype=np.int64)
    rank_vu = np.empty(m, dtype=np.int64)
    tie_uv = np.empty(m, dtype=np.int64)
    tie_vu = np.empty(m, dtype=np.int64)
    nn1 = np.empty(n, dtype=np.int64)      # nearest-neighbour distance of each node
    for i in range(n):
        row = D[i].copy()
        row[i] = np.iinfo(np.int64).max
        nn1[i] = row.min()
    for u in range(n):
        sel = np.nonzero(edges[:, 0] == u)[0]
        if sel.size == 0:
            continue
        row = D[u]
        du = row[edges[sel, 1]]
        less = (row[None, :] < du[:, None])
        less[:, u] = False
        tie = (row[None, :] == du[:, None])
        tie[:, u] = False
        tie = tie & (row[None, :] >= 0)
        # lexical tie-break by id
        ids = np.arange(n)[None, :]
        lt = less | (tie & (ids < edges[sel, 1][:, None]))
        rank_uv[sel] = lt.sum(axis=1)
        tie_uv[sel] = tie.sum(axis=1) - 1
    # reverse direction by symmetry of edges array: rank of u at v
    # (recompute using the same D; cheap enough)
    Dt = D
    for v in range(n):
        sel = np.nonzero(edges[:, 1] == v)[0]
        if sel.size == 0:
            continue
        row = Dt[v]
        du = row[edges[sel, 0]]
        less = (row[None, :] < du[:, None])
        less[:, v] = False
        tie = (row[None, :] == du[:, None])
        tie[:, v] = False
        tie = tie & (row[None, :] >= 0)
        ids = np.arange(n)[None, :]
        lt = less | (tie & (ids < edges[sel, 0][:, None]))
        rank_vu[sel] = lt.sum(axis=1)
        tie_vu[sel] = tie.sum(axis=1) - 1
    return {"rank_uv": rank_uv, "rank_vu": rank_vu,
            "tie_uv": tie_uv, "tie_vu": tie_vu, "nn1": nn1}


# ---------------------------------------------------------------------------
# Gabriel / relative neighbourhood / beta-skeleton membership
# ---------------------------------------------------------------------------
def skeleton_membership(inst: T.Instance, edges: np.ndarray,
                        betas=(1.0, 1.5, 2.0), tol: float = 1e-9) -> dict:
    """Open-lune beta-skeleton membership for every edge.

    beta >= 1: edge uv is present iff the intersection of the two disks with
    radius beta*|uv|/2 centred at c1=(1-beta/2)u+(beta/2)v and c2=(beta/2)u+(1-beta/2)v
    contains no other point (open lune; boundary points do not exclude).
    beta = 1 -> Gabriel graph, beta = 2 -> relative neighbourhood graph.
    Also returns the Gabriel flag separately (same as beta=1) and RNG (beta=2).
    """
    P = inst.coords
    out = {b: np.zeros(len(edges), dtype=bool) for b in betas}
    for k, (u, v) in enumerate(edges):
        p, q = P[u], P[v]
        d = float(np.hypot(*(q - p)))
        others = np.arange(inst.n)
        if d == 0:
            for b in betas:
                out[b][k] = True
            continue
        # distances from the two centres, computed for all points at once
        for b in betas:
            r = b * d / 2.0
            c1 = (1.0 - b / 2.0) * p + (b / 2.0) * q
            c2 = (b / 2.0) * p + (1.0 - b / 2.0) * q
            d1 = np.hypot(P[:, 0] - c1[0], P[:, 1] - c1[1])
            d2 = np.hypot(P[:, 0] - c2[0], P[:, 1] - c2[1])
            inside = (d1 < r - tol) & (d2 < r - tol)
            inside[u] = False
            inside[v] = False
            out[b][k] = not inside.any()
    return out


# ---------------------------------------------------------------------------
# grid/spatial bucket index (for fast locality statistics if needed)
# ---------------------------------------------------------------------------
def grid_index(P: np.ndarray, cell: float):
    keys = np.floor(P / cell).astype(np.int64)
    from collections import defaultdict
    d = defaultdict(list)
    for i, k in enumerate(map(tuple, keys)):
        d[k].append(i)
    return d, keys


def spearman(x: np.ndarray, y: np.ndarray) -> float:
    """Spearman rank correlation (ties: average ranks)."""
    def ranks(a):
        order = np.argsort(a, kind="mergesort")
        r = np.empty(len(a), dtype=float)
        sa = a[order]
        i = 0
        while i < len(a):
            j = i
            while j + 1 < len(a) and sa[j + 1] == sa[i]:
                j += 1
            r[order[i:j + 1]] = 0.5 * (i + j)
            i = j + 1
        return r
    rx, ry = ranks(np.asarray(x, float)), ranks(np.asarray(y, float))
    rx -= rx.mean(); ry -= ry.mean()
    den = np.sqrt((rx * rx).sum() * (ry * ry).sum())
    return float((rx * ry).sum() / den) if den > 0 else 0.0


def auc(scores: np.ndarray, labels: np.ndarray) -> float:
    """AUC of `scores` separating labels==1 from labels==0 (rank based)."""
    labels = np.asarray(labels, dtype=bool)
    pos, neg = scores[labels], scores[~labels]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    r = np.argsort(np.concatenate([pos, neg]), kind="mergesort")
    allv = np.concatenate([pos, neg])
    ranks = np.empty(len(allv)); ranks[r] = np.arange(1, len(allv) + 1)
    return float((ranks[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2)
                 / (len(pos) * len(neg)))
