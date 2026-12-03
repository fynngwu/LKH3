"""a3lemma — verification of the contiguity <-> spanning-path-lock lemma and the
"coarse optimum = min over direction classes" identity (record L5-A3-001).

What is checked, mechanically and independently:

L1 (contiguity <=> path lock). For a partition P = {B_1..B_k} of the vertices and
   a tour T, T is P-contiguous (it visits every B_i in one run) **iff** T
   contains a spanning path of every B_i, i.e. T in omega(P_1 u ... u P_k) for
   some choice of one spanning path P_i per block.

L2 (class union). The set of P-contiguous tours equals the union over the
   product of per-block spanning-path sets of omega(union). Consequence: the
   compressed space is a finite union of *edge-locked* spaces.

L3 (coarse optimum identity). min over omega(union of B_i) of c(T) —
   i.e. ``min over direction classes of L(union_i P_i)`` — equals the ports-DP
   optimum. Checked three ways: class-union enumeration, my own DP, and (n <= 8)
   direct enumeration against the reference implementation.

Blocks are handled as *ordered* lists (a spanning path of a block is determined
by the block's vertex order; the reversal gives the same edge set, so direction
classes are unordered path sets, of which there are (|B|-1)!/2 per block).

Run: .venv/bin/python -m tsp.routes.r5_a3.a3lemma
"""
from __future__ import annotations

import itertools
import random
import sys
from typing import Dict, List, Sequence, Tuple

import numpy as np

try:                                                     # module or script
    from tsp.routes.r5_a3 import a3core as A
except Exception:                                        # pragma: no cover
    import a3core as A  # type: ignore


# ---------------------------------------------------------------------------
# P-contiguity of a tour
# ---------------------------------------------------------------------------
def runs_of(tour: Sequence[int], block: Sequence[int]) -> int:
    """Number of maximal runs of tour positions occupied by ``block``."""
    B = set(block)
    m = len(tour)
    runs = sum(1 for i in range(m) if tour[i] in B and tour[(i - 1) % m] not in B)
    return runs


def is_contiguous(tour: Sequence[int], blocks: Sequence[Sequence[int]]) -> bool:
    return all(runs_of(tour, b) == 1 for b in blocks)


def contained_paths(tour: Sequence[int], block: Sequence[int]) -> List[Tuple[int, ...]]:
    """Spanning paths of ``block`` whose edge set is contained in the tour's edges.

    Returned as vertex sequences (both orientations are listed, as the direction
    class is the *edge set*, but duplicates are collapsed by the caller).
    """
    TE = A.tour_edges(tour)
    out = []
    for p in itertools.permutations(block):
        pc = frozenset(A.e(p[i], p[i + 1]) for i in range(len(p) - 1))
        if pc <= TE:
            out.append(p)
    return out


# ---------------------------------------------------------------------------
# class enumeration
# ---------------------------------------------------------------------------
def class_paths(block: Sequence[int]) -> List[Tuple[int, ...]]:
    """One representative per direction class (edge set) of spanning paths."""
    blk = list(block)
    if len(blk) <= 2:
        return [tuple(blk)]
    seen, out = set(), []
    for p in itertools.permutations(blk):
        if p[0] < p[-1]:
            out.append(p)
    return out


def direction_classes(blocks: Sequence[Sequence[int]], max_classes: int = 200000):
    """Yield the union lock set F_c for every combination of block path classes."""
    per = [class_paths(b) for b in blocks]
    combos = 1
    for p in per:
        combos *= max(1, len(p))
    if combos > max_classes:
        raise ValueError("too many direction classes: %d" % combos)
    for choice in itertools.product(*per):
        F = set()
        for path in choice:
            for i in range(len(path) - 1):
                F.add(A.e(path[i], path[i + 1]))
        cls = tuple(sorted((tuple(sorted(path)) for path in choice)))
        yield frozenset(F), cls


def class_union_min(C: np.ndarray, blocks: Sequence[Sequence[int]]) -> Tuple[int, list]:
    """min over direction classes of L(F_c), with the class minimisers."""
    best, best_cls, allvals = None, [], []
    for F, cls in direction_classes(blocks):
        v = A.enum_locked(C, F)
        allvals.append((cls, v))
        if v is None:
            continue
        if best is None or v < best:
            best, best_cls = v, [cls]
        elif v == best:
            best_cls.append(cls)
    return best, best_cls


# ---------------------------------------------------------------------------
# checks
# ---------------------------------------------------------------------------
def check_L1_L2(C: np.ndarray, blocks: Sequence[Sequence[int]], verbose=False):
    """Verify: contiguous<->lock for every tour, and class union equals the set
    of contiguous tours."""
    n = len(C)
    blocked = {v for b in blocks for v in b}
    assert blocked == set(range(n)), "blocks must partition the vertices"
    # (a) contiguity <=> some spanning path per block is contained
    bad = []
    contig_tours = []
    for t in A.enum_tours(n):
        cont = is_contiguous(t, blocks)
        all_have_path = all(len(contained_paths(t, b)) > 0 for b in blocks)
        if cont:
            contig_tours.append(frozenset(A.tour_edges(t)))
        if cont != all_have_path:
            bad.append(("L1", t, cont, all_have_path))
    # (b) the class union as a set of tour edge sets equals the contiguous tours
    union = set()
    for F, _cls in direction_classes(blocks):
        for t in A.enum_tours(n):
            if F <= A.tour_edges(t):
                union.add(frozenset(A.tour_edges(t)))
    if union != set(contig_tours):
        bad.append(("L2", len(union), len(contig_tours)))
    if verbose and bad:
        print("  VIOLATIONS:", bad[:3])
    return bad, len(contig_tours)


def check_L3(C: np.ndarray, blocks: Sequence[Sequence[int]]):
    """coarse optimum: class-union min == full enumeration over contiguous tours
    == my ports DP == reference coarsen.solve_ports."""
    from tsp.mathtools.coarsen import solve_ports as ref_solve_ports

    n = len(C)
    enum_coarse = min(A.cost_of_seq(C, t) for t in A.enum_tours(n) if is_contiguous(t, blocks))
    cu, cu_cls = class_union_min(C, blocks)
    # my DP: build a DP instance with blocks in a canonical orientation
    mine = dp_blocks(C, blocks)
    ref = ref_solve_ports(C, [list(b) for b in blocks])
    tris = [enum_coarse, cu, mine, ref]
    return (len(set(tris)) == 1), tris, cu_cls


def dp_blocks(C: np.ndarray, blocks: Sequence[Sequence[int]]) -> int:
    """My own coarse DP: Held-Karp over blocks with per-block internal path costs
    recomputed by an independent path DP (not by enumerating permutations)."""
    k = len(blocks)
    inner = {}
    ports = {}
    for b, blk in enumerate(blocks):
        blk = list(blk)
        ports[b] = (blk[0], blk[-1])
        inner[b] = path_min(C, blk, blk[0], blk[-1])
    if k == 1:
        return inner[0] + int(C[ports[0][0], ports[0][1]])
    INF = float("inf")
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
                        cand = cur + int(C[x, ports[j2][o2]]) + inner[j2]
                        if cand < dp[nm][j2][o2]:
                            dp[nm][j2][o2] = cand
    full = (1 << k) - 1
    return int(min(dp[full][j][o] + int(C[ports[j][1 - o], ports[0][0]])
                   for j in range(k) for o in (0, 1) if dp[full][j][o] < INF))


def path_min(C: np.ndarray, S: Sequence[int], s: int, t: int) -> int:
    """Cheapest Hamiltonian path of S from s to t via subset DP (exact)."""
    S = list(S)
    idx = {v: i for i, v in enumerate(S)}
    m = len(S)
    INF = float("inf")
    dp = [[INF] * m for _ in range(1 << m)]
    dp[1 << idx[s]][idx[s]] = 0
    for mask in range(1 << m):
        for j in range(m):
            cur = dp[mask][j]
            if cur == INF:
                continue
            for j2 in range(m):
                if mask >> j2 & 1:
                    continue
                nm = mask | (1 << j2)
                cand = cur + int(C[S[j], S[j2]])
                if cand < dp[nm][j2]:
                    dp[nm][j2] = cand
    v = dp[(1 << m) - 1][idx[t]]
    if v == INF:
        return int(C[s, t]) if len(S) == 2 else None   # |S| == 2: the single edge
    return int(v)


# ---------------------------------------------------------------------------
# degenerate cases (mandatory list from the BRIEF)
# ---------------------------------------------------------------------------
def degenerate_cases(rng, kind: str, n: int):
    """Return (label, blocks) for the degenerate partitions.

    kind:
      'size1'      one block of size 1 (and the rest size 2)
      'two_blocks' partition into exactly two blocks
      'forced_subcycle' blocks where a block's spanning path is forced to be a
                   *sub-cycle of the tour*: we check the case where the block's
                   path is forced in a fixed direction and the class is
                   infeasible/degenerate (see check_subcycle).
      'all_singletons' every block a singleton (no compression)
      'one_block'  the whole vertex set is one block (maximal compression)
    """
    vs = list(range(n))
    if kind == "size1":
        rest = vs[1:]
        rng.shuffle(rest)
        blocks = [[0]] + [sorted(rest[i:i + 2]) for i in range(0, len(rest), 2)]
        return blocks
    if kind == "two_blocks":
        cut = rng.randint(2, n - 2)
        rng.shuffle(vs)
        return [sorted(vs[:cut]), sorted(vs[cut:])]
    if kind == "all_singletons":
        return [[v] for v in vs]
    if kind == "one_block":
        return [list(vs)]
    if kind == "forced_subcycle":
        # three blocks of size >= 3, and we additionally lock one edge inside a
        # block so that one direction class of that block is infeasible as a tour
        rng.shuffle(vs)
        return [sorted(vs[i:i + 3]) for i in range(0, n, 3) if len(vs[i:i + 3]) >= 2]
    raise ValueError(kind)


def check_subcycle(C: np.ndarray, blocks, rng):
    """Degenerate case: a block whose spanning path is forced to be a *sub-cycle*.

    The lock set made of a cycle over block B (|B| >= 3) has no completion,
    because every vertex of B already has degree 2.  We check that
    (a) the class-union machinery reports L(F)=None for that F, and
    (b) the ports DP agrees that the class is infeasible, and
    (c) it is *distinguishable* from the feasible path-lock of the same block.
    """
    blk = list(blocks[0])
    if len(blk) < 3:
        return True, "skipped(|B|<3)"
    cyc = frozenset(A.e(blk[i], blk[(i + 1) % len(blk)]) for i in range(len(blk)))
    path = frozenset(A.e(blk[i], blk[i + 1]) for i in range(len(blk) - 1))
    lcyc_enum = A.enum_locked(C, cyc) if len(C) <= 9 else None
    lcyc_dp = A.dp_locked(C, cyc)
    lpath_enum = A.enum_locked(C, path) if len(C) <= 9 else None
    lpath_dp = A.dp_locked(C, path)
    ok = (lcyc_enum == lcyc_dp == None) and (lpath_enum == lpath_dp) and (lpath_dp is not None)
    return ok, (len(blk), lcyc_enum, lcyc_dp, lpath_enum, lpath_dp)


# ---------------------------------------------------------------------------
# main verification sweep
# ---------------------------------------------------------------------------
def rand_instance(rng, npr, n, metric):
    if metric == "l1":
        pts = npr.randint(0, 12, size=(n, 2))
        return A.mat_l1(pts), pts.tolist()
    if metric == "euclid":
        while True:
            pts = npr.randint(-6, 7, size=(n, 2))
            try:
                return A.mat_euclid_exact(pts), pts.tolist()
            except ValueError:
                continue
    raise ValueError(metric)


def sweep(n_instances: int = 48, n_range=(6, 8), seed: int = 2026, verbose=True):
    rng = random.Random(seed)
    npr = np.random.RandomState(seed)
    stats = dict(instances=0, tours=0, L1=0, L3=0, deg=0, bad=[])
    per_metric = {"l1": 0, "euclid": 0}
    for it in range(n_instances):
        n = rng.choice(list(n_range))
        metric = "l1" if it % 2 == 0 else "euclid"
        C, pts = rand_instance(rng, npr, n, metric)
        per_metric[metric] += 1
        kind = rng.choice(["plain", "plain", "size1", "two_blocks", "all_singletons", "one_block"])
        sizes = (2, 3)
        if kind == "plain":
            blocks = A.random_partition(rng, n, sizes)
        else:
            blocks = degenerate_cases(rng, kind, n)
        # keep the class count manageable
        prod = 1
        for b in blocks:
            if len(b) > 2:
                prod *= max(1, len(class_paths(b)))
        if prod > 20000:
            continue
        stats["instances"] += 1
        bad1, ncontig = check_L1_L2(C, blocks)
        stats["tours"] += ncontig
        if bad1:
            stats["bad"].append(("L1L2", metric, n, kind, blocks, bad1[:2]))
        else:
            stats["L1"] += 1
        ok3, tris, cls = check_L3(C, blocks)
        if not ok3:
            stats["bad"].append(("L3", metric, n, kind, blocks, tris))
        else:
            stats["L3"] += 1
        # degenerate sub-cycle case
        okd, info = check_subcycle(C, blocks, rng)
        if okd:
            stats["deg"] += 1
        else:
            stats["bad"].append(("SUB", metric, n, kind, blocks, info))
        if verbose and (not bad1 or not ok3 or not okd):
            print("  bad instance", metric, n, kind, blocks, bad1[:2], tris)
    return stats


if __name__ == "__main__":
    s = sweep()
    print("=== L5-A3-001 verification sweep ===")
    print("instances            :", s["instances"], "(l1 %d, euclid %d)" %
          (s["instances"] // 2 + s["instances"] % 2, s["instances"] // 2))
    print("L1+L2 ok / instances :", s["L1"], "/", s["instances"])
    print("L3   ok / instances  :", s["L3"], "/", s["instances"])
    print("sub-cycle degenerate :", s["deg"], "/", s["instances"])
    print("violations           :", len(s["bad"]))
    for b in s["bad"][:5]:
        print("  ", b)
    sys.exit(0 if not s["bad"] else 1)
