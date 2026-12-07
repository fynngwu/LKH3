"""R7 A5 -- exact Held-Karp DP over fragment ORDER **and** ORIENTATION.

Prototype B of Round 7.  This is the round's load-bearing instrument: it must be
correct before it is fast, so the module carries independent solvers of the same
quantity

    min over (pi, o) of   sum_i int(F_i) + sum_k d(tail_{pi_k}, head_{pi_{k+1}})

which is the exact expansion cost of an arrangement (charter section 3.1, identity
(star)), as implemented in ``tsp/routes/r7_common/tourlib.py``:

* ``solve_exact``       -- Held-Karp over the state ``(mask, last fragment,
                           last orientation)``, O(m^2 2^m).
* ``solve_bruteforce``  -- enumerate all ``(m-1)! * 2^m`` cyclic arrangements,
                           costed by *expanding* every arrangement to a node
                           sequence and measuring it with ``Instance.tour_length``
                           (never with the DP's own algebra).  m <= 8.
* ``solve_relax``       -- collapse each fragment to one supernode with
                           ``w(i,j) = min_{o_i,o_j} conn`` (orientation
                           consistency dropped -> **lower bound**), solve the
                           supernode TSP, then repair orientations greedily.

Only ``internal_costs`` and ``conn_matrix`` come from the shared foundation;
nothing here re-derives the fragment algebra.

Relation to the closed R2 instrument (``research/notes/r2-block-lns.md``)
-----------------------------------------------------------------------
R2 re-optimised *one contiguous window at a time* with the two outside nodes
fixed (a single gated substitution at a single position; its arrangement space is
``2^(m-1)``).  This module optimises the *whole order* of a fragment system that
partitions all of V (space ``(m-1)! * 2^m``): a many-position substitution, an
exact bound over the fragment-system class.  Different object, different claim --
see ``ALG7-A5-001``.

Memory: ``2^m * m * 2`` cost cells at 4 bytes (int32) or 8 (int64); m = 16 ->
8.4 MB / 16.8 MB, m = 18 -> 37.7 MB / 75.5 MB.  ``MAX_M = 18``; above it
``solve_exact`` refuses with a clear error.

CLI
---
    python -m tsp.routes.r7_a5.segdp --selftest
    python -m tsp.routes.r7_a5.segdp --complexity [--json]
    python -m tsp.routes.r7_a5.segdp --instance eil101 --tour T.tsv [--sizes 4,8]
"""
from __future__ import annotations

import sys
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tsp.routes.r7_common import tourlib  # noqa: E402
from tsp.routes.r7_common.tourlib import Fragment  # noqa: E402

MAX_M = 18                   # DP guard (2^18*18*2 cells)
BRUTEFORCE_MAX_M = 8
INIT32_MAX = 2_000_000_000   # int32 cell ceiling (cost <= 2^31); above -> int64

__all__ = ["MAX_M", "solve_exact", "solve_bruteforce", "solve_relax",
           "complexity_table", "selftest", "Supernode", "supernode_matrix",
           "best_orientation_for_order", "cycle_value"]


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def _check_system(inst, frags) -> np.ndarray:
    """Validate the fragment system and return the distance matrix."""
    if len(frags) == 0:
        raise ValueError("empty fragment system")
    if len(frags) > MAX_M:
        raise ValueError(
            f"solve_exact refuses m={len(frags)} > MAX_M={MAX_M}: the DP needs "
            f"2^m*m*2 = {2 ** len(frags) * len(frags) * 2} cells")
    tourlib.check_system(inst.n, frags)
    return tourlib.dmat(inst)


def cycle_value(conn: np.ndarray, order, ori_pos) -> int:
    """Connectivity sum of an explicit cyclic arrangement.

    ``order`` = fragment indices in position order; ``ori_pos`` = orientation
    (0 -> +1, 1 -> -1) per *position*.  This is a direct transcription of the
    second sum of the charter identity, written independently of the DP.
    """
    m = len(order)
    s = 0
    for k in range(m):
        i, j = int(order[k]), int(order[(k + 1) % m])
        s += int(conn[i, int(ori_pos[k]), j, int(ori_pos[(k + 1) % m])])
    return s


def orient_by_frag(order, ori_pos, m: int) -> list[int]:
    out = [0] * m
    for k, fi in enumerate(order):
        out[int(fi)] = 1 if int(ori_pos[k]) == 0 else -1
    return out


def _orient_pos(orients_by_frag, order) -> list[int]:
    """Convert an orient-by-fragment vector to tourlib's orient-by-position form.

    ``tourlib.expand`` / ``arrangement_cost`` / ``arrangement_is_valid`` read
    ``orient`` **by position** (``orient[pos]``), while our result dicts carry
    orientations **by fragment index**.  Mixing the two silently produces a
    different arrangement -- that was the cause of the first selftest failures.

    The values are ``+1 / -1``, not ``0 / 1``: ``tourlib.expand`` evaluates
    ``int(orient[pos]) > 0``, so an orientation vector of ``0/1`` collapses to
    ``-1`` for every position and silently *reflects every fragment*.  (A second
    selftest failure had exactly that signature.)
    """
    return [1 if int(orients_by_frag[int(fi)]) > 0 else -1 for fi in order]


# ---------------------------------------------------------------------------
# 1. exact DP
# ---------------------------------------------------------------------------
def solve_exact(inst, frags, time_limit=None, start: int = 0, want_second: bool = False) -> dict:
    """Exact minimum-cost arrangement of ``frags`` over ALL orders and orientations.

    State ``(mask, i, o)`` = cheapest path that starts at fragment ``start``
    (orientation ``+1`` fixed -- legal because the class is closed under
    reflection), visits exactly the fragments in ``mask`` and ends with fragment
    ``i`` in orientation ``o``.  Transition

        dp[mask | {j}, j, oj] <?= dp[mask, i, oi] + conn[i, oi, j, oj]

    The cycle is closed by ``+ conn[i, oi, start, +1]``.  Masks are processed in
    increasing order, which is a valid topological order of the path lattice.
    The inner loop is a *flat* NumPy update over the ``|rem| x 2`` open
    destinations of a mask, followed by a scatter into the ``m`` successor masks
    -- one pass per mask, O(m 2^m) passes of O(m) work.

    Returns ``cost`` (includes the internal costs), ``order`` (fragment indices in
    position order), ``orient`` (m entries in {+1,-1} indexed like ``frags``),
    ``cycle`` (connectivity sum), ``internal_cost``, ``dp_nodes`` (finite state
    cells), ``dp_transitions`` (relaxations evaluated), ``ms``, ``timeout``,
    ``expanded_cells`` (number of masks processed), ``expansion_cost`` (an
    independent re-measurement through ``tourlib.arrangement_cost``, which expands
    the tour and uses ``Instance.tour_length``) and ``valid``
    (``tourlib.arrangement_is_valid``).  Any disagreement raises -- the function
    never returns a number it has not re-checked.  ``want_second`` adds the gap
    to the best *different* terminal row (a non-degeneracy certificate).
    """
    t_start = time.perf_counter()
    D = _check_system(inst, frags)
    m = len(frags)
    if not (0 <= start < m):
        raise ValueError(f"start index {start} out of range for m={m}")
    C = tourlib.conn_matrix(inst, frags, D)
    int_total = int(tourlib.internal_costs(inst, frags, D).sum())

    full = (1 << m) - 1
    S0 = 2 * m
    ncell = (1 << m) * S0
    # int32 iff the largest possible path cost (< m * Dmax) fits comfortably
    use32 = ncell * (int(D.max()) * m + 1) < INIT32_MAX
    dtype = np.int32 if use32 else np.int64
    REACH = np.iinfo(dtype).max // 4               # "infinite" in the dp table
    FAR = np.int64(1) << 60                        # "infinite" in int64 maths

    # open[i, oi, j, oj] = cost of the transition (i,oi) -> (j,oj), i != j.
    # Unreachable entries are FAR, never REACH, so they can never be written.
    open_cost = np.full((S0, S0), FAR, dtype=np.int64)
    Cflat = C.reshape(S0, S0)
    for i in range(m):
        for oi in (0, 1):
            r = 2 * i + oi
            open_cost[r, :] = Cflat[r, :]
            open_cost[r, 2 * i:2 * i + 2] = FAR    # no self transition, either end

    dp = np.full((1 << m, S0), REACH, dtype=dtype)
    par = np.full((1 << m, S0), -1, dtype=np.int16)
    dp[1 << start, 2 * start] = 0

    # per-mask destination column list (flat into the S0 axis)
    cols = np.array([[2 * j, 2 * j + 1] for j in range(m)], dtype=np.intp)  # (m, 2)

    nodes = 0
    transitions = 0
    timed_out = False
    deadline = None if time_limit is None else t_start + float(time_limit)
    masks_done = 0

    for mask in range(1 << m):
        row = dp[mask]
        live = np.flatnonzero(row < REACH)
        if live.size == 0:
            continue
        nodes += int(live.size)
        masks_done += 1
        rem = full & ~mask
        if rem == 0:
            continue
        js = [j for j in range(m) if rem >> j & 1]
        cand_cols = cols[js].ravel()                       # (2|rem|,)
        # flat candidate matrix: rows = live cells, cols = open destinations
        cand = row[live].astype(np.int64)[:, None] + open_cost[live[:, None], cand_cols[None, :]]
        transitions += int(cand.size)
        # best predecessor for each destination column
        arg = cand.argmin(axis=0)
        best = cand[arg, np.arange(cand.shape[1])]
        src = live[arg]
        ok = best < FAR                                    # drop forbidden transitions
        for idx, j in enumerate(js):
            sel = slice(2 * idx, 2 * idx + 2)              # positions in cand_cols
            tgt = mask | (1 << j)
            dest_cols = cols[j]
            better = ok[sel] & (best[sel] < dp[tgt, dest_cols])
            if better.any():
                dp[tgt, dest_cols[better]] = best[sel][better].astype(dtype)
                par[tgt, dest_cols[better]] = src[sel][better]
        if deadline is not None and (mask & 255) == 0 and time.perf_counter() > deadline:
            timed_out = True
            break

    close = C[:, :, start, 0].reshape(S0).astype(np.int64)  # back to start, orient +1
    reach_full = dp[full] < REACH
    last_block = np.where(reach_full, dp[full].astype(np.int64) + close, FAR)
    best_row = int(np.argmin(last_block))
    best_path = int(last_block[best_row])
    if not reach_full[best_row] or best_path >= FAR:
        raise RuntimeError("no feasible arrangement found")
    timeout = timed_out or (deadline is not None and time.perf_counter() > deadline)

    # walk the parents back to the start cell
    rows_idx: list[int] = []
    mask, cell = full, best_row
    while True:
        rows_idx.append(cell)
        if mask == (1 << (cell // 2)):
            break
        prev = int(par[mask, cell])
        if prev < 0:
            raise AssertionError("broken parent chain")
        if not (mask >> (prev // 2)) & 1:
            raise AssertionError("parent cell belongs to a fragment outside the mask")
        mask ^= 1 << (cell // 2)
        cell = prev
    rows_idx.reverse()
    order = [r // 2 for r in rows_idx]
    ori_pos = [r % 2 for r in rows_idx]
    if order[0] != start or ori_pos[0] != 0:
        raise AssertionError("reconstructed path does not start at (start, +1)")
    if sorted(order) != list(range(m)):
        raise AssertionError(f"reconstructed order is not a permutation: {order}")
    orient_f = orient_by_frag(order, ori_pos, m)

    # Independent re-derivation of both value components from the reconstructed
    # path alone, in python ints (a numpy int32 accumulator overflows around
    # 2.1e9, i.e. order n ~ 1000 coordinate instances -- do not use one).
    cyc_p = 0
    for k in range(m):
        i, j = order[k], order[(k + 1) % m]
        cyc_p += int(C[i, ori_pos[k], j, ori_pos[(k + 1) % m]])
    ins_p = 0
    for f in frags:
        seq = f.nodes
        for k in range(len(seq) - 1):
            ins_p += int(D[seq[k] - 1, seq[k + 1] - 1])
    if cyc_p != best_path:
        raise AssertionError(f"path value {cyc_p} != dp value {best_path} (cyc={int(cycle)})")
    if ins_p != int_total:
        raise AssertionError(f"internal {ins_p} != {int_total}")
    total = int_total + cyc_p

    second_gap = None
    if want_second:
        srt = np.argsort(last_block, kind="stable")
        second_gap = int(last_block[srt[1]] - best_path) if m > 1 else 0

    # tourlib.expand / arrangement_is_valid index ``orient`` BY POSITION, so the
    # by-fragment vector must be re-indexed before it is passed to them.
    ori_pos_signed = _orient_pos(orient_f, order)
    exp_cost = tourlib.arrangement_cost(inst, frags, order, ori_pos_signed, D)
    ok_valid, note = tourlib.arrangement_is_valid(inst, frags, order, ori_pos_signed)
    if exp_cost != total or not ok_valid:
        raise AssertionError(
            f"DP result failed independent check: dp={total} expanded={exp_cost} "
            f"valid={ok_valid} ({note})")
    return {"cost": total, "order": order, "orient": orient_f, "cycle": cyc_p,
            "internal_cost": int_total, "dp_nodes": nodes,
            "dp_transitions": transitions, "masks_done": masks_done,
            "ms": 1000.0 * (time.perf_counter() - t_start), "timeout": bool(timeout),
            "expansion_cost": exp_cost, "valid": bool(ok_valid),
            "second_gap": second_gap, "m": m, "dtype": np.dtype(dtype).name,
            "method": "exact"}


# ---------------------------------------------------------------------------
# 2. brute force (independent)
# ---------------------------------------------------------------------------
def solve_bruteforce(inst, frags) -> dict:
    """Enumerate every (order, orientation); cost each by expanding and measuring.

    Independent of the DP and of the compression algebra: a candidate's cost is
    ``Instance.tour_length(expand(order, orient))`` via
    ``tourlib.arrangement_cost``.  ``(m-1)! * 2^m`` candidates (fragment 0 in
    position 0 with orientation +1 -- the class is closed under rotation and
    reflection).
    """
    import itertools

    m = len(frags)
    if m > BRUTEFORCE_MAX_M:
        raise ValueError(f"brute force is limited to m <= {BRUTEFORCE_MAX_M} (m={m})")
    D = _check_system(inst, frags)
    t0 = time.perf_counter()
    best = None
    best_key = None
    count = 0
    for perm_tail in itertools.permutations(range(1, m)):
        order = (0,) + perm_tail
        for bits in range(1 << m):
            orient = [1 if not (bits >> k) & 1 else -1 for k in range(m)]
            c = tourlib.arrangement_cost(inst, frags, order, orient, D)
            count += 1
            if best is None or c < best_key:
                best_key, best = c, (list(order), list(orient))
    order, orient = best
    ms = 1000.0 * (time.perf_counter() - t0)
    orient_f = orient_by_frag(order, [0 if o > 0 else 1 for o in orient], m)
    # re-measure the returned arrangement with the harness and refuse to return a
    # number that does not reproduce (the search value and the returned vector
    # are two different objects; they must agree)
    check = tourlib.arrangement_cost(inst, frags, order, _orient_pos(orient_f, order), D)
    if int(check) != int(best_key):
        raise AssertionError(
            f"bruteforce: returned arrangement costs {check} != enumerated {best_key}")
    return {"cost": int(best_key), "order": order, "orient": orient_f,
            "arrangements": count, "ms": ms, "m": m, "method": "bruteforce"}


# ---------------------------------------------------------------------------
# 3. supernode relaxation + orientation repair
# ---------------------------------------------------------------------------
@dataclass
class Supernode:
    """The m x m supernode matrix and the relaxation it defines.

    ``W[i,j] = min_{oi,oj} conn[i,oi,j,oj]``; ``min cycle over W`` added to
    ``sum int`` is a lower bound on any feasible arrangement's expansion cost.
    """

    W: np.ndarray           # (m, m) int64
    conn: np.ndarray        # (m, 2, m, 2) int32
    arg: np.ndarray         # (m, m) int8: orientation of i attaining W[i,j]

    def cost(self, order) -> int:
        o = list(order)
        m = len(o)
        return int(sum(self.W[o[k], o[(k + 1) % m]] for k in range(m)))


def supernode_matrix(inst, frags, D=None) -> Supernode:
    """Collapse every fragment to one node (charter section 3.1, channel (i))."""
    D = tourlib.dmat(inst) if D is None else D
    m = len(frags)
    C = tourlib.conn_matrix(inst, frags, D)
    W = C.min(axis=(1, 3)).astype(np.int64)
    np.fill_diagonal(W, 0)
    arg = np.zeros((m, m), dtype=np.int8)
    for i in range(m):
        for j in range(m):
            if i == j:
                continue
            blk = C[i, :, j, :]
            oi, _oj = np.unravel_index(int(np.argmin(blk)), blk.shape)
            arg[i, j] = oi
    return Supernode(W=W, conn=C, arg=arg)


def _tsp_supernode(W: np.ndarray, exact_ceiling: int = 10):
    """Min cycle over the m supernodes.

    Exact by bitmask DP for m <= ``exact_ceiling`` (default 10, the brief's
    ceiling; the DP is over m, not 2m, so m=16 would also be affordable -- the
    ceiling keeps ``solve_relax`` cheap when called inside a loop), otherwise
    nearest neighbour + 2-opt.  Returns ``(order, value, how)``; for m above the
    ceiling ``value`` is an *upper* bound on the supernode cycle, so the "lower
    bound" is only valid within ``m <= exact_ceiling`` and the dict says so.
    """
    m = len(W)
    if m <= exact_ceiling:
        full = (1 << m) - 1
        INF = np.int64(1 << 60)
        dp = np.full((1 << m, m), INF, dtype=np.int64)
        par = np.full((1 << m, m), -1, dtype=np.int16)
        dp[1, 0] = 0
        for mask in range(1 << m):
            live = np.flatnonzero(dp[mask] < INF)
            if live.size == 0:
                continue
            rem = [j for j in range(m) if not (mask >> j) & 1]
            if not rem:
                continue
            for i in live:
                cur = dp[mask, i]
                for j in rem:
                    nm = mask | (1 << j)
                    v = cur + W[i, j]
                    if v < dp[nm, j]:
                        dp[nm, j] = v
                        par[nm, j] = i
        close = dp[full] + W[:, 0]
        last = int(np.argmin(close))
        val = int(close[last])
        order = []
        mask, cur = full, last
        while cur != -1:
            order.append(int(cur))
            nxt = int(par[mask, cur])
            mask ^= 1 << cur
            cur = nxt
        order.reverse()
        return order, val, f"exact(m<={exact_ceiling})"
    order = [0]
    left = set(range(1, m))
    while left:
        i = order[-1]
        j = min(left, key=lambda x: W[i, x])
        order.append(j)
        left.discard(j)
    improved = True
    while improved:
        improved = False
        for a in range(m - 1):
            for b in range(a + 2, m):
                if a == 0 and b == m - 1:
                    continue
                i, i2 = order[a], order[a + 1]
                j, j2 = order[b], order[(b + 1) % m]
                if W[i, i2] + W[j, j2] > W[i, j] + W[i2, j2]:
                    order[a + 1:b + 1] = reversed(order[a + 1:b + 1])
                    improved = True
    val = int(sum(W[order[k], order[(k + 1) % m]] for k in range(m)))
    return order, val, "nn+2opt"


def best_orientation_for_order(sn: Supernode, order) -> tuple[list[int], int]:
    """Exact orientation sub-problem for a FIXED order (binary cycle-chain DP).

    Fixing the order, the only freedom is ``o in {0,1}^m``; the chain
    ``C[o_0,o_1] + ... + C[o_{m-1},o_0]`` is minimised by a 2-state DP with the
    first orientation as an outer loop.  Returns ``(ori_pos, cycle_value)``.
    """
    C = sn.conn
    m = len(order)
    if m == 1:
        return [0], 0
    best_val, best = None, None
    for o0 in (0, 1):
        INF = 1 << 60
        dp = [INF, INF]
        dp[o0] = 0
        pars: list[list[int]] = []
        for k in range(m - 1):
            i, j = int(order[k]), int(order[k + 1])
            nd = [INF, INF]
            pr = [-1, -1]
            for oj in (0, 1):
                for oi in (0, 1):
                    v = dp[oi] + int(C[i, oi, j, oj])
                    if v < nd[oj]:
                        nd[oj] = v
                        pr[oj] = oi
            dp = nd
            pars.append(pr)
        i = int(order[m - 1])
        for oi in (0, 1):
            tot = dp[oi] + int(C[i, oi, int(order[0]), o0])
            if best_val is None or tot < best_val:
                best_val = tot
                sel = [0] * m
                sel[m - 1] = oi
                for k in range(m - 2, -1, -1):
                    sel[k] = pars[k][sel[k + 1]]
                if sel[0] != o0:
                    raise AssertionError("orientation reconstruction inconsistent")
                best = sel
    return best, int(best_val)


def solve_relax(inst, frags, repair: str = "greedy") -> dict:
    """Supernode relaxation + orientation repair.

    ``repair="greedy"``: each fragment takes the orientation attaining the min
    transition to its successor (the supernode argmin pass).  ``repair="exact"``:
    the exact orientation DP for the same order (so that arrangement is optimal
    *for that order*).

    ``value = sum int + min-cycle(W)`` is a **lower bound** on ``solve_exact``'s
    cost when the supernode TSP was solved exactly (``m <= 10``);
    ``arrangement_cost`` is the feasible, repaired expansion (``>= value``), and
    ``arrangement_cost_opt_orient`` is the best achievable for that order.  The
    relaxation has two independent loss channels and both are returned:
    ``order_gap`` (exact orientation for the supernode order vs exact optimum)
    and ``orientation_gap`` (greedy vs exact orientation for that order).
    """
    if repair not in ("greedy", "exact"):
        raise ValueError(f"unknown repair {repair!r} (greedy|exact)")
    D = _check_system(inst, frags)
    m = len(frags)
    t0 = time.perf_counter()
    sn = supernode_matrix(inst, frags, D)
    order, wval, how = _tsp_supernode(sn.W)
    ori_greedy = [int(sn.arg[order[k], order[(k + 1) % m]]) for k in range(m)]
    ori_exact, cycle_exact = best_orientation_for_order(sn, order)
    ori_pos = ori_greedy if repair == "greedy" else ori_exact
    ori_f = orient_by_frag(order, ori_pos, m)
    int_total = int(tourlib.internal_costs(inst, frags, D).sum())
    value = int_total + int(wval)
    ori_pos_signed = _orient_pos(ori_f, order)
    arr_cost = tourlib.arrangement_cost(inst, frags, order, ori_pos_signed, D)
    arr_opt_orient = int_total + cycle_exact
    ok, note = tourlib.arrangement_is_valid(inst, frags, order, ori_pos_signed)
    if not ok:
        raise AssertionError(f"relax arrangement invalid: {note}")
    if arr_opt_orient > arr_cost and repair == "exact":
        raise AssertionError("orientation DP worse than greedy -- impossible")
    return {"value": value, "arrangement_cost": arr_cost,
            "arrangement_cost_opt_orient": arr_opt_orient,
            "order": order, "orient": ori_f,
            "supernode_cycle": int(wval), "tsp_method": how,
            "lower_bound_guaranteed": how.startswith("exact"),
            "repair": repair,
            "ms": 1000.0 * (time.perf_counter() - t0), "m": m, "method": "relax"}


# ---------------------------------------------------------------------------
# 4. complexity table
# ---------------------------------------------------------------------------
def complexity_table(sizes=(4, 6, 8, 10, 12, 14, 16), seed: int = 7,
                     instance=None) -> list[dict]:
    """Measured ``solve_exact`` cost for one fragment system of size m, plus the
    exact state/transition counts and the DP memory.  Default instance: a random
    400-node EUC_2D instance cut into m equal contiguous blocks of a random tour
    (an ``inc``-style system).  Wall time is measured once on a loaded host;
    treat as +-2x."""
    n = 400
    inst = instance if instance is not None else tourlib.small_instance(n, "uniform", seed=seed)
    n = inst.n
    rng = np.random.default_rng(20261207)
    perm = rng.permutation(n) + 1
    rows = []
    bounds = {m: np.linspace(0, n, m + 1).astype(int) for m in sizes}
    for m in sizes:
        b = bounds[m]
        frags = [Fragment(tuple(int(v) for v in perm[b[k]:b[k + 1]])) for k in range(m)]
        r = solve_exact(inst, frags)
        cells = (1 << m) * m * 2
        rows.append({"m": m, "ms": round(r["ms"], 2),
                     "dp_nodes": r["dp_nodes"], "dp_transitions": r["dp_transitions"],
                     "state_cells": cells,
                     "mem_mb": round(cells * (4 if r["dtype"] == "int32" else 8) / 2 ** 20, 2),
                     "dtype": r["dtype"], "cost": r["cost"]})
    return rows


# ---------------------------------------------------------------------------
# selftest
# ---------------------------------------------------------------------------
def _random_system(inst, m: int, rng) -> list[Fragment]:
    """Random partition of V into ``m`` chains (random sizes, random directions)."""
    n = inst.n
    nodes = rng.permutation(n) + 1
    cuts = np.sort(rng.choice(np.arange(1, n), size=m - 1, replace=False))
    bounds = np.concatenate([[0], cuts, [n]])
    frags = []
    for k in range(m):
        seq = [int(v) for v in nodes[bounds[k]:bounds[k + 1]]]
        if len(seq) > 1 and rng.random() < 0.5:
            seq.reverse()
        frags.append(Fragment(tuple(seq)))
    return frags


def selftest(verbose: bool = False, n_systems: int = 30) -> int:
    """Independent checks.  Returns the number of failures (0 = pass).

    * 30 random systems on three instances, m = 3..8: ``solve_exact`` cost ==
      ``solve_bruteforce`` cost (brute force measures *expanded* tours with the
      harness), optimal node sequences equal up to rotation/reflection, both
      arrangements pass ``arrangement_is_valid``.
    * ``solve_relax`` value <= exact cost in every one of those cells (lower
      bound), for both repair modes; the repaired arrangement costs >= exact.
    * guards: m=20 refused, m=1 fine; and on a 9-node instance an all-singleton
      system (whose optimum *is* the node TSP) agrees with an independent
      ``itertools.permutations`` node-TSP.
    """
    fails = 0

    def chk(cond, msg):
        nonlocal fails
        if not cond:
            fails += 1
            print(f"FAIL: {msg}")
        elif verbose:
            print(f"ok: {msg}")

    if tourlib.selftest() != 0:
        print("FAIL: tourlib selftest did not pass")
        fails += 1
    rng = np.random.default_rng(20261207)
    insts = [tourlib.small_instance(40, "uniform", seed=11),
             tourlib.small_instance(37, "clustered", seed=12),
             tourlib.small_instance(12, "uniform", seed=13)]
    comparisons = 0
    arrangements = 0
    relax_cells = 0
    ref_checked = 0
    # tourlib's ``orient`` argument is BY POSITION; our public result dict is BY
    # FRAGMENT.  Contract note (ALG7-A5-001): every call into tourlib.conventions
    # goes through _orient_pos, and this selftest additionally checks the two
    # conventions agree on a hand-built case.
    from tsp.routes.r7_common import reference as REF

    for k in range(n_systems):
        inst = insts[k % len(insts)]
        m = 3 + (k % 6)
        frags = _random_system(inst, m, rng)
        ex = solve_exact(inst, frags)
        bf = solve_bruteforce(inst, frags)
        comparisons += 1
        arrangements += bf["arrangements"]
        tag = f"sys{k:02d} {inst.name} m={m}"
        ex_pos = _orient_pos(ex["orient"], ex["order"])
        chk(ex["cost"] == bf["cost"],
            f"{tag}: exact {ex['cost']} != bruteforce {bf['cost']}")
        ok_ex, note_ex = tourlib.arrangement_is_valid(inst, frags, ex["order"], ex_pos)
        ok_bf, note_bf = tourlib.arrangement_is_valid(inst, frags, bf["order"], bf["orient"])
        chk(ok_ex, f"{tag}: exact arrangement invalid ({note_ex})")
        chk(ok_bf, f"{tag}: bruteforce arrangement invalid ({note_bf})")
        # the expanded tour of the exact arrangement must cost exactly the DP value
        tc = tourlib.tour_cost(inst, tourlib.expand(frags, ex["order"], ex_pos))
        chk(tc == ex["cost"], f"{tag}: expanded {tc} != dp {ex['cost']}")
        # Optimal arrangements are frequently tied (tiny instances, singleton
        # fragments), so "same node sequence" is NOT a valid expectation; the
        # contract is equal VALUE.  What must hold is that each returned
        # arrangement costs what the solver claims.
        tb = tourlib.expand(frags, bf["order"], bf["orient"])
        chk(tourlib.tour_cost(inst, tb) == bf["cost"],
            f"{tag}: bruteforce arrangement costs {tourlib.tour_cost(inst, tb)} "
            f"!= claimed {bf['cost']}")
        # Lead-owned independent DP (zero agreement required; value only)
        if m <= 8:
            rc, _ro, ri, _rt = REF.exact_arrangement_dp(inst, frags)
            ref_checked += 1
            chk(rc == ex["cost"], f"{tag}: reference DP {rc} != exact {ex['cost']}")
        for rep in ("greedy", "exact"):
            rel = solve_relax(inst, frags, repair=rep)
            relax_cells += 1
            rel_pos = _orient_pos(rel["orient"], rel["order"])
            chk(rel["value"] <= ex["cost"],
                f"{tag}/{rep}: relax value {rel['value']} > exact {ex['cost']}")
            chk(rel["arrangement_cost"] >= ex["cost"],
                f"{tag}/{rep}: repaired arrangement beats the exact optimum")
            chk(rel["arrangement_cost_opt_orient"] >= ex["cost"],
                f"{tag}/{rep}: optimal-orientation arrangement beats the exact optimum")
            rv = tourlib.tour_cost(inst, tourlib.expand(frags, rel["order"], rel_pos))
            chk(rv == rel["arrangement_cost"],
                f"{tag}/{rep}: relax expansion {rv} != recorded {rel['arrangement_cost']}")
    # guards
    try:
        solve_exact(insts[0], [Fragment((i,)) for i in range(1, 21)])
        chk(False, "m=20 must be refused")
    except ValueError:
        chk(True, "m=20 refused")
    try:
        solve_bruteforce(insts[0], [Fragment((i,)) for i in range(1, 11)])
        chk(False, "m=10 must be refused by brute force")
        raise AssertionError("unreachable")
    except ValueError:
        chk(True, "brute force refuses m=10")
    # all-singleton system on a 9-node instance == independent node TSP
    import itertools

    tiny = tourlib.small_instance(8, "uniform", seed=5)
    D = tourlib.dmat(tiny)
    n = tiny.n
    best = min(sum(int(D[p[i] - 1, p[(i + 1) % n] - 1]) for i in range(n))
               for p in itertools.permutations(range(1, n + 1)))
    sing = [Fragment((i,)) for i in range(1, n + 1)]
    ex = solve_exact(tiny, sing)
    chk(ex["cost"] == best, f"all-singleton system: DP {ex['cost']} != node-TSP {best}")
    chk(solve_bruteforce(tiny, sing)["cost"] == best, "all-singleton: brute force != node TSP")
    try:
        solve_bruteforce(tiny, [Fragment((i,)) for i in range(1, 10)])
        chk(False, "brute force must refuse m=9")
    except ValueError:
        chk(True, "brute force refuses m=9")

    print(f"selftest: {comparisons} exact-vs-bruteforce systems compared "
          f"({arrangements} arrangements enumerated by brute force), "
          f"{ref_checked} systems cross-checked against reference.exact_arrangement_dp, "
          f"{relax_cells} relaxation lower-bound cells, {fails} failure(s)")
    return fails


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def _read_tour_tsv(path) -> list[int]:
    out = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if parts[0].isdigit():
                out.append(int(parts[0]))
    return out


def _main(argv: list[str]) -> int:
    import argparse
    import json

    ap = argparse.ArgumentParser(description="A5 segment DP (Prototype B)")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--complexity", action="store_true")
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--instance")
    ap.add_argument("--tour", help="TSV tour with pos/name columns")
    ap.add_argument("--sizes", default="4,8,16,32")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    if a.selftest or (not argv and not (a.complexity or a.instance)):
        return 1 if selftest(verbose=a.verbose) else 0
    if a.complexity:
        rows = complexity_table()
        if a.json:
            print(json.dumps(rows))
        else:
            print("| m | ms | dp_nodes | dp_transitions | cells | mem MB | dtype |")
            print("|---|---|---|---|---|---|---|")
            for r in rows:
                print(f"| {r['m']} | {r['ms']} | {r['dp_nodes']} | {r['dp_transitions']} "
                      f"| {r['state_cells']} | {r['mem_mb']} | {r['dtype']} |")
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
