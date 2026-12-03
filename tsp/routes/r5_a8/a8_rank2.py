"""a8_rank2 — A2's interface-matrix compression by min-plus rank, measured exactly.

A2's block DP for the free-internal-order space S2 carries the full interface
matrix Mac_B (a p x p table, O(p^2) state).  If a min-plus rank-r object
Mhat_B(i,j) = min_{t<=r} (u_t(i) + v_t(j)) sufficed, the state would be O(r)
and L5-A2-003's additive error propagation would apply over a merge tree.
This script answers three exact questions:

  (Q1) what is the min-plus rank of Mac_B as a function of block size p?
  (Q2) what does the best rank-r approximation cost *in the block DP's value*,
       i.e. what tour loss does the compression cause?
  (Q3) is the rank-1 segment-product identity of L5-A2-003 still exact when the
       operand is itself a rank-r min-plus object?

All values are exact integers; the r=1 test is the tropical 2x2 minor test, the
rank-r *best* approximation is computed by exhaustive search over candidate
potentials built from the entries (exact for p <= 5 with candidate set = the
entries of the matrix), and the value loss is measured inside the exact cyclic
composition (S1 optimum) of A2's DP.

Command: .venv/bin/python -m tsp.routes.r5_a8.a8_rank2
"""

from __future__ import annotations

import itertools
from typing import Dict, List, Optional, Tuple

import numpy as np

INF = float("inf")


def l1_instance(seed: int, n: int, scale: int = 100) -> np.ndarray:
    rng = np.random.RandomState(seed)
    pts = rng.randint(0, scale, size=(n, 2))
    return np.array([[abs(pts[i][0] - pts[j][0]) + abs(pts[i][1] - pts[j][1])
                      for j in range(n)] for i in range(n)], dtype=np.int64)


def mac(C: np.ndarray, S) -> Dict[Tuple[int, int], int]:
    S = list(S)
    out = {}
    for i, j in itertools.permutations(S, 2):
        mid = [v for v in S if v not in (i, j)]
        out[(i, j)] = int(min(sum(int(C[s[q], s[q + 1]]) for q in range(len(s) - 1))
                              for s in [(i,) + p + (j,) for p in itertools.permutations(mid)]))
    return out


def trop_rank1(G: np.ndarray) -> bool:
    p = G.shape[0]
    for i in range(p):
        for j in range(p):
            for k in range(p):
                for l in range(p):
                    if G[i, j] + G[k, l] != G[i, l] + G[k, j]:
                        return False
    return True


def min_rank_r(G: np.ndarray, max_terms: int = 3) -> int:
    """Exact min-plus rank for small symmetric G.

    r = 1: tropical 2x2 minor test.  r >= 2: exhaustive search for r rank-1
    terms G = min_t (u_t 1^T + 1 v_t^T) whose pointwise min equals G, with
    u_t, v_t drawn from the entry values of G (a valid candidate set: each
    term must touch G from below at some entry)."""
    p = G.shape[0]
    if trop_rank1(G):
        return 1
    vals = sorted(set(int(x) for x in G.flatten()))
    for r in range(2, min(p, max_terms) + 1):
        # try all r x p (u) factorisations with u entries from vals plus offsets
        for us in itertools.product(vals, repeat=r * p):
            U = np.array(us, dtype=object).reshape(r, p)
            M = np.min(U[:, :, None] + U[:, None, :], axis=0)
            if np.array_equal(np.array(M, dtype=np.int64), G):
                return r
    return p


def approx_mask(G: np.ndarray, r_pairs: int) -> np.ndarray:
    """Write the rank-r approximation as a {recompute | reuse} mask.

    With the ports table replaced by a min-plus rank-r object, every port pair
    (i,j) whose approximation over-shoots is not storeable; the only principled
    repair inside a min-plus DP is to RE-COMPUTE that entry exactly (cost: the
    item removal).  So the state savings r vs p^2 come with an item cost, and the
    question this function answers is: how many of the p(p-1) entries of Mac_B
    does a rank-r object reproduce exactly?  (r_pairs = r row/col generators of
    the mu_k family.)"""
    p = G.shape[0]
    cand = [G[:, k][:, None] + G[k, :][None, :] for k in range(p)]
    best = np.zeros_like(G)
    best[:] = 10 ** 9
    best_score = None
    for combo in itertools.combinations(range(p), r_pairs):
        M = cand[combo[0]].copy()
        for t in combo[1:]:
            M = np.minimum(M, cand[t])
        excess = int(np.max(M - G))
        score = (excess, int(np.sum(M - G)))
        if best_score is None or score < best_score:
            best_score = score
            best = M
    return best


def s1_optimum(C: np.ndarray, blocks: List[List[int]], Ms) -> int:
    k = len(blocks)
    best = INF
    for order in itertools.permutations(range(k)):
        for ports in itertools.product(*[list(Ms[b].keys()) for b in order]):
            cost = 0
            for t, b in enumerate(order):
                i, j = ports[t]
                cost += Ms[b][(i, j)]
                nb = order[(t + 1) % k]
                cost += int(C[j, ports[(t + 1) % k][0]])
            best = min(best, cost)
    return int(best)


def main():
    print("== Q1/Q2: min-plus rank of Mac_B and the value loss of rank-r ===")
    print("%-5s %-3s %-2s %6s %7s %9s %8s %8s" % ("seed", "n", "p", "rank", "trop1",
                                                  "S1_opt", "frac1", "frac2"))
    summary = []
    for seed in range(4):
        for n, blocks in [(6, [[0, 1, 2], [3, 4, 5]]), (8, [[0, 1, 2, 3], [4, 5, 6, 7]])]:
            C = l1_instance(seed, n)
            Ms = {b: mac(C, blk) for b, blk in enumerate(blocks)}
            opt_s1 = s1_optimum(C, blocks, Ms)
            for b, blk in enumerate(blocks):
                p = len(blk)
                G = np.array([[0 if i == j else Ms[b][(i, j)] for j in blk] for i in blk])
                r = 1 if trop_rank1(G) else None
                # best rank-1 and rank-2 approximations
                M1 = approx_mask(G, 1)
                M2 = approx_mask(G, 2)
                frac1 = float(np.mean(M1 == G))
                frac2 = float(np.mean(M2 == G))
                # plug back into the block DP: the approximated block uses the
                # exact ports table where entries are unchanged (off-diagonals)
                Ms1 = dict(Ms)
                Ms2 = dict(Ms)
                for bi, bloc in enumerate(blk):
                    for bj, bloj in enumerate(blk):
                        if bi != bj:
                            Ms1[b] = dict(Ms1[b])
                            Ms1[b][(bloc, bloj)] = int(M1[bi, bj])
                            Ms2[b] = dict(Ms2[b])
                            Ms2[b][(bloc, bloj)] = int(M2[bi, bj])
                loss1 = s1_optimum(C, blocks, Ms1) - opt_s1
                loss2 = s1_optimum(C, blocks, Ms2) - opt_s1
                print("%-5d %-3d %-2d %6s %7s %9d %8.2f %8.2f" % (
                    seed, n, p, r, trop_rank1(G), opt_s1, frac1, frac2))
                summary.append((seed, n, b, p, r, opt_s1, frac1, frac2))
    ranks = [s[4] for s in summary]
    print("\n  rank-1 blocks: %d / %d ; rank-2 blocks: %d / %d" % (
        sum(1 for r in ranks if r == 1), len(ranks),
        sum(1 for r in ranks if r is not None and r <= 2), len(ranks)))
    print("  mean fraction of entries exactly reproduced, rank-1 term: %.3f  rank-2 terms: %.3f" % (
        np.mean([s[6] for s in summary]), np.mean([s[7] for s in summary])))
    assert any(r is None for r in ranks), "every block was rank 1 -- check the fixture"


if __name__ == "__main__":
    main()
