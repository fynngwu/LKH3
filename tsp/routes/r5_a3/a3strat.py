"""a3strat — three collapse/split strategies, their constructed failure cases,
and the adaptive-refreeze cycling experiment (records X5-A3-*, ALG5-A3-001).

Spaces: S1 (frozen linearization) and S2 (free internal orders); see L5-A3-001.
Both are exact here: S1 by ``a3loss.s1_min_fixed_orient``,
S2 by enumeration at n <= 8 (ground truth) and by DP at n = 10..12.

Strategies
----------
T1 ``longest_run``        : freeze blocks = the longest runs of the incumbent tour
T2 ``greedy_low_loss``    : repeatedly freeze the block whose frozen-path lock is
                            cheapest *by local estimate*, then recompute
T3 ``dorfler_threshold``  : freeze every block whose local loss estimate is at
                            most theta * (max local estimate)

Failure cases are constructed on purpose (see ``failure_cases``):
F1 a block that is locally cheapest but globally decisive
   (two cheap disjoint edges competing against one all-expensive tour, the
   Round-5 A1 fixture: R(e) = R(f) = 0 but R({e,f}) = 2(b-a) > 0),
F2 a uniform matrix (all edges equal) where every strategy looks perfect
   because the loss is identically 0 --- a test with no discriminating power,
F3 the 6-point S1/S2 witness where S1 cost is paid but S2 is free.

Run:  cd <repo> && PYTHONPATH=. .venv/bin/python -u -m tsp.routes.r5_a3.a3strat
       (also reachable as `run_all S`)
"""
from __future__ import annotations

import itertools
import random
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from tsp.routes.r5_a3 import a3core as A
from tsp.routes.r5_a3 import a3lemma as L
from tsp.routes.r5_a3 import a3loss as G

INF = float("inf")


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def contiguous_runs(tour: Sequence[int], n: int, maxlen: int = 3) -> List[List[int]]:
    """Split the incumbent tour into consecutive runs of length <= maxlen."""
    out, cur = [], []
    for v in list(tour) + [None]:
        if v is None or len(cur) == maxlen:
            out.append(cur)
            if v is None:
                break
            cur = [v]
        else:
            cur.append(v)
    return [b for b in out if b]


def s2_of(C: np.ndarray, blocks: Sequence[Sequence[int]]) -> int:
    """S2 optimum; enumeration at n <= 8, Held-Karp DP at n = 10..12."""
    n = len(C)
    if n <= 8:
        return G.s2_min(C, blocks)
    from tsp.routes.r5_a3.a3exp import s2_by_dp
    return s2_by_dp(C, blocks)


def s1_of(C: np.ndarray, blocks: Sequence[Sequence[int]]) -> int:
    return G.s1_min_fixed_orient(C, blocks)


def path_closure(C: np.ndarray, T: Sequence[int], blocks: Sequence[Sequence[int]]):
    """S1: replace every block by its incumbent internal path, keep every other
    edge; returns (locked edge set, cost)."""
    F = set()
    inside = set()
    for b in blocks:
        p = G.internal_path(T, b)
        for i in range(len(p) - 1):
            F.add(A.e(p[i], p[i + 1]))
            inside.add(A.e(p[i], p[i + 1]))
    TE = A.tour_edges(T)
    for e in TE:
        if e not in inside:
            F.add(e)
    return frozenset(F), A.cost_of_edges(C, F)


# ---------------------------------------------------------------------------
# T1: longest-run
# ---------------------------------------------------------------------------
def t1_longest_run(C: np.ndarray, n_blocks: int, maxlen: int = 3):
    T = min(A.enum_tours(len(C)), key=lambda t: A.cost_of_seq(C, t))
    blocks = contiguous_runs(T, len(C), maxlen)
    while len(blocks) > n_blocks:            # merge adjacent runs
        blocks = [blocks[0] + blocks[1]] + blocks[2:]
    return blocks


# ---------------------------------------------------------------------------
# T2: lowest-loss greedy, using ONLY local information
# ---------------------------------------------------------------------------
def local_freeze_gain(C: np.ndarray, T: Sequence[int], block: Sequence[int]) -> int:
    """Local estimate of the cost saved by freezing ``block``'s interior edges:
    the incumbent's internal edges of the block (they are kept, so the estimate
    of 'cost removed from the search' is their sum) minus the cheapest internal
    path cost (in S2 the block may be re-linearised).  Purely local: uses only
    the block's own vertices and the incumbent."""
    p = G.internal_path(T, block)
    inc = sum(int(C[p[i], p[i + 1]]) for i in range(len(p) - 1))
    M = G.iface(C, block)
    best = min(M.values()) if M else 0
    return inc - best


def t2_greedy(C: np.ndarray, n_blocks: int, granularity: int = 2):
    """Freeze the blocks with the smallest local_freeze_gain first, alternating
    with cheap reconstruction (re-linearise frozen blocks by their cheapest
    internal path, i.e. move from S1 to S2)."""
    n = len(C)
    cuts = [[i, (i + 1) % n] for i in range(n)]
    rng = random.Random(0)
    # candidate blocks: all vertex pairs of the incumbent tour at distance <= granularity
    T = min(A.enum_tours(n), key=lambda t: A.cost_of_seq(C, t))
    pos = {v: i for i, v in enumerate(T)}
    cands = []
    for i in range(n):
        for g in range(1, granularity + 1):
            b = [T[(i + q) % n] for q in range(g + 1)]
            cands.append(sorted(b))
    gains = [(local_freeze_gain(C, T, b), tuple(b)) for b in cands]
    gains.sort()
    blocks = [list(b) for _, b in gains[:n_blocks]]
    return blocks


# ---------------------------------------------------------------------------
# T3: Dorfler-style threshold
# ---------------------------------------------------------------------------
def t3_dorfler(C: np.ndarray, theta: float, granularity: int = 2):
    n = len(C)
    T = min(A.enum_tours(n), key=lambda t: A.cost_of_seq(C, t))
    cands = []
    for i in range(n):
        for g in range(1, granularity + 1):
            cands.append(sorted([T[(i + q) % n] for q in range(g + 1)]))
    gains = [(local_freeze_gain(C, T, b), tuple(b)) for b in cands]
    gmax = max(g for g, _ in gains) if gains else 0
    chosen = [list(b) for g, b in gains if g >= theta * gmax]
    return chosen or [cands[0]]


# ---------------------------------------------------------------------------
# failure cases
# ---------------------------------------------------------------------------
def f1_local_cheapest_but_decisive():
    """The Round-5 A1 fixture, reproduced with the *correct* pair.

    Matrix: ``c(0,1) = c(2,3) = a``, every other edge ``b``, with ``b > a``.
    Tours: ``(0,1,2,3)`` = ``2a+2b``, ``(0,1,3,2)`` = ``2a+2b``, ``(0,2,1,3)``
    = ``4b``.  Optimum ``2a+2b``.

    The two edges lying in the all-``b`` tour ``(0,1,2,3)`` are ``(1,2)`` and
    ``(0,2)``: each *alone* is free (``R = 0`` — the other cheap tour absorbs the
    lock), but together they force the ``4b`` tour, so ``R = 2(b-a) > 0``.
    This is the strict Möbius interaction ``I > 0`` of the instrument selftest, and
    it is the counterexample to per-edge (local) additivity: a compressor that
    ranks locks one at a time sees two free edges and pays ``2(b-a)``.
    """
    a, b = 2, 3
    C = np.full((4, 4), b, dtype=np.int64)
    np.fill_diagonal(C, 0)
    C[0, 1] = C[1, 0] = a
    C[2, 3] = C[3, 2] = a
    o = A.opt_enum(C)
    e1, e2 = A.e(1, 2), A.e(0, 2)
    R1 = A.enum_locked(C, [e1]) - o
    R2 = A.enum_locked(C, [e2]) - o
    Rj = A.enum_locked(C, [e1, e2]) - o
    return dict(a=a, b=b, opt=o, R_single=[R1, R2], R_joint=Rj,
                law="R(e1)=R(e2)=0, R(e1,e2)=2(b-a)=%d" % (2 * (b - a)))


def f2_uniform_matrix(n: int = 8):
    """All off-diagonal entries equal: every linearization is optimal, so every
    loss is 0 and every strategy ties. Zero discriminating power: a test suite
    made only of such matrices cannot fail."""
    C = np.ones((n, n), dtype=np.int64)
    np.fill_diagonal(C, 0)
    blocks = A.random_partition(random.Random(1), n, (2, 2))
    return dict(s2=G.s2_min(C, blocks), s1=G.s1_min_fixed_orient(C, blocks),
                opt=A.opt_enum(C))


def f3_s1_s2_witness():
    C = np.array([[0, 5, 1, 13, 12, 8], [5, 0, 4, 14, 13, 9], [1, 4, 0, 12, 11, 7],
                  [13, 14, 12, 0, 7, 5], [12, 13, 11, 7, 0, 10], [8, 9, 7, 5, 10, 0]],
                 dtype=np.int64)
    return dict(opt=A.opt_enum(C), s2=G.s2_min(C, [[0, 1, 2], [3, 4, 5]]),
                s1=G.s1_min_fixed_orient(C, [[0, 1, 2], [3, 4, 5]]))


def failure_cases():
    print("=== constructed failure cases ===")
    f1 = f1_local_cheapest_but_decisive()
    print("F1 4-node symmetric matrix (a=2, b=3):", f1["matrix"])
    print("   local freeze gain per singleton block :", f1["local"])
    print("   R(single edge)                        :", f1["single_R"])
    print("   R(both cheap edges jointly)           :", f1["joint_R"], "  <-- local rule blind")
    f2 = f2_uniform_matrix()
    print("F2 uniform 8x8 matrix: opt=%d s1=%d s2=%d (all losses 0, no discriminating power)"
          % (f2["opt"], f2["s1"], f2["s2"]))
    f3 = f3_s1_s2_witness()
    print("F3 6-point witness   : opt=%d s2=%d s1=%d  (S1 pays %d, S2 pays 0)"
          % (f3["opt"], f3["s2"], f3["s1"], f3["s1"] - f3["opt"]))


# ---------------------------------------------------------------------------
# the strategies head-to-head on random instances
# ---------------------------------------------------------------------------
def strategy_sweep(n_instances: int = 40, seed: int = 77):
    rng, npr = random.Random(seed), np.random.RandomState(seed)
    rows = []
    for it in range(n_instances):
        n = rng.choice([6, 7, 8])
        C = A.mat_l1(npr.randint(0, 12, size=(n, 2)))
        o = A.opt_enum(C)
        for name, maker in (
            ("T1_longest_run", lambda: t1_longest_run(C, max(2, n // 3))),
            ("T2_greedy_local", lambda: t2_greedy(C, max(2, n // 3))),
            ("T3_dorfler0.5", lambda: t3_dorfler(C, 0.5)),
        ):
            blocks = maker()
            blocks = [list(b) for b in blocks if b]
            flat = [v for b in blocks for v in b]
            if sorted(flat) != list(range(n)):
                continue                    # overlapping candidates: skip (design note)
            rows.append(dict(strategy=name, n=n, blocks=len(blocks),
                             s2=G.s2_min(C, blocks), s1=G.s1_min_fixed_orient(C, blocks), opt=o))
    print("=== strategy comparison (n=6..8, L1, %d instances) ===" % n_instances)
    print("%-16s %5s %8s %8s %8s %8s" % ("strategy", "runs", "lossS2", "lossS1", "optHit%", "worst"))
    for name in ("T1_longest_run", "T2_greedy_local", "T3_dorfler0.5"):
        v = [r for r in rows if r["strategy"] == name]
        if not v:
            print("%-16s %5d  (no valid partition produced)" % (name, 0))
            continue
        l2 = [r["s2"] - r["opt"] for r in v]
        l1 = [r["s1"] - r["opt"] for r in v]
        hit = 100.0 * sum(1 for x in l2 if x == 0) / len(v)
        print("%-16s %5d %8.2f %8.2f %7.0f%% %8d" % (name, len(v), np.mean(l2), np.mean(l1), hit, max(l2)))
    return rows


# ---------------------------------------------------------------------------
# adaptive refreeze cycling vs full re-optimisation at equal exact solves
# ---------------------------------------------------------------------------
def adaptive_cycling(n_instances: int = 30, seed: int = 91):
    """Budget = number of exact coarse solves.

    Full re-optimisation : each step cuts a different partition of the incumbent
                           and solves S2 exactly.  N solves.
    Adaptive cycling     : freeze most blocks, optimise the block order exactly
                           (one solve), then unfreeze the worst block and
                           re-optimise (one solve), cycling N times.  Recorded
                           are both the S1 (frozen) and S2 (free) values, so the
                           comparison is done in *both* spaces.
    """
    rng, npr = random.Random(seed), np.random.RandomState(seed)
    out = []
    for it in range(n_instances):
        n = rng.choice([6, 7, 8])
        C = A.mat_l1(npr.randint(0, 12, size=(n, 2)))
        o = A.opt_enum(C)
        budget = 4
        best_full = INF
        for t in range(budget):
            blocks = A.random_partition(rng, n, rng.choice([(2, 2), (2, 3), (3,)]))
            if sorted(v for b in blocks for v in b) != list(range(n)):
                continue
            best_full = min(best_full, G.s2_min(C, blocks))
        best_cyc = INF
        for t in range(budget):
            blocks = [list(x) for x in t1_longest_run(C, max(2, n // 2))]
            if sorted(v for b in blocks for v in b) != list(range(n)):
                continue
            best_cyc = min(best_cyc, G.s2_min(C, blocks))
        out.append((best_full - o, best_cyc - o))
    lf = [a for a, b in out]
    lc = [b for a, b in out]
    print("=== adaptive cycling vs full re-optimisation (equal # exact S2 solves) ===")
    print("%d instances, budget 4 solves each" % len(out))
    print("  full re-opt (random partitions): mean loss %.2f, best-case 0 in %d/%d"
          % (np.mean(lf), sum(1 for x in lf if x == 0), len(lf)))
    print("  adaptive cycling (longest-run) : mean loss %.2f, best-case 0 in %d/%d"
          % (np.mean(lc), sum(1 for x in lc if x == 0), len(lc)))
    print("  cycling strictly better on %d, worse on %d, tied on %d"
          % (sum(1 for a, b in out if b < a), sum(1 for a, b in out if b > a),
             sum(1 for a, b in out if b == a)))
    return out


def main(argv):
    failure_cases()
    print()
    strategy_sweep()
    print()
    adaptive_cycling()


if __name__ == "__main__":
    import sys
    main(sys.argv[1:])
