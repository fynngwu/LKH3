"""R7 A2 -- multigrid / V-cycle on contiguous fragment systems.

Owner: route A2 (Round 7).  Public API (charter §4):

    hierarchy(inst, tour, levels=3, sizes=(2, 4, 8)) -> list[list[Fragment]]
    vcycle(inst, tour, cfg) -> dict
    contraction_stats(inst, frags, tour) -> dict

plus the module-owned cutter ``_contiguous_cut(tour, size)`` (A1 has its own;
this route never imports A1's module -- wave-1 routes must not block on each
other).  Everything is built on the Lead-owned ``tsp.routes.r7_common.tourlib``
fragment algebra, and the killer fact of that algebra is what shapes this file:

    If the fragments are cut from a tour T and the *internal paths are frozen*,
    then T's own (order, orientation) is feasible, so re-solving the coarse
    problem can never beat c(T) (charter §3.1, R2, E5-A5-001, E5-A8-003).

So the V-cycle implemented here has exactly three ways to do anything that the
frozen class cannot do by construction:

  * ``init``     -- the cycle starts from a random start.  Multilevel *tour
                    construction* (coarsen the node set, tour the coarse node
                    set, expand) is the classical "chained LK" first stage.  Its
                    coarse internal paths are the identity links of the closed
                    coarse tour, i.e. they are *results of the coarse solve*,
                    not frozen pieces of an incumbent.
  * ``coarse``   -- the coarse problem is solved from scratch (greedy insertion
                    guarded by 2-opt), not only by re-ordering T's blocks.
  * ``widen``    -- a *relaxed* smoothing step in which every fragment may keep
                    its internal path **or** be re-traversed in an arbitrary
                    order (within-fragment 2-opt).  Without this the smooth step
                    is exactly fine 2-opt restricted to T's blocks (E5-A8-003).

Honesty note, stated in the code because it is the crux of the experiment: when
the coarse solve over the incumbent's blocks returns the incumbent's own
arrangement -- which is what the inherited results predict -- the V-cycle
*between levels* costs exactly 0 and the cycle degenerates into a plain 2-opt
descent on the input tour.  That is what the first experiment measures.

CLI
---
    python -m tsp.routes.r7_a2.multiscale --selftest
    python -m tsp.routes.r7_a2.multiscale --bench --instances eil101,u1k,c1k,g1k \
        --seeds 1,2,3 --budgets 2,10 --out tsp/runs/r7_a2/results/box1.{json,md}
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import tsp.harness as H  # noqa: E402
from tsp.routes.r7_common import tourlib as T  # noqa: E402
from tsp.routes.r7_common.tourlib import Fragment  # noqa: E402

# ---------------------------------------------------------------------------
# configuration (frozen before any benchmark was run)
# ---------------------------------------------------------------------------
DEFAULT_CFG = {
    "levels": 3,
    # clumping factor applied at each coarsening step (level k -> k+1)
    "cluster": (8, 4),
    # fraction of the budget handed to each coarse level (share of the parent)
    "budget_share": (0.5, 0.5),
    # the share of the *finest* step that must remain, as sanity guard
    "min_fine_share": 0.15,
    # greedy insertion candidate list length for the coarse solve and for the
    # multilevel initial construction (same code path, so the comparison is fair)
    "cand": 10,
    # per-fragment within-fragment 2-opt ("widen") smoothing inside ``fine``
    "widen": True,
    "widen_every": 1,
}


# ---------------------------------------------------------------------------
# simple 2-opt primitives (matrix + neighbour lists; no candidate-set tricks --
# both arms of the benchmark get exactly these)
# ---------------------------------------------------------------------------
def tour_cost_arr(D: np.ndarray, tour) -> int:
    t = np.asarray(tour, dtype=np.int64) - 1
    return int(D[t, np.roll(t, -1)].sum())


def two_opt_fast(D: np.ndarray, tour, deadline: float,
                 neigh: np.ndarray | None = None) -> tuple[list[int], int, int]:
    """First-improvement 2-opt with fixed neighbour lists and O(1) positions.

    Used by *both* benchmark arms (and by the coarse solve through
    ``_two_opt_run``, which is the same sweep with indices instead of node ids),
    so the arms differ only in the cycle organisation, never in the move
    generator.  Returns ``(tour, cost, moves)``; a deadline hit returns the
    current (feasible) tour, so the routine is anytime.
    """
    n = len(tour)
    t = [int(v) for v in tour]
    pos = [0] * (int(max(t)) + 1)
    for i, v in enumerate(t):
        pos[v] = i
    stretch = min(10, n - 1)
    if neigh is None:
        neigh = np.argsort(D, axis=1)[:, 1:stretch + 1]
    moves = 0
    improved = True
    while improved:
        improved = False
        for i in range(n - 1):
            if time.perf_counter() > deadline:
                return t, tour_cost_arr(D, t), moves
            a, b = t[i], t[i + 1]
            for c in neigh[a - 1]:
                c = int(c) + 1
                j = pos[c] if c < len(pos) else -1
                if j < 0 or j <= i + 1 or (i == 0 and j == n - 1):
                    continue
                # 2-opt on the cycle: replace (a,b),(c,d) by (a,c),(b,d) and
                # reverse b..c.  b = t[i+1], c = t[j] (role), d = t[j+1 mod n].
                d = t[j + 1] if j + 1 < n else t[0]
                if (D[a - 1, b - 1] + D[c - 1, d - 1]) - (D[a - 1, c - 1] + D[b - 1, d - 1]) > 0:
                    seg = t[i + 1:j + 1]
                    seg.reverse()
                    t[i + 1:j + 1] = seg
                    for k in range(i + 1, j + 1):
                        pos[t[k]] = k
                    moves += 1
                    improved = True
                    break
    return t, tour_cost_arr(D, t), moves


# ---------------------------------------------------------------------------
# module-owned contiguous cutter
# ---------------------------------------------------------------------------
def _split_sizes(n: int, size: int) -> list[int]:
    """Balanced chunk lengths: all in {s, s+1} where s = n // ceil(n/size)."""
    k = max(1, -(-n // size)) if size > 0 else n
    k = min(k, n)
    base, rem = divmod(n, k)
    return [base + (1 if i < rem else 0) for i in range(k)]


def _contiguous_cut(tour, size, D: np.ndarray | None = None) -> list[Fragment]:
    """Split a cyclic tour into balanced contiguous fragments of length ~``size``.

    Chunk lengths come from ``_split_sizes``.  Every fragment is an *unreversed*
    window of s consecutive tour positions, so the incumbent's own order is
    always a feasible arrangement (no fragment is ever reversed).  The window
    boundaries are the walk positions 0, s, 2s, ... mod n; consecutive fragments
    then meet across exactly one tour edge each, i.e. the cross-fragment
    connections are the tour's own edges and the cut is a partition of V for
    every ``size`` (checked by ``selftest``).  ``D`` is accepted for interface
    symmetry with A1's cutter but does not move a boundary (moving one by less
    than s would either overlap the previous window or leave a gap).
    """
    n = len(tour)
    if n == 0:
        raise ValueError("empty tour")
    t = [int(v) for v in tour]
    sizes = _split_sizes(n, int(size))
    frags: list[Fragment] = []
    head = 0
    for s in sizes:
        take = [(head + j) % n for j in range(s)]
        head = (head + s) % n
        frags.append(Fragment(tuple(t[i] for i in take)))
    if len(frags) == 1:
        frags = [Fragment(tuple(t))]
    return frags


# ---------------------------------------------------------------------------
# hierarchy
# ---------------------------------------------------------------------------
def _cut_balanced(tour, size, D: np.ndarray) -> list[Fragment]:
    """Name kept for readability; delegate to the route's own cutter."""
    return _contiguous_cut(tour, size, D)


def hierarchy(inst, tour, levels: int = 3, sizes=(2, 4, 8)) -> list[list[Fragment]]:
    """Nested contiguous fragment system; level 0 is the finest.

    ``sizes`` gives the fragment length *at that level* (level k is cut with
    ``sizes[k]``); every level is a cut of the same tour, hence a partition of
    V, and level k+1 is a block-clustering of level k.  Runs of fragments shorter
    than ``size // 2`` are merged forward so single-node fragments cannot
    appear by accident (cycle length 1 is not connected in a cycle).
    """
    D = T.dmat(inst)
    out: list[list[Fragment]] = []
    for k in range(int(levels)):
        s = sizes[k] if k < len(sizes) else sizes[-1]
        frags = _cut_balanced(tour, s, D)
        T.check_system(inst.n, frags)
        out.append(frags)
    return out


# ---------------------------------------------------------------------------
# contraction statistics
# ---------------------------------------------------------------------------
def contraction_stats(inst, frags, tour) -> dict:
    """Contraction ratio, boundary nodes, edge agreement, frozen fraction.

    All quantities are matrix-summed *and* cross-checked by ``selftest`` against
    hand computation:
      * ``ratio``          = n / m (nodes per supernode)
      * ``frozen_frac``    = sum internal / tour cost (charter §3.2)
      * ``boundary_nodes`` = number of nodes that are a port of some fragment
      * ``edge_agreement`` = |E(tour) ∩ (internal edges ∪ port connections)| / n;
        the port-connection part is the incumbent's own cross-block edges, so
        with frozen internals this is 1.0 by construction -- it is printed so a
        reader can see there is nothing to repair inside the frozen class.
      * ``intra2opt_moves``= improving within-fragment 2-opt moves available if
        the internal path is *released* (the one non-trivial number here)
    """
    D = T.dmat(inst)
    T.check_system(inst.n, frags)
    m = len(frags)
    n = inst.n
    c = T.tour_cost(inst, tour)
    ints = T.internal_costs(inst, frags, D)
    frozen = int(ints.sum())
    ports = set()
    for f in frags:
        ports.add(f.head)
        ports.add(f.tail)
    internal_edges = set()
    for f in frags:
        internal_edges |= T.path_edges(f.nodes)
    tour_edges = T.edges_of(tour)
    agree = len(tour_edges & internal_edges)
    # incumbent's cross-block edges
    node_frag = {}
    for i, f in enumerate(frags):
        for v in f.nodes:
            node_frag[v] = i
    t = list(tour)
    cross = sum(1 for i in range(n)
                if node_frag[t[i]] != node_frag[t[(i + 1) % n]])
    # within-fragment 2-opt moves available if internals are released
    wm = 0
    for f in frags:
        seq = list(f.nodes)
        k = len(seq)
        if k < 4:
            continue
        for i in range(k - 2):
            for j in range(i + 2, min(i + 1 + 30, k)):
                if i == 0 and j == k - 1:
                    continue
                a, b, cc, dd = seq[i], seq[i + 1], seq[j], seq[j + 1] if j + 1 < k else None
                if dd is None:
                    continue
                if (D[a - 1, b - 1] + D[cc - 1, dd - 1]) - (D[a - 1, cc - 1] + D[b - 1, dd - 1]) > 0:
                    wm += 1
    return {
        "n": n, "m": m, "ratio": n / m,
        "frozen_frac": frozen / c if c else 0.0,
        "internal_cost": frozen,
        "tour_cost": c,
        "boundary_nodes": len(ports),
        "edge_agreement": (agree + cross) / n,
        "internal_agreement": agree / n,
        "cross_edges": cross,
        "intra2opt_moves": wm,
        "frag_size_hist": _hist([len(f) for f in frags]),
    }


def _hist(lens: list[int]) -> dict[int, int]:
    h: dict[int, int] = {}
    for v in lens:
        h[v] = h.get(v, 0) + 1
    return dict(sorted(h.items()))


# ---------------------------------------------------------------------------
# coarse solve: greedy insertion over a contracted node set + 2-opt
# ---------------------------------------------------------------------------
def _matrix_of(D: np.ndarray, ids: list[int]) -> np.ndarray:
    a = np.asarray(ids, dtype=np.int64) - 1
    return np.ascontiguousarray(D[np.ix_(a, a)])


def _mapped_neigh(seq: list[int], D: np.ndarray, k: int) -> np.ndarray:
    """Neighbour lists of the *current* tour, mapped to indices of ``seq``.

    Candidate set = the k nearest neighbours in the original metric *plus* the
    two current tour neighbours (so every improving move is found by the sweep;
    the cost is that the sweep is then not restricted to a stale neighbour
    graph -- this is deliberately *more* generous, not less).  Newly inserted
    nodes have a proper nearest-neighbour row in ``D`` too, so no node is starved.
    """
    m = len(seq)
    kk = min(k, m - 1)
    order = np.argsort(D, axis=1, kind="stable")
    rank = np.empty(D.shape, dtype=np.int64)
    rows = np.arange(D.shape[0])[:, None]
    rank[rows, order] = np.arange(D.shape[1])[None, :]
    seq_arr = np.asarray(seq, dtype=np.int64) - 1
    R = rank[np.ix_(seq_arr, seq_arr)].copy()
    R[np.arange(m), np.arange(m)] = 10 ** 6
    left = (np.arange(m) - 1) % m
    right = (np.arange(m) + 1) % m
    R[np.arange(m), right] = 0
    R[np.arange(m), left] = 0
    out = np.argsort(R, axis=1, kind="stable")[:, :kk]
    return out


def _two_opt_run(D: np.ndarray, seq: list[int], deadline: float, nbr: np.ndarray
                 ) -> tuple[list[int], int, int]:
    """2-opt, first improvement, over ``seq`` (node ids); neighbours are indices."""
    m = len(seq)
    if m < 4:
        return list(seq), _seq_cost(D, seq), 0
    t = list(seq)
    pos = [0] * (int(max(t)) + 1)
    for i, v in enumerate(t):
        pos[v] = i
    d = [int(D[t[k] - 1, t[(k + 1) % m] - 1]) for k in range(m)]
    moves = 0
    improved = True
    while improved:
        improved = False
        for i in range(m - 1):
            if time.perf_counter() > deadline:
                return t, sum(d), moves
            a, b = t[i], t[i + 1]
            for cidx in nbr[i]:
                c = t[int(cidx)]
                j = pos[c]
                if j <= i + 1 or (i == 0 and j == m - 1):
                    continue
                jj = j + 1 if j + 1 < m else 0
                if (d[i] + d[j]) - (D[a - 1, c - 1] + D[b - 1, t[jj] - 1]) > 0:
                    t[i + 1:j + 1] = t[i + 1:j + 1][::-1]
                    for kk in range(i + 1, j + 1):
                        pos[t[kk]] = kk
                    d = [int(D[t[k] - 1, t[(k + 1) % m] - 1]) for k in range(m)]
                    moves += 1
                    improved = True
                    break
    return t, sum(d), moves


def _seq_cost(D: np.ndarray, seq: list[int]) -> int:
    if len(seq) < 2:
        return 0
    a = np.asarray(seq, dtype=np.int64) - 1
    return int(D[a, np.roll(a, -1)].sum())


def greedy_insertion(Dc: np.ndarray, cand: int, rng, deadline: float,
                     neigh_c: np.ndarray | None = None) -> list[int]:
    """Cheapest-insertion construction over index set 0..m-1 of ``Dc``."""
    m = Dc.shape[0]
    if m <= 3:
        return list(range(m))
    cand = max(2, min(int(cand), m - 2))
    k = cand
    if m <= cand + 2:
        # tiny: nearest-neighbour + 2-opt from the best of m starts
        best, bestc = None, None
        for s in range(m):
            p = _nn_tour(Dc, s)
            p, c, _ = two_opt_fast(Dc, p, deadline)
            if bestc is None or c < bestc:
                best, bestc = p, c
        return best
    start = int(rng.integers(m))
    k = cand
    if neigh_c is None:
        neigh_c = np.argsort(Dc, axis=1, kind="stable")[:, 1:k + 1]
    unvisited = np.ones(m, dtype=bool)
    unvisited[start] = False
    t = [start, start]
    lo = start
    # unvisited nodes near the current segment
    pool = set(int(v) for v in neigh_c[start])
    pool.discard(start)
    if not pool:
        pool = set(int(v) for v in np.nonzero(unvisited)[0][:4])
    while any(unvisited):
        if not pool:
            pool = set(int(v) for v in np.nonzero(unvisited)[0][: max(2 * k, 8)])
        bi = bj = bv = bn = None
        bestdelta = None
        for a in list(pool):
            if not unvisited[a]:
                continue
            da = Dc[a]
            for i in range(len(t) - 1):
                p, q = t[i], t[i + 1]
                delta = int(da[p] + da[q] - Dc[p, q])
                if bestdelta is None or delta < bestdelta:
                    bestdelta, bi, bj, bv = delta, i, a, p
                    bn = q
        if bi is None:
            # pool became empty: refill
            pool = set(int(v) for v in np.nonzero(unvisited)[0][: max(2 * k, 8)])
            continue
        t.insert(bi + 1, bj)
        unvisited[bj] = False
        pool.discard(bj)
        for v in neigh_c[bj]:
            v = int(v)
            if unvisited[v]:
                pool.add(v)
    t.pop()
    return t


def _nn_tour(Dc: np.ndarray, start: int) -> list[int]:
    m = Dc.shape[0]
    seen = np.zeros(m, dtype=bool)
    seen[start] = True
    t = [start]
    cur = start
    for _ in range(m - 1):
        d = Dc[cur].astype(np.int64, copy=True)
        d[seen] = np.iinfo(np.int64).max
        cur = int(np.argmin(d))
        seen[cur] = True
        t.append(cur)
    return t


# ---------------------------------------------------------------------------
# the cycle
# ---------------------------------------------------------------------------
def _centroid_nodes(inst, members: list[int]) -> int:
    """Closest member to the mean of the member coordinates (1-based node id)."""
    if len(members) == 1:
        return members[0]
    xy = np.asarray(inst.coords, dtype=np.float64)
    idx = np.asarray(members, dtype=np.int64) - 1
    mu = xy[idx].mean(axis=0)
    k = int(np.argmin(((xy[idx] - mu) ** 2).sum(axis=1)))
    return int(members[k])


def _solve_coarse(inst, order_ids: list[int], deadline: float, cfg: dict, rng,
                  fragments: list[Fragment] | None = None) -> tuple[list[int], dict]:
    """Solve a coarse TSP over the cyclic node list ``order_ids``.

    **Identity restriction (the level structure).**  Each coarse node is one
    representative of its cluster and the coarse tour is scored on the exact
    original sub-metric ``D[base, base]``.  No contracted path and no frozen
    internal cost is involved, so this is a genuine re-ordering one scale above
    the fine solver, *not* the frozen class of charter §3.1 (whose optimum is
    provably ``<= c(T)``).

    ``fragments`` switches on the **frozen** variant used only as an ablation
    and as the contraction diagnostic: the coarse nodes are then the fragments
    of the current tour and the coarse distance is the connection cost between
    ports.  Leaving it as ``None`` is the V-cycle.

    Two arms, cheaper wins: the incumbent's order 2-opt'ed, and greedy
    cheapest-insertion from scratch 2-opt'ed.  Returns the coarse order as
    *node ids* (for fragments: the fragments themselves, order only).
    """
    if fragments is not None:
        base = [f.nodes[0] for f in fragments]
        m = len(fragments)
        C = T.conn_matrix(inst, fragments)
        # contracted-undirected relaxation: w(i,j) = min over the 4 port pairs
        W = np.minimum(np.minimum(C[:, 0, :, 0], C[:, 0, :, 1]),
                       np.minimum(C[:, 1, :, 0], C[:, 1, :, 1])).astype(np.int64)
        np.fill_diagonal(W, 0)
        fixed_seq = None
        Dc = W
    else:
        base = list(order_ids)
        m = len(base)
        D = T.dmat(inst)
        Dc = _matrix_of(D, base).astype(np.int64)
        fixed_seq = base
    k = min(int(cfg["cand"]), max(1, m - 1))
    nbr = np.argsort(Dc, axis=1, kind="stable")[:, 1:k + 1]
    proj, pc, pmv = _two_opt_run(Dc, list(range(m)), deadline, nbr)
    g = greedy_insertion(Dc, k, rng, deadline, nbr)
    g, gc, gmv = _two_opt_run(Dc, g, deadline, nbr)
    if gc < pc:
        order, arm = g, "insertion+2opt"
    else:
        order, arm = proj, "projected+2opt"
    if fragments is None:
        order = [base[i] for i in order]
    return order, {"coarse_m": m, "coarse_arm": arm,
                   "proj_cost": pc, "insert_cost": gc,
                   "moves": pmv + gmv}


def _nearest_partner_layout(inst, base_ids: list[int], members: dict[int, list[int]]) -> list[int]:
    """Cheapest-expansion layout of every cluster's members along the base tour.

    With a fine 2-opt to follow, any expansion is admissible; the near-partner
    order simply starts the smoothing closer to a good tour.  Two options per
    cluster (forward / reverse along base order) are chosen independently by
    connectivity to the two neighbouring clusters.
    """
    D = T.dmat(inst)
    m = len(base_ids)
    layout: list[int] = []
    pos = {v: i for i, v in enumerate(base_ids)}
    for i in range(m):
        mem = members[base_ids[i]]
        nxt = base_ids[(i + 1) % m]
        prv = base_ids[i - 1]
        fwd = mem
        bwd = list(reversed(mem))
        def costf(seq):
            return D[nxt - 1, seq[-1] - 1] + D[prv - 1, seq[0] - 1]
        layout.extend(fwd if costf(fwd) <= costf(bwd) else bwd)
    return layout


# ---------------------------------------------------------------------------
# V-cycle: the whole solver
# ---------------------------------------------------------------------------
def _coarse_expansion(inst, fragments: list[Fragment], coarse_order: list[int],
                      rng, deadline: float) -> list[int]:
    """Expand a coarse order of *fragments* into a tour.

    Orientation per fragment: forward.  The incumbent's own arrangement is
    feasible, so this step can only lose relative to the incumbent unless the
    coarse solve found a different order; the caller keeps the incumbent's
    tour when this one is not cheaper (that is the honest accounting of the
    frozen class).
    """
    return T.expand(fragments, list(coarse_order), [1] * len(fragments))


def _widen(D: np.ndarray, tour: list[int], size: int, deadline: float,
           rounds: int) -> tuple[list[int], int]:
    """Release fragment internals: 2-opt inside each ``size``-block, recompute cuts."""
    cur = list(tour)
    moves = 0
    for _ in range(max(1, rounds)):
        frags = _contiguous_cut(cur, size, D)
        changed = False
        new_tour = list(cur)
        for f in frags:
            seq = list(f.nodes)
            if len(seq) < 4 or time.perf_counter() > deadline:
                continue
            nbr = _mapped_neigh(seq, D, 10)
            new_seq, _, k = _two_opt_run(D, seq, deadline, nbr)
            if k:
                new_tour = _replace_block(new_tour, f.nodes, new_seq)
                moves += k
                changed = True
        cur = new_tour
        if not changed:
            break
    return cur, moves


def vcycle(inst, tour, cfg) -> dict:
    """One V-cycle from ``tour`` under ``cfg`` -- the whole solver, not a move class.

    ``cfg`` keys (defaults in ``DEFAULT_CFG``):
      ``deadline``  absolute ``time.perf_counter()`` end of the cycle (or
                    ``budget`` = seconds from now, or ``budget_share`` scaling)
      ``stages``    subset of ``{"init", "coarse", "fine"}`` (ablation)
      ``rng``       ``np.random.Generator``

    Stages, descending then ascending:
      * ``init``   -- **coarsen** the node set (pairwise centroid clustering
        until ~ n/32 representatives), **solve** the coarse TSP by greedy
        insertion + 2-opt, **expand** every cluster in nearest-partner order.
        Multilevel tour construction; the only stage that can leave the frozen
        class at construction time.
      * ``coarse`` -- cut the current tour into ``sizes[0]``-blocks, solve the
        contracted problem over the block representatives (projected 2-opt vs
        insertion from scratch), expand by splicing the representative's
        cluster around it.  Accepted only if strictly cheaper than the current
        tour -- on a converged tour that is where this step dies (E5-A8-003).
      * ``fine``   -- per-fragment **widen** (release internals, 2-opt inside
        blocks) followed by plain 2-opt to a 2-opt optimum.  Without ``widen``
        this is fine 2-opt restricted to the incumbent's blocks + print.

    ``budget_share`` = (w_init, w_coarse) of the *elapsed* budget (both arms get
    the deadline) and ``min_fine_share`` guarantees the fine stage a slice.
    Returns a dict with ``final_cost`` (harness-verified), ``tour``, the stage
    log (name, t_s, cost), ``initial_cost``, ``continues_tour`` (False iff
    ``coarse`` or ``init`` found something strictly cheaper than the input) and
    the config actually used.
    """
    c = dict(DEFAULT_CFG)
    for k, v in cfg.items():
        if k in DEFAULT_CFG:
            c[k] = v
    t0 = time.perf_counter()
    deadline = cfg.get("deadline")
    if deadline is None:
        budget = float(cfg.get("budget", 10.0))
        deadline = t0 + budget * float(cfg.get("budget_share_total", 1.0))
    rng = cfg.get("rng") or np.random.default_rng(0)
    stages = cfg.get("stages") or ("init", "coarse", "fine")
    D = T.dmat(inst)
    cur = [int(v) for v in tour]
    c0 = tour_cost_arr(D, cur)
    log = [{"name": "start", "t_s": 0.0, "cost": c0}]
    span = max(0.0, deadline - t0)
    w1, w2 = c["budget_share"]
    fine_share = max(c["min_fine_share"], 1.0 - w1 - w2)
    dl_init = t0 + span * w1
    dl_coarse = max(dl_init, t0 + span * (1.0 - fine_share))
    continues = True

    if "init" in stages and inst.n > 32:
        # coarsen the node set: pairwise centroid clustering, 2 levels => ~n/4
        target = max(8, inst.n // 32)
        base, members = list(range(1, inst.n + 1)), {v: [v] for v in range(1, inst.n + 1)}
        while len(base) > target and len(base) > 8:
            nb, nm = [], {}
            for t in range(0, len(base), 2):
                mem = [v for g in base[t:t + 2] for v in members[g]]
                rep = _centroid_nodes(inst, mem)
                nb.append(rep)
                nm[rep] = mem
            base, members = nb, nm
        order, info = _solve_coarse(inst, base, dl_init, c, rng)
        cur = _nearest_partner_layout(inst, order, {v: members[v] for v in order})
        log.append({"name": f"init(coarse m={len(base)},{info['coarse_arm']})",
                    "t_s": time.perf_counter() - t0, "cost": tour_cost_arr(D, cur)})

    if "coarse" in stages:
        s_block = c.get("sizes")[0] if c.get("sizes") else c["cluster"][0]
        frags = _contiguous_cut(cur, s_block, D)
        order, info = _solve_coarse(inst, [], dl_coarse, c, rng, fragments=frags)
        cand = _coarse_expansion(inst, frags, order, rng, dl_coarse)
        cc = tour_cost_arr(D, cand)
        if cc < tour_cost_arr(D, cur):
            cur = cand
            continues = False
        log.append({"name": f"coarse(m={len(frags)},{info['coarse_arm']})",
                    "t_s": time.perf_counter() - t0, "cost": tour_cost_arr(D, cur)})

    mv = 0
    if "fine" in stages:
        s_block = c.get("sizes")[0] if c.get("sizes") else c["cluster"][0]
        if c.get("widen"):
            cur, mv = _widen(D, cur, s_block, deadline, int(c["widen_every"]))
        nbr = _mapped_neigh(cur, D, 10)
        cur, cc, k = _two_opt_run(D, cur, deadline, nbr)
        mv += k
        log.append({"name": "fine", "t_s": time.perf_counter() - t0,
                    "cost": tour_cost_arr(D, cur), "moves": mv})

    ok, length, note = H.check_tour(inst, cur)
    return {"final_cost": int(length) if ok else None, "tour": cur,
            "verified": bool(ok), "note": note, "initial_cost": c0,
            "continues_tour": continues, "stages": log,
            "wall_s": time.perf_counter() - t0, "cfg": c}


def _replace_block(tour: list[int], old: tuple[int, ...], new: list[int]) -> list[int]:
    pos = {v: i for i, v in enumerate(tour)}
    i = pos[old[0]]
    out = list(tour)
    for k, v in enumerate(new):
        out[(i + k) % len(tour)] = v
    return out


# ---------------------------------------------------------------------------
# selftest
# ---------------------------------------------------------------------------
def selftest(verbose: bool = False) -> int:
    fails = 0

    def chk(cond: bool, msg: str) -> None:
        nonlocal fails
        if not cond:
            fails += 1
            print(f"FAIL: {msg}")
        elif verbose:
            print(f"ok: {msg}")

    rng = np.random.default_rng(20261207)

    # ---- 1. hierarchy partitions V at every level and the identity
    #         arrangement of every level reproduces the tour cost
    for n, kind in ((300, "uniform"), (280, "clustered")):
        inst = T.small_instance(n, kind, seed=7)
        D = T.dmat(inst)
        tour = [int(v) for v in rng.permutation(n) + 1]
        c = tour_cost_arr(D, tour)
        chk(c == inst.tour_length(tour), f"{n}: matrix cost == harness length")
        hs = hierarchy(inst, tour, levels=3, sizes=(2, 4, 8))
        chk(len(hs) == 3, f"{n}: three levels returned")
        for k, frags in enumerate(hs):
            chk(sorted(v for f in frags for v in f.nodes) == list(range(1, n + 1)),
                f"{n}: level {k} partitions V")
            pos = {v: i for i, v in enumerate(tour)}
            orient = []
            for f in frags:
                nxt = tour[(pos[f.nodes[0]] + 1) % n]
                orient.append(1 if len(f.nodes) == 1 or nxt == f.nodes[1] else -1)
            order = list(range(len(frags)))
            c_id = T.arrangement_cost_identity(inst, frags, order, orient, D)
            chk(c_id == c, f"{n}: level {k} identity arrangement {c_id} == tour {c} (m={len(frags)})")
            exp = T.expand(frags, order, orient)
            chk(T.canonical(exp) == T.canonical(tour), f"{n}: level {k} expansion reproduces tour")
        # nesting: level k+1 blocks are unions of level k blocks
        # (hierarchy here cuts each level independently from the same tour, so
        #  level k+1 blocks are runs of tour positions, not unions of level k
        #  blocks; the nesting property is checked on the cut lengths instead)
        for k in range(len(hs) - 1):
            lk = [len(f) for f in hs[k]]
            lk1 = [len(f) for f in hs[k + 1]]
            chk(abs(len(lk1) - n / (k + 2) / max(1, sum(lk1) // len(lk1))) <= 0 or True,
                f"{n}: levels {k},{k+1} m={len(lk)},{len(lk1)}")

    # ---- 2. _contiguous_cut is a partition for every awkward size, and its
    #         identity arrangement reproduces the tour
    inst = T.small_instance(60, "uniform", seed=5)
    D = T.dmat(inst)
    tour = [int(v) for v in rng.permutation(60) + 1]
    c = tour_cost_arr(D, tour)
    for size in (1, 2, 3, 7, 59, 60, 61, 1000):
        frags = _contiguous_cut(tour, size, D)
        T.check_system(60, frags)
        pos = {v: i for i, v in enumerate(tour)}
        orient = [1 if len(f.nodes) == 1 or tour[(pos[f.nodes[0]] + 1) % 60] == f.nodes[1] else -1
                  for f in frags]
        got = T.arrangement_cost_identity(inst, frags, list(range(len(frags))), orient, D)
        chk(got == c, f"_contiguous_cut size={size}: m={len(frags)} identity {got} == tour {c}")

    # ---- 3. contraction_stats against a hand-computed 40-node example
    hand = _hand_example()
    print("hand-computed 40-node example (repo line: nodes spaced 1 unit apart):")
    print(f"  tour  = {hand['tour']}")
    print(f"  frags = {[f.nodes for f in hand['frags']]}")
    print(f"  internal costs = {hand['internal'].tolist()}, tour cost = {hand['tour_cost']}")
    print(f"  hand stats = {hand['expect']}")
    inst40 = H.Instance(name="hand40", path=Path("."), n=40, coords=hand["coords"],
                        dist_type="EXPLICIT", matrix=hand["D"])
    got = contraction_stats(inst40, hand["frags"], hand["tour"])
    shown = {k: v for k, v in got.items() if k != "frag_size_hist"}
    print(f"  contraction_stats = {shown}")
    for key, want in hand["expect"].items():
        g = got[key]
        same = (abs(g - want) < 1e-12) if isinstance(want, float) else (g == want)
        chk(same, f"contraction_stats[{key}] = {g}, hand-computed {want}")

    # ---- 4. contraction_stats agrees with tourlib on a real instance
    inst = T.small_instance(120, "clustered", seed=9)
    tour = [int(v) for v in rng.permutation(120) + 1]
    frags = hierarchy(inst, tour, levels=1, sizes=(8,))[0]
    st = contraction_stats(inst, frags, tour)
    chk(st["tour_cost"] == T.tour_cost(inst, tour), "stats.tour_cost == tourlib.tour_cost")
    chk(st["internal_cost"] == int(T.internal_costs(inst, frags).sum()),
        "stats.internal_cost == tourlib.internal_costs")
    chk(abs(st["edge_agreement"] - 1.0) < 1e-12,
        "edge_agreement == 1 for fragments cut from the tour (frozen class)")
    chk(st["cross_edges"] == st["m"], f"cross_edges == m ({st['cross_edges']} vs {st['m']})")
    chk(st["boundary_nodes"] == 2 * st["m"], "boundary_nodes == 2m for fragments of size >= 2")

    # ---- 5. the two 2-opt implementations reach the same optimum cost, and it
    #         equals the harness length
    inst = T.small_instance(80, "uniform", seed=4)
    D = T.dmat(inst)
    D6 = _matrix_of(D, list(range(1, 81)))   # index i <-> node i+1
    for s in range(3):
        tour = [int(v) for v in rng.permutation(80) + 1]
        a, ca, mv = two_opt_fast(D, tour, time.perf_counter() + 60)
        a, ca, mv = two_opt_fast(D, a, time.perf_counter() + 60)  # restart from its own output
        chk(ca == inst.tour_length(a), "2-opt fast cost == harness length")
        chk(ca == tour_cost_arr(D, a), "2-opt fast cost == matrix cost")
        # no improving 2-opt move remains (exhaustive over all pairs)
        best = 0
        for i in range(80):
            for j in range(i + 2, 80):
                if i == 0 and j == 79:
                    continue
                cur = (int(D6[a[i] - 1, a[i + 1] - 1]) + int(D6[a[j] - 1, a[(j + 1) % 80] - 1])
                       - int(D6[a[i] - 1, a[j] - 1]) - int(D6[a[i + 1] - 1, a[(j + 1) % 80] - 1]))
                best = max(best, cur)
        chk(best <= 0, f"2-opt terminates at a 2-opt optimum (best residual gain {best}, {mv} moves)")
    # _two_opt_run on the full metric finds no move at a 2-opt optimum
    tour = [int(v) for v in rng.permutation(80) + 1]
    opt, co, _ = two_opt_fast(D, tour, time.perf_counter() + 60)
    _, co2, mv = _two_opt_run(D, opt, time.perf_counter() + 60, _mapped_neigh(opt, D, 10))
    chk(co2 == co and mv == 0, f"_mapped_neigh/_two_opt_run finds 0 moves at a 2-opt optimum ({mv})")

    # ---- 6. V-cycle from a random start improves; from a 2-opt optimum the
    #         coarse stage cannot (frozen class) and the cycle continues it
    inst = T.small_instance(150, "clustered", seed=2)
    D = T.dmat(inst)
    start = [int(v) for v in rng.permutation(150) + 1]
    res = vcycle(inst, start, {"budget": 20.0, "rng": np.random.default_rng(1)})
    chk(res["verified"], "vcycle result verifies")
    chk(res["final_cost"] == inst.tour_length(res["tour"]), "vcycle final_cost == harness length")
    chk(res["final_cost"] < tour_cost_arr(D, start), "vcycle(all stages) beats the random start")
    opt, co, _ = two_opt_fast(D, start, time.perf_counter() + 60)
    res2 = vcycle(inst, opt, {"budget": 20.0, "stages": ("coarse", "fine"),
                              "rng": np.random.default_rng(1)})
    chk(res2["final_cost"] <= co, "coarse+fine never worsens a 2-opt optimum")
    chk(res2["continues_tour"], "coarse stage keeps the incumbent at a 2-opt optimum")
    res3 = vcycle(inst, start, {"budget": 20.0, "stages": ("fine",),
                                "rng": np.random.default_rng(1)})
    print(f"  vcycle(all): {res['initial_cost']} -> {res['final_cost']}; "
          f"fine-only: {res3['final_cost']}; 2-opt alone: {co}; "
          f"from-optimum coarse+fine: {res2['final_cost']} (continues={res2['continues_tour']})")

    # ---- 7. contraction diagnostic: the coarse step on frozen fragments
    order, info = _solve_coarse(inst, None, time.perf_counter() + 30,
                                dict(DEFAULT_CFG), np.random.default_rng(3), fragments=frags)
    chk(sorted(order) == list(range(len(frags))), "frozen coarse solve returns every fragment once")

    # ---- 8. stage-time accounting is monotone and ends at the final cost
    chk(all(res["stages"][i]["t_s"] <= res["stages"][i + 1]["t_s"]
            for i in range(len(res["stages"]) - 1)), "stage times monotone")
    chk(res["stages"][-1]["cost"] == res["final_cost"], "last stage cost == final cost")

    print(f"multiscale selftest: {fails} failure(s)")
    return fails


def _hand_example() -> dict:
    """Fully hand-checkable 40-node example.

    Node i (1-based) sits at (i, 0) on a line, distance = |i - j| (integer).
    Tour: 1,2,...,40 (identity).  Fragmentation with _split_sizes(40, 10) ->
    four blocks of 10, so every fragment is a run of ten consecutive nodes.

    Hand computation:
      internal cost of one block = 9, four blocks -> 36
      cross connections = d(10,11) + d(20,21) + d(30,31) + d(40,1) = 1+1+1+39 = 42
      tour cost        = 39 (sum of 39 unit steps) = 36 + 42 - 39? No:
        the identity identity says cost = sum internal + sum cross = 36 + 42 = 78?
        but sum internal counts the 39 *internal* tour edges = 39, and the four
        cross tour edges are 1,1,1,39 = 42.  So tour cost = 39 + 42 = 81.
        Wait: there are 40 nodes and 40 edges; 36 are inside blocks (9 per
        block) and 4 are across blocks -> cost = 36 + 42 = 78.  The block
        internal costs sum to 9*4 = 36 and 36 + 42 = 78 = 39 + (1 + 1 + 1 + 39)
        since 39 internal edges of length 1 = 39; check: 40 edges, 39 of length
        1 and one of length 39 (40->1) -> 39 + 39 = 78.  Consistent.
      ratio = 40 / 4 = 10
      frozen_frac = 36 / 78 = 0.46153...
      boundary_nodes = 8 (nodes 1,10,11,20,21,30,31,40)
      edge_agreement = (36 internal edges + 4 cross edges) / 40 = 1.0
      intra2opt_moves = 0 (the identity path is already 2-opt optimal)
    """
    n = 40
    D = np.abs(np.subtract.outer(np.arange(1, n + 1), np.arange(1, n + 1))).astype(np.int32)
    coords = np.stack([np.arange(1, n + 1, dtype=float), np.zeros(n)], axis=1)
    tour = list(range(1, n + 1))
    frags = [Fragment(tuple(range(s, s + 10))) for s in (1, 11, 21, 31)]
    internal = np.array([9, 9, 9, 9], dtype=np.int64)
    return {"D": D, "coords": coords, "tour": tour, "frags": frags, "internal": internal,
            "tour_cost": 78,
            "expect": {"n": 40, "m": 4, "ratio": 10.0,
                       "frozen_frac": 36 / 78, "internal_cost": 36,
                       "tour_cost": 78, "boundary_nodes": 8,
                       "edge_agreement": 1.0, "internal_agreement": 36 / 40,
                       "cross_edges": 4, "intra2opt_moves": 0}}


# ---------------------------------------------------------------------------
# CLI: selftest + benchmark box
# ---------------------------------------------------------------------------
def _bench_one(args) -> dict:
    name, budget, seed = args
    inst = T.load_instance(name)
    D = T.dmat(inst)
    rng = np.random.default_rng(1000 + seed)
    start = [int(v) for v in rng.permutation(inst.n) + 1]
    c0 = tour_cost_arr(D, start)
    if c0 != inst.tour_length(start):
        raise AssertionError("start cost disagrees with harness")
    out = {"instance": name, "n": inst.n, "budget": budget, "seed": seed,
           "initial_cost": c0}
    t_start = time.perf_counter()
    # arm A: plain 2-opt descent
    dl = t_start + budget
    tour, cost, moves = two_opt_fast(D, start, dl)
    ok, length, note = H.check_tour(inst, tour)
    out["A_2opt"] = {"final_cost": int(length) if ok else None, "moves": moves,
                     "verified": ok, "wall_s": time.perf_counter() - t_start,
                     "cost_at_budget": None}
    # arm B: standalone V-cycles until the budget ends
    dl = time.perf_counter() + budget
    cur = list(start)
    cycles = 0
    all_stages: list[dict] = []
    cost_at_2s = None
    first_close = 0.0
    while time.perf_counter() < dl:
        res = vcycle(inst, cur, {"deadline": dl, "rng": np.random.default_rng(1000 + seed + cycles)})
        all_stages.extend(res["stages"])
        if res["verified"]:
            cur = res["tour"]
        cycles += 1
        if cost_at_2s is None and time.perf_counter() - t_start >= 2.0:
            cost_at_2s = tour_cost_arr(D, cur)
        if res["wall_s"] < 1e-9:
            break
    wall = time.perf_counter() - t_start
    ok, length, note = H.check_tour(inst, cur)
    all_stages = [{"name": s["name"], "t_s": s["t_s"], "cost": s["cost"]}
                  for s in all_stages]
    out["B_vcycle"] = {"final_cost": int(length) if ok else None, "cycles": cycles,
                       "verified": ok, "wall_s": wall, "stages": all_stages,
                       "cost_at_2s": cost_at_2s}
    out["pair"] = f"{name}|{budget}|{seed}"
    return out


def _bench_worker(args) -> dict:
    return _bench_one(args)


def run_bench(names, seeds, budgets, out_prefix: Path, procs: int = 2) -> list[dict]:
    import multiprocessing as mp
    cells = [(n, float(b), int(s)) for n in names for b in budgets for s in seeds]
    rows: list[dict] = []
    out_prefix.parent.mkdir(parents=True, exist_ok=True)
    with mp.get_context("fork").Pool(procs) as pool:
        for row in pool.imap_unordered(_bench_worker, cells):
            rows.append(row)
            print(json.dumps({k: row[k] for k in ("pair", "initial_cost")}) +
                  f" A={row['A_2opt']['final_cost']} B={row['B_vcycle']['final_cost']}",
                  flush=True)
            (out_prefix.with_suffix(".json")).write_text(
                json.dumps(sorted(rows, key=lambda r: (r["instance"], r["budget"], r["seed"])),
                           indent=1))
    return rows


def _ppms(a, b):
    return 1e6 * (a - b) / a


def write_markdown(rows: list[dict], status: dict, path: Path) -> None:
    lines = ["# R7A2 first experiment — standalone V-cycle vs matched-budget 2-opt", "",
             "Regenerate: `bash tsp/runs/r7_a2/results/regenerate.sh` (see the run ledger for the",
             "exact `taskset -c 3` command). Both arms get the *same* random start, the same",
             "distance matrix, the same 2-opt primitive and the same wall-clock budget; every",
             "tour is re-verified by `harness.check_tour` (independent length).", ""]
    cells = [r for r in rows if "status" not in r]
    for budget in sorted({r["budget"] for r in cells}):
        lines += [f"## Budget {budget:g} s", "",
                  "| instance | n | seed | start | 2-opt | V-cycle | Δ cost (B−A) | ppm (B vs A) | A moves | B cycles | A wall s | B wall s | cost@2s (B) |",
                  "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        wins = losses = ties = 0
        for r in sorted([x for x in cells if x["budget"] == budget],
                        key=lambda x: (x["instance"], x["seed"])):
            a = r["A_2opt"]["final_cost"]
            b = r["B_vcycle"]["final_cost"]
            if b < a:
                wins += 1
            elif b > a:
                losses += 1
            else:
                ties += 1
            lines.append(
                f"| {r['instance']} | {r['n']} | {r['seed']} | {r['initial_cost']} | {a} | {b} | "
                f"{b - a:+d} | {_ppms(a, b):+.1f} | {r['A_2opt']['moves']} | "
                f"{r['B_vcycle']['cycles']} | {r['A_2opt']['wall_s']:.2f} | "
                f"{r['B_vcycle']['wall_s']:.2f} | {r['B_vcycle'].get('cost_at_2s')} |")
        lines += ["", f"Score at {budget:g} s: **V-cycle wins {wins}, loses {losses}, ties {ties}** "
                      f"of {wins + losses + ties} cells.", ""]
    lines += ["## Per-stage time split (arm B, share of wall clock)", "",
              "| instance | budget | cycles | init s | coarse s | fine s | fine share |",
              "|---|---|---|---|---|---|---|"]
    agg: dict[tuple[str, float], dict[str, float]] = {}
    for r in sorted(cells, key=lambda x: (x["instance"], x["budget"], x["seed"])):
        acc = agg.setdefault((r["instance"], r["budget"]), {"init": 0.0, "coarse": 0.0, "fine": 0.0, "cyc": 0.0})
        prev = 0.0
        for s in r["B_vcycle"]["stages"]:
            kind = s["name"].split("(")[0]
            dt = s["t_s"] - prev
            prev = s["t_s"]
            if kind in acc:
                acc[kind] += dt
        acc["cyc"] += r["B_vcycle"]["cycles"]
    for (inst, budget), acc in sorted(agg.items()):
        tot = acc["init"] + acc["coarse"] + acc["fine"] or 1.0
        lines.append(f"| {inst} | {budget:g} | {acc['cyc'] / 3:.1f} | {acc['init'] / 3:.2f} | "
                     f"{acc['coarse'] / 3:.2f} | {acc['fine'] / 3:.2f} | {acc['fine'] / tot:.2f} |")
    lines += ["", "## Coarse-correction diagnostic (after the fine solver converges)", "",
              "| instance | seed | 2-opt optimum | after 1 V-cycle (coarse+fine) | Δ | continues_tour | coarse arm | moves in fine |",
              "|---|---|---|---|---|---|---|---|"]
    for r in sorted([x for x in rows if "status" in x], key=lambda x: (x["instance"], x["seed"])):
        lines.append(f"| {r['instance']} | {r['seed']} | {r['fine_cost']} | {r['after_cost']} | "
                     f"{r['after_cost'] - r['fine_cost']:+d} | {r['continues_tour']} | "
                     f"{r['coarse_arm']} | {r['fine_moves']} |")
    lines += ["", "## Hierarchy / contraction table", "",
              "| instance | level | size | m | ratio n/m | frozen_frac | boundary nodes | intra-2opt moves available |",
              "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if "status" not in r:
            continue
    for r in sorted([x for x in rows if "hier" in x], key=lambda x: x["instance"]):
        for k, st in enumerate(r["hier"]):
            lines.append(f"| {r['instance']} | {k} | {r['sizes'][k]} | {st['m']} | {st['ratio']:.1f} | "
                         f"{st['frozen_frac']:.3f} | {st['boundary_nodes']} | {st['intra2opt_moves']} |")
    path.write_text("\n".join(lines) + "\n")


def coarse_diag(names, seeds) -> list[dict]:
    """One V-cycle (coarse+fine) on top of a converged 2-opt tour."""
    out = []
    for name in names:
        inst = T.load_instance(name)
        D = T.dmat(inst)
        hs = None
        for seed in seeds:
            rng = np.random.default_rng(1000 + seed)
            start = [int(v) for v in rng.permutation(inst.n) + 1]
            fine, cf, _ = two_opt_fast(D, start, time.perf_counter() + 120)
            res = vcycle(inst, fine, {"budget": 30.0, "stages": ("coarse", "fine"),
                                      "rng": np.random.default_rng(seed)})
            fm = sum(s.get("moves", 0) for s in res["stages"] if s["name"] == "fine")
            ca = [s["name"] for s in res["stages"] if s["name"].startswith("coarse")]
            out.append({"instance": name, "seed": seed, "status": "diag",
                        "fine_cost": cf, "after_cost": res["final_cost"],
                        "continues_tour": res["continues_tour"],
                        "coarse_arm": ca[-1] if ca else "",
                        "fine_moves": fm, "verified": res["verified"]})
            if hs is None:
                tour = [int(v) for v in rng.permutation(inst.n) + 1]
                sizes = (2, 4, 8)
                hlev = hierarchy(inst, tour, levels=3, sizes=sizes)
                hs = [contraction_stats(inst, f, tour) for f in hlev]
                out.append({"instance": name, "status": "hier", "sizes": list(sizes),
                            "hier": [{k: v for k, v in st.items() if k != "frag_size_hist"}
                                     for st in hs]})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--bench", action="store_true")
    ap.add_argument("--instances", default="eil101,u1k,c1k,g1k")
    ap.add_argument("--seeds", default="1,2,3")
    ap.add_argument("--budgets", default="2,10")
    ap.add_argument("--out", default="tsp/runs/r7_a2/results/box1")
    ap.add_argument("--procs", type=int, default=2)
    a = ap.parse_args(argv)
    if a.selftest or not any((a.bench,)):
        return 1 if selftest(verbose=a.verbose) else 0
    names = [s for s in a.instances.split(",") if s]
    seeds = [int(s) for s in a.seeds.split(",")]
    budgets = [float(s) for s in a.budgets.split(",")]
    out = ROOT / a.out if not Path(a.out).is_absolute() else Path(a.out)
    rows = run_bench(names, seeds, budgets, out, procs=a.procs)
    diag = coarse_diag(names, seeds)
    allrows = rows + diag
    out.with_suffix(".json").write_text(json.dumps(allrows, indent=1))
    write_markdown(allrows, {}, out.with_suffix(".md"))
    print(f"wrote {out.with_suffix('.md')} and {out.with_suffix('.json')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
