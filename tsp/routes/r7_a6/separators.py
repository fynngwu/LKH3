"""R7 A6 -- exact small-n optimum, vertex separators of the tour graph, boundary DP.

Public API (ROUND7_CHARTER.md §4; 1-based node ids, as in tourlib / harness):

    exact_optimum(inst)                  -> dict   Held-Karp O(n^2 2^n), n <= 14
    separator_profile(inst, tour, k=3)   -> dict   cut vertices, size-2/3 separators
                                                   of the tour's kNN graph (k=5)
    boundary_dp(inst, tour, sep, frags)  -> dict   exact best pairing of boundary
                                                   ports across the components

Conventions
-----------
Graph.  ``G = (V, E)``, ``E = edges of the given tour  U  symmetrised 5-NN
edges``; distances from the official matrix (``tourlib.dmat``, asserted
symmetric).

Separator.  ``S`` separates parts ``P_1..P_q`` (``q >= 2``, disjoint, no edge
between them, ``|P_i| >= n / PART_DEN``) when every path between two parts meets
``S``.  ``separator_profile`` returns the minimum-size separator and, for
``<= k``, every graded-minimal one admitting such parts (a part may be a union
of components of ``G - S``; the literal one-component reading is reported too).

boundary_dp.  Exact best pairing of boundary ports: each fragment is placed as
one contiguous block with either orientation, blocks are ordered.  Every fragment
has a port in the separator (or is a component singleton), so every tour of the
instance is exactly one such arrangement -- no tour is excluded (contrast
X5-A6-001, where the locked edges were interior).  Costs via
``tourlib.arrangement_cost_identity``; the winner is expanded and re-measured
with ``Instance.tour_length``.

Selftest: ``.venv/bin/python -m tsp.routes.r7_a6.separators --selftest``.
"""
from __future__ import annotations

import itertools
import math
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import tsp.harness as H  # noqa: E402
from tsp.routes.r7_common import tourlib as TL  # noqa: E402

RUNS = ROOT / "tsp" / "runs" / "r7_a6"
EXACT_DIR = RUNS / "exact"
INPUT_DIR = RUNS / "inputs"
RESULTS_DIR = RUNS / "results"

KNN_K = 5            # kNN degree of the graph separator_profile searches
PART_DEN = 10        # a part must have size >= n / PART_DEN
EXACT_MAX_N = 14     # exact_optimum guard


# ---------------------------------------------------------------------------
# graph helpers (0-based bool adjacency matrices)
# ---------------------------------------------------------------------------
def knn_adjacency(D: np.ndarray, k: int = KNN_K) -> np.ndarray:
    """Symmetrised k-nearest-neighbour adjacency."""
    n = D.shape[0]
    if n < 2:
        return np.zeros((n, n), dtype=bool)
    kk = min(k, n - 1)
    M = D.astype(np.int64, copy=True)
    np.fill_diagonal(M, np.iinfo(np.int64).max)
    idx = np.argpartition(M, kk - 1, axis=1)[:, :kk]
    adj = np.zeros((n, n), dtype=bool)
    adj[np.arange(n)[:, None], idx] = True
    return adj | adj.T


def tour_adjacency(tour, n: int) -> np.ndarray:
    t = [int(v) - 1 for v in tour]
    adj = np.zeros((n, n), dtype=bool)
    adj[t, np.roll(t, -1)] = True
    return adj | adj.T


def graph_adjacency(inst: H.Instance, tour, k: int = KNN_K,
                    D: np.ndarray | None = None) -> np.ndarray:
    """Adjacency of ``tour edges + symmetrised k-NN edges``."""
    D = TL.dmat(inst) if D is None else D
    n = D.shape[0]
    return knn_adjacency(D, k) | tour_adjacency(tour, n)


def components(adj: np.ndarray, alive: np.ndarray) -> list[list[int]]:
    """Connected components of ``adj`` restricted to the vertex set ``alive``."""
    n = adj.shape[0]
    seen = np.zeros(n, dtype=bool)
    out: list[list[int]] = []
    for s in np.nonzero(alive)[0]:
        s = int(s)
        if seen[s]:
            continue
        seen[s] = True
        stack = [s]
        comp = []
        while stack:
            v = stack.pop()
            comp.append(v)
            for u in np.nonzero(adj[v] & alive & ~seen)[0]:
                seen[int(u)] = True
                stack.append(int(u))
        out.append(sorted(comp))
    return out


def reachable(adj: np.ndarray, src: int, alive: np.ndarray) -> np.ndarray:
    """Vertices of ``alive`` reachable from ``src`` (``src`` must be alive)."""
    seen = np.zeros(adj.shape[0], dtype=bool)
    seen[src] = True
    stack = [src]
    while stack:
        v = stack.pop()
        for u in np.nonzero(adj[v] & alive & ~seen)[0]:
            seen[int(u)] = True
            stack.append(int(u))
    return seen


# ---------------------------------------------------------------------------
# 0. exact_optimum (Held-Karp): the small-n ground truth
# ---------------------------------------------------------------------------
_DBG = 0
def exact_optimum(inst: H.Instance) -> dict:
    global _DBG
    _DBG += 1
    """Held-Karp exact TSP optimum, ``O(n^2 2^n)`` time and ``O(n 2^n)`` memory.

    Node 1 is the fixed start.  ``dp[j, S]`` = cost of a path from node 1 that
    visits exactly the set ``S`` (bit ``b`` = node ``b + 2``) and ends at ``j``
    (``j`` in ``1..n-1``).  The tour is reconstructed and re-measured with
    ``Instance.tour_length`` -- an independent check of the DP value.
    """
    n = inst.n
    if n > EXACT_MAX_N:
        raise ValueError(f"exact_optimum: n={n} > {EXACT_MAX_N} (Held-Karp guard)")
    if n < 3:
        raise ValueError("exact_optimum: n < 3")
    D = np.asarray(TL.dmat(inst), dtype=np.int64)
    if not np.array_equal(D, D.T):
        raise ValueError(f"{inst.name}: distance matrix not symmetric")
    t0 = time.time()
    m = n - 1
    full = 1 << m
    INF = np.int64(1 << 60)
    dp = np.full((m, full), INF, dtype=np.int64)
    par = np.full((m, full), -1, dtype=np.int16)  # predecessor, keyed by j's state
    for b in range(m):
        dp[b, 1 << b] = D[0, b + 1]
    for S in range(1, full):
        col = dp[:, S]
        live = np.nonzero(col < INF)[0]
        if live.size == 0:
            continue
        eds = D[live + 1]                                   # (L, n)
        rest = full - 1 - S
        b = 0
        while rest:
            if rest & 1:
                tgt = S | (1 << b)
                cand = col[live] + eds[:, b + 1]
                k = int(np.argmin(cand))
                if cand[k] < dp[b, tgt]:
                    dp[b, tgt] = cand[k]
                    par[b, tgt] = int(live[k])
            rest >>= 1
            b += 1
    finals = dp[:, full - 1]
    last = int(np.argmin(finals))
    cost = int(finals[last])
    # ``order`` is the reversed path: the node just before closing to node 1
    # first, then its predecessor, ..., and the start (par == -1) last.
    order: list[int] = []
    S, j = full - 1, last
    while j >= 0:
        order.append(j)
        prev = int(par[j, S])   # predecessor in the state that ends at j
        S ^= 1 << j
        j = prev
    if S != 0 or order[-1] != 0:
        raise AssertionError(f"exact_optimum: broken parent chain (S={S}, order={order}, ncalls={_DBG})")
    tour = [1] + [v + 2 for v in reversed(order[:-1])]
    ok, length, note = H.check_tour(inst, tour)
    if not ok or length != cost:
        raise AssertionError(f"exact_optimum reconstruction failed ({note}): "
                             f"dp={cost} len={length}")
    return {"name": inst.name, "n": n, "cost": cost, "tour": tour,
            "dp_states": int((dp < INF).sum()),
            "wall_s": time.time() - t0, "verified": True}


# ---------------------------------------------------------------------------
# 1. separator enumeration
# ---------------------------------------------------------------------------
def _as_mask(idx) -> np.ndarray:
    return np.asarray(sorted(int(v) for v in idx), dtype=np.int64)


def _union(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return np.union1d(a, b) if a.size else b.copy()


def _diff(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return np.setdiff1d(a, b, assume_unique=True) if b.size else a.copy()


def _inter(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return np.intersect1d(a, b, assume_unique=True)


def _comps_of(adj: np.ndarray, vertices: np.ndarray) -> list[np.ndarray]:
    """Components of the subgraph induced by ``vertices``."""
    if vertices.size == 0:
        return []
    out = []
    for c in components(adj, np.isin(np.arange(adj.shape[0]), vertices)):
        out.append(np.asarray(c, dtype=np.int64))
    return out
def connects(adj: np.ndarray, X: np.ndarray, Y: np.ndarray, free: np.ndarray) -> bool:
    """Does the component of ``X`` in the induced subgraph ``free`` meet ``Y``?

    ``X`` and ``Y`` must be subsets of ``free``.
    """
    if X.size == 0 or Y.size == 0:
        return False
    seen = reachable(adj, int(X[0]), free)
    return bool(seen[Y].any())


def sep_components(adj: np.ndarray, S) -> list[tuple[int, ...]]:
    """Components of ``G - S`` as tuples of 0-based ids."""
    S = _as_mask(S)
    alive = np.ones(adj.shape[0], dtype=bool)
    alive[S] = False
    return [tuple(int(v) for v in c) for c in components(adj, alive)]


def _open_neighbours(adj: np.ndarray, a: np.ndarray) -> np.ndarray:
    """``N(a) \\ a`` as a sorted array."""
    if a.size == 0:
        return np.zeros(0, dtype=np.int64)
    nv = np.zeros(adj.shape[0], dtype=bool)
    nv[a] = adj[a].any(axis=1)
    nv[a] = False
    return np.nonzero(nv)[0]


def minimal_separators(adj: np.ndarray, s: int, k: int) -> list[tuple[int, ...]]:
    """Every minimal ``s``-separator ``S`` of size <= ``k`` (0-based sorted tuples).

    ``S`` is an ``s``-separator when some component of ``G - S`` misses ``s``.
    Candidates lie in the closed neighbourhood ``AS(s) = {s} U N(s)``.

    Enumeration = publishers' algorithm, variant E (Berry, Pogorelcnik & Simonet
    2003).  ``a`` holds ``s``; ``a`` is *minimal* when ``s`` reaches every
    component of ``a`` and ``b`` (vertices of ``a - s`` with a neighbour outside
    ``a``) is an ``s``-separator.  A marker adds one vertex ``x in b`` with
    ``x`` not adjacent to ``s`` (E-simple) or one atomic token -- a component of
    ``G - a - s``, or a single vertex of a component that meets ``b``.  ``b`` is
    recomputed exactly after every marker, so ``a``-minimality is verified rather
    than assumed.  The publisher argument gives that each state is reached from
    exactly one sequence of markers, hence (together with the size bound
    ``|b| >= |a - s| + 1``) the state count is bounded.

    Cross-checked in ``selftest`` against ``extremal_separators`` (a different
    algorithm that returns *all* extremal separators, not only the ones with
    ``s ~ S``).
    """
    n = adj.shape[0]
    verts = np.arange(n, dtype=np.int64)
    s_arr = np.array([s], dtype=np.int64)

    def state(a: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Return ``(b, comps_of_G_minus_a_without_s, tokens)`` for ``a``.

        ``tokens`` is empty exactly when ``a`` is not minimal."""
        a_in = np.isin(verts, a)
        b = _open_neighbours(adj, a[a != s])
        free = ~a_in & (verts != s)
        comps = [np.asarray(c, dtype=np.int64) for c in components(adj, free)]
        # maximality: every component of a (besides s) has a neighbour outside a
        # computed by construction of b: a component of a not meeting b would
        # make `a` non-minimal
        if not _a_connects(b, adj, verts, a_in):
            return b, comps, []
        return b, comps, comps

    def _a_connects(b, adj, verts, a_in) -> bool:
        """Minimality: every component of ``a`` must meet ``b`` (BFS inside ``a``)."""
        seen = np.zeros(adj.shape[0], dtype=bool)
        bs = np.zeros(adj.shape[0], dtype=bool)
        bs[b] = True
        for v in np.nonzero(a_in)[0]:
            if seen[v]:
                continue
            comp = reachable(adj, int(v), a_in)
            seen |= comp
            if not (bs & comp).any():
                return False
        return True

    found: list[tuple[int, ...]] = []
    seen_states: set[tuple[int, ...]] = set()
    stack: list[np.ndarray] = [s_arr.copy()]
    while stack:
        a = stack.pop()
        key = tuple(int(v) for v in a)
        if key in seen_states:
            continue
        seen_states.add(key)
        b, comps, tokens = state(a)
        if not tokens:
            continue
        found.append(tuple(int(v) for v in b))
        if b.size + 1 > k:
            continue
        aset = np.isin(verts, a)
        free = ~aset & (verts != s)
        for x in b:
            if not adj[s, int(x)]:
                stack.append(_union(a, np.int64(int(x))))
        for comp in comps:
            if connects(adj, b, comp, free):
                if comp.size == 1:
                    stack.append(_union(a, comp))
                else:
                    for v in comp:
                        stack.append(_union(a, np.int64(int(v))))
    return found


def extremal_separators(adj: np.ndarray, k: int) -> list[tuple[int, ...]]:
    """Every *extremal* separator of size <= ``k`` (0-based sorted tuples).

    ``S`` is extremal when ``S = N(A)`` for a side ``A`` that is a union of
    components of ``G - S`` and is maximal on its side (``S = N(A)``).  A
    minimum separator is extremal; an ``s``-separator is extremal iff it is a
    maximal ``s``-separator.

    Algorithm (naive iterator, no pruning): start from ``{v}`` and repeatedly
    add every component of ``G - A`` that ``A``'s neighbourhood does not touch;
    the fixpoint satisfies ``S = N(A)`` and is maximal on its side.  Every
    extremal separator is reached from some ``{v}`` in its side (adding
    components never leaves the side of a separator) and the fixpoint is
    independent of the order, so the set returned is complete for the pairs
    whose side contains a singleton start.
    """
    n = adj.shape[0]
    verts = np.arange(n, dtype=np.int64)
    if len(components(adj, np.ones(n, dtype=bool))) > 1:
        return [tuple()]
    out: set[tuple[int, ...]] = set()
    for v0 in range(n):
        a = np.array([v0], dtype=np.int64)
        alter = True
        while alter:
            alter = False
            ina = np.isin(verts, a)
            nv = np.zeros(n, dtype=bool)
            nv[a] = adj[a].any(axis=1)
            nv[ina] = False
            for comp in components(adj, ~ina):
                comp = np.asarray(comp, dtype=np.int64)
                if comp.size and not nv[comp].any():
                    a = _union(a, comp)
                    alter = True
        ina = np.isin(verts, a)
        nv = np.zeros(n, dtype=bool)
        nv[a] = adj[a].any(axis=1)
        nv[ina] = False
        S = np.nonzero(nv)[0]
        if S.size <= k:
            out.add(tuple(int(v) for v in S))
    return sorted(out)
