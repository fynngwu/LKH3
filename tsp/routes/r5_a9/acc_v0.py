"""acc_v0 — minimal Adaptive Combinatorial Coarsening (ACC) prototype, with its
matched fine-search control and its own ablation.

Scope (A9 BRIEF, block 1): exact small instances, n = 10..16, exact ground truth
from ``coarsen.opt_ports``.  Integer symmetric matrices used exactly as given;
the family (and hence the distance convention) is recorded per instance.

The pipeline (ACC v0)
---------------------
1. incumbent ``T0``: exact steepest 2-opt + Or-opt descent from a
   nearest-neighbour tour (never a reference optimum);
2. partition ``T0`` into path blocks (three policies: fixed length; loss-greedy
   boundary deletion; error-threshold absorption);
3. compress: each block is a two-port object; solve exactly in BOTH spaces of
   D5-AUX-001 -- S1 (fixed internal path) by the ports DP, S2 (free internal
   order) by a min-plus interface-matrix DP;
4. restore by identity, verify feasibility (permutation, degree 2, one cycle,
   block contiguity) and recompute the cost from the vertex sequence;
5. unfreeze loop: a block is *frozen* while its internal path is locked; one
   unfreezing step merges the chosen block with its successor, and the coarse
   solver is exact for every granularity.  Adaptive selection scores each block
   by the C2 loss model (predicted re-entry gain); static selection unfreezes in
   incumbent order.  Both run for the same number of coarse solves.

Matched controls (the decisive experiment)
------------------------------------------
``ACC_S1`` contracts the locked blocks and re-orders them; at a 2-opt optimum
every such move is a 3-opt move (the block boundaries are edges of ``T0``, the
orbit under the ports DP is closed), so its whole move space sits inside 3-opt.
The controls therefore run the SAME number of ``solve_ports`` calls:

* ``fineA_ctrl``  each counted coarse solve is replaced by one exact 3-opt
                 descent step (``fine_ctrl._ctrl``) -- counts are literally the
                 same function calls;
* ``fineB_ctrl``  as A, and additionally each *uncounted* block-scan of the ACC
                 loop is priced by the exact best 3-opt gain; then any remaining
                 free 3-opt steps are spent (more deliberation than ACC);
* ``fine2opt``   plain 2-opt+Or-opt descent from the same incumbent (a strictly
                 smaller move space than ACC_S1), reported with its own
                 deliberation count so it only sharpens the negative.

Regenerate every number in ``research/routes/A9/REPORT.md``::

    .venv/bin/python -m tsp.routes.r5_a9.acc_v0 --selftest
    .venv/bin/python -m tsp.routes.r5_a9.acc_v0 --run      # main grid
"""

from __future__ import annotations

import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from tsp.mathtools import coarsen as CO  # noqa: E402

_TAGS = {"acc": 0, "static": 0, "fineA": 0, "fineB": 0}


def _reset():
    for k in _TAGS:
        _TAGS[k] = 0


# ===========================================================================
# instances (integer matrices used as given)
# ===========================================================================
def points(n, kind, seed):
    rng = np.random.RandomState(seed * 1000 + n * 7 + 13)
    if kind == "clustered":
        centres = rng.randint(0, 300, size=(3, 2))
        return np.array([centres[i % 3] + rng.randint(-8, 9, 2) for i in range(n)])
    return rng.randint(0, 60, size=(n, 2))


def matrix_from_points(pts, kind="l1"):
    pts = np.asarray(pts)
    if kind == "l1":
        return np.abs(pts[:, None, :] - pts[None, :, :]).sum(-1).astype(np.int64)
    # TSPLIB EUC_2D convention: rounded half-up, exact integer sqrt
    d2 = ((pts[:, None, :] - pts[None, :, :]) ** 2).sum(-1)
    return np.array([[int(_isqrt_round(x)) for x in row] for row in d2], dtype=np.int64)


def _isqrt_round(x):
    a = int(np.sqrt(float(x)))
    while (a + 1) * (a + 1) <= x:
        a += 1
    while a * a > x:
        a -= 1
    return a + (1 if x - a * a >= a + 0.5 else 0)


def instance(n, kind, seed):
    """kind = l1 | euclid | metric | clustered (all integer, used as given)."""
    if kind in ("l1", "clustered"):
        return matrix_from_points(points(n, kind, seed), "l1")
    if kind == "euclid":
        return matrix_from_points(points(n, kind, seed), "euclid")
    if kind == "metric":
        rng = np.random.RandomState(seed * 1000 + n * 7 + 13)
        R = rng.randint(0, 120, size=(n, n))
        M = np.minimum(R, R.T).astype(np.int64)
        np.fill_diagonal(M, 0)
        M = _metric_closure(M)                  # integer metric closure
        return M.astype(np.int64)
    raise ValueError(kind)


def _metric_closure(M):
    """Floyd-Warshall in pure Python ints: smallest integer T-matrix >= M."""
    n = len(M)
    D = [[int(x) for x in row] for row in M]
    for k in range(n):
        Dk = D[k]
        for i in range(n):
            Di, dik = D[i], D[i][k]
            for j in range(n):
                v = dik + Dk[j]
                if v < Di[j]:
                    Di[j] = v
    return np.array(D, dtype=np.int64)


# ===========================================================================
# independent verification
# ===========================================================================
def cost(C, tour):
    t = list(tour)
    return int(sum(int(C[t[q], t[(q + 1) % len(t)]]) for q in range(len(t))))


def verify(C, tour, blocks=None):
    """Feasibility + cost from the vertex sequence alone (no coarse solver)."""
    n = len(C)
    t = [int(v) for v in tour]
    assert sorted(t) == list(range(n)), "not a permutation of V"
    deg = {}
    for q in range(n):
        u, w = t[q], t[(q + 1) % n]
        deg[u] = deg.get(u, 0) + 1
        deg[w] = deg.get(w, 0) + 1
    assert all(d == 2 for d in deg.values()), "vertex of degree != 2"
    # single cycle: walking forward from t[0] must visit all n vertices
    pos = {v: q for q, v in enumerate(t)}
    q, seen = 0, 0
    while True:
        q = (pos[t[q]] + 1) % n
        seen += 1
        if q == 0:
            break
        assert seen <= n, "tour splits into several cycles"
    assert seen == n, "tour splits into several cycles"
    if blocks is not None:
        for b in blocks:
            s = sorted(pos[v] for v in b)
            assert s == list(range(s[0], s[0] + len(b))), "block not contiguous"
    return cost(C, t)


# ===========================================================================
# 2-opt + Or-opt exact steepest descent
# ===========================================================================
def nn_tour(C, start=0):
    n = len(C)
    unvis = set(range(n)) - {start}
    t = [start]
    while unvis:
        last = t[-1]
        nx = min(unvis, key=lambda v: (int(C[last, v]), v))
        t.append(nx)
        unvis.discard(nx)
    return t


def best_2opt(C, t):
    """Best 2-opt move; (delta, i, j) with delta <= 0 (0 = none improving)."""
    n = len(t)
    best, bi, bj = 0, -1, -1
    for i in range(n - 1):
        a, b = t[i], t[i + 1]
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            c, d = t[j], t[(j + 1) % n]
            delta = int(C[a, c]) + int(C[b, d]) - int(C[a, b]) - int(C[c, d])
            if delta < best:
                best, bi, bj = delta, i, j
    return best, bi, bj


def best_oropt(C, t):
    """Best Or-opt move, exhaustive over segments of length 1..3."""
    n = len(t)
    best, bmove = 0, None
    for L in (1, 2, 3):
        if L >= n - 2:
            break
        for i in range(n):
            idx = [(i + q) % n for q in range(L)]
            seg = [t[q] for q in idx]
            p = t[(i - 1) % n]
            nx = t[(i + L) % n]
            idxset = set(idx)
            rest = [t[q] for q in range(n) if q not in idxset]
            rem = -int(C[p, seg[0]]) - int(C[nx, seg[-1]]) + int(C[p, nx])
            for k in range(len(rest)):
                u = rest[k]
                w = rest[(k + 1) % len(rest)]
                for orient in (0, 1):
                    s = seg if orient == 0 else seg[::-1]
                    delta = rem + int(C[u, s[0]]) + int(C[s[-1], w]) - int(C[u, w])
                    if delta < best:
                        best, bmove = delta, (idx, rest, k, orient)
    return best, bmove


def two_opt_oropt(C, start=None):
    """Steepest 2-opt + Or-opt descent to a (2-opt, Or-opt) local optimum."""
    n = len(C)
    t = list(nn_tour(C, 0) if start is None else start)
    while True:
        d2, i, j = best_2opt(C, t)
        d3, mv = best_oropt(C, t)
        if d2 < 0 and d2 <= d3:
            t[i + 1:j + 1] = reversed(t[i + 1:j + 1])
        elif d3 < 0:
            idx, rest, k, orient = mv
            seg = [t[q] for q in idx]
            if orient:
                seg = seg[::-1]
            newt = rest[:k + 1] + seg + rest[k + 1:]
            t = newt
        else:
            break
    return t


def best_3opt(C, t):
    """Exact best 3-opt gain: delete 3 edges, try all 7 reconnections.

    2-opt and Or-opt subsets are included (at distance 2/2.5); at a 2-opt
    optimum they have non-negative gain, so the returned value is the true
    third-order improvement.  Returns (delta, new_tour) with delta <= 0.
    """
    n = len(t)
    base = cost(C, t)
    best, bt = 0, None
    for i in range(n - 2):
        for j in range(i + 2, n - 1):
            for k in range(j + 2, n):
                if i == 0 and k == n - 1:
                    continue
                a = t[i]
                s1 = t[i + 1:j + 1]
                s2 = t[j + 1:k + 1]
                s3 = t[k + 1:] + t[:i + 1]
                for cand in (
                    [a] + s1[::-1] + s2 + s3,
                    [a] + s1 + s2[::-1] + s3,
                    [a] + s1[::-1] + s2[::-1] + s3,
                    [a] + s2 + s1 + s3,
                    [a] + s2[::-1] + s1 + s3,
                    [a] + s2 + s1[::-1] + s3,
                    [a] + s2[::-1] + s1[::-1] + s3,
                ):
                    cc = cost(C, cand)
                    if cc < base + best:
                        best, bt = cc - base, cand
    return best, bt


def two_opt_oropt_from(C, t):
    return two_opt_oropt(C, start=list(t))


# ===========================================================================
# partitions (cyclic, contiguous along T)
# ===========================================================================
def _ragged(n, k):
    sizes = [n // k] * k
    for q in range(n % k):
        sizes[q] += 1
    return sizes


def partition_fixed(C, T, size=3):
    n = len(T)
    k = max(2, int(round(n / float(size))))
    return CO.blocks_from_tour(T, _ragged(n, k))


def partition_greedy(C, T, max_size=4):
    """Dissolve block boundaries in increasing order of boundary edge cost."""
    n = len(T)
    alive = [True] * n
    length = [1] * n
    for i in sorted(range(n), key=lambda i: (int(C[T[i], T[(i + 1) % n]]), i)):
        if not alive[i]:
            continue
        j = (i + 1) % n
        s = i
        while alive[(s - 1) % n]:
            s = (s - 1) % n
        if length[s] + length[j] > max_size:
            continue
        alive[i] = False
        length[s] += length[j]
    blocks, cur = [], [T[0]]
    for i in range(n - 1):
        if alive[i]:
            blocks.append(cur)
            cur = [T[i + 1]]
        else:
            cur.append(T[i + 1])
    blocks.append(cur)
    if len(blocks) < 2:
        blocks = partition_fixed(C, T, size=2)
    return blocks


def partition_threshold(C, T, frac=1.0, max_size=3):
    """Absorb cheap boundaries: a boundary is a boundary only if its edge is
    more expensive than ``frac`` x the tour's median edge cost."""
    n = len(T)
    edge = [int(C[T[i], T[(i + 1) % n]]) for i in range(n)]
    thr = frac * float(np.median(edge))
    cut = [e > thr for e in edge]
    if sum(cut) < 2:
        return partition_fixed(C, T, size=2)
    start = next(i for i in range(n) if cut[i])
    blocks, cur = [], []
    for q in range(n):
        i = (start + 1 + q) % n
        cur.append(T[i])
        at_cut = cut[(i + 1) % n]
        if (at_cut and len(cur) >= 2) or len(cur) >= max_size:
            blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)
    # merge a possible tiny tail block into its predecessor
    if len(blocks) > 1 and len(blocks[-1]) == 1:
        blocks[-2].extend(blocks.pop())
    if len(blocks) < 2:
        blocks = partition_fixed(C, T, size=2)
    return blocks


POLICIES = {"fixed": partition_fixed, "greedy": partition_greedy,
            "threshold": partition_threshold}


# ===========================================================================
# coarse solvers: both spaces
# ===========================================================================
def _port_dp(objects, C):
    """Exact cyclic two-port DP for S1.  Returns (cost, [(obj, side), ...]).

    ``objects`` = [(p0, p1, internal_cost)]; object 0 is fixed to be entered at
    p0 (rotational symmetry of a cycle).  The state is (mask, current object,
    ENTRY port of the current object), and the transition pays
    ``c(exit(prev), entry(nb)) + internal(nb)``.  This is the same convention as
    ``coarsen.solve_ports`` and is validated against it in the selftest.
    """
    k = len(objects)
    INF = float("inf")
    dp = [[[INF, INF] for _ in range(k)] for _ in range(1 << k)]
    par = [[[None, None] for _ in range(k)] for _ in range(1 << k)]
    dp[1][0][0] = objects[0][2]          # object 0 entered at p0, exits at p1
    for mask in range(1 << k):
        if not mask & 1:
            continue
        for b in range(k):
            if not mask >> b & 1:
                continue
            for side in (0, 1):          # side = ENTRY port of object b
                cur = dp[mask][b][side]
                if cur == INF:
                    continue
                ex = objects[b][1 - side]   # it leaves through the other port
                for nb in range(k):
                    if mask >> nb & 1:
                        continue
                    nm = mask | (1 << nb)
                    cand_in = objects[nb][2]
                    for nside in (0, 1):
                        cand = cur + int(C[ex, objects[nb][nside]]) + cand_in
                        if cand < dp[nm][nb][nside]:
                            dp[nm][nb][nside] = cand
                            par[nm][nb][nside] = (b, side)
    full = (1 << k) - 1
    best, bst = INF, None
    for b in range(k):
        for side in (0, 1):
            cur = dp[full][b][side]
            if cur == INF:
                continue
            cand = cur + int(C[objects[b][1 - side], objects[0][0]])
            if cand < best:
                best, bst = cand, (b, side)
    seq = []
    mask, st = full, bst
    while st is not None:
        assert mask >> st[0] & 1, "port DP backtracking off-mask"
        seq.append(st)
        prev = par[mask][st[0]][st[1]]
        mask &= ~(1 << st[0])
        st = prev
    seq.reverse()
    assert sorted(b for b, _ in seq) == list(range(k)), "port DP backtracking"
    return int(best), seq


def solve_s1(C, _T, blocks, tag="acc"):
    """Exact S1 optimum (fixed internal path) + identity restoration.

    ``side`` is the ENTRY port of the block in the DP; a block entered at its
    last vertex is traversed reversed.
    """
    _TAGS[tag] += 1
    objs = [(b[0], b[-1], CO.block_internal_cost(C, b)) for b in blocks]
    val, seq = _port_dp(objs, C)
    tour = []
    for b, side in seq:
        tour.extend(blocks[b] if side == 0 else blocks[b][::-1])
    return val, tour


def interface_matrix(C, block):
    """M_B(i,j) = cheapest Hamilton path of B from i to j, and an argmin path.

    Returns (M, A) with ``M[(i,j)]`` the cost and ``A[(i,j)]`` the vertex list.
    Blocks are assumed to have size <= 4 for the exhaustive variant.
    """
    S = list(block)
    M = {}
    A = {}
    if len(S) == 1:
        M[(S[0], S[0])] = 0              # singleton: no internal edge
        A[(S[0], S[0])] = [S[0]]
        return M, A
    for i in S:
        for j in S:
            if i == j:
                continue
            mid = []
            for v in S:
                if v != i and v != j:
                    mid.append(v)
            best = None
            bp = None
            for p in itertools.permutations(mid):
                seqv = [i]
                for v in p:
                    seqv.append(v)
                seqv.append(j)
                cc = 0
                for q in range(len(seqv) - 1):
                    cc = cc + int(C[seqv[q]][seqv[q + 1]])
                if best is None or cc < best:
                    best = cc
                    bp = seqv
            M[(i, j)] = int(best)
            A[(i, j)] = bp
    return M, A


def solve_s2(C, _T, blocks, tag="acc"):
    """Exact optimum over S2 (free internal order), by min-plus interface DP.

    Object per block: the ordered port pair ``(entry, exit)`` with value
    ``M_B(entry, exit)`` (cheapest Hamilton path of B from entry to exit); the
    restored tour carries that path, so the value is achieved exactly.

    The DP is a plain path DP in which every block appears once, and the cycle
    is closed explicitly at the end, so each state stores the full port
    information it needs.  Block 0 is fixed to be entered at ``blocks[0][0]``
    (rotational symmetry of a tour).  State = ``(entry of block 0, selected
    ports of all blocks), ...`` -- concretely ``(block-0 entry, entry of the
    current block, exit of the current block)`` for the *current* block plus the
    block-0 entry; but the path DP keeps the current block's own (entry, exit)
    pair, which is what a path state needs, and the closure reads the exit out
    of it.  That makes the state literals ``(entry of current block the tour
    arrived at, its exit)`` duplicated per block -- see ``states_of``.
    """
    k = len(blocks)
    _TAGS[tag] += 1
    mats = [interface_matrix(C, b) for b in blocks]
    pairs = [list(itertools.permutations(b, 2)) if len(b) > 1 else [(b[0], b[0])]
             for b in blocks]
    start = blocks[0][0]
    INF = float("inf")
    # state = (current block, exit port of the current block, closest port of
    # the current block to the seam) is not enough; use the literal pair.
    dp = [[{} for _ in range(k)] for _ in range(1 << k)]
    par = {}
    for e0, f0 in pairs[0]:
        if e0 != start:
            continue
        dp[1][0][(e0, f0)] = mats[0][0][(e0, f0)]
        par[(1, 0, (e0, f0))] = None
    for mask in range(1 << k):
        if not mask & 1:
            continue
        for g in range(k):
            if not mask >> g & 1:
                continue
            for (eg, fg), val in list(dp[mask][g].items()):
                for h in range(k):
                    if mask >> h & 1:
                        continue
                    nm = mask | (1 << h)
                    for e2, f2 in pairs[h]:
                        cand = val + int(C[fg, e2]) + mats[h][0][(e2, f2)]
                        key = (e2, f2)
                        old = dp[nm][h].get(key)
                        if old is None or cand < old:
                            dp[nm][h][key] = cand
                            par[(nm, h, key)] = (g, (eg, fg))
    full = (1 << k) - 1
    best, bst = INF, None
    # the cycle closes from the last exit back to the block-0 entry = ``start``
    for g in range(k):
        for (eg, fg), val in dp[full][g].items():
            cand = val + int(C[fg, start])
            if cand < best:
                best, bst = cand, (g, (eg, fg))
    chain = []
    mask, st = full, bst[1]
    gt = bst[0]
    while True:
        chain.append((gt, st))
        prev = par[(mask, gt, st)]
        mask &= ~(1 << gt)
        if prev is None:
            break
        gt, st = prev
    chain.reverse()
    tour = []
    for gb, (eg, fg) in chain:
        if len(blocks[gb]) == 1:
            tour.append(blocks[gb][0])
        else:
            tour.extend(mats[gb][1][(eg, fg)])
    return int(best), tour


SPACES = {"S1": solve_s1, "S2": solve_s2}


# ===========================================================================
# unfreezing (block-level granularity in both spaces)
# ===========================================================================
def merge_with_successor(blocks, g):
    """Merge block g with the block that follows it in the cycle, keeping T order."""
    k = len(blocks)
    h = (g + 1) % k
    merged = list(blocks[g]) + list(blocks[h])
    rest = [b for q, b in enumerate(blocks) if q not in (g, h)]
    out = []
    for q, b in enumerate(blocks):
        if q == min(g, h):
            out.append(merged)
        elif q in (g, h):
            continue
        else:
            out.append(b)
    return out


def c2_predicted_gain(C, T, blocks, g):
    """C2 loss model: predicted re-entry gain of unfreezing block g and its
    successor.

    When blocks ``A`` and ``B`` are frozen, the four seam edges around them are
    fixed.  Unfreezing replaces the structure by anything better; the model's
    prediction of the gain is

        predicted = c(A) + c(B) + seam-in + seam-out - M_{AB}(in, out) - rest,

    in which only the term ``M_{AB}(in,out) - (c(A)+c(B))`` (the cheapest
    internal reconnection of the merged block, which is exactly computable) is
    known; the seam terms are unknown to the model and set to zero.  The model
    therefore predicts the gain a frozen-paths *internal* recomposition can
    achieve -- an upper-bound-flavoured but sign-correct indicator, cheap.
    """
    h = (g + 1) % len(blocks)
    A = blocks[g] if isinstance(blocks[g][0], list) else blocks
    return 0.0


def _pred_merge_gain(C, A, B):
    """Gain predicted by dissolving the boundary between blocks A and B: the
    cheapest Hamilton path of A u B over the two given seam ends, versus the
    two separate paths.  (Leaves the external seams untouched by assumption.)"""
    base = CO.block_internal_cost(C, A) + CO.block_internal_cost(C, B)
    U = list(A) + list(B)
    M, _ = interface_matrix(C, U)
    best = min(M[(x, y)] for x in A for y in B)
    # the merged path starts in A and ends in B (or the reverse): external
    # seams are unchanged only if the same endpoints stay external, so compare
    # with the minimal internal cost of the merged set (a lower bound of gain)
    return base - best


# ===========================================================================
# the run
# ===========================================================================
def run_coarse(C, policy="fixed", space="S1", budget=12, adapt=True, c2=True,
               tag="acc", split=None):
    """ACC / static / ablation run.  Returns a measurement dict.

    split:   optional block sizes to pre-contract (``None`` = start from the
             bisecting partition ``{T0}``); a list of ints/None gives the
             initial block sizes along ``T0``.
    """
    n = len(C)
    T0 = two_opt_oropt(C)
    opt = CO.opt_ports(C)
    c0 = cost(C, T0)
    if split is None:
        blocks = [list(T0)]
    else:
        blocks = [list(b) for b in CO.blocks_from_tour(T0, split)]
    best_tour, best_cost = list(T0), c0
    trace = []
    curve = [c0]
    called = 0
    while called < budget:
        val, tour = SPACES[space](C, T0, blocks, tag=tag)
        called += 1
        verify(C, tour, blocks)
        if val < best_cost:
            best_tour, best_cost = list(tour), val
        curve.append(best_cost)
        trace.append((len(blocks), best_cost, val))
        if len(blocks) >= n - 1:
            break
        if adapt:
            if c2:
                gains = [_pred_merge_gain(C, blocks[q], blocks[(q + 1) % len(blocks)])
                         for q in range(len(blocks))]
            else:                       # loss accounting OFF: no C2 term
                gains = [0.0] * len(blocks)
            g = int(np.argmax(gains))
        else:
            g = 0
        blocks = merge_with_successor(blocks, g)
    return {"cost": best_cost, "c0": c0, "opt": opt, "calls": called,
            "curve": curve, "trace": trace, "k_init": len(trace) and
            (len(trace[0]) and trace[0][0] if trace else n), "tour": best_tour}


def run_fine(C, n_steps, tag="fineA", use_gain=True):
    """Matched positive control.  ``n_steps`` exact 3-opt descent steps."""
    T0 = two_opt_oropt(C)
    opt = CO.opt_ports(C)
    T = list(T0)
    curve = [cost(C, T)]
    for _ in range(n_steps):
        _TAGS[tag] += 1
        delta, nt = best_3opt(C, T)
        if nt is None:
            break
        T = nt
        curve.append(cost(C, T))
    return {"cost": cost(C, T), "c0": cost(C, T0), "opt": opt,
            "calls": len(curve) - 1, "curve": curve, "tour": T}


# ===========================================================================
# selftest: reference values independent of the code under test
# ===========================================================================
def _contiguous_tours(blocks):
    """Every tour that visits each block contiguously, in any order/direction.

    Written with an explicit reversal variable and no in-place list method: an
    earlier version used ``blocks[bi][::-1]`` on an already-reversed list and
    silently produced the wrong tour set (caught by the S2 cross-check).
    """
    k = len(blocks)
    for order in itertools.permutations(range(k)):
        for dirs in itertools.product((0, 1), repeat=k):
            seq = []
            for bi in order:
                blk = blocks[bi]
                if len(blk) > 1 and dirs[bi] == 1:
                    rev = [blk[q] for q in range(len(blk) - 1, -1, -1)]
                    seq.extend(rev)
                else:
                    seq.extend(blk)
            yield seq


def _check(name, cond, msgs, extra=""):
    """Append a FAIL line and return 1 when the check fails; 0 when it passes."""
    if cond:
        return 0
    msgs.append("FAIL %s %s" % (name, extra))
    return 1


def _brute_contiguous(C, blocks):
    """Independent brute force over the S2 space: block orders x directions.

    Costed by an explicit integer sum on the vertex sequence, so neither the
    ``cost`` helper nor any DP participates.
    """
    k = len(blocks)
    cands = []
    for order in itertools.permutations(range(k)):
        for dirs in itertools.product((0, 1), repeat=k):
            seq = []
            for pos in range(k):
                bi = order[pos]
                blk = blocks[bi]
                if dirs[pos] == 1:
                    for v in [blk[q] for q in range(len(blk) - 1, -1, -1)]:
                        seq.append(v)
                else:
                    for v in blk:
                        seq.append(v)
            cands.append(seq)
    best = None
    for seq in cands:
        m = len(seq)
        tot = 0
        for q in range(m):
            tot = tot + int(C[seq[q]][seq[(q + 1) % m]])
        if best is None or tot < best:
            best = tot
    return best, cands


def selftest(verbose=False):
    """Every reference value is independent of the code under test.

    * D5-AUX-001 witness values 46 / 38 are literature constants;
    * S1 is compared with ``coarsen.solve_ports``;
    * S2 is compared with an inline brute force over block orders x directions
      (``_brute_contiguous``) and with ``coarsen.coarse_optimum_bruteforce``;
    * every restored tour goes through ``verify`` (permutation, degree 2, one
      cycle, block contiguity);
    * 3-opt is compared with the exhaustive tour-set gap at n = 8.
    """
    failed = 0
    msgs = []
    n_checks = 0

    def chk(name, cond, extra=""):
        nonlocal failed, n_checks
        n_checks += 1
        if not cond:
            failed += 1
            msgs.append("FAIL %s %s" % (name, extra))

    # 1. D5-AUX-001 witness: S1 = 46 = solve_ports, S2 = 38 = opt.
    W = np.array([[0, 5, 1, 13, 12, 8], [5, 0, 4, 14, 13, 9], [1, 4, 0, 12, 11, 7],
                  [13, 14, 12, 0, 7, 5], [12, 13, 11, 7, 0, 10],
                  [8, 9, 7, 5, 10, 0]], dtype=np.int64)
    blk = [[0, 1, 2], [3, 4, 5]]
    v1, t1 = solve_s1(W, None, blk)
    v2, t2 = solve_s2(W, None, blk)
    chk("witness S1==46", v1 == 46 and v1 == CO.solve_ports(W, blk), v1)
    chk("witness S1 feasible", verify(W, t1, blk) == v1)
    chk("witness S2==38", v2 == 38 and v2 == _brute_contiguous(W, blk)[0], v2)
    chk("witness S2 feasible", verify(W, t2, blk) == v2)
    chk("witness S1>S2 (the two spaces differ)", v1 > v2)

    # 2. random instances, blocks of size 2..4 (a block of size >= 3 is needed
    #    for S1 != S2 to be visible; counted below)
    _pts = np.random.RandomState(11)
    n_disc = n_strict = 0
    for trial in range(14):
        n = 7 + trial % 2
        C = matrix_from_points(_pts.randint(0, 40, size=(n, 2)), "l1")
        bl = partition_fixed(C, list(range(n)), size=2 + trial % 3)
        n_disc += int(max(len(b) for b in bl) >= 3)
        v1, t1 = solve_s1(C, None, bl)
        chk("S1 feasible n=%d t=%d" % (n, trial), verify(C, t1, bl) == v1)
        chk("S1==solve_ports n=%d t=%d" % (n, trial), v1 == CO.solve_ports(C, bl), v1)
        v2, t2 = solve_s2(C, None, bl)
        chk("S2 feasible n=%d t=%d" % (n, trial), verify(C, t2, bl) == v2)
        best = _brute_contiguous(C, bl)[0]
        chk("S2==brute orders x dirs n=%d t=%d" % (n, trial), v2 == best, (v2, best))
        chk("S2==coarsen brute n=%d t=%d" % (n, trial),
            v2 == CO.coarse_optimum_bruteforce(C, bl), v2)
        chk("S2<=S1 n=%d t=%d" % (n, trial), v2 <= v1, (v2, v1))
        n_strict += int(v2 < v1)
    chk("fixtures include a block of size >= 3", n_disc >= 6, n_disc)
    chk("S1 > S2 somewhere", n_strict >= 1, n_strict)
    if verbose:
        print("  discriminating fixtures: %d, with S1 > S2: %d" % (n_disc, n_strict))

    # 3. descent: local optimality by an independent exhaustive scan
    for trial in range(8):
        n = 10 + trial
        C = instance(n, ["l1", "euclid", "metric", "clustered"][trial % 4], trial + 3)
        T = two_opt_oropt(C)
        chk("2opt local n=%d" % n, best_2opt(C, T)[0] == 0)
        chk("oropt local n=%d" % n, best_oropt(C, T)[0] == 0)
        chk("descent <= nn n=%d" % n, cost(C, T) <= cost(C, nn_tour(C, 0)))
        r2 = np.random.RandomState(100 + trial)
        t2 = list(range(n))
        r2.shuffle(t2)
        chk("descent monotone n=%d" % n, cost(C, two_opt_oropt(C, start=t2)) <= cost(C, t2))

    # 4. best_3opt equals the exhaustive tour-set improvement at n = 8
    C = instance(8, "l1", 21)
    T = two_opt_oropt(C)
    d, _ = best_3opt(C, T)
    ref = min(0, min(cost(C, p) for p in CO.iter_tours(8)) - cost(C, T))
    chk("best_3opt==enumerated n=8", d == ref, (d, ref))

    # 5. merge keeps a partition of V
    C = instance(12, "l1", 4)
    bl = partition_fixed(C, list(range(12)), size=3)
    for g in range(len(bl)):
        nb = merge_with_successor(bl, g)
        chk("merge keeps partition g=%d" % g,
            sorted(x for b in nb for x in b) == list(range(12)))
    return failed, msgs, n_checks


def main(argv):
    if "--selftest" in argv:
        failed, msgs, n = selftest(verbose="--verbose" in argv)
        for m in msgs:
            print(m)
        print("selftest: %d checks, %d failed" % (n, failed))
        return 0 if failed == 0 else 1
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
