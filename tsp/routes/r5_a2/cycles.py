"""cycles — the cyclic min-plus composition (the correct coarse solver).

A tour that visits every block of a partition ``B_1..B_k`` **contiguously** (one
contiguous run per block) is, up to rotation, a sequence of blocks
``pi(1)..pi(k)``; inside block ``Bl`` it uses a spanning path whose two endpoints
are the two vertices joined to the neighbouring blocks.  Hence

    opt(S1) = min over block orders pi, over (in_l, out_l) in Bl x Bl, in_l != out_l
              [ sum_l M_{Bl}(in_l, out_l)
                + sum_l c(out_l, in_{l+1}) ]  with index cyclic.

Two exact algorithms:

* :func:`cyclic_composition` — enumerate every subset S of blocks and every pair
  of ports (i, j) with i, j in S, and compute the cheapest path that *starts* at
  i, visits all blocks of S contiguously once each, and *ends* at j, all via
  min-plus products of the interface matrices.  The tour is closed by
  ``+ c(j, i)``.  This is the direct cyclic composition; it is what the
  ``solve_ports``-style DP does in another form.
* :func:`cyclic_dp` — the subset DP with state
  ``(mask, last block, entry port, exit port)``: carrying the *entry port*
  (not just the exit port) is what repairs the AUD-V-5-001 defect.

Both are validated against :func:`cyclic_bruteforce` (all tours, filtered to
those visiting every block in exactly one contiguous run).
"""
from __future__ import annotations

import itertools
import math
import numpy as np
from typing import Dict, List, Sequence, Tuple

from . import core
INF = math.inf


# --------------------------------------------------------------------------
# the space of tours that visit every block contiguously once
# --------------------------------------------------------------------------
def block_runs(tour: Sequence[int], blocks: Sequence[Sequence[int]]) -> List[int]:
    """For each block, the number of maximal contiguous runs of block vertices in
    the (cyclic) tour."""
    n = len(tour)
    which = {}
    for bi, blk in enumerate(blocks):
        for v in blk:
            which[v] = bi
    lab = [which[v] for v in tour]
    runs = [0] * len(blocks)
    for t in range(n):
        if lab[t] != lab[t - 1]:
            runs[lab[t]] += 1
    return runs


def cyclic_bruteforce(C: np.ndarray, blocks: Sequence[Sequence[int]]):
    """All tours; returns (best over all tours, best over S1-contiguous tours, per-block runs of the overall optimum)."""
    best = None
    best_c = None
    for t in core.iter_tours(len(C)):
        c = core.tour_cost(C, t)
        runs = block_runs(t, blocks)
        if best is None or c < best[0]:
            best = (c, t, runs)
        if all(r == 1 for r in runs):
            if best_c is None or c < best_c[0]:
                best_c = (c, t)
    return best, best_c


# --------------------------------------------------------------------------
# the interface matrices, cached
# --------------------------------------------------------------------------
def mac_cache(C: np.ndarray, blocks: Sequence[Sequence[int]]):
    return [core.interface_matrix(C, blk) for blk in blocks]


def best_interface(M: Dict[Tuple[int, int], int], i, j):
    """M(i,j) or M(j,i) whichever exists (symmetric dataset => equal)."""
    if (i, j) in M:
        return M[(i, j)]
    return M[(j, i)]


# --------------------------------------------------------------------------
# subset DP over blocks with (entry port, exit port) state
# --------------------------------------------------------------------------
def cyclic_dp(C: np.ndarray, blocks: Sequence[Sequence[int]]) -> int:
    """Exact S1 optimum, subset DP with state (visited set, block,
    entry port, exit port) of the last block.

    The closing edge needs the *entrance port of the first block*; it is either
    dropped from the state (yielding ``T5-A2-004(a)``: the DP returns a **Hamilton
    path** value over the blocks, not a cycle value — too low) or kept explicit
    (:func:`cyclic_dp_firstport`, the correct one).  This function is the
    *incorrect* variant kept as the counterexample of X5-A2-002.

    Complexity ``O(2^k k^2 p^4)`` states with ``p = max |Bl|``.
    """
    k = len(blocks)
    if k == 1:
        return _single_block_cycle(C, blocks[0])
    ports = [list(b) for b in blocks]
    M = [core.interface_matrix(C, b) for b in blocks]
    dp = {}
    for b in range(k):
        dp[((1 << b), b)] = {(pi_, po): M[b][(pi_, po)]
                             for pi_ in ports[b] for po in ports[b] if pi_ != po}
    for mask in range(1, 1 << k):
        for b in range(k):
            if not mask >> b & 1:
                continue
            for (pi_, po), cur in list(dp.get((mask, b), {}).items()):
                for nb in range(k):
                    if mask >> nb & 1:
                        continue
                    nm = mask | (1 << nb)
                    for qi, qo in itertools.permutations(ports[nb], 2):
                        val = cur + int(C[po, qi]) + M[nb][(qi, qo)]
                        row = dp.setdefault((nm, nb), {})
                        if (qi, qo) not in row or val < row[(qi, qo)]:
                            row[(qi, qo)] = val
    full = (1 << k) - 1
    best = INF
    for b in range(k):
        for (pi_, po), v in dp.get((full, b), {}).items():
            best = min(best, v)
    return int(best)


def cyclic_dp_firstport(C: np.ndarray, blocks: Sequence[Sequence[int]]) -> int:
    """Exact S1 optimum by a subset DP that keeps (entry port, exit port) of the
    last block **and** the entrance port of the first block (needed for closing).

    The first block is block 0 WLOG (a tour is a rotation-invariant object); its
    entrance port ``f`` is fixed before the DP starts.  State:

        dp[mask][b][(qi, po)] = min cost of the chain that starts at ``f``, visits
                                exactly the blocks of ``mask``, and ends having
                                traversed block ``b`` from entry ``qi`` to exit ``po``

    complexity ``O(p * 2^k * k^2 * p^2)``, ``p = max |Bl|``.
    """
    k = len(blocks)
    if k == 1:
        return _single_block_cycle(C, blocks[0])
    ports = [list(b) for b in blocks]
    M = [core.interface_matrix(C, b) for b in blocks]
    best = INF
    for f in ports[0]:
        dp = {(1, 0): {(f, po): M[0][(f, po)] for po in ports[0] if po != f}}
        for mask in range(1, 1 << k):
            if not mask & 1:
                continue
            for b in range(k):
                if not mask >> b & 1:
                    continue
                row = dp.get((mask, b))
                if not row:
                    continue
                for (qi, po), cur in list(row.items()):
                    for nb in range(k):
                        if mask >> nb & 1:
                            continue
                        nm = mask | (1 << nb)
                        nrow = dp.setdefault((nm, nb), {})
                        for rj, ro in itertools.permutations(ports[nb], 2):
                            val = cur + int(C[po, rj]) + M[nb][(rj, ro)]
                            if (rj, ro) not in nrow or val < nrow[(rj, ro)]:
                                nrow[(rj, ro)] = val
        full = (1 << k) - 1
        for b in range(k):
            for (qi, po), v in dp.get((full, b), {}).items():
                best = min(best, v + int(C[po, f]))
    return int(best)


def _single_block_cycle(C: np.ndarray, block: Sequence[int]) -> int:
    """Cheapest Hamilton cycle of the vertex set ``block`` (the only tour that
    visits the single block contiguously)."""
    blk = list(block)
    m = len(blk)
    best = INF
    for p in itertools.permutations(blk[1:]):
        seq = (blk[0],) + p
        best = min(best, core.tour_cost(C, seq))
    return int(best)


# --------------------------------------------------------------------------
# cyclic min-plus composition (explicit products; no DP)
# --------------------------------------------------------------------------
def cyclic_composition(C: np.ndarray, blocks: Sequence[Sequence[int]]) -> int:
    """Same value as :func:`cyclic_dp_firstport`, computed by **explicit min-plus
    products** (no DP): the cyclic composition

        min over block orders pi and ports (in_l, out_l) of
            Sum_l M_{B_l}(in_l, out_l) + Sum_l c(out_l, in_{l+1})   (l cyclic).

    Enumeration is ``k! * prod_l (|B_l|)(|B_l|-1)`` terms, so it is used only as
    the independent check of the DP at small k (<= 4).
    """
    k = len(blocks)
    if k == 1:
        return _single_block_cycle(C, blocks[0])
    M = [core.interface_matrix(C, b) for b in blocks]
    best = INF
    for order in itertools.permutations(range(k)):
        choice_lists = [[(i, j) for i, j in itertools.permutations(blocks[b], 2)]
                        for b in order]
        for combo in itertools.product(*choice_lists):
            val = sum(M[b][p] for b, p in zip(order, combo))
            for t in range(k):
                val += int(C[combo[t][1], combo[(t + 1) % k][0]])
            if val < best:
                best = val
    return int(best)


def blocks_ok(C, blocks):
    n = len(C)
    flat = [v for b in blocks for v in b]
    return sorted(flat) == list(range(n))
