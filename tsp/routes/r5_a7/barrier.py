"""barrier — exact minimax barrier heights between local optima (BRIEF step 2).

Definition (BRIEF; aligned with D-MD-005's endpoint-normalised minimax)
-----------------------------------------------------------------------
Over the undirected move graph ``G_F`` on the tour space (vertices: tours,
edge ``{T, T'}`` iff some move of the declared family ``F`` maps one to the
other, with ``F`` a subset of ``{2opt, oropt}``), the **barrier height** between
two tours ``a`` and ``b`` is

    beta_F(a, b) = min over walks a -> b in G_F of  max_{v on the walk} c(v)
                   - max(c(a), c(b))       (>= 0 by definition).

``beta_F`` is the bottleneck value of the minimax path, computed exactly from
the sorted distinct cost levels (increasing admissibility threshold, union-find
connectivity).  A **path achieving it** is reconstructed by BFS restricted to
the cost level ``max(c(a),c(b)) + beta_F``.

Only 2-opt and Or-opt (segment length <= 3) are used, exactly as the BRIEF
asks; 3-opt connectivity is tested separately by
:func:`three_opt_barrier` which adds all 3-opt neighbours at the current
threshold (see ``zero_gain`` for the 3-opt enumeration).

Cost convention: integer exact.  Determinism: cost-sorted levels,
lexicographic tie-breaking; no randomness.
"""
from __future__ import annotations

import sys
from collections import deque
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from tsp.mathtools import enumerate as E, local, tourio  # noqa: E402

__all__ = ["all_costs", "minimax_barrier", "minimax_barrier_lift", "three_opt_barrier"]

FAMS = ("2opt", "oropt")


def all_costs(D):
    """Cost of every tour (dense array indexed like ``E.all_tours``), O(#tours·n)."""
    n = D.shape[0]
    return np.array([int(tourio.tour_cost(D, t)) for t in E.all_tours(n)], dtype=np.int64)


def _nb_2opt_oropt(D, T, idx, families=FAMS, max_seg=3):
    """Tour indices at 2-opt / Or-opt distance 1 from ``T``."""
    out = set()
    if "2opt" in families:
        for i, j in local.two_opt_moves(T):
            out.add(idx[frozenset(tourio.edges(local.two_opt(T, i, j)))])
    if "oropt" in families:
        for m in local.or_opt_moves(T, max_seg):
            out.add(idx[frozenset(tourio.edges(local.or_opt(T, *m)))])
    return out


class _Space:
    """Cached tour list, edge-set index and level-sorted costs for one instance."""

    def __init__(self, D, families=FAMS, max_seg=3):
        self.D = D
        self.n = D.shape[0]
        self.tours = E.all_tours(self.n)
        self.edges = [frozenset(tourio.edges(t)) for t in self.tours]
        self.idx = {e: i for i, e in enumerate(self.edges)}
        self.costs = np.array([int(tourio.tour_cost(D, t)) for t in self.tours], dtype=np.int64)
        self.families = families
        self.max_seg = max_seg
        self._nb = {}

    def key(self, T):
        return self.idx[frozenset(tourio.edges(T))]

    def nbrs(self, v):
        if v not in self._nb:
            self._nb[v] = _nb_2opt_oropt(self.D, self.tours[v], self.idx,
                                         self.families, self.max_seg)
        return self._nb[v]


def minimax_barrier(D, a, b, families=FAMS, max_seg=3, space=None):
    """Exact ``beta_F(a, b)`` and one minimax path (list of tours), or ``(None, None)``.

    Both endpoints must be in the same component of ``G_F``; otherwise the
    barrier is infinite and ``(None, None)`` is returned.
    """
    sp = space or _Space(D, families, max_seg)
    ca, cb = int(tourio.tour_cost(D, a)), int(tourio.tour_cost(D, b))
    va, vb = sp.key(a), sp.key(b)
    base = max(ca, cb)
    levels = np.unique(sp.costs)
    parent = list(range(len(sp.tours)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    active = np.zeros(len(sp.tours), dtype=bool)
    live = []                      # every index activated so far, in activation order
    for lv in levels:
        lv = int(lv)
        if lv < base:
            continue
        # Activate the whole level FIRST.  Two cautions, both measured:
        #  * a tour of the *base* endpoint's own level must be activated even when
        #    it is one of the endpoints (it is not re-scanned otherwise), and
        #  * edges between two tours that are both new at this level are only
        #    seen if the scan runs after the whole level is active.
        for v in np.where(sp.costs == lv)[0]:
            if not active[int(v)]:
                active[int(v)] = True
                live.append(int(v))
        # the sweep starts at level max(c(a), c(b)); the endpoint that sits on a
        # *lower* level (the cheaper optimum) is live from the first level on and
        # must be scanned too -- it is only re-scanned once, at the first level.
        for v in (va, vb):
            if not active[v] and sp.costs[v] <= lv:
                active[v] = True
                live.append(int(v))
        for v in live:
            for w in sp.nbrs(v):
                if active[w]:
                    ra, rb = find(v), find(w)
                    if ra != rb:
                        parent[ra] = rb
                    # the component root of every live tour may have changed: the
                    # scan is over tours, so nothing has to be re-indexed, but the
                    # endpoint roots must be re-read (they are, below).
        if find(va) == find(vb):
            beta = lv - base
            path = _path_within(D, sp, va, vb, lv)
            return int(beta), path
    return None, None


def _path_within(D, sp, va, vb, limit):
    """BFS path ``va -> vb`` inside ``{v : c(v) <= limit}``; returns tours."""
    prev = {va: None}
    q = deque([va])
    while q:
        v = q.popleft()
        if v == vb:
            break
        for w in sp.nbrs(v):
            if w not in prev and sp.costs[w] <= limit:
                prev[w] = v
                q.append(w)
    if vb not in prev:
        return None
    path, v = [], vb
    while v is not None:
        path.append(list(sp.tours[v]))
        v = prev[v]
    return path[::-1]


def three_opt_barrier(D, a, b, families=FAMS, max_seg=3, space=None, max_level=None):
    """Barrier height when **3-opt** neighbours are also admissible at the threshold.

    Not a full {2-opt, 3-opt} graph walk (that graph is dense at n >= 8); this is
    the *one-step* test used by the BRIEF's "2-opt alone vs only under 3-opt"
    question: for each 2-opt cost level ``L``, a 3-opt move from a tour with
    ``c <= L`` reaching a tour with ``c <= L`` enlarges the connected components.
    The procedure: sweep levels; at each level activate 2-opt edges, then for
    every newly active tour scan its 3-opt neighbourhood and union any
    ``c <= L`` 3-opt neighbour; stop when ``a`` and ``b`` connect.
    """
    from tsp.routes.r5_a7.zero_gain import three_opt_zero_edges  # local import: heavy

    sp = space or _Space(D, families, max_seg)
    ca, cb = int(tourio.tour_cost(D, a)), int(tourio.tour_cost(D, b))
    va, vb = sp.key(a), sp.key(b)
    base = max(ca, cb)
    levels = np.unique(sp.costs)
    parent = list(range(len(sp.tours)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x, y):
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[rx] = ry

    active = np.zeros(len(sp.tours), dtype=bool)
    three_done = np.zeros(len(sp.tours), dtype=bool)
    for lv in levels:
        lv = int(lv)
        if lv < base:
            continue
        fresh = list(np.where(sp.costs == lv)[0])
        for v in fresh:
            active[v] = True
        for v in np.where(active)[0]:
            for w in sp.nbrs(int(v)):
                if active[w]:
                    union(int(v), w)
        if max_level is not None and lv > max_level:
            return None, None
        for v in np.where(active)[0]:
            if three_done[v] or sp.costs[v] > lv:
                continue
            three_done[v] = True
            for _, Tp in three_opt_zero_edges(D, sp.tours[int(v)]):
                w = sp.key(Tp)
                if sp.costs[w] <= lv:
                    union(int(v), w)
        if find(va) == find(vb):
            # height is the level at which they connect; a full 3-opt path is not
            # reconstructed here (kept for the follow-up block).
            return int(lv - base), None
    return None, None
