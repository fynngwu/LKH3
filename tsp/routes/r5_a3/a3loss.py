"""a3loss — S1 vs S2 compression loss, per-block loss table, and the
predictability question (records E5-A3-001/002, T5-A3-001).

TWO compressed spaces (the BRIEF's single "compressed space" is wrong; this was
found by AUD-V-5-001 and reproduced here independently):

  (S1) fixed-internal-path space.  Each block's internal vertex order is FROZEN
       to a given linearization.  The free variables are the block order and the
       block directions.  This is exactly the union of 2^{k-1} edge-locked classes
       omega(P_1 u ... u P_k).  Restoration is the identity on tours, so there is
       no decompression error *inside S1*; the whole loss is R(locked paths).
       Locking a block to one *specific* path is L(S1-path-lock).

  (S2) free-internal contiguous space.  The supernode carries the full interface
       matrix M_S(i,j) (cheapest Hamiltonian path of S from i to j over ALL of S).
       S2 = the set of tours that visit every block contiguously, nothing more.
       S2 is a strict superset of S1 when some block has |S| >= 3, and
       S2 == S1 when all blocks have size <= 2.

Both are exact problems. Naive per-block formulas:
  * ``lossS2_fixed(k)`` = sum over blocks of M_B(p,q) - opt(C), p,q the incumbent
    ports (a weak upper bound on the per-block loss);
  * ``lossS2_retouch(B)`` = coarse_opt(partition) - coarse_opt(partition with B
    merged into one block) summed over the two neighbouring blocks: measures
    "the vertices of B glued to their neighbours, all cross-block freedom kept".
  * ``misS2(k)`` = sum over blocks of [M_B(p,q) - min_{u!=v} M_B(u,v)]: the
    per-block internal penalty of keeping the incumbent ports.

Every number in a record cites a function here and a command in the docstring of
``main``.
"""
from __future__ import annotations

import itertools
import random
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from tsp.routes.r5_a3 import a3core as A
from tsp.routes.r5_a3 import a3lemma as L

INF = float("inf")


# ---------------------------------------------------------------------------
# the two coarse optima
# ---------------------------------------------------------------------------
def s1_min_fixed_orient(C: np.ndarray, blocks: Sequence[Sequence[int]]) -> int:
    """S1 with a *given* linearization of each block (block order x direction).

    This is the object ``tsp.mathtools.coarsen.solve_ports`` computes (after the
    2026-12-02 correction).  Same arithmetic as L.dp_blocks; kept as a second
    implementation with an explicit interface matrix for the min-plus view.
    """
    k = len(blocks)
    inner = [L.path_min(C, b, b[0], b[-1]) for b in blocks]
    if k == 1:
        return inner[0] + int(C[blocks[0][0], blocks[0][-1]])
    if k == 2:
        a, b = blocks
        ia, ib = inner
        return int(min(int(C[a[0], b[0]]) + int(C[a[-1], b[-1]]),
                       int(C[a[0], b[-1]]) + int(C[a[-1], b[0]])) + ia + ib)
    ports = [(b[0], b[-1]) for b in blocks]
    dp = [[[INF, INF] for _ in range(k)] for _ in range(1 << k)]
    dp[1][0][0] = inner[0]
    for mask in range(1 << k):
        if not mask & 1:
            continue
        for j in range(k):
            if not mask >> j & 1:
                continue
            for o in (0, 1):
                cur = dp[mask][j][o]
                if cur == INF:
                    continue
                x = ports[j][1 - o]
                for j2 in range(k):
                    if mask >> j2 & 1:
                        continue
                    nm = mask | (1 << j2)
                    for o2 in (0, 1):
                        c = cur + int(C[x, ports[j2][o2]]) + inner[j2]
                        if c < dp[nm][j2][o2]:
                            dp[nm][j2][o2] = c
    full = (1 << k) - 1
    return int(min(dp[full][j][o] + int(C[ports[j][1 - o], ports[0][0]])
                   for j in range(k) for o in (0, 1) if dp[full][j][o] < INF))


def iface(C: np.ndarray, S: Sequence[int]) -> Dict[Tuple[int, int], int]:
    """Full interface matrix M_S(i,j) over ALL of S, unordered keys (a < b).

    A symmetric matrix, so one key per pair; for the *directed* form used by the
    DP states use :func:`iface_sym`, which keeps both orientations as keys."""
    S = list(S)
    return {(i, j): L.path_min(C, S, i, j) for i in S for j in S if i < j}


def iface_sym(C: np.ndarray, S: Sequence[int]) -> Dict[Tuple[int, int], int]:
    """Directed-key interface matrix: M[i,j] = cheapest path of S from i to j."""
    S = list(S)
    out = {}
    for i in S:
        for j in S:
            if i == j:
                continue
            v = L.path_min(C, S, i, j)
            out[(i, j)] = v if v is not None else int(C[i, j])
    return out


def minplus_block_cycle(C: np.ndarray, blocks: Sequence[Sequence[int]]) -> int:
    """S2 optimum as a min-plus composition of the interface matrices.

    Independent of :func:`a3exp.s2_by_dp` in its state: it enumerates block
    *orders* explicitly and carries only the entry port of the first block and
    the exit port of the last (the intermediate blocks are contracted by a
    two-level min-plus over their port pairs).
    """
    k = len(blocks)
    if k == 1:
        M = iface(C, blocks[0])
        return int(min(M.values())) if M else 0
    Ms = [iface(C, b) for b in blocks]
    best = INF
    for order in itertools.permutations(range(k)):
        b0, bl = order[0], order[-1]
        for (a1, a2), v0 in Ms[b0].items():
            for (z1, z2), vl in Ms[bl].items():
                # fix block b0 entered at a1 and left at a2, block bl entered
                # at z1 left at z2; close the cycle with C[a2,...] and C[...,a1]
                for (e0, f0) in ((a1, a2), (a2, a1)):
                    # e0 = entry vertex, f0 = exit vertex of b0
                    cur = {(b0, e0, f0): v0}
                    for t in range(1, k):
                        b = order[t]
                        new = {}
                        if t == k - 1:
                            for (jj, e, f), v in cur.items():
                                for (e2, f2) in ((z1, z2), (z2, z1)):
                                    cand = v + int(C[f, e2]) + Ms[b][(min(e2, f2), max(e2, f2))]
                                    key = (b, e2, f2)
                                    if cand < new.get(key, INF):
                                        new[key] = cand
                        else:
                            for (jj, e, f), v in cur.items():
                                for (e2, f2), v2 in Ms[b].items():
                                    for (p, q) in ((e2, f2), (f2, e2)):
                                        cand = v + int(C[f, p]) + v2
                                        key = (b, p, q)
                                        if cand < new.get(key, INF):
                                            new[key] = cand
                        cur = new
                    for (jj, e, f), v in cur.items():
                        cand = v + int(C[f, a1 if f0 != a1 else a1])
                        # close: last exit back to the entry vertex of b0
                        cand = v + int(C[f, e0])
                        if cand < best:
                            best = cand
    return int(best)


def s2_min(C: np.ndarray, blocks: Sequence[Sequence[int]]) -> int:
    """S2 optimum by direct enumeration over P-contiguous tours (ground truth)."""
    return int(min(A.cost_of_seq(C, t) for t in A.enum_tours(len(C))
                   if L.is_contiguous(t, blocks)))


# ---------------------------------------------------------------------------
# incumbent and per-block losses
# ---------------------------------------------------------------------------
def optimal_tours(C: np.ndarray) -> List[Tuple[int, ...]]:
    o = A.opt_enum(C)
    return [t for t in A.enum_tours(len(C)) if A.cost_of_seq(C, t) == o]


def block_ports(tour: Sequence[int], block: Sequence[int]) -> Tuple[int, int]:
    """The two ports of ``block`` in ``tour``: its predecessor/successor vertices
    on the tour (the tour cuts the block out and reconnects through these)."""
    B = set(block)
    m = len(tour)
    for i in range(m):
        if tour[i] in B:
            j = i
            while tour[(j + 1) % m] in B:
                j += 1
            return tour[(i - 1) % m], tour[(j + 1) % m]
    raise ValueError("block not on tour")


def internal_path(tour: Sequence[int], block: Sequence[int]) -> List[int]:
    B = set(block)
    m = len(tour)
    for i in range(m):
        if tour[i] in B:
            j = i
            while tour[(j + 1) % m] in B:
                j += 1
            return [tour[(i + q) % m] for q in range(j - i + 1)]
    raise ValueError("block not on tour")


def loss_s1_pathlock(C: np.ndarray, tour: Sequence[int], block: Sequence[int]) -> int:
    """S1 loss: freeze the incumbent's internal path of ``block`` AND both its
    cut edges; L(F) - opt.  This is the true cost of compressing that block
    (in S1) while every other degree of freedom is left free."""
    path = internal_path(tour, block)
    F = frozenset(A.e(path[i], path[i + 1]) for i in range(len(path) - 1))
    p, q = block_ports(tour, block)
    if len(path) >= 2:
        F = F | {A.e(p, path[0]), A.e(path[-1], q)}
    return A.enum_locked(C, F) - A.opt_enum(C)


def loss_s1_class(C: np.ndarray, tour: Sequence[int], block: Sequence[int]) -> int:
    """S1 loss when only the internal path is frozen, ports free (the BRIEF's
    "loss of compressing block B", S1 reading)."""
    path = internal_path(tour, block)
    F = frozenset(A.e(path[i], path[i + 1]) for i in range(len(path) - 1))
    return A.enum_locked(C, F) - A.opt_enum(C)


def loss_s2_fixed(C: np.ndarray, tour: Sequence[int], block: Sequence[int]) -> int:
    """S2 loss, local formula: keeping the incumbent ports p,q for block B costs
    M_B(p,q) instead of the best pair.  (A stand-in; see loss_s2_retouch.)"""
    M = iface(C, block)
    p, q = block_ports(tour, block)
    inner = sum(int(C[block[i], block[i + 1]]) for i in range(len(block) - 1))
    return int(M[(min(p, q), max(p, q))]) - inner


def mes(a_band: Sequence[int], b_band: Sequence[int]) -> int:
    """Minimum edge weight between two disjoint vertex sets (an s-t cut edge)."""
    return min(int(Creuse[a, b]) for a in a_band for b in b_band)


Creuse: Optional[np.ndarray] = None


def mes_C(C: np.ndarray, a_band: Sequence[int], b_band: Sequence[int]) -> int:
    return min(int(C[a, b]) for a in a_band for b in b_band)


def cut_edges(C: np.ndarray, tour: Sequence[int], block: Sequence[int]) -> Tuple[int, int]:
    """Cost of the two tour edges that leave ``block``."""
    p, q = block_ports(tour, block)
    path = internal_path(tour, block)
    return int(C[p, path[0]]), int(C[path[-1], q])


def ensemble_min(C: np.ndarray, tour: Sequence[int], block: Sequence[int],
                 X: Sequence[int]) -> int:
    """Exact minimal ensemble-edge sum when block is split into R = block \\ X
    (outer, visited R|X|R) and X (inner), keeping the incumbent tour portrait:
    edges p-Rstart, Rend-Xstart, Xend-Rstart2, Rend2-q, where the two cross edges
    are minimised JOINTLY over the four band ends (both must be admissible)."""
    R = [v for v in block if v not in set(X)]
    X = list(X)
    if not R or not X:
        raise ValueError("empty band")
    p, q = block_ports(tour, block)
    path = internal_path(tour, block)
    u, v = path[0], path[-1]
    best = INF
    for r1 in R:
        for r2 in R:
            if r1 == r2:
                continue
            for x1 in X:
                for x2 in X:
                    if x1 == x2:
                        continue
                    val = int(C[p, u if r1 == u else r1]) if len(R) == 1 else int(C[p, u])
                    # keep the convention that the outer band keeps the block's
                    # original ends u and v adjacent to the cut ports
                    val = int(C[p, u]) + int(C[v, q]) + int(C[r2, x1]) + int(C[x2, r1])
                    if val < best:
                        best = val
    return int(best)


def best_split(C: np.ndarray, tour: Sequence[int], block: Sequence[int],
               xsize: Optional[int] = None):
    """Min over allowed inner-band positions of the ensemble cost."""
    best, arg = INF, None
    blk = list(block)
    for sz in ([xsize] if xsize else range(1, len(blk))):
        for X in itertools.combinations(blk, sz):
            val = ensemble_min(C, tour, block, list(X))
            if val < best:
                best, arg = val, X
    return int(best), arg


def portrait_cost(C: np.ndarray, tour: Sequence[int], block: Sequence[int]) -> int:
    """Ensemble-edge sum of the unsplit portrait: both cut edges."""
    p, q = block_ports(tour, block)
    path = internal_path(tour, block)
    return int(C[p, path[0]] + C[path[-1], q])
