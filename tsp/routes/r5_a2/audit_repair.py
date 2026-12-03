"""audit_repair — the AUD-V-5-001 defect and the exact repair, as first-class
objects of route A2.

AUD-V-5-001 (auditor) failed: "the compressed space = union of edge-locked
classes over direction choices and ``solve_ports`` is exact on it".
Witness: blocks {0,1,2}, {3,4,5},

    C = [[0,5,1,13,12,8],[5,0,4,14,13,9],[1,4,0,12,11,7],
         [13,14,12,0,7,5],[12,13,11,7,0,10],[8,9,7,5,10,0]]

The tour 0-1-4-3-5-2 is contiguous on both blocks (runs = (1,1)) and costs 38;
``solve_ports`` (which assumes a *fixed* internal path per block and only flips
direction) returns 46, because the block-{0,1,2} segment is the optimal path
0-1-2 (cost 9) but the block-{3,4,5} segment is 4-3-5 (cost 12), which is NOT a
spanning path of the fixed order 3-4-5 or its reversal.

The repair (L5-A2-007): the coarse state of a block is its **interface matrix**
``M_B(i,j)`` = cheapest Hamilton path of B between the ordered port pair
``(i, j)``, for all ordered pairs -- i.e. *any* internal order is allowed, and
the two ports are the only datum the rest of the tour sees.  With that object

    S1_opt = min over (block order, in/out port pairs) of the cyclic min-plus
             composition  Sum_l M_{Bl}(in_l, out_l) + Sum_l c(out_l, in_{l+1}).

This module computes that value in three independent ways and reports the
correction over the fixed-path classes.
"""
from __future__ import annotations

import itertools
import math
from typing import Dict, List, Sequence, Tuple

import numpy as np

from . import core, cycles

INF = math.inf

AUDIT_C = np.array([[0, 5, 1, 13, 12, 8],
                    [5, 0, 4, 14, 13, 9],
                    [1, 4, 0, 12, 11, 7],
                    [13, 14, 12, 0, 7, 5],
                    [12, 13, 11, 7, 0, 10],
                    [8, 9, 7, 5, 10, 0]], dtype=np.int64)
AUDIT_BLOCKS = [[0, 1, 2], [3, 4, 5]]
AUDIT_TOUR = (0, 1, 4, 3, 5, 2)


def fixed_path_classes(
    C: np.ndarray, blocks: Sequence[Sequence[int]], internals: Sequence[Sequence[int]]
) -> int:
    """Optimum over the fixed-internal-order classes: each block ``Bl`` is traversed
    in the order ``internals[l]`` or its reversal; blocks are permuted."""
    k = len(blocks)
    best = INF
    for order in itertools.permutations(range(k)):
        for dirs in itertools.product((0, 1), repeat=k):
            seq = []
            for b in order:
                blk = list(internals[b])
                seq.extend(blk if dirs[b] == 0 else blk[::-1])
            best = min(best, core.tour_cost(C, seq))
    return int(best)


def best_interface_cyclic(C: np.ndarray, blocks: Sequence[Sequence[int]]):
    """Explicit enumeration of the min-plus cyclic composition: returns (value,
    witness (order, in/out port pairs))."""
    k = len(blocks)
    M = [core.interface_matrix(C, b) for b in blocks]
    best = (INF, None)
    if k == 1:
        # a single block: the tour is the minimum Hamilton *cycle* of the block;
        # this is NOT representable by the interface matrix (open path only).
        return (INF, None)
    for order in itertools.permutations(range(k)):
        choices = [[(i, j) for i, j in itertools.permutations(blocks[b], 2)] for b in order]
        for combo in itertools.product(*choices):
            val = sum(M[b][p] for b, p in zip(order, combo))
            for t in range(k):
                val += int(C[combo[t][1], combo[(t + 1) % k][0]])
            if val < best[0]:
                best = (val, (order, combo))
    return best


def S2_fixed_path_value(C: np.ndarray, blocks, internals) -> int:
    return fixed_path_classes(C, blocks, internals)


def report():
    C = AUDIT_C
    blocks = AUDIT_BLOCKS
    tour = AUDIT_TOUR
    print("== AUD-V-5-001 ==")
    print("   C =", C.tolist())
    runs = cycles.block_runs(tour, blocks)
    print("   tour", tour, "cost", core.tour_cost(C, tour), "block runs", runs)
    segA = [0, 1, 2]
    segB = [4, 3, 5]
    print("   block-0 segment", segA, "cost", core.path_cost(C, segA))
    print("   block-1 segment", segB, "cost", core.path_cost(C, segB), "(not a "
          "spanning path of 3-4-5 or 5-4-3)")
    Ma = core.interface_matrix(C, blocks[0])
    Mb = core.interface_matrix(C, blocks[1])
    print("   M_A =", {k: Ma[k] for k in sorted(Ma)})
    print("   M_B =", {k: Mb[k] for k in sorted(Mb)})
    best, wit = best_interface_cyclic(C, blocks)
    print("   min-plus cyclic composition =", best, "witness", wit)
    print("   cyclic DP                    =", cycles.cyclic_dp(C, blocks))
    bf_all, bf_s1 = cycles.cyclic_bruteforce(C, blocks)
    print("   brute force: all tours", bf_all[0], bf_all[1], bf_all[2],
          "| S1 tours", bf_s1[0], bf_s1[1])
    fixed = fixed_path_classes(C, blocks, blocks)
    print("   fixed-path classes (one optimal internal order per block, both "
          "directions) =", fixed)
    return dict(composition=best, dp=cycles.cyclic_dp(C, blocks),
                s1=bf_s1[0], all_tours=bf_all[0], fixed=fixed)


# --------------------------------------------------------------------------
# span form (for the additive error bound)
# --------------------------------------------------------------------------
def span_form(M: Dict[Tuple[int, int], int], j: int, delta: Dict[int, int]) -> Dict[int, int]:
    """Closed form of the merge over one block B with in-port j:

        min_i M(i, j) + delta(i)   where delta(i) is the (fixed) incoming cost.

    This is the object whose approximate version has the exact error cost
    ``min_i [max(M(i,j)+delta_i, Mh(i,j)+delta_i)] - min_i [M(i,j)+delta_i]``.
    """
    return {i: M[(i, j)] + delta[i] for i in delta}


def error_cost(M: Dict[Tuple[int, int], int], Mh: Dict[Tuple[int, int], int],
               j: int, delta: Dict[int, int], eps) -> int:
    """Exact cost of an entrywise perturbation bounded by eps, for the span form."""
    true = min(M[(i, j)] + delta[i] for i in delta)
    lo = min(Mh[(i, j)] + delta[i] - eps for i in delta)
    hi = min(Mh[(i, j)] + delta[i] + eps for i in delta)
    return (hi - true) - (lo - true), hi - true
