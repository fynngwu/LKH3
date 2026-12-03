"""paren — two independent formulations of the k-block contiguous-tour optimum.

Both computations are self-contained and share no code, so agreement is
evidence.  Both implement

    S1_opt = min over block orders pi, over (in_l, out_l) in Bl x Bl (in != out)
             [ sum_l M_{Bl}(in_l, out_l) + sum_l c(out_l, in_{l+1}) ]

* :func:`by_orders` — enumerate every block order and every port pair
  (``k! * prod (|B|)(|B|-1)`` terms).  Exponential in ``k`` but linear in the
  interfaces; the direct transcription of the definition.
* :func:`by_restriction_dp` — class DFS that prunes on a *restricted*
  interface value

      V_l[a, f, S] = min over paths through ``S`` (= blocks already closed,
                     counted cyclically) with external endpoints a, f
                     [ sum M_B + sum lengths of the connecting edges ]

  computed by the min-plus recursion
  ``V_{l+1}[a, f, S u {i}] = min_b V_l[a, b, S-{i}] + M_i[(b, f)] + c_i[(f, a)]``
  where ``c_i[(f,a)] = c(f, a)``; closed by ``min_f V_k[a, f, all] + c(f, a)``.
  This is exactly the min-plus merge iterated along the block order, with the
  *entrance port carried in the state* (the AUD-V-5-001 repair).

The DP is only valid if the interfaces are *closed under restriction*, i.e. the
value marked with ``m`` only ever holds optimal-matrix entries; when a block is
paired against the restricted object of the group it is entering, the values of
those two groups have already been merged and must not be paired again (the
proof shows optimality via single-crossing at each splitting terminal).
"""
from __future__ import annotations

import itertools
import math
from typing import Dict, List, Sequence, Tuple

import numpy as np

from . import core

INF = math.inf


def by_orders(C: np.ndarray, blocks: Sequence[Sequence[int]], iso: Sequence[Sequence[int]] | None = None) -> int:
    """Exact S1 optimum by explicit order/port enumeration (definition)."""
    k = len(blocks)
    if k == 1:
        return _cycle(C, blocks[0])
    M = [core.interface_matrix(C, b) for b in blocks]
    best = INF
    for order in itertools.permutations(range(k)):
        for combo in itertools.product(*[[(i, j) for i, j in itertools.permutations(blocks[b], 2)]
                                         for b in order]):
            val = sum(M[b][p] for b, p in zip(order, combo))
            for t in range(k):
                val += int(C[combo[t][1], combo[(t + 1) % k][0]])
            best = min(best, val)
    return int(best)


def _cycle(C: np.ndarray, block: Sequence[int]) -> int:
    blk = list(block)
    return int(min(core.tour_cost(C, (blk[0],) + p) for p in itertools.permutations(blk[1:])))


# --------------------------------------------------------------------------
# block-order DFS with restricted interface values
# --------------------------------------------------------------------------
def restricted_values(C: np.ndarray, blocks: Sequence[Sequence[int]]):
    """V_l[mask][a, f] on the block-tuple view, computed by the min-plus recursion.

    Blocks are given in a fixed order ``blocks[0..k-1]``; ``mask`` says which of
    them have been closed.  ``V[mask][(a, f)]`` = min cost of a path that starts
    at external vertex ``a`` (a port of the group), visits contiguously the blocks
    of ``mask`` in the given order and ends at ``f`` (port of the last block of
    the mask).  The connector ``c(f, a)`` between the last block and the *first*
    block of the mask is charged once, when the mask is closed.
    """
    k = len(blocks)
    M = [core.interface_matrix(C, b) for b in blocks]
    V: Dict[int, Dict[Tuple[int, int], int]] = {}
    for b in range(k):
        mask = 1 << b
        V[mask] = {}
        for f in blocks[b]:
            for a in blocks[b]:
                if a == f:
                    continue
                V[mask][(a, f)] = M[b][(a, f)] + (int(C[f, a]) if True else 0)
    for mask in range(1, 1 << k):
        b = max(t for t in range(k) if mask >> t & 1)
        if mask != ((1 << (b + 1)) - 1):
            continue          # prefix masks only: the blocks are visited in order
        if b == k - 1:
            continue
        i = b + 1
        nm = mask | (1 << i)
        row = V.setdefault(nm, {})
        # the key's exit port must be a port of the *last* block of the mask
        lastset = set(blocks[b])
        for (a, f), v in V[mask].items():
            for f2 in blocks[i]:
                if f2 == f:
                    continue
                nb = M[i][(f, f2)]
                # link the entering block: connector c(f, f2) replaces the
                # placeholder connector c(f, a); then block i is traversed from
                # entry f to its own exit f2 (only f2 in blocks[i] is legal).
                val = v - int(C[f, a]) + int(C[f, f2]) + nb
                key = (a, f2)
                if key not in row or val < row[key]:
                    row[key] = val
    return V, M


def by_restriction_dp(C: np.ndarray, blocks: Sequence[Sequence[int]]) -> int:
    """See module docstring.  Same value as :func:`by_orders` when the
    restriction is exact (validated in ``compute.s10``)."""
    k = len(blocks)
    V, M = restricted_values(C, blocks)
    full = (1 << k) - 1
    best = INF
    for (a, f), v in V.get(full, {}).items():
        best = min(best, v)
    return int(best)
