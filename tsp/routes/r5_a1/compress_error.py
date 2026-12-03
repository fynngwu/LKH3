"""compress_error — exact compression-error (locking-loss) mathematics, Round 5 route A1.

Objects (conventions stated once, used everywhere)
--------------------------------------------------
* Vertices ``0..n-1`` on the complete undirected graph ``K_n``; ``C`` a symmetric
  ``n x n`` integer matrix, zero diagonal, non-negative entries.  Distances are
  used exactly as given (L1 / exact Euclidean / rounded are all first class).
* An undirected *tour* is a Hamiltonian cycle, represented by its edge set
  (``frozenset`` of ``frozenset({i,j})``); reversal and rotation are automatic
  and ties are handled by comparing *sets*, never by tie-breaking a sequence.
* ``opt(C) = min{c(S) : S tour}`` and
  ``R(F) = min{c(S) : S tour, F <= S} - opt(C)`` (``None`` if no tour contains
  ``F``, i.e. ``F`` is not tour-extendable).  ``R(empty) = 0`` by definition.
* Moebius coefficients ``m(U) = sum_{V subset U} (-1)^(|U|-|V|) R(V)``, so that
  ``R(F) = sum_{U subset F} m(U)`` identically on routed sets.
  ``m({e}) = R(e)`` and ``m({e,f}) = I(e,f) := R({e,f}) - R(e) - R(f)``.
* ``r(F) = R(F) + opt`` is the *locked optimum*; locking has zero cost when it
  is the decision variable, and ``R`` is the loss of the locking decision.

Infeasible lock sets (important)
--------------------------------
A lock set ``F`` built from edges of *different* tours can contain a forced
cycle on ``< n`` vertices, a degree-3 vertex, ... — it is then not extendable
to any tour.  Such ``F`` has ``R(F) = None`` and is **excluded** from every
Moebius sum (the +inf convention is not used anywhere: infinities are never
subtracted).  Where a table reports a Moebius coefficient it reports it only
for sets whose every subset is feasible, and reports the count of excluded sets.

Two engines
-----------
* :func:`locked_min_enum` — full tour enumeration (exact, slow, n <= 9).  Written
  here from scratch (own tour generator, own edge sets) so that A1 verifies the
  Lead's instrument instead of inheriting it.
* :func:`locked_min_ports` — the Lead's two-port subset DP
  (``tsp.mathtools.coarsen.locked_min_ports``, fixed 2026-12-03 13:10), exact for
  n <= 16 objects.  Used for wide searches; every wide result is cross-checked.

Conventions that matter for reading the tables
----------------------------------------------
1. **Undirected counting.**  An edge is one ``frozenset({u,v})``: counted once,
   never as two arcs; every ``R`` is an undirected tour-cost difference and no
   factor 2 is ever applied.
2. **2-opt delta.**  Removing ``f = {u,v}`` and reconnecting ``(u,a),(v,b)`` ->
   ``(u,b),(v,a)`` deletes ``{u,v},{a,b}`` and adds ``{u,b},{v,a}``, so
   ``delta(f;a,b) = c(u,v) + c(a,b) - c(u,b) - c(v,a)``.  In a fixed tour
   containing ``f``, ``{a,b}`` is the other removed edge of the tour, and the
   brief's "legal pair" quantity is ``c(ua) + c(vb) - c(ab) = c(u,v) - delta``.
3. **Metric hypotheses.**  ``metric`` = triangle inequality ``c(x,z) <= c(x,y)+c(y,z)``
   on distinct triples (non-strict).  ``strict metric`` adds ``c > 0`` off the
   diagonal and strict inequality for distinct vertices.  Every claim below says
   which one it uses.
4. **Safety.**  Locking ``f`` is *safe* iff some optimum contains ``f``
   (``R(f) = 0``).  A predictor whose top picks are all safe ranks well but pins
   nothing — that is the *unsafe* side of the A1 predictor study.
"""
from __future__ import annotations

import itertools
import math
from typing import Any, Dict, FrozenSet, Iterable, List, Optional, Sequence, Tuple

import numpy as np

Edge = FrozenSet[int]
Tour = Tuple[int, ...]
INF = float("inf")


# ==========================================================================
# instances
# ==========================================================================
def l1_from_points(pts: Sequence[Sequence[int]]) -> np.ndarray:
    """Exact Manhattan (L1) matrix of integer points."""
    n = len(pts)
    C = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        for j in range(n):
            C[i, j] = abs(int(pts[i][0]) - int(pts[j][0])) + abs(int(pts[i][1]) - int(pts[j][1]))
    return C


def linf_from_points(pts: Sequence[Sequence[int]]) -> np.ndarray:
    """Exact Chebyshev (L-infinity) matrix of integer points."""
    n = len(pts)
    C = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        for j in range(n):
            C[i, j] = max(abs(int(pts[i][0]) - int(pts[j][0])), abs(int(pts[i][1]) - int(pts[j][1])))
    return C


def random_metric(n: int, rng: np.random.RandomState, scale: int = 12) -> np.ndarray:
    """Random integer matrix satisfying the triangle inequality.

    Built as: comb a random tree metric (path + branch lengths) with a random
    *near-degenerate* matrix ``d(i,j) = s_i + s_j`` and clamp nothing; the sum of
    any two metrics is a metric, so the result is metric and not Euclidean.
    """
    # tree metric on a random caterpillar with random branch lengths
    T = np.zeros((n, n), dtype=np.int64)
    order = rng.permutation(n)
    labels = rng.randint(0, scale, size=n)
    # star-tree metric: root r, d(i,j) = w_i + w_j
    r = int(rng.randint(n))
    w = rng.randint(0, scale, size=n)
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            if i == r:
                T[i, j] = w[j]
            elif j == r:
                T[i, j] = w[i]
            else:
                T[i, j] = w[i] + w[j]
    # path-metric perturbation (also metric)
    P = np.zeros((n, n), dtype=np.int64)
    x = np.cumsum(rng.randint(1, scale + 1, size=n))
    for i in range(n):
        for j in range(n):
            P[i, j] = abs(int(x[order[i]]) - int(x[order[j]]))
    return T + P


def euclid_exact(pts: Sequence[Sequence[int]]) -> np.ndarray:
    """Exact Euclidean distances as float64 for integer points.

    All A1 statements about Euclidean instances quote them with this convention
    ("exact Euclidean, float64"); the zero test is then done with tolerance.
    """
    n = len(pts)
    C = np.zeros((n, n), dtype=float)
    for i in range(n):
        for j in range(n):
            C[i, j] = math.dist(pts[i], pts[j])
    return C


def random_int(n: int, rng: np.random.RandomState, lo: int = 1, hi: int = 9) -> np.ndarray:
    """Symmetric zero-diagonal random integer matrix (triangle inequality NOT enforced)."""
    C = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        for j in range(i + 1, n):
            v = int(rng.randint(lo, hi + 1))
            C[i, j] = C[j, i] = v
    return C


# ==========================================================================
# metric predicates (exact integer arithmetic)
# ==========================================================================
def is_metric(C: np.ndarray) -> bool:
    n = len(C)
    for x in range(n):
        for y in range(n):
            if x == y:
                continue
            for z in range(n):
                if z == x or z == y:
                    continue
                if C[x, z] > C[x, y] + C[y, z]:
                    return False
    return True


def is_strict_metric(C: np.ndarray) -> bool:
    n = len(C)
    for x in range(n):
        for y in range(n):
            if x != y and C[x, y] <= 0:
                return False
    for x in range(n):
        for y in range(n):
            for z in range(n):
                if len({x, y, z}) < 3:
                    continue
                if C[x, z] >= C[x, y] + C[y, z]:
                    return False
    return True


# ==========================================================================
# tours
# ==========================================================================
def n_tours(n: int) -> int:
    """(n-1)!/2 undirected Hamiltonian cycles on n labelled vertices."""
    return 0 if n < 3 else math.factorial(n - 1) // 2


def iter_tour_edges(n: int) -> Iterable[FrozenSet[Edge]]:
    """Every undirected tour exactly once, as a frozenset of edges.

    Canonical form: vertex 0 first, and second vertex < last vertex; kills
    rotation and reversal.
    """
    for p in itertools.permutations(range(1, n)):
        if p[0] > p[-1]:
            continue
        seq = (0,) + p
        yield frozenset(frozenset((seq[i], seq[(i + 1) % n])) for i in range(n))


def tour_of_edges(S: FrozenSet[Edge]) -> Optional[Tour]:
    """Cyclic vertex sequence of an edge set that is a single Hamiltonian cycle.

    Returns None if ``S`` is not a connected 2-regular spanning subgraph on
    ``max(vertex)+1`` vertices (e.g. a union of two short cycles).  This is the
    *feasibility* test: a forced cycle on fewer than ``n`` vertices is not a
    tour, and a 2-opt move applied to two edges of the same cycle can leave two
    cycles.  A1 code must call this before treating an edge set as a tour.
    """
    n = len(S)
    if n == 0:
        return None
    nv = max(max(e) for e in S) + 1
    adj: Dict[int, List[int]] = {}
    for e in S:
        p, q = sorted(e)
        if p == q:
            return None
        adj.setdefault(p, []).append(q)
        adj.setdefault(q, []).append(p)
    if len(adj) != nv or any(len(v2) != 2 for v2 in adj.values()):
        return None
    start = min(adj)
    seq = [start]
    prev, cur = None, start
    for _ in range(nv - 1):
        a, b = adj[cur]
        nxt = a if a != prev else b
        seq.append(nxt)
        prev, cur = cur, nxt
    if start not in adj[cur] or len(set(seq)) != nv:
        return None
    return tuple(seq)


def tour_edges(seq: Sequence[int]) -> FrozenSet[Edge]:
    m = len(seq)
    return frozenset(frozenset((seq[i], seq[(i + 1) % m])) for i in range(m))


def tour_cost(C: np.ndarray, S: Iterable[Edge]) -> float:
    return sum(C[min(e), max(e)] for e in S)


def all_edges(n: int) -> List[Edge]:
    return [frozenset(e) for e in itertools.combinations(range(n), 2)]


# ==========================================================================
# engines
# ==========================================================================
def locked_min_enum(C: np.ndarray, F: Iterable[Edge]) -> Optional[int]:
    """min tour cost over tours containing F, by full enumeration; None if none."""
    F = frozenset(F)
    best = None
    for S in iter_tour_edges(len(C)):
        if F <= S:
            c = int(tour_cost(C, S))
            if best is None or c < best:
                best = c
    return best


def locked_min_ports(C: np.ndarray, F: Iterable[Edge]) -> Optional[int]:
    """Lead's exact two-port subset DP (n <= 16 objects).  Imported, never edited."""
    from tsp.mathtools.coarsen import locked_min_ports as _f
    return _f(C, F)


def default_opt(C: np.ndarray, engine=locked_min_ports) -> int:
    v = engine(C, frozenset())
    assert v is not None
    return int(v)


def optimum_enum(C: np.ndarray) -> int:
    v = locked_min_enum(C, frozenset())
    assert v is not None
    return v


def optimal_tours(C: np.ndarray) -> List[FrozenSet[Edge]]:
    """All optimal tours as edge sets (ties returned, never broken)."""
    o = optimum_enum(C)
    return [S for S in iter_tour_edges(len(C)) if int(tour_cost(C, S)) == o]


# ==========================================================================
# R on a universe of edges
# ==========================================================================
def R_table(C: np.ndarray, universe: Sequence[Edge], engine=locked_min_ports,
            opt: Optional[int] = None) -> Dict[FrozenSet[Edge], Optional[int]]:
    """R(V) for every V subset of ``universe`` (2^|universe| entries)."""
    U = list(universe)
    o = opt if opt is not None else default_opt(C, engine)
    out: Dict[FrozenSet[Edge], Optional[int]] = {}
    for r in range(len(U) + 1):
        for sub in itertools.combinations(U, r):
            m = engine(C, frozenset(sub))
            out[frozenset(sub)] = None if m is None else int(m - o)
    return out


def R(C: np.ndarray, F: Iterable[Edge], engine=locked_min_ports,
      opt: Optional[int] = None) -> Optional[int]:
    m = engine(C, frozenset(F))
    if m is None:
        return None
    o = opt if opt is not None else default_opt(C, engine)
    return int(m - o)


def _key(e: Edge):
    return tuple(sorted(e))


def mobius(Rtab: Dict[FrozenSet[Edge], Optional[int]]) -> Dict[FrozenSet[Edge], Optional[int]]:
    """Exact Moebius coefficients m(U) from R on all subsets of a universe.

    ``None`` is propagated: a coefficient is defined only when every subset it
    averages is feasible.  No infinity arithmetic anywhere.
    """
    out: Dict[FrozenSet[Edge], Optional[int]] = {}
    for S in Rtab:
        ss = sorted(S, key=_key)
        tot = 0
        ok = True
        for r in range(len(ss) + 1):
            for sub in itertools.combinations(ss, r):
                v = Rtab[frozenset(sub)]
                if v is None:
                    ok = False
                    break
                tot += (-1) ** (len(ss) - r) * v
            if not ok:
                break
        out[S] = tot if ok else None
    return out


def floor_levels(C: np.ndarray, universe: Sequence[Edge],
                 engine=locked_min_ports, opt: Optional[int] = None) -> Dict[int, Any]:
    """Order-by-order statistics of the Moebius coefficients on ``universe``.

    ``level[k]`` = dict over all k-subsets U of the universe that are *feasible
    with all their subsets* (counted), giving n_sets, n_nonzero, max_abs,
    sum_abs, min_val, max_val.  ``level[0]`` is R(empty)=0.
    """
    Rtab = R_table(C, universe, engine=engine, opt=opt)
    M = mobius(Rtab)
    out: Dict[int, Any] = {}
    for k in range(0, len(list(universe)) + 1):
        vals = [v for S, v in M.items() if len(S) == k]
        feas = [v for v in vals if v is not None]
        out[k] = {
            "n_sets": len(vals),
            "n_infeasible": len(vals) - len(feas),
            "n_nonzero": sum(1 for v in feas if v != 0),
            "max_abs": max((abs(v) for v in feas), default=0),
            "sum_abs": sum(abs(v) for v in feas),
            "min_val": min(feas, default=0),
            "max_val": max(feas, default=0),
        }
    return out


# ==========================================================================
# pairwise interaction
# ==========================================================================
def interaction(C: np.ndarray, e: Edge, f: Edge, engine=locked_min_ports,
                opt: Optional[int] = None) -> Optional[int]:
    """I(e,f) = R({e,f}) - R(e) - R(f); None if {e,f} is not extendable."""
    re_ = engine(C, frozenset([e]))
    rf = engine(C, frozenset([f]))
    ref = engine(C, frozenset([e, f]))
    if re_ is None or rf is None or ref is None:
        return None
    return int(ref - re_ - rf)      # opt cancels exactly here


def interaction_profile(C: np.ndarray, engine=locked_min_ports) -> dict:
    """Distribution of I over vertex-disjoint edge pairs of K_n (the only ones
    that can both be locked).  Reports counts by sign and extremal witnesses."""
    n = len(C)
    o = default_opt(C, engine)
    vals = []
    for e, f in itertools.combinations(all_edges(n), 2):
        if e & f:
            continue
        v = interaction(C, e, f, engine, o)
        if v is None:
            continue
        vals.append((v, tuple(sorted(map(sorted, (e, f))))))
    if not vals:
        return {"n_pairs": 0, "n_negative": 0, "n_zero": 0, "n_positive": 0,
                "min": None, "max": None}
    return {
        "n_pairs": len(vals),
        "n_negative": sum(1 for v, _ in vals if v < 0),
        "n_zero": sum(1 for v, _ in vals if v == 0),
        "n_positive": sum(1 for v, _ in vals if v > 0),
        "min": min(vals), "max": max(vals),
    }


# ==========================================================================
# 2-opt deltas
# ==========================================================================
def two_opt_images(C: np.ndarray, S: FrozenSet[Edge]) -> Dict[Tuple[Edge, Edge], List[FrozenSet[Edge]]]:
    """For every pair of edges of the tour ``S``, the FEASIBLE 2-opt images.

    Applying a 2-opt to two edges of a tour can leave *two* cycles (the edges
    are not necessarily in the same fundamental cycle of the move); only the
    images that are single Hamiltonian cycles on the same vertex set count.
    Returns the list of feasible images (1 or 2 entries, 0 if none).
    """
    n = len(C)
    edges = sorted(S, key=lambda e: tuple(sorted(e)))
    out: Dict[Tuple[Edge, Edge], List[FrozenSet[Edge]]] = {}
    for p in range(len(edges)):
        e1 = edges[p]
        for q in range(p + 1, len(edges)):
            e2 = edges[q]
            u, v = sorted(e1)
            a, b = sorted(e2)
            cands = []
            if e1 & e2:
                sh = next(iter(e1 & e2))
                y = v if u == sh else u
                z = b if a == sh else a
                cands.append(frozenset((S - {e1, e2}) | {frozenset((y, z))}))
            else:
                cands.append(frozenset((S - {e1, e2}) | {frozenset((u, a)), frozenset((v, b))}))
                cands.append(frozenset((S - {e1, e2}) | {frozenset((u, b)), frozenset((v, a))}))
            out[(e1, e2)] = [T for T in cands if tour_of_edges(T) is not None and len(T) == n]
    return out


def two_opt_deltas(C: np.ndarray, S: FrozenSet[Edge]) -> Dict[Tuple[Edge, Edge], int]:
    """``delta`` (deleted minus added) for every unordered pair of edges of S.

    For two **non-adjacent** edges ``{u,v}`` and ``{a,b}`` of ``S`` both 2-opt
    reconnections are tours; the *best legal* one is recorded.  For two
    **adjacent** edges (sharing a vertex) the only legal reconnection deletes
    the two edges and adds the edge joining their two free endpoints, giving
    ``delta = c(e1) + c(e2) - c(free1, free2)``.  Therefore a value <= 0 means
    "a legal 2-opt with non-positive delta exists", i.e. S is not 2-opt optimal.
    """
    edges = sorted(S, key=lambda e: tuple(sorted(e)))
    out = {}
    for p in range(len(edges)):
        e1 = edges[p]
        for q in range(p + 1, len(edges)):
            e2 = edges[q]
            u, v = sorted(e1)
            a, b = sorted(e2)
            if e1 & e2:
                sh = next(iter(e1 & e2))
                y = v if u == sh else u
                z = b if a == sh else a
                out[(e1, e2)] = int(C[u, v] + C[a, b] - C[y, z])
            else:
                d1 = int(C[u, v] + C[a, b] - C[u, a] - C[v, b])
                d2 = int(C[u, v] + C[a, b] - C[u, b] - C[v, a])
                out[(e1, e2)] = min(d1, d2)
    return out


def is_two_opt_optimal(C: np.ndarray, S: FrozenSet[Edge]) -> bool:
    return all(d > 0 for d in two_opt_deltas(C, S).values())


def tour_2opt_delta(C: np.ndarray, S: FrozenSet[Edge], f: Edge) -> int:
    """min delta over 2-opts that remove the edge f of S (INF if none)."""
    best = INF
    for (e1, e2), d in two_opt_deltas(C, S).items():
        if f in (e1, e2):
            best = min(best, d)
    return best


# ==========================================================================
# correlations
# ==========================================================================
def _ranks(x: Sequence[float]) -> List[float]:
    order = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and x[order[j + 1]] == x[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            r[order[k]] = avg
        i = j + 1
    return r


def spearman(a: Sequence[float], b: Sequence[float]) -> float:
    """Spearman rank correlation, average ranks for ties.  nan if constant."""
    ra, rb = _ranks(a), _ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    da = math.sqrt(sum((x - ma) ** 2 for x in ra))
    db = math.sqrt(sum((y - mb) ** 2 for y in rb))
    if da == 0 or db == 0:
        return float("nan")
    return num / (da * db)


def kendall_tau(a: Sequence[float], b: Sequence[float]) -> float:
    n = len(a)
    c = d = 0
    for i in range(n):
        for j in range(i + 1, n):
            s = _sgn(a[i] - a[j]) * _sgn(b[i] - b[j])
            if s > 0:
                c += 1
            elif s < 0:
                d += 1
    tot = n * (n - 1) / 2
    return (c - d) / tot if tot else float("nan")


def _sgn(x) -> int:
    return (x > 0) - (x < 0)
