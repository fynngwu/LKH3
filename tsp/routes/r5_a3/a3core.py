"""A3 route core — independent re-implementation of the path-block locking
mathematics (Round 5, route A3, second launch).

This module is deliberately written **independently** of
``tsp/mathtools/coarsen.py``: different algorithms, different data structures,
different canonicalisation. It is the cross-check party for every number the
route publishes. Do not import ``tsp.mathtools.coarsen`` here except in the
files that explicitly *compare* against it.

Conventions (documented once, used everywhere):
* vertices 0-based, tour = tuple of vertices, edges = ``(a, b)`` with ``a < b``;
* ``C`` symmetric non-negative ``n x n`` integer matrix, zero diagonal,
  distances used exactly as given (no re-rounding);
* a *lock set* ``F`` is a set of edges; ``omega(F)`` = set of tours whose edge
  set contains ``F``; ``L(F) = min{c(T) : T in omega(F)}`` (``None`` if empty);
* ``R(F) = L(F) - opt(C)``.

Ground-truth engines
--------------------
``enum_locked``  : full tour enumeration, ``n <= 9``. Ground truth.
``dp_locked``    : subset DP over *objects* (maximal forced paths as two-port
                   objects, free vertices as one-port objects). Exact for
                   ``n <= 16`` objects. Independent of the enumeration engine.
"""
from __future__ import annotations

import itertools
from typing import Dict, FrozenSet, List, Optional, Sequence, Tuple

import numpy as np

Edge = Tuple[int, int]
Tour = Tuple[int, ...]
LockSet = FrozenSet[Edge]


# ---------------------------------------------------------------------------
# canonical edge / tour helpers
# ---------------------------------------------------------------------------
def e(a: int, b: int) -> Edge:
    return (a, b) if a < b else (b, a)


def lockedges(F) -> LockSet:
    return frozenset(e(*x) for x in F)


def tour_edges(seq: Sequence[int]) -> LockSet:
    m = len(seq)
    return frozenset(e(seq[i], seq[(i + 1) % m]) for i in range(m))


def cost_of_edges(C: np.ndarray, E) -> int:
    return int(sum(int(C[a, b]) for a, b in E))


def cost_of_seq(C: np.ndarray, seq: Sequence[int]) -> int:
    m = len(seq)
    return int(sum(int(C[seq[i], seq[(i + 1) % m]]) for i in range(m)))


# ---------------------------------------------------------------------------
# ground truth engine 1: full enumeration
# ---------------------------------------------------------------------------
def enum_tours(n: int):
    """Every undirected Hamiltonian cycle on n labelled vertices, once each.

    Canonical form: starts at 0, second vertex < last vertex (kills reversal).
    """
    if n < 3:
        return
    for p in itertools.permutations(range(1, n)):
        if p[0] < p[-1]:
            yield (0,) + p


def enum_locked(C: np.ndarray, F) -> Optional[int]:
    """L(F) by full enumeration. Exact for n <= 9 (20160 tours at n=9)."""
    F = lockedges(F)
    best = None
    for t in enum_tours(len(C)):
        ce = tour_edges(t)
        if F <= ce:
            c = cost_of_edges(C, ce)
            if best is None or c < best:
                best = c
    return best


def opt_enum(C: np.ndarray) -> int:
    v = enum_locked(C, frozenset())
    assert v is not None
    return v


# ---------------------------------------------------------------------------
# forced structure: split a degree-<=2 edge set into paths and cycles
# ---------------------------------------------------------------------------
def split_forced(F) -> Tuple[List[List[int]], List[List[int]], List[int]]:
    """Return (paths, cycles, violations).

    Independent implementation: connected components by explicit BFS, then walk
    each component from one of its endpoints (or from the minimum vertex if it is
    a cycle). ``violations`` lists vertices of degree > 2.
    """
    F = lockedges(F)
    adj: Dict[int, List[int]] = {}
    for a, b in F:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    viol = sorted(v for v, nb in adj.items() if len(nb) > 2)
    if viol:
        return [], [], viol
    seen = set()
    paths: List[List[int]] = []
    cycles: List[List[int]] = []
    for s in sorted(adj):
        if s in seen:
            continue
        # BFS the component
        comp, stack = [], [s]
        seen.add(s)
        while stack:
            v = stack.pop()
            comp.append(v)
            for w in adj[v]:
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        comp_set = set(comp)
        ends = [v for v in comp_set if len(adj[v]) == 1]
        if ends:
            start = ends[0]
            order = [start]
            prev, cur = None, start
            while True:
                nxt = [w for w in adj[cur] if w != prev]
                if not nxt:
                    break
                prev, cur = cur, nxt[0]
                order.append(cur)
            paths.append(order)
        else:
            start = min(comp_set)
            order = [start]
            prev, cur = None, start
            nxt = [w for w in adj[cur] if w != prev]
            prev, cur = cur, nxt[0]
            order.append(cur)
            while True:
                nxt = [w for w in adj[cur] if w != prev]
                if not nxt:
                    break
                prev, cur = cur, nxt[0]
                if cur == start:
                    break
                order.append(cur)
            cycles.append(order)
    return paths, cycles, []


def path_cost(C: np.ndarray, p: Sequence[int]) -> int:
    return int(sum(int(C[p[i], p[i + 1]]) for i in range(len(p) - 1)))


# ---------------------------------------------------------------------------
# ground truth engine 2: port DP over objects (independent of coarsen.py)
# ---------------------------------------------------------------------------
def objects_of(F, n: int):
    """Return (objs, infeasible_reason).

    objs = list of (port0, port1, internal_cost_placeholder_path) where a forced
    path is one object with two ports; a free vertex is a degenerate object with
    port0 == port1.
    """
    paths, cycles, viol = split_forced(F)
    if viol:
        return None, "degree>2 at %s" % (viol,)
    if cycles:
        if len(cycles) == 1 and len(cycles[0]) == n and not paths:
            return None, "hamiltonian-cycle"
        return None, "sub-cycle"
    used = {v for p in paths for v in p}
    objs = [(p[0], p[-1], p) for p in paths]
    for v in range(n):
        if v not in used:
            objs.append((v, v, [v]))
    return objs, ""


INF = float("inf")


def dp_locked(C: np.ndarray, F) -> Optional[int]:
    """L(F) by Held-Karp over contracted objects. Exact for <= 16 objects.

    State: (mask of placed objects, last object, which of its two ports is the
    exit). Objects that are a forced path have fixed internal cost and must be
    entered at one port and left at the other; single-vertex objects have one
    port. The tour closes from the last exit port to the *entry* port of the
    first object (object 0, forced to be entered at port 0 unless it is a
    single-vertex object, where both orientations coincide).
    """
    n = len(C)
    objs, why = objects_of(F, n)
    if objs is None:
        if why == "hamiltonian-cycle":
            paths, cycles, _ = split_forced(F)
            return path_cost(C, cycles[0] + [cycles[0][0]])
        return None
    k = len(objs)
    if k == 1:
        p0, p1, path = objs[0]
        if p0 == p1:
            return None            # impossible for n >= 3 (a one-vertex tour)
        return int(path_cost(C, path) + C[p0, p1])
    if k > 16:
        raise ValueError("dp_locked: %d objects > 16" % k)
    inner = [path_cost(C, path) for (_, _, path) in objs]
    # entry port of object j when it is entered in orientation `o`:
    #   o = 0 -> entered at port0, left at port1 ; o = 1 -> entered at port1, left at port0
    def entry(j, o):
        return objs[j][o]

    def exitp(j, o):
        return objs[j][1 - o]

    # dp[mask][j][o] : min cost so far, last visited object j, left through exitp(j,o)
    dp = [[[INF, INF] for _ in range(k)] for _ in range(1 << k)]
    dp[1][0][0] = inner[0]                      # object 0 entered at port0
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
                x = exitp(j, o)
                for j2 in range(k):
                    if mask >> j2 & 1:
                        continue
                    nm = mask | (1 << j2)
                    for o2 in (0, 1):
                        cand = cur + int(C[x, entry(j2, o2)]) + inner[j2]
                        if cand < dp[nm][j2][o2]:
                            dp[nm][j2][o2] = cand
    full = (1 << k) - 1
    best = INF
    start = objs[0][0]
    for j in range(k):
        for o in (0, 1):
            cur = dp[full][j][o]
            if cur == INF:
                continue
            cand = cur + int(C[exitp(j, o), start])
            if cand < best:
                best = cand
    return None if best == INF else int(best)


def opt_dp(C: np.ndarray) -> int:
    v = dp_locked(C, frozenset())
    assert v is not None
    return v


def dp_locked_tour(C: np.ndarray, F) -> Optional[Tuple[int, List[int]]]:
    """Same DP with parent pointers, for reproducing a concrete optimal tour."""
    n = len(C)
    objs, why = objects_of(F, n)
    if objs is None:
        if why == "hamiltonian-cycle":
            paths, cycles, _ = split_forced(F)
            seq = cycles[0] + [cycles[0][0]]
            return path_cost(C, cycles[0] + [cycles[0][0]]), seq
        return None
    k = len(objs)
    if k == 1:
        p0, p1, path = objs[0]
        if p0 == p1:
            return None
        return int(path_cost(C, path) + C[p0, p1]), list(path) + [p0]
    if k > 16:
        raise ValueError("too many objects")
    inner = [path_cost(C, path) for (_, _, path) in objs]
    dp = [[[INF, INF] for _ in range(k)] for _ in range(1 << k)]
    par = [[[None, None] for _ in range(k)] for _ in range(1 << k)]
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
                x = objs[j][1 - o]
                for j2 in range(k):
                    if mask >> j2 & 1:
                        continue
                    nm = mask | (1 << j2)
                    for o2 in (0, 1):
                        cand = cur + int(C[x, objs[j2][o2]]) + inner[j2]
                        if cand < dp[nm][j2][o2]:
                            dp[nm][j2][o2] = cand
                            par[nm][j2][o2] = (mask, j, o)
    full = (1 << k) - 1
    best, arg = INF, None
    for j in range(k):
        for o in (0, 1):
            cur = dp[full][j][o]
            if cur == INF:
                continue
            cand = cur + int(C[objs[j][1 - o], objs[0][0]])
            if cand < best:
                best, arg = cand, (j, o)
    if arg is None:
        return None
    seq_objs = []
    mask, j, o = full, arg[0], arg[1]
    while True:
        seq_objs.append((j, o))
        p = par[mask][j][o]
        if p is None:
            break
        mask, j, o = p
    seq_objs.reverse()
    tour: List[int] = []
    for j, o in seq_objs:
        path = objs[j][2]
        tour.extend(path if o == 0 else path[::-1])
    return int(best), tour


# ---------------------------------------------------------------------------
# instance generators (all exact integer matrices, no re-rounding)
# ---------------------------------------------------------------------------
def mat_l1(pts) -> np.ndarray:
    pts = np.asarray(pts, dtype=np.int64)
    n = len(pts)
    C = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        for j in range(n):
            C[i, j] = abs(int(pts[i, 0]) - int(pts[j, 0])) + abs(int(pts[i, 1]) - int(pts[j, 1]))
    return C


def mat_euclid_exact(pts) -> np.ndarray:
    """Exact Euclidean distances for integer points whose squared distances are
    perfect squares; otherwise raises. Integer exact, no rounding."""
    import math
    pts = np.asarray(pts, dtype=np.int64)
    n = len(pts)
    C = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        for j in range(n):
            d2 = int((pts[i, 0] - pts[j, 0]) ** 2 + (pts[i, 1] - pts[j, 1]) ** 2)
            r = int(round(math.isqrt(d2)))
            if r * r != d2:
                raise ValueError("non-perfect-square distance")
            C[i, j] = r
    return C


def random_partition(rng, n: int, sizes=(2, 3)) -> List[List[int]]:
    """Random partition of range(n) into blocks of sizes drawn from `sizes`."""
    vs = list(range(n))
    rng.shuffle(vs)
    blocks, i = [], 0
    while i < len(vs):
        s = rng.choice(list(sizes))
        blocks.append(sorted(vs[i:i + s]))
        i += s
    return blocks


def random_lock_from_partition(rng, blocks, edges_per_block: Optional[int] = None) -> LockSet:
    """A lock set made of *paths inside the blocks* (guarantees path-shaped locks)."""
    F = set()
    for blk in blocks:
        if len(blk) < 2:
            continue
        seq = list(blk)
        rng.shuffle(seq)
        take = len(seq) - 1 if edges_per_block is None else min(edges_per_block, len(seq) - 1)
        for i in range(take):
            F.add(e(seq[i], seq[i + 1]))
    return frozenset(F)
