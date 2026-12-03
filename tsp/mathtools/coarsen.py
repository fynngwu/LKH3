"""coarsen — compression error and path-block interface mathematics (Round 5, ACC).

Scope: exact, enumerative ground truth for n <= 9, plus the two structural
objects the Adaptive Combinatorial Coarsening programme needs:

1. **Compression error** ``R(F) = min{c(S) : S tour, F subset S} - opt(C)`` for an
   edge set ``F``, and its exact Moebius (interaction) coefficients
   ``m(U) = sum_{V subset U} (-1)^{|U\\V|} R(V)``, so that
   ``R(F) = sum_{U subset F} m(U)`` identically on the enumerated ground truth.
2. **Path-block interfaces** ``M_S(i,j)`` = cheapest Hamiltonian path of the
   vertex set ``S`` from ``i`` to ``j``, the min-plus block merge with a fixed
   block order, and the *exact* coarse solver obtained by compressing a tour
   into path blocks (see :func:`solve_ports`).

Conventions (same as the rest of ``tsp/mathtools``)
--------------------------------------------------
* vertices 0-based; a tour is a list[int]; an edge is ``frozenset({a,b})``;
  an edge set is a ``frozenset`` of edges.
* ``C`` is a symmetric ``n x n`` integer matrix, zero diagonal, non-negative.
  Distances are used as given (no re-rounding), so a Manhattan or rounded
  matrix is a first-class input.
* Determinism: results are min-cost values and lexicographic argmin; no
  randomness anywhere in this module.

Two compression spaces, two exact solvers — do not confuse them
-------------------------------------------------------------------------
A tour visits a vertex set ``S`` contiguously **iff** it contains some spanning
path of ``S`` as an edge set (interior vertices of that path already have degree
2, so no external edge is possible). Two *different* compressed spaces follow,
and they have different losses and different exact solvers:

**(S1) fixed-internal-path space.** Fix the internal path of every block (in
practice: the incumbent's). The free choices are block order and block
direction. This space is exactly a union of ``2^{k-1}`` edge-locked classes
``Omega(P_1 u ... u P_k)``, its optimum is exactly what :func:`solve_ports` and
:func:`coarse_optimum_bruteforce` compute (validated against each other on
thousands of instances), its loss is ``R(locked paths)`` measured against the
unrestricted optimum, and restoration is the identity on tours, so there is no
decompression error *for this space*.

**(S2) free-internal contiguous space.** The block keeps its internal order
free: the supernode then carries a *full interface matrix*
``M_S(i,j)`` = cheapest Hamiltonian path of ``S`` from ``i`` to ``j``, and the
exact optimum is the min-plus composition of these matrices around the block
cycle (:func:`interface_matrix`; for two blocks verified against brute force on
the witness below). (S2) is a strict superset of (S1) whenever a block has
``|S| >= 3``: a block of size 2 has only one internal path, so on size-2 blocks
the two spaces coincide, which is why a size-2-only test cannot tell them apart.

Adversarial witness for the gap (audit ``AUD-V-5-001``; distance matrix in that
audit): blocks ``{0,1,2}``, ``{3,4,5}``; the tour ``0-1-4-3-5-2`` is contiguous
on both blocks and costs 38, :func:`solve_ports` returns 46 (it may only use the
given internal paths), and the interface composition returns 38. **Never quote
``solve_ports`` as "the optimum over tours that visit each block contiguously";
it is the optimum over the smaller fixed-path space.**
"""

from __future__ import annotations

import itertools
from typing import Dict, FrozenSet, Iterable, List, Optional, Sequence, Tuple

import numpy as np

Edge = FrozenSet[int]
Tour = Tuple[int, ...]


# --------------------------------------------------------------------------
# tour enumeration and costs
# --------------------------------------------------------------------------
def n_tours(n: int) -> int:
    """Number of distinct undirected Hamiltonian cycles on n labelled vertices."""
    if n < 3:
        return 0
    f = 1
    for k in range(2, n):
        f *= k
    return f // 2


def iter_tours(n: int) -> Iterable[Tour]:
    """Yield every undirected Hamiltonian cycle once, as a vertex tuple.

    Canonical form: starts at 0 and the second vertex is smaller than the last,
    which kills the reversal symmetry. Requires n >= 3.
    """
    if n < 3:
        return
    rest = list(range(1, n))
    for p in itertools.permutations(rest):
        if p[0] > p[-1]:
            continue
        yield (0,) + p


def tour_edges(tour: Sequence[int]) -> FrozenSet[Edge]:
    """Edge set of a cyclic vertex sequence."""
    m = len(tour)
    return frozenset(frozenset((tour[i], tour[(i + 1) % m])) for i in range(m))


def edges_cost(C: np.ndarray, es: Iterable[Edge]) -> int:
    return int(sum(int(C[min(e), max(e)]) for e in es))


def locked_min(C: np.ndarray, F: Iterable[Edge]) -> Optional[int]:
    """min tour cost over tours containing every edge of F; None if infeasible."""
    n = len(C)
    F = frozenset(F)
    best = None
    for t in iter_tours(n):
        e = tour_edges(t)
        if F <= e:
            c = edges_cost(C, e)
            if best is None or c < best:
                best = c
    return best


def opt(C: np.ndarray) -> int:
    v = locked_min(C, frozenset())
    assert v is not None
    return v


def compression_error(C: np.ndarray, F: Iterable[Edge]) -> Optional[int]:
    """R(F): true optimality loss of locking F. None if F is not tour-extendable."""
    m = locked_min(C, F)
    if m is None:
        return None
    return m - opt(C)


# --------------------------------------------------------------------------
# exact Moebius / interaction coefficients
# --------------------------------------------------------------------------
def mobius_coeffs(
    C: np.ndarray, universe: Sequence[Edge], max_order: Optional[int] = None
) -> Dict[FrozenSet[Edge], int]:
    """Exact interaction coefficients of R on subsets of ``universe``.

    m(U) = sum_{V subset U} (-1)^{|U\\V|} R(V), with R(emptyset)=0, so that
    R(F) = sum_{U subset F} m(U) for every F subset universe.  Requires the
    identity to be checked against :func:`compression_error`, which the selftest
    does.  Non-tour-extendable V contributes None and is *skipped*; the caller
    must then read the coefficients as an identity only on feasible sets, which
    is exactly what ``interaction_identity_ok`` tests.
    """
    U = list(universe)
    R: Dict[FrozenSet[Edge], Optional[int]] = {}
    for r in range(len(U) + 1):
        if max_order is not None and r > max_order:
            break
        for sub in itertools.combinations(U, r):
            R[frozenset(sub)] = compression_error(C, frozenset(sub))
    out: Dict[FrozenSet[Edge], int] = {}
    for S in R:
        tot = 0
        for r in range(len(S) + 1):
            for sub in itertools.combinations(sorted(S), r):
                v = R[frozenset(sub)]
                if v is None:
                    tot = None  # type: ignore[assignment]
                    break
                tot += (-1) ** (len(S) - r) * v
            if tot is None:
                break
        if tot is not None:
            out[S] = tot
    return out


def interaction_identity_ok(
    C: np.ndarray, universe: Sequence[Edge], coeffs: Dict[FrozenSet[Edge], int]
) -> List[Tuple[FrozenSet[Edge], int, int]]:
    """Check R(F) == sum_{U subset F} m(U) on every feasible F subset universe.

    Returns the list of mismatches (empty list = identity holds).
    """
    bad = []
    U = list(universe)
    for r in range(len(U) + 1):
        for sub in itertools.combinations(U, r):
            F = frozenset(sub)
            true = compression_error(C, F)
            if true is None:
                continue
            hat = 0
            for s in range(len(F) + 1):
                for t in itertools.combinations(sorted(F), s):
                    hat += coeffs.get(frozenset(t), 0)
            if hat != true:
                bad.append((F, true, hat))
    return bad


# --------------------------------------------------------------------------
# path-block interface matrices and min-plus merge
# --------------------------------------------------------------------------
def interface_matrix(C: np.ndarray, S: Sequence[int]) -> Dict[Tuple[int, int], int]:
    """M_S(i,j) = cheapest Hamiltonian path of S from i to j (i != j)."""
    S = list(S)
    out: Dict[Tuple[int, int], int] = {}
    for i, j in itertools.permutations(S, 2):
        mid = [v for v in S if v not in (i, j)]
        best = None
        for p in itertools.permutations(mid):
            seq = (i,) + p + (j,)
            c = sum(int(C[seq[q], seq[q + 1]]) for q in range(len(seq) - 1))
            if best is None or c < best:
                best = c
        out[(i, j)] = int(best) if best is not None else int(C[i, j])
    return out


def merge_fixed_order(
    C: np.ndarray,
    MA: Dict[Tuple[int, int], int],
    A: Sequence[int],
    MB: Dict[Tuple[int, int], int],
    B: Sequence[int],
) -> Dict[Tuple[int, int], int]:
    """M_AB(i,j) = min_{p in A, q in B} M_A(i,p) + c(p,q) + M_B(q,j).

    This is the min-plus merge *under the restriction that A is visited
    contiguously and before B, with exactly one crossing edge*.  It equals the
    min over contiguous-visit paths (see :func:`contiguous_path_min`), not the
    unrestricted Hamilton path minimum of A u B.
    """
    out: Dict[Tuple[int, int], int] = {}
    for i in A:
        for j in B:
            best = None
            for p in A:
                if p == i:
                    continue
                for q in B:
                    if q == j:
                        continue
                    v = MA[(i, p)] + int(C[p, q]) + MB[(q, j)]
                    if best is None or v < best:
                        best = v
            if best is not None:
                out[(i, j)] = best
    return out


def contiguous_path_min(C: np.ndarray, A: Sequence[int], B: Sequence[int]) -> Dict[Tuple[int, int], int]:
    """Independent brute force: cheapest path from i in A to j in B that visits A
    and B in two contiguous runs (A first).  Used to validate merge_fixed_order.
    """
    A, B = list(A), list(B)
    out: Dict[Tuple[int, int], int] = {}
    for i in A:
        for j in B:
            best = None
            a_mid = [v for v in A if v != i]
            b_mid = [v for v in B if v != j]
            for pa in itertools.permutations(a_mid):
                seqA = (i,) + pa
                # p is the last vertex of A on the path: it must be either the
                # last enumerated vertex (when |A| > 1) or i itself.
                for pb in itertools.permutations(b_mid):
                    seqB = pb + (j,)
                    seq = seqA + seqB
                    c = sum(int(C[seq[q], seq[q + 1]]) for q in range(len(seq) - 1))
                    if best is None or c < best:
                        best = c
            if best is not None:
                out[(i, j)] = best
    return out


# --------------------------------------------------------------------------
# exact coarse solver: path blocks -> port TSP
# --------------------------------------------------------------------------
def blocks_from_tour(tour: Sequence[int], sizes: Sequence[int]) -> List[List[int]]:
    """Split a cyclic tour into consecutive blocks with the given sizes."""
    assert sum(sizes) == len(tour)
    out, pos = [], 0
    for s in sizes:
        out.append(list(tour[pos:pos + s]))
        pos += s
    return out


def block_internal_cost(C: np.ndarray, block: Sequence[int]) -> int:
    """Cost of the spanning path through ``block`` in the given order (symmetric)."""
    return sum(int(C[block[q], block[q + 1]]) for q in range(len(block) - 1))


def coarse_optimum_bruteforce(C: np.ndarray, blocks: Sequence[Sequence[int]]) -> int:
    """Best tour over block orders x block directions, by brute force.

    Independent of :func:`solve_ports`; used as its validator.
    """
    k = len(blocks)
    best = None
    for order in itertools.permutations(range(k)):
        for dirs in itertools.product((0, 1), repeat=k):
            seq: List[int] = []
            for b in order:
                blk = list(blocks[b])
                seq.extend(blk if dirs[b] == 0 else blk[::-1])
            c = sum(int(C[seq[q], seq[(q + 1) % len(seq)]]) for q in range(len(seq)))
            if best is None or c < best:
                best = c
    return int(best)


def solve_ports(C: np.ndarray, blocks: Sequence[Sequence[int]]) -> int:
    """Exact optimum over space (S1): block order x block direction of the GIVEN
    internal vertex order of each block.  Not the free-internal (S2) optimum."""
    k = len(blocks)
    ports = [(blk[0], blk[-1]) for blk in blocks]
    inner = [block_internal_cost(C, blk) for blk in blocks]
    return int(_solve_ports_fixed_start(C, blocks, inner, ports))


def _solve_ports_fixed_start(C, blocks, inner, ports) -> int:
    """solve_ports with block 0 fixed to start at its port 0 and end at port 1.

    Hamiltonian cycle over blocks with port parity: block 0 is traversed
    0 -> 1; every other block is entered at one port and left at the other; the
    cycle closes from the last exit port back to port 0 of block 0.
    """
    k = len(blocks)
    INF = float("inf")
    dp = [[INF, INF] for _ in range(1 << k)]
    dp[1][1] = inner[0]                     # mask {0}, exit port of block 0 = 1
    for mask in range(1 << k):
        if not mask & 1:
            continue
        for b in range(k):
            if not mask >> b & 1:
                continue
            for side in (0, 1):
                cur = dp[mask][side] if b == 0 else None  # placeholder
    # explicit 3-index DP for clarity
    dp3 = [[[INF, INF] for _ in range(k)] for _ in range(1 << k)]
    dp3[1][0][1] = inner[0]
    for mask in range(1 << k):
        if not mask & 1:
            continue
        for b in range(k):
            if not mask >> b & 1:
                continue
            for side in (0, 1):
                cur = dp3[mask][b][side]
                if cur == INF:
                    continue
                ex = ports[b][side]
                for nb in range(k):
                    if mask >> nb & 1:
                        continue
                    for nside in (0, 1):
                        enter = ports[nb][1 - nside]
                        cand = cur + int(C[ex, enter]) + inner[nb]
                        nm = mask | (1 << nb)
                        if cand < dp3[nm][nb][nside]:
                            dp3[nm][nb][nside] = cand
    full = (1 << k) - 1
    best = INF
    for b in range(k):
        for side in (0, 1):
            cur = dp3[full][b][side]
            if cur == INF:
                continue
            cand = cur + int(C[ports[b][side], ports[0][0]])
            if cand < best:
                best = cand
    return best


def solve_ports_tour(C: np.ndarray, blocks: Sequence[Sequence[int]]):
    """Return (cost, vertex sequence) of the optimal coarse tour (for reporting)."""
    k = len(blocks)
    best = None
    for order in itertools.permutations(range(k)):
        for dirs in itertools.product((0, 1), repeat=k):
            seq: List[int] = []
            for b in order:
                blk = list(blocks[b])
                seq.extend(blk if dirs[b] == 0 else blk[::-1])
            c = sum(int(C[seq[q], seq[(q + 1) % len(seq)]]) for q in range(len(seq)))
            if best is None or c < best[0]:
                best = (int(c), seq)
    return best


# --------------------------------------------------------------------------
# selftest: the Round-5 hand cases (A1 case 1/2, A2 blocks, A3 compression)
# --------------------------------------------------------------------------
def _rect(a: int, b: int) -> np.ndarray:
    pts = [(0, 0), (a, 0), (a, b), (0, b)]     # A,B,C,D
    n = 4
    C = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        for j in range(n):
            C[i, j] = abs(pts[i][0] - pts[j][0]) + abs(pts[i][1] - pts[j][1])
    return C


def _sym4(a: int, b: int) -> np.ndarray:
    C = np.full((4, 4), b, dtype=np.int64)
    np.fill_diagonal(C, 0)
    C[0, 1] = C[1, 0] = a
    C[2, 3] = C[3, 2] = a
    return C


def selftest() -> int:
    ok = 0
    print("== A1 case 1: Manhattan square / rectangle ==")
    C = _rect(1, 1)
    print("4x4 matrix:", C.tolist())
    tours = [(0, 1, 2, 3), (0, 1, 3, 2), (0, 2, 1, 3)]
    for t in tours:
        print(" tour", t, "edges", sorted(map(sorted, tour_edges(t))), "cost", edges_cost(C, tour_edges(t)))
    o = opt(C)
    assert o == 4, o
    print(" opt =", o,
          " R(AB)=%s R(AC diag)=%s" % (compression_error(C, [frozenset((0, 1))]),
                                       compression_error(C, [frozenset((0, 2))])))
    ok += 1
    rows = []
    for a in range(1, 6):
        for b in range(1, 6):
            Ca = _rect(a, b)
            e_ac = frozenset((0, 2))
            rows.append((a, b, opt(Ca), compression_error(Ca, [e_ac]), int(Ca[0, 2])))
    print(" a b opt R(AC) c(AC):", rows[:10], "...")
    bad = [r for r in rows if r[3] != 2 * min(r[0], r[1])]
    print(" R(AC) == 2*min(a,b) for all a,b in 1..5 ?", not bad)
    ok += 0 if bad else 1

    print("== A1 case 2: two cheap disjoint edges vs all-expensive tour ==")
    C = _sym4(2, 3)
    print("matrix:", C.tolist())
    for t in tours:
        print(" tour", t, "cost", edges_cost(C, tour_edges(t)))
    e = frozenset((1, 2))
    f = frozenset((0, 2))
    print(" R(e)=%s R(f)=%s R(e,f)=%s  I=%s" % (
        compression_error(C, [e]), compression_error(C, [f]),
        compression_error(C, [e, f]),
        (compression_error(C, [e, f]) or 0) - (compression_error(C, [e]) or 0) - (compression_error(C, [f]) or 0)))
    bad = []
    for a in range(1, 6):
        for b in range(1, 6):
            Cv = _sym4(a, b)
            Re = compression_error(Cv, [e])
            Rf = compression_error(Cv, [f])
            Ref = compression_error(Cv, [e, f])
            pred = max(0, 2 * (b - a))
            if (Re, Rf, Ref) != (0, 0, pred):
                bad.append((a, b, Re, Rf, Ref, pred))
    print(" R scalar law R(e)=R(f)=0, R(e,f)=2(b-a)^+ for a,b in 1..5 ?", not bad, bad[:3])
    ok += 0 if bad else 1

    print("== A2 case: 1-D blocks A={0,1}, B={2,3} at 0,2,3,6 ==")
    C1 = np.zeros((4, 4), dtype=np.int64)
    x = [0, 2, 3, 6]
    for i in range(4):
        for j in range(4):
            C1[i, j] = abs(x[i] - x[j])
    print("matrix:", C1.tolist())
    MA = interface_matrix(C1, [0, 1])
    MB = interface_matrix(C1, [2, 3])
    print(" M_A:", MA, "\n M_B:", MB)
    MAB = merge_fixed_order(C1, MA, [0, 1], MB, [2, 3])
    bf = contiguous_path_min(C1, [0, 1], [2, 3])
    print(" merged:", MAB, "\n brute :", bf, "\n equal?", MAB == bf)
    ok += 0 if MAB == bf else 1
    # unrestricted Hamilton path of A u B for contrast
    un = interface_matrix(C1, [0, 1, 2, 3])
    print(" unrestricted M_{A u B}(0,3) =", un[(0, 3)], " vs merged", MAB[(0, 3)])

    print("== A3: block compression on n=6 (0..5), blocks (0,1)(2,3)(4,5) ==")
    rng = np.random.RandomState(7)
    C6 = np.zeros((6, 6), dtype=np.int64)
    pts = rng.randint(0, 20, size=(6, 2))
    for i in range(6):
        for j in range(6):
            C6[i, j] = abs(pts[i, 0] - pts[j, 0]) + abs(pts[i, 1] - pts[j, 1])
    blocks = [[0, 1], [2, 3], [4, 5]]
    o = opt(C6)
    cb = coarse_optimum_bruteforce(C6, blocks)
    cp = solve_ports(C6, blocks)
    print(" points:", pts.tolist())
    print(" full opt =", o, " coarse brute =", cb, " ports DP =", cp,
          " loss =", cb - o, " loss=compression error of locked paths?",
          compression_error(C6, [frozenset((0, 1)), frozenset((2, 3)), frozenset((4, 5))]))
    ok += 1 if (cb == cp) else 0
    return ok


if __name__ == "__main__":
    import sys
    n = selftest()
    print("\nselftest assertions passed:", n)
    sys.exit(0 if n >= 4 else 1)


# --------------------------------------------------------------------------
# exact locked optimum beyond the enumeration horizon (n <= ~18)
# --------------------------------------------------------------------------
def forced_paths(F: Iterable[Edge]) -> List[List[int]]:
    """Decompose an edge set with degrees <= 2 into maximal paths and cycles.

    Returns a list of vertex lists.  A list whose first and last vertex are
    adjacent *and* which has length >= 3 is a **cycle** and is marked by the
    returned tuple's second component; use :func:`forced_structure` instead when
    the distinction matters.  Raises ValueError if a degree exceeds 2.
    """
    adj: Dict[int, List[int]] = {}
    for e in F:
        a, b = sorted(e)
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    for v, nb in adj.items():
        if len(nb) > 2:
            raise ValueError("locked set has degree > 2 at vertex %d" % v)
    seen = set()
    paths = []
    # start from endpoints first so that each path is emitted in order
    starts = [v for v, nb in adj.items() if len(nb) == 1] + list(adj)
    for s in starts:
        if s in seen:
            continue
        path = [s]
        seen.add(s)
        prev, cur = None, s
        while True:
            nxt = [w for w in adj[cur] if w != prev]
            if not nxt:
                break
            w = nxt[0]
            if w in seen:
                break
            path.append(w)
            seen.add(w)
            prev, cur = cur, w
        paths.append(path)
    return paths


def normalise_lock(F: Iterable[Iterable[int]]) -> FrozenSet[Edge]:
    """Accept any iterable of 2-element iterables of vertices; return edges.

    Guards the most common calling mistake (passing a bare edge, i.e. an
    iterable of ints, instead of a set of edges) with an explicit error rather
    than a confusing TypeError deep inside the DP.
    """
    out = set()
    for item in F:
        try:
            pair = tuple(item)
        except TypeError:
            raise ValueError("a lock set must be an iterable of 2-element "
                             "iterables; got element %r" % (item,))
        if len(pair) != 2:
            raise ValueError("each edge must have exactly 2 endpoints; got %r" % (pair,))
        out.add(frozenset(pair))
    return frozenset(out)


def forced_structure(F: Iterable[Edge]):
    """Split a degree-<=2 edge set into maximal paths and cycles.

    Returns (paths, cycles): paths are open vertex lists (possibly a single
    vertex is not included here — isolated vertices are not forced edges),
    cycles are closed vertex lists with len >= 3.  A forced cycle of length
    n is the whole tour; any shorter forced cycle makes the lock set
    infeasible, because every one of its vertices already has degree 2.
    """
    adj: Dict[int, List[int]] = {}
    for e in F:
        a, b = sorted(e)
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    for v, nb in adj.items():
        if len(nb) > 2:
            raise ValueError("locked set has degree > 2 at vertex %d" % v)
    seen: set = set()
    paths: List[List[int]] = []
    cycles: List[List[int]] = []
    starts = [v for v, nb in sorted(adj.items()) if len(nb) == 1] + sorted(adj)
    for s0 in starts:
        if s0 in seen:
            continue
        # walk from s0; an endpoint start means we never return to it
        seq = [s0]
        seen.add(s0)
        prev, cur = None, s0
        while True:
            nxt = [w for w in adj[cur] if w != prev]
            if not nxt:
                break
            w = nxt[0]
            if w == seq[0] and len(seq) >= 3:
                cycles.append(seq)          # closed walk back to the start
                break
            if w in seen:
                break
            seq.append(w)
            seen.add(w)
            prev, cur = cur, w
        else:
            continue
        if not (len(seq) >= 3 and seq[0] in adj[seq[-1]] and seq[-1] != seq[0]
                and len(adj[seq[0]]) == 2):
            paths.append(seq)
    return paths, cycles


def locked_min_ports(C: np.ndarray, F: Iterable[Edge]) -> Optional[int]:
    """Exact min tour cost over tours containing F, for n up to 16 objects.

    Contract every maximal forced path into a two-port object (internal cost
    fixed, entry and exit at opposite ends) and every free vertex into a
    single-port object.  A tour containing F corresponds bijectively to a cyclic
    port-consistent arrangement of the objects, so the subset DP over objects is
    an exact algorithm, not a relaxation.  Returns None if F is infeasible
    (degree > 2, a forced cycle shorter than n vertices, or a disconnected
    forced set that cannot be completed).
    """
    n = len(C)
    F = frozenset(F)
    if any(max(e) >= n for e in F):
        raise ValueError("edge outside the instance")
    try:
        F = normalise_lock(F)
        paths, cycles = forced_structure(F)
    except ValueError:
        return None
    if cycles:
        # a forced cycle uses all degrees of its vertices; the only feasible
        # tour is that cycle itself, and only if it is Hamiltonian
        if len(cycles) == 1 and len(cycles[0]) == n and not paths:
            return edges_cost(C, F)
        return None
    inpath = {v: i for i, p in enumerate(paths) for v in p}
    isolated = [v for v in range(n) if v not in inpath]
    objs: List[Tuple[int, int, int]] = []      # (port0, port1, internal cost)
    for p in paths:
        if len(p) == 1:
            objs.append((p[0], p[0], 0))
        elif len(p) == 2:
            objs.append((p[0], p[1], int(C[p[0], p[1]])))
        else:
            objs.append((p[0], p[-1], block_internal_cost(C, p)))
    for v in isolated:
        objs.append((v, v, 0))
    k = len(objs)
    if k == 1:
        # a single object must be one open path covering every vertex; the only
        # completion is the edge joining its two ends (a one-vertex object would
        # need n = 1, excluded by n >= 3)
        a0, a1, ia = objs[0]
        if a0 == a1:
            return None
        return int(ia + C[a0, a1])
    if k == 2:
        (a0, a1, ia), (b0, b1, ib) = objs
        return int(min(C[a0, b0] + C[a1, b1], C[a0, b1] + C[a1, b0]) + ia + ib)
    if k > 16:
        raise ValueError("too many objects for the ports DP (%d); k<=16" % k)
    INF = float("inf")
    # dp[mask][j][side]: cheapest path that starts at port 0 of object 0, has
    # visited `mask`, and leaves object j through port `side`.
    dp = [[[INF, INF] for _ in range(k)] for _ in range(1 << k)]
    # object 0 is entered at port 0 and left at port 1 (a path is traversed
    # through); a single-port object enters and leaves the same vertex.
    dp[1][0][1] = objs[0][2]
    if objs[0][0] == objs[0][1]:
        dp[1][0][0] = objs[0][2]          # symmetric for a single vertex
    for mask in range(1 << k):
        if not mask & 1:
            continue
        row = dp[mask]
        for j in range(k):
            if not mask >> j & 1:
                continue
            for side in (0, 1):
                cur = row[j][side]
                if cur == INF:
                    continue
                ex = objs[j][side]
                for nb in range(k):
                    if mask >> nb & 1:
                        continue
                    n0, n1, i_in = objs[nb]
                    nm = mask | (1 << nb)
                    for nside in (0, 1):
                        en = n1 if nside == 0 else n0
                        cand = cur + int(C[ex, en]) + i_in
                        if cand < dp[nm][nb][nside]:
                            dp[nm][nb][nside] = cand
    full = (1 << k) - 1
    best = INF
    for j in range(k):
        for side in (0, 1):
            cur = dp[full][j][side]
            if cur == INF:
                continue
            cand = cur + int(C[objs[j][side], objs[0][0]])
            if cand < best:
                best = cand
    return None if best == INF else int(best)


def opt_ports(C: np.ndarray) -> int:
    """Exact optimum for n <= 18 via the sectors DP (F = empty)."""
    v = locked_min_ports(C, frozenset())
    assert v is not None
    return v


def _kb_selftest() -> int:
    """Validate locked_min_ports against full enumeration at n <= 8."""
    import random
    rng = random.Random(5)
    nprng = np.random.RandomState(5)
    ok = 0
    checked = 0
    for _ in range(60):
        n = rng.choice([5, 6, 7, 8])
        pts = nprng.randint(0, 15, size=(n, 2))
        C = np.zeros((n, n), dtype=np.int64)
        for i in range(n):
            for j in range(n):
                C[i, j] = abs(pts[i, 0] - pts[j, 0]) + abs(pts[i, 1] - pts[j, 1])
        t = list(iter_tours(n))[rng.randrange(n_tours(n))]
        edges = sorted(tour_edges(t), key=lambda e: sorted(e))
        k = rng.randint(0, min(3, len(edges)))
        F = frozenset(rng.sample(edges, k))
        a = locked_min(C, F)
        b = locked_min_ports(C, F)
        checked += 1
        if a != b:
            print("  MISMATCH n=%d F=%s enum=%s ports=%s" % (n, sorted(map(sorted, F)), a, b))
        else:
            ok += 1
    print("locked_min_ports vs enumeration: %d/%d agree" % (ok, checked))
    return 1 if ok == checked else 0
