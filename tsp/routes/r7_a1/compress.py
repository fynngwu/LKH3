"""R7 route A1 -- reversible path compression: fragments, ports, cost accounting.

Public API (charter §4, imported by route A9)::

    cut_contiguous(tour, sizes)            -> list[Fragment]
    cut_frozen(tour, frozen_edges)         -> list[Fragment]
    supernode_matrix(inst, frags)          -> np.ndarray (m x m)
    orientation_gap(inst, frags, order, orient) -> int
    write_coarse(inst, frags, path)        -> Path
    roundtrip_check(inst, tour, frags)     -> dict
    compress_stats(inst, frags, tour)      -> dict

Conventions (checked in ``--selftest`` against quantities computed *without*
this module):
  * node ids are 1-based (TSPLIB); fragment indices are 0-based;
  * orientation is ``+1`` = traverse ``nodes`` head->tail, ``-1`` = tail->head;
  * ``supernode_matrix[i, j] = min_{oi, oj in {+1,-1}} d(tail_i(oi), head_j(oj))``;
  * ``orientation_gap`` = (relaxed supernode cost of an arrangement) - (exact
    cost of the same arrangement), i.e. the orientation-consistency price of
    collapsing each fragment to one supernode.  It is expected to be >= 0.

Run ``.venv/bin/python -m tsp.routes.r7_a1.compress --selftest``.
"""
from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import tsp.harness as H  # noqa: E402
from tsp.routes.r7_common import tourlib as TL  # noqa: E402

Fragment = TL.Fragment
HERE = Path(__file__).resolve().parent
RUNS = ROOT / "tsp" / "runs" / "r7_a1"


# ---------------------------------------------------------------------------
# 1. fragment sources
# ---------------------------------------------------------------------------
def cut_contiguous(tour, sizes) -> list[Fragment]:
    """Cut a cyclic tour into consecutive fragments walking along the tour.

    ``sizes`` is an int target size ``k`` (fragments of k nodes; the last one
    absorbs the remainder) or an explicit cycle of sizes ``[s0, s1, ...]``
    repeated until ``n`` nodes are consumed (again, the last fragment absorbs
    the remainder).  Fragment ``i`` is stored in tour direction, head = the
    tour node where the cut starts.
    """
    t = [int(v) for v in tour]
    n = len(t)
    if n == 0:
        raise ValueError("empty tour")
    if len(set(t)) != n:
        raise ValueError("tour visits a node twice; a fragment cut needs a permutation")
    if isinstance(sizes, (int, np.integer)):
        cycle = [int(sizes)]
    else:
        cycle = [int(s) for s in sizes]
        if not cycle or any(s < 1 for s in cycle):
            raise ValueError(f"sizes must be a non-empty cycle of positive ints, got {sizes!r}")
    frags: list[Fragment] = []
    pos, k = 0, 0
    while pos < n:
        s = min(cycle[k % len(cycle)], n - pos)
        frags.append(Fragment(tuple(t[pos:pos + s])))
        pos += s
        k += 1
    TL.check_system(n, frags)
    return frags


def cut_frozen(tour, frozen_edges) -> list[Fragment]:
    """Maximal runs of frozen edges along the tour (singletons elsewhere).

    ``frozen_edges`` is any iterable of undirected node pairs ``(u, v)``.
    Every tour edge that is not frozen becomes a cut.  The cut point is placed
    at the *end* of a frozen run, so each fragment is a maximal run of frozen
    edges; an unfrozen edge between two frozen runs produces two singletons at
    the run boundaries.  Returns fragments in tour order, stored in tour
    direction (wrap-around is linearised: the fragment that would straddle the
    tour start is returned as two separate fragments).
    """
    t = [int(v) for v in tour]
    n = len(t)
    if n == 0:
        raise ValueError("empty tour")
    if len(set(t)) != n:
        raise ValueError("tour visits a node twice")
    F = {frozenset((int(u), int(v))) for u, v in frozen_edges}
    F.discard(None)
    # cut edges: non-frozen tour edges; index i is edge (t[i], t[i+1 mod n])
    cuts = [i for i in range(n) if frozenset((t[i], t[(i + 1) % n])) not in F]
    if not cuts:                      # everything frozen -> the whole tour is one path
        return [Fragment(tuple(t[:-1] + [t[-1]]))] if n >= 2 else [Fragment(tuple(t))]
    start = (cuts[0] + 1) % n         # first node after the first cut edge
    order = [t[(start + k) % n] for k in range(n)]
    frags: list[Fragment] = []
    cur: list[int] = []
    for k in range(n):
        cur.append(order[k])
        nxt = order[(k + 1) % n]
        closed = frozenset((order[k], nxt))
        if closed not in F:           # cut after this node
            frags.append(Fragment(tuple(cur)))
            cur = []
    if cur:
        frags.append(Fragment(tuple(cur)))
    TL.check_system(n, frags)
    return frags


def fragment_sizes(frags: list[Fragment]) -> list[int]:
    return [len(f) for f in frags]


# ---------------------------------------------------------------------------
# 2. the compression algebra
# ---------------------------------------------------------------------------
_ORIENTS = (1, -1)


def _ports_matrix(frags: list[Fragment]) -> np.ndarray:
    """``P[i, o, :]`` = (tail under orientation o, head under orientation o)."""
    m = len(frags)
    P = np.zeros((m, 2, 2), dtype=np.int64)   # o-index 0 -> +1, 1 -> -1
    for i, f in enumerate(frags):
        P[i, 0] = (f.tail, f.head)
        P[i, 1] = (f.head, f.tail)
    return P


def supernode_matrix(inst: H.Instance, frags: list[Fragment],
                     D: np.ndarray | None = None) -> np.ndarray:
    """``m x m`` matrix ``w[i, j] = min over the 4 orientation pairs of conn``.

    ``w[i, j]`` is the cheapest way to join the end of fragment ``i`` to the
    start of fragment ``j`` *ignoring* the orientations that the rest of the
    arrangement will force.  Diagonal is 0 (a fragment never links to itself;
    for m = 1 the closed tour costs ``int(F) + d(tail, head)``, see
    :func:`relaxed_supernode_cost`).

    Note the matrix is *not* symmetric: ``w[i, j]`` and ``w[j, i]`` test
    different port pairs.  Its min-plus cyclic tour (keep the j-to-i entry)
    is the orientation-collapsed supernode problem.
    """
    D = TL.dmat(inst) if D is None else D
    m = len(frags)
    if m == 0:
        return np.zeros((0, 0), dtype=np.int64)
    P = _ports_matrix(frags)       # P[i, o, 0] = tail, P[i, o, 1] = head
    tails = P[:, :, 0]             # (m, 2): tail per orientation
    heads = P[:, :, 1]             # (m, 2): head per orientation
    W = None
    for a in (0, 1):
        for b in (0, 1):
            sub = D[tails[:, a][:, None] - 1, heads[:, b][None, :] - 1].astype(np.int64)
            W = sub if W is None else np.minimum(W, sub)
    return W


def exact_arrangement_cost(inst: H.Instance, frags: list[Fragment], order, orient) -> int:
    """Exact cost of an arrangement (route A1's own second implementation of (★)).

    Sums the internal path costs and the connection distances directly from the
    distance matrix.  This is deliberately *not* a call to
    :func:`tourlib.arrangement_cost` (which expands and re-measures): the two are
    compared against the harness in ``--selftest``.
    """
    D = TL.dmat(inst)
    m = len(frags)
    ints = TL.internal_costs(inst, frags, D)
    total = int(ints.sum())
    if m == 1:
        f = frags[0]
        return total + int(D[f.tail - 1, f.head - 1])   # single path closed into a cycle
    for k in range(m):
        i, j = int(order[k]), int(order[(k + 1) % m])
        oi = 1 if int(orient[k]) > 0 else -1
        oj = 1 if int(orient[(k + 1) % m]) > 0 else -1
        a, b = frags[i].ports(oi)[1], frags[j].ports(oj)[0]   # tail_i -> head_j
        total += int(D[a - 1, b - 1])
    return total


def consistent_extension(inst: H.Instance, frags: list[Fragment], order, orient=None,
                         D: np.ndarray | None = None) -> tuple[int, list[list[int]]]:
    """(exact cost, ``edges`` table) of the cheapest arrangement **with this order**.

    An arrangement is consistent iff one orientation state ``a_k in {0,1}`` per
    fragment -- which port of fragment ``pi_k`` its incoming connection touches --
    serves both of its incident boundaries.  Minimising over the states on the
    cycle is a two-state DP (fix the closing state twice).  The returned table
    ``edges[k][a][b]`` is the distance of boundary ``k`` for states ``(a, b)``.
    """
    D = TL.dmat(inst) if D is None else D
    m = len(frags)
    order = [int(v) for v in order]
    total = int(TL.internal_costs(inst, frags, D).sum())
    if m == 1:
        f = frags[0]
        d1 = int(D[f.tail - 1, f.head - 1])
        return total + d1, [[d1, d1], [d1, d1]]
    edges = _boundary_tables(inst, frags, order, D)
    best = min(_cyclic_two_state(edges, s0) for s0 in (0, 1))
    return total + int(best), edges


def _boundary_tables(inst: H.Instance, frags: list[Fragment], order,
                     D: np.ndarray | None = None) -> list[list[list[int]]]:
    """``edges[k][a][b]`` = d(tail_i, head_j) with state a/b in {0:*a_i,1:a_j}."""
    D = TL.dmat(inst) if D is None else D
    out = []
    for k in range(len(order)):
        i, j = int(order[k]), int(order[(k + 1) % len(order)])
        mat = [[int(D[frags[i].ports(1 if a == 0 else -1)[1] - 1,
                    frags[j].ports(1 if b == 0 else -1)[0] - 1]) for b in (0, 1)] for a in (0, 1)]
        out.append(mat)
    return out


def relaxed_supernode_cost(inst: H.Instance, frags: list[Fragment], order, orient,
                           _unused=None) -> int:
    """Orientation-collapsed supernode cost of the *fragment order* (a lower bound).

    ``sum int(F_i) + min over one orientation STATE a_k in {0,1} per fragment of
    sum_k d(tail_{pi_k}(a_k), head_{pi_{k+1}}(a_{k+1}))``, a cyclic two-state DP
    with the closing state fixed twice.  State ``a_k`` is which port of fragment
    ``pi_k`` the incoming edge touches; one bit per fragment is the only
    orientation degree of freedom a supernode may keep, so this is the strongest
    relaxation of charter §3.1 and it does lower-bound the exact cost (selftest
    checks it, and the brute-force optimum at m <= 7).

    ``orient`` is accepted (charter signature) and ignored: the relaxation does
    not know the arrangement's orientations.
    """
    ints = TL.internal_costs(inst, frags)
    m = len(frags)
    if m == 1:
        f = frags[0]
        return int(ints[0]) + int(TL.dmat(inst)[f.tail - 1, f.head - 1])
    edges = _boundary_tables(inst, frags, order)
    best = min(_cyclic_two_state(edges, s0) for s0 in (0, 1))
    return int(ints.sum()) + int(best)


def _cyclic_two_state(edges: list[list[list[int]]], s0: int) -> int:
    """min over a_1..a_m with a_0 = a_m = s0 of sum_k edges[k][a_k][a_{k+1}]."""
    m = len(edges)
    INF = float("inf")
    f = [INF, INF]
    f[s0] = 0.0
    for k in range(m):
        g = [INF, INF]
        for p in (0, 1):
            if f[p] == INF:
                continue
            for q in (0, 1):
                v = f[p] + edges[k][p][q]
                if v < g[q]:
                    g[q] = v
        f = g
    return f[s0]


def orientation_gap(inst: H.Instance, frags: list[Fragment], order, orient) -> int:
    """Relaxed supernode cost - exact cost of the cheapest consistent arrangement.

    Both terms use the *same fragment order*.  The exact term is the cheapest
    arrangement over all orientations along that order, so the gap is the price
    of one orientation bit per fragment -- the orientation-consistency gap of
    charter §3.1.  (Charter §3.1 writes the relaxed term literally as
    ``sum w`` over the arrangement's own orientation pairs; that literal sum is
    evaluated by ``sum W[o_k, o_{k+1}]`` on the 4-orientation minima and is *not*
    a lower bound -- a counterexample is in the selftest and in record X7-A1-001.)
    """
    relaxed = relaxed_supernode_cost(inst, frags, order, orient)
    exact, _ = consistent_extension(inst, frags, order, orient)
    return int(relaxed - exact)


def write_coarse(inst: H.Instance, frags: list[Fragment], path) -> Path:
    """Write a coarse problem for LKH as an EXPLICIT TSPLIB instance.

    Node ``i+1`` of the file is fragment ``i``; the matrix is
    :func:`supernode_matrix` with a zero diagonal, i.e. the supernode relaxation
    of charter §3.1.  It is written for *order search* (and for A9 to hand to
    LKH); its tour costs are not guaranteed to lower-bound the exact expansion
    cost, because the matrix takes the 4 orientation pairs independently (see
    ``--selftest`` and record X7-A1-001).  The re-parse check in ``--selftest``
    compares the file against the in-memory matrix element by element.
    """
    m = len(frags)
    W = supernode_matrix(inst, frags).astype(np.int64).copy()
    np.fill_diagonal(W, 0)
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w") as f:
        f.write(f"NAME : {inst.name}_coarse_m{m}\n")
        f.write(f"COMMENT : R7A1 supernode relaxation of {inst.name} ({m} fragments)\n")
        f.write("TYPE : TSP\n")
        f.write(f"DIMENSION : {m}\n")
        f.write("EDGE_WEIGHT_TYPE : EXPLICIT\n")
        f.write("EDGE_WEIGHT_FORMAT : FULL_MATRIX\n")
        f.write("EDGE_WEIGHT_SECTION\n")
        for i in range(m):
            f.write(" ".join(str(int(v)) for v in W[i]) + "\n")
        f.write("EOF\n")
    return p
    """Lift a coarse (supernode) tour to a *consistent* (order, orient).

    The supernode relaxation picks the 4 orientation pairs independently, so a
    coarse tour is not yet an arrangement.  This routine walks the coarse order
    and picks, greedily and left to right, the orientation state (``+1``/``-1``
    of each fragment) that minimises the *actual* connection cost of the next
    boundary given the state already fixed at the previous fragment.  The loop
    closes on the start state choice.  It makes no claim of optimality: route
    A5 owns the exact orientation DP; the price of this lift is measured by
    ``orientation_gap`` against the exact arrangement cost.
    """
    D = TL.dmat(inst)
    m = len(frags)
    order = [int(v) for v in coarse_tour]
    if sorted(order) != list(range(m)):
        raise ValueError("coarse tour is not a permutation of 0..m-1")

    def conn(i: int, oi: int, j: int, oj: int) -> int:
        return int(D[frags[i].ports(oi)[1] - 1, frags[j].ports(oj)[0] - 1])

    if m == 1:
        return order, [1]
    best = None
    for first in (1, -1):                      # choice of orientation at position 0
        ori = [first]
        for k in range(1, m):
            i, j = order[k - 1], order[k]
            oi = ori[-1]
            oj = min((1, -1), key=lambda o: conn(i, oi, j, o))
            ori.append(oj)
            oi = oj
        close = conn(order[-1], ori[-1], order[0], ori[0])
        tot = sum(conn(order[k], ori[k], order[k + 1], ori[(k + 1) % m]) for k in range(m))
        if best is None or tot + 0 * close < best[0]:
            best = (tot, ori)
    return order, list(best[1])


# ---------------------------------------------------------------------------
# 3. round trip
# ---------------------------------------------------------------------------
def roundtrip_check(inst: H.Instance, tour, frags: list[Fragment]) -> dict:
    """Cut -> read off arrangement -> expand -> verify, plus (★) and monotonicity."""
    t = [int(v) for v in tour]
    out: dict = {"ok": False}
    TL.check_system(inst.n, frags)
    m = len(frags)
    out["m"] = m
    out["n"] = len(t)
    # (a) identity + expansion, computed by tourlib (independent of this module)
    try:
        order, orient = TL.arrangement_of_tour(frags, t)
    except ValueError as e:
        out["error"] = f"arrangement_of_tour: {e}"
        return out
    out["order"], out["orient"] = order, orient
    c_tour = int(inst.tour_length(t))
    c_exp = TL.arrangement_cost(inst, frags, order, orient)
    c_id = TL.arrangement_cost_identity(inst, frags, order, orient)
    transformed = TL.expand(frags, order, orient)
    # the expansion is T as a *cyclic* sequence possibly rotated; accept any rotation of T
    def _rot_equal(a: list[int], b: list[int]) -> bool:
        if len(a) != len(b):
            return False
        if not a:
            return True
        try:
            k = b.index(a[0])
        except ValueError:
            return False
        return all(b[(k + i) % len(b)] == a[i] for i in range(len(a)))
    identity_ok = c_tour == c_exp == c_id
    valid, note = TL.arrangement_is_valid(inst, frags, order, orient)
    expand_ok = _rot_equal(t, transformed) or _rot_equal(t, transformed[::-1])
    # (c) harness verification of the expanded tour
    ok_h, len_h, note_h = H.check_tour(inst, transformed)
    # (b) port multiplicity: every cut edge of T is a connection in the arrangement
    cut_edges = set()
    edges_t = set()
    for k in range(len(t)):
        a, b = t[k], t[(k + 1) % len(t)]
        edges_t.add(frozenset((a, b)))
        if _frag_of_node(frags, a) != _frag_of_node(frags, b):
            cut_edges.add(frozenset((a, b)))
    conn = set()
    for k in range(m):
        i, j = order[k], order[(k + 1) % m]
        if m == 1:
            a, b = frags[i].tail, frags[i].head
        else:
            a, b = frags[i].ports(orient[k])[1], frags[j].ports(orient[(k + 1) % m])[0]
        conn.add(frozenset((a, b)))
    if m == 1:                      # one fragment = whole tour: no cut edge exists, and the
        # single closure edge is the only connection (Lead fix 2026-12-07: the earlier
        # form required len(cut_edges) == 1, which no single-fragment system can satisfy)
        edges_ok = (conn == {frozenset((frags[0].tail, frags[0].head))}
                    and len(cut_edges) == 0)
    else:
        edges_ok = (cut_edges <= conn and len(cut_edges) == m and len(conn) == m)
    # (d) monotonicity: random arrangements of F never cost less than the system optimum,
    #     which is <= c(T) because T's own arrangement is feasible (Corollary B).
    rng = np.random.default_rng(12345 + m)
    best_rand = None
    for _ in range(8):
        perm = [int(v) for v in rng.permutation(m)]
        ori = [int(v) for v in rng.choice(_ORIENTS, size=m)]
        c = TL.arrangement_cost(inst, frags, perm, ori)
        best_rand = c if best_rand is None else min(best_rand, c)
    feasible_own = c_exp <= c_tour
    monotone = (best_rand is not None and best_rand <= c_tour) or m <= 1
    out.update({
        "cost_tour": c_tour, "cost_expand": c_exp, "cost_identity": c_id,
        "identity_ok": bool(identity_ok),
        "expand_ok": bool(expand_ok),
        "valid": bool(valid), "valid_note": note,
        "harness_ok": bool(ok_h), "harness_len": len_h, "harness_note": note_h,
        "ports_ok": bool(edges_ok),
        "own_arrangement_feasible": bool(feasible_own),
        "best_random_arrangement_le_tour": bool(monotone),
        "own_gap": orientation_gap(inst, frags, order, orient),
    })
    out["ok"] = bool(identity_ok and expand_ok and ok_h and valid and edges_ok and feasible_own)
    return out


def _frag_of_node(frags: list[Fragment], v: int) -> int:
    """Index of the fragment containing node ``v`` (-1 if none)."""
    for i, f in enumerate(frags):
        if v in f.nodes:
            return i
    return -1


def spacing_topology(d: int) -> str:
    """Topological kind of the boundary distance of two contiguous fragments.

    Let ``d`` = number of nodes from the tail of one fragment to the head of the
    next along the incumbent.  ``d >= 2``: path topology (nodes strictly between,
    at least one unfrozen edge).  ``d == 1``: the fragments share a cut edge and
    reconnect it -- the boundary is ``T``'s own edge, slack 0.  ``d == 0``: the
    two fragments are adjacent and the connection crosses the alternative
    boundary (head-to-head / tail-to-tail), slack >= 0 by the triangle
    inequality.
    """
    if d < 0:
        raise ValueError("d must be >= 0")
    if d == 0:
        return "alt"
    if d == 1:
        return "cut"
    return "path"


def compress_stats(inst: H.Instance, frags: list[Fragment], tour) -> dict:
    """Accounting of one compression (charter §3.2 + the port decomposition)."""
    t = [int(v) for v in tour]
    n = len(t)
    m = len(frags)
    c_tour = int(inst.tour_length(t))
    ints = TL.internal_costs(inst, frags)
    frozen = int(ints.sum())
    sizes = fragment_sizes(frags)
    hist: dict[int, int] = {}
    for s in sizes:
        hist[s] = hist.get(s, 0) + 1
    # arrangement-space accounting (charter §3.2)
    if m >= 2:
        log2_space = math.lgamma(m) / math.log(2) + m                     # log2((m-1)! * 2^m)
        log2_orig = math.lgamma(n) / math.log(2) - 1                      # log2((n-1)!/2)
        log2_reduction = log2_orig - log2_space
        log2_arrangements = math.lgamma(m) / math.log(2) - 1 + m          # log2((m-1)!/2 * 2^m)
    else:
        log2_reduction = math.lgamma(n) / math.log(2) - 1
        log2_arrangements = 0.0
    # port decomposition along the tour's own arrangement
    order, orient = TL.arrangement_of_tour(frags, t)
    pos = {v: k for k, v in enumerate(t)}
    D = TL.dmat(inst)
    slack = {"cut": 0, "alt": 0, "path": 0}
    cnt = {"cut": 0, "alt": 0, "path": 0}
    no_slack = 0
    if m >= 2:
        for k in range(m):
            i, j = order[k], order[(k + 1) % m]
            a = frags[i].ports(orient[k])[1]
            b = frags[j].ports(orient[(k + 1) % m])[0]
            dd = (pos[b] - pos[a]) % n
            kind = spacing_topology(dd)
            s = int(D[a - 1, b - 1]) - dd          # |ab| - (number of tour edges on the ab path)
            slack[kind] += s
            cnt[kind] += 1
            if s == 0:
                no_slack += 1
    boundary = c_tour - frozen
    return {
        "n": n, "m": m, "n_over_m": n / m if m else float("nan"),
        "frozen_cost": frozen, "boundary_cost": boundary,
        "frozen_frac": frozen / c_tour if c_tour else float("nan"),
        "hist": dict(sorted(hist.items())),
        "min_size": min(sizes) if sizes else 0, "max_size": max(sizes) if sizes else 0,
        "log2_orig_space": log2_orig if m >= 2 else math.lgamma(n) / math.log(2) - 1,
        "log2_arrangement_space": log2_arrangements,
        "log2_reduction": log2_reduction,
        "port_count": cnt, "port_slack": slack,
        "zero_slack_ports": no_slack,
        "zero_slack_frac": no_slack / m if m else float("nan"),
        "gap_own": orientation_gap(inst, frags, order, orient),
        "tour_cost": c_tour,
    }


# ---------------------------------------------------------------------------
# 4. selftest -- every check uses a quantity computed WITHOUT this module
# ---------------------------------------------------------------------------
def _brute_force_optimum(inst: H.Instance, frags: list[Fragment]) -> int:
    """Optimal arrangement cost by enumerating all orders and orientations."""
    m = len(frags)
    best = None
    for perm in itertools.permutations(range(m)):
        for ori in itertools.product(_ORIENTS, repeat=m):
            if frags[perm[0]].nodes > frags[perm[0]].oriented(ori[0]):
                continue  # fix the first fragment's orientation: reversal symmetry
            c = TL.arrangement_cost(inst, frags, perm, ori)
            best = c if best is None else min(best, c)
    return int(best)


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

    # ---- 0. Fragment type/conventions ---------------------------------------
    f = Fragment((3, 1, 2))
    chk(f.head == 3 and f.tail == 2, "Fragment ports: head=nodes[0], tail=nodes[-1]")
    chk(f.ports(-1) == (2, 3), "Fragment.ports(-1) swaps head/tail")
    chk(f.oriented(-1) == (2, 1, 3), "Fragment.oriented(-1) reverses the path")

    # ---- cuts: the cycle-of-sizes semantics ---------------------------------
    base = [7, 3, 9, 1, 5, 11, 12, 2, 4, 6, 8, 10]
    fr = cut_contiguous(base, 5)
    chk([len(x) for x in fr] == [5, 5, 2], f"cut_contiguous(int k) sizes {[len(x) for x in fr]} == [5,5,2]")
    chk([v for x in fr for v in x.nodes] == base, "cut_contiguous(int k) preserves the tour order")
    fr = cut_contiguous(base, [4, 3])
    chk([len(x) for x in fr] == [4, 3, 4, 1], f"cut_contiguous(cycle) sizes {[len(x) for x in fr]} == [4,3,4,1]")
    fr = cut_contiguous(base, [5, 5, 5, 9])
    chk(sum(len(x) for x in fr) == len(base) and len(fr) == 3,
        "cut_contiguous(cycle) hits n exactly, last fragment absorbs the remainder")
    # frozen edges: the identity-bad case is a single frozen edge -> two singletons
    fr = cut_frozen(base, [])
    chk(all(len(x) == 1 for x in fr) and len(fr) == len(base), "cut_frozen(no frozen) -> n singletons")
    fr = cut_frozen(base, [frozenset((base[i], base[i + 1])) for i in range(5)])
    # frozen edges are (base[i], base[i+1]) for i<5: a run of 6 nodes, then 6 cut edges.
    # Linearising at a cut edge puts the run as the LAST fragment (it straddles nowhere).
    chk(sorted(len(x) for x in fr) == [1] * 6 + [6],
        f"cut_frozen(5 frozen edges) -> {sorted(len(x) for x in fr)} == 6 singletons + one 6-path")
    fr = cut_frozen(base, [frozenset((base[i], base[(i + 1) % len(base)])) for i in range(4)])
    chk(sorted(len(x) for x in fr) == sorted([5] + [1] * 7), "cut_frozen treats edges as undirected")

    # ---- 1-4 on instances ---------------------------------------------------
    cells = [("small12", TL.small_instance(12, "uniform", seed=7)),
             ("small30", TL.small_instance(30, "clustered", seed=7)),
             ("eil101", TL.load_instance("eil101"))]
    n_rt = 0
    viol = 0
    for name, inst in cells:
        Dtl = TL.dmat(inst)
        # independent distance source: Instance.distances on random pairs
        bad = sum(1 for _ in range(100)
                  for i, j in [tuple(int(x) for x in rng.integers(1, inst.n + 1, size=2))]
                  if inst.distances(i, j) != int(Dtl[i - 1, j - 1]))
        chk(bad == 0, f"{name}: tourlib.dmat == Instance.distances on 100 pairs ({bad} bad)")
        for trial in range(20):
            k = int(rng.choice([4, 8, 16, 32, 64]))
            tour = [int(v) for v in rng.permutation(inst.n) + 1]
            frags = cut_contiguous(tour, k)
            # --- 1. round-trip cost identity (tourlib computes both sides) ---
            order, orient = TL.arrangement_of_tour(frags, tour)
            c_id = TL.arrangement_cost_identity(inst, frags, order, orient)
            c_exp = TL.arrangement_cost(inst, frags, order, orient)
            c_h = int(inst.tour_length(tour))          # harness, independent
            n_rt += 1
            chk(c_id == c_exp == c_h,
                f"{name} trial{trial} k={k}: identity {c_id} == expand {c_exp} == harness {c_h}")
            rt = roundtrip_check(inst, tour, frags)
            chk(rt["ok"], f"{name} trial{trial} k={k}: roundtrip_check ok ({rt.get('error')})")
            # --- 4. the relaxation property, in both of its two forms --------
            # (i) supernode_matrix[i,j] <= d(tail_i(oi), head_j(oj)) for all
            #     orientation pairs: the 4-pair min lower-bounds *closed walks*.
            W = supernode_matrix(inst, frags)
            tot_int = int(TL.internal_costs(inst, frags).sum())
            for _ in range(5):
                perm = [int(v) for v in rng.permutation(len(frags))]
                walk = tot_int + sum(int(W[perm[i], perm[(i + 1) % len(frags)]])
                                     for i in range(len(frags)))
                viol += int(walk > TL.arrangement_cost(inst, frags, perm,
                                                       [int(v) for v in rng.choice(_ORIENTS, size=len(frags))]))
                # (ii) the orientation-collapsed state DP lower-bounds *any* cost
                #      with this order, hence this arrangement's exact cost.
                exact_own = TL.arrangement_cost(inst, frags, perm, [1] * len(frags))
                relaxed_order = relaxed_supernode_cost(inst, frags, perm, [1] * len(frags))
                chk(relaxed_order <= exact_own,
                    f"{name} trial{trial} k={k}: relaxed(order) {relaxed_order} <= exact {exact_own}")
                best_own, _ = consistent_extension(inst, frags, perm)
                chk(best_own <= exact_own,
                    f"{name}: cheapest orientation along the order {best_own} <= this orientation {exact_own}")
                chk(orientation_gap(inst, frags, perm, [1] * len(frags)) == relaxed_order - best_own,
                    f"{name}: orientation_gap == relaxed(order) - best(exact, same order)")
            # (iii) our exact_arrangement_cost (own implementation of (★)) agrees
            #       with the harness on this arrangement
            order, orient = TL.arrangement_of_tour(frags, tour)
            chk(exact_arrangement_cost(inst, frags, order, orient) == int(inst.tour_length(tour)),
                f"{name} trial{trial}: exact_arrangement_cost == harness")
    chk(n_rt == 60, f"round-trip identity checked on {n_rt} (tour, size) cells (3 instances x 20 tours)")
    chk(viol == 0, f"relaxation lower-bound violations: {viol}")

    # ---- 2. write_coarse re-parsed by harness -------------------------------
    for name, inst in cells:
        tour = [int(v) for v in rng.permutation(inst.n) + 1]
        for k in (3, 8):
            frags = cut_contiguous(tour, k)
            if len(frags) < 2:
                continue
            p = HERE / "data" / "raw" / f"coarse_selftest_{name}_m{len(frags)}.tsp"
            write_coarse(inst, frags, p)
            ci = H.parse_tsplib(p)
            W = supernode_matrix(inst, frags)
            chk(ci.n == len(frags), f"{name} k={k}: re-parsed coarse n {ci.n} == m {len(frags)}")
            chk(ci.dist_type == "EXPLICIT", f"{name}: re-parsed coarse is EXPLICIT")
            A = np.asarray(ci.matrix)
            chk(A.shape == (len(frags), len(frags)), f"{name}: re-parsed coarse matrix is m x m")
            chk(np.array_equal(A, A.T), f"{name}: re-parsed coarse matrix symmetric")
            B = W.copy()
            np.fill_diagonal(B, 0)
            chk(np.array_equal(A, B), f"{name} k={k}: re-parsed coarse == supernode_matrix")
            # independent recomputation of w by Instance.distances (not tourlib/our numpy path)
            fh = [x.head for x in frags]
            ft = [x.tail for x in frags]
            okd = all(int(ci.matrix[i, j]) == min(inst.distances(a, b)
                                                  for a in (ft[i], fh[i])
                                                  for b in (fh[j], ft[j]))
                      for i in range(len(frags)) for j in range(len(frags)))
            chk(okd, f"{name} k={k}: coarse entry == min over 4 oriented port pairs (Instance.distances)")
            try:
                p.unlink()
            except OSError:
                pass

    # ---- 3. expand(arrangement_of_tour) == original cost, + brute force ----
    inst = cells[0][1]
    for trial in range(20):
        k = int(rng.choice([2, 3, 4, 5, 6]))
        tour = [int(v) for v in rng.permutation(inst.n) + 1]
        frags = cut_contiguous(tour, k)
        order, orient = TL.arrangement_of_tour(frags, tour)
        chk(TL.arrangement_cost(inst, frags, order, orient) == int(inst.tour_length(tour)),
            f"small12 trial{trial} k={k}: expand(arrangement_of_tour(T)) has T's cost")
        if 2 <= len(frags) <= 7:
            bf = _brute_force_optimum(inst, frags)
            chk(bf <= int(inst.tour_length(tour)),
                f"small12 trial{trial} k={k}: brute optimum {bf} <= c(T) {int(inst.tour_length(tour))}")
            rel = _brute_force_relaxed(inst, frags)
            chk(rel <= bf, f"small12 trial{trial} k={k}: relaxed optimum {rel} <= exact optimum {bf}")
    # m = 1: one fragment covering the whole tour
    tour = [int(v) for v in rng.permutation(inst.n) + 1]
    frags = cut_contiguous(tour, inst.n)
    chk(len(frags) == 1, "cut_contiguous(n) -> a single fragment")
    W = supernode_matrix(inst, frags)
    chk(W.shape == (1, 1), "supernode_matrix is 1x1 for m=1")
    cT = int(inst.tour_length(tour))
    close = int(inst.distances(tour[-1], tour[0]))     # v1..vn, vn->v1 is T's closing edge
    gap = orientation_gap(inst, frags, [0], [1])
    # relaxed m=1 cost = int(F) + d(tail, head); exact = int(F) + closing edge = c(T).
    # int(F) is independently computed as c(T) - d(vn, v1).
    chk(gap == (cT - close + close) - cT and gap >= 0,
        f"m=1: gap == relaxed - exact == 0 ({gap})")
    rt = roundtrip_check(inst, tour, frags)
    chk(rt["identity_ok"] and rt["cost_expand"] == cT, "m=1 roundtrip identity")

    # ---- stats closed forms -------------------------------------------------
    st = compress_stats(inst, cut_contiguous(tour, 5), tour)
    n_, m_ = int(st["n"]), int(st["m"])
    chk(abs(st["log2_orig_space"] - (math.lgamma(n_) / math.log(2) - 1)) < 1e-9,
        "log2 original arrangement space == log2((n-1)!/2)")
    chk(abs(st["log2_arrangement_space"] - (math.lgamma(m_) / math.log(2) - 1 + m_)) < 1e-9,
        "log2 fragment arrangement space == log2((m-1)!/2) + m")
    chk(abs(st["frozen_frac"] * st["tour_cost"] - st["frozen_cost"]) < 1e-9, "frozen_frac == frozen/c(T)")

    print(f"r7_a1/compress selftest: {fails} failure(s)")
    return fails


def _brute_force_relaxed(inst: H.Instance, frags: list[Fragment]) -> int:
    """Relaxed optimum: min over fragment orders of the one-bit-state boundary DP."""
    m = len(frags)
    ints = int(TL.internal_costs(inst, frags).sum())
    best = None
    for perm in itertools.permutations(range(m)):
        if perm[0] != 0:
            continue
        edges = _boundary_tables(inst, frags, perm)
        c = min(_cyclic_two_state(edges, s0) for s0 in (0, 1))
        best = c if best is None else min(best, c)
    return int(ints) + int(best)


# ---------------------------------------------------------------------------
# 5. experiment: compression accounting table on LKH tours
# ---------------------------------------------------------------------------
def _lkh_tour(name: str, budget: float, seed: int) -> tuple[H.Instance, list[int], int]:
    """Load (or produce) a verified LKH tour for ``name`` at ``budget`` s.

    Reuses an earlier run under ``tsp/runs/lkh/<name>/<budget>s/seed<seed>/`` if
    it is verified; otherwise runs ``tsp.harness.run_lkh``.  Every tour is
    re-verified with ``harness.check_tour`` here.  No optimum and no BKS is read.
    """
    inst = TL.load_instance(name)
    d = H.run_dir_for("lkh", inst.name, budget, seed)
    tp = d / "tour.tsp"
    if tp.exists():
        tour = H.read_tour(tp)
        ok, length, note = H.check_tour(inst, tour)
        if ok:
            return inst, tour, int(length)
    spec = next(s for s in H.suite_instances() if s["name"] == name)
    res = H.run_lkh(Path(spec["path"]), budget, seed)
    if not res.verified or res.final_cost is None:
        raise RuntimeError(f"LKH failed on {name}: status={res.status}")
    tour = H.read_tour(Path(res.run_dir) / "tour.tsp")
    ok, length, note = H.check_tour(inst, tour)
    if not ok:
        raise RuntimeError(f"LKH tour for {name} fails check_tour: {note}")
    return inst, tour, int(length)


def compress_table(instances=("eil101", "u1k", "c1k"), targets=(4, 8, 16, 32, 64),
                   budget: float = 10.0, seed: int = 1, out_dir: Path | None = None) -> dict:
    out_dir = RUNS / "results" if out_dir is None else Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    tours = {}
    for name in instances:
        inst, tour, cost = _lkh_tour(name, budget, seed)
        tours[name] = (inst, tour, cost)
        H.write_tour(out_dir / f"lkh_{name}_{budget:g}s_seed{seed}.tour", inst, tour, cost)
        for k in targets:
            frags = cut_contiguous(tour, k)
            if len(frags) < 2:
                continue
            rt = roundtrip_check(inst, tour, frags)
            st = compress_stats(inst, frags, tour)
            frz = cut_frozen(tour, [frozenset((tour[i], tour[(i + 1) % len(tour)]))
                                    for i in range(len(tour)) if i % k != k - 1])
            rows.append({
                "instance": name, "n": st["n"], "target": k, "m": st["m"],
                "n_over_m": st["n_over_m"], "tour_cost": st["tour_cost"],
                "frozen_frac": st["frozen_frac"], "log2_reduction": st["log2_reduction"],
                "log2_arrangement_space": st["log2_arrangement_space"],
                "log2_orig_space": st["log2_orig_space"],
                "zero_slack_frac": st["zero_slack_frac"],
                "port_count": st["port_count"], "port_slack": st["port_slack"],
                "gap_own": st["gap_own"], "roundtrip_ok": bool(rt["ok"]),
                "identity_ok": bool(rt["identity_ok"]),
                "m_frozen_k": len(frz),
                "frozen_frac_k": compress_stats(inst, frz, tour)["frozen_frac"],
            })
    res = {"budget_s": budget, "seed": seed, "taskset_core": 2, "rows": rows,
           "optima": {n: TL.load_instance(n).optimum for n in instances}}
    (out_dir / "compress_table.json").write_text(json.dumps(res, indent=1))
    return res


def render_table(res: dict) -> str:
    rows = res["rows"]
    L = []
    L.append(f"# R7A1 compression accounting table\n")
    L.append(f"LKH-3.0.6, `TIME_LIMIT = {res['budget_s']:g}` s, seed {res['seed']}, "
             f"single core (`taskset -c 2`, `OMP_NUM_THREADS=1`). Tours written to "
             f"`tsp/runs/r7_a1/results/lkh_<inst>_{res['budget_s']:g}s_seed{res['seed']}.tour`.")
    L.append("Every tour passed `harness.check_tour` (permutation + independent length).\n")
    L.append("Fragment source `inc` = `cut_contiguous(tour, k)` (cycle-of-sizes; last fragment "
             "absorbs the remainder). `log2_reduction` = log2((n-1)!/2) - log2((m-1)!/2) - m, i.e. "
             "how many bits the arrangement space loses. `zero_slack` = fraction of the m ports "
             "whose connection is T's own edge (`d=1` cut edge) or head-to-head/tail-to-tail "
             "(`d=0`, slack >= 0 by triangle inequality). `gap_own` = relaxed-supernode cost "
             "- exact cost of T's own arrangement (must be >= 0).\n")
    L.append("| instance | n | k | m | n/m | c(T) | frozen_frac | log2_reduction | zero_slack_frac | ports cut/alt/path | gap_own | roundtrip |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        pc = r["port_count"]
        L.append(f"| {r['instance']} | {r['n']} | {r['target']} | {r['m']} | {r['n_over_m']:.2f} | "
                 f"{r['tour_cost']} | {r['frozen_frac']:.4f} | {r['log2_reduction']:.2f} | "
                 f"{r['zero_slack_frac']:.4f} | {pc.get('cut',0)}/{pc.get('alt',0)}/{pc.get('path',0)} | "
                 f"{r['gap_own']} | {'ok' if r['roundtrip_ok'] else 'FAIL'} |")
    L.append("")
    L.append("## Readings\n")
    # n/m vs k, frozen_frac vs k, monotonicity
    byinst = {}
    for r in rows:
        byinst.setdefault(r["instance"], []).append(r)
    for name, rs in byinst.items():
        fr = [r["frozen_frac"] for r in rs]
        L.append(f"* **{name}**: frozen_frac rises {fr[0]:.4f} (k={rs[0]['target']}) -> "
                 f"{fr[-1]:.4f} (k={rs[-1]['target']}) in {len(rs)} cells, monotone: "
                 f"{'yes' if all(fr[i] <= fr[i+1] + 1e-15 for i in range(len(fr)-1)) else 'NO'}; "
                 f"1/n upper bound reached within 2/n at k={rs[-1]['target']}: "
                 f"{1 - fr[-1] <= 2.0/max(rs[-1]['n'], 1)}.")
    L.append("")
    L.append("### Command that regenerates this table\n")
    L.append("```\nOMP_NUM_THREADS=1 taskset -c 2 .venv/bin/python -m tsp.routes.r7_a1.compress --table\n```")
    L.append("")
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if "--selftest" in argv:
        return 1 if selftest(verbose="--verbose" in argv) else 0
    if "--table" in argv:
        inst_names = ["eil101", "u1k", "c1k"]
        budget = 10.0
        seed = 1
        if "--instances" in argv:
            inst_names = argv[argv.index("--instances") + 1].split(",")
        if "--budget" in argv:
            budget = float(argv[argv.index("--budget") + 1])
        if "--seed" in argv:
            seed = int(argv[argv.index("--seed") + 1])
        res = compress_table(tuple(inst_names), budget=budget, seed=seed)
        txt = render_table(res)
        out = RUNS / "results" / "compress_table.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(txt)
        print(txt)
        return 0
    if "--cut" in argv:
        # exercise every public callable once on one instance (smoke test)
        inst = TL.load_instance("eil101")
        tour = [int(v) for v in np.random.default_rng(1).permutation(inst.n) + 1]
        frags = cut_contiguous(tour, 8)
        frz = cut_frozen(tour, [frozenset((tour[0], tour[-1]))])
        order, orient = TL.arrangement_of_tour(frags, tour)
        print(len(frags), supernode_matrix(inst, frags).shape, orientation_gap(inst, frags, order, orient),
              roundtrip_check(inst, tour, frags)["ok"], len(frz),
              compress_stats(inst, frags, tour)["frozen_frac"])
        return 0
    print("usage: python -m tsp.routes.r7_a1.compress [--selftest [--verbose] | --table | --cut]")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
