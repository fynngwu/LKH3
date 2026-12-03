"""core — path-block interface mathematics, min-plus merge algebra and multi-port
boundary states (Round 5, route A2).

Conventions (shared with ``tsp/mathtools/coarsen.py``)
-----------------------------------------------------
* vertices 0-based; ``C`` is a symmetric integer matrix, zero diagonal,
  non-negative, distances used exactly as given.
* ``M_S(i,j)`` = cheapest Hamiltonian path of the vertex set ``S`` from ``i`` to
  ``j`` (both in ``S``, ``i != j``).
* ``Multiport_S(ports, T, pairing)`` = port-homogeneous multi-port state:
  ``T`` is the set of ports that must be **interior** of a path, the remaining
  ports are paired up by ``pairing`` (each is an endpoint of a path).  This
  closes the state under merge (lemma L5-A2-004).

Everything is exact integer arithmetic; no randomness, no rounding.  All
brute-force enumerations are over permutations/partitions, so the code is only
run for ``n <= 9``; the polynomial algorithms are validated against them.
"""

from __future__ import annotations

import itertools
import math
from typing import Dict, FrozenSet, List, Optional, Sequence, Tuple

import numpy as np

INF = math.inf

Pairing = FrozenSet[FrozenSet[int]]
PortState = Tuple[FrozenSet[int], Pairing]


# --------------------------------------------------------------------------
# generic instance helpers
# --------------------------------------------------------------------------
def dist_matrix(pts: Sequence[Sequence[float]], kind: str = "l1") -> np.ndarray:
    n = len(pts)
    C = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        for j in range(n):
            dx = abs(pts[i][0] - pts[j][0])
            dy = abs(pts[i][1] - pts[j][1])
            if kind == "l1":
                v = dx + dy
            elif kind == "linf":
                v = max(dx, dy)
            elif kind == "l2-exact":
                v = math.isqrt(int(dx * dx + dy * dy))
                if v * v != int(dx * dx + dy * dy):
                    raise ValueError("l2-exact needs Pythagorean points")
            else:
                raise ValueError(kind)
            C[i, j] = int(v)
    return C


def check_metric(C: np.ndarray) -> bool:
    n = len(C)
    for i in range(n):
        if C[i, i] != 0:
            return False
        for j in range(n):
            for k in range(n):
                if C[i, j] > C[i, k] + C[k, j]:
                    return False
    return True


def symmetric(C) -> bool:
    C = np.asarray(C)
    return bool((C == C.T).all())


# --------------------------------------------------------------------------
# tours
# --------------------------------------------------------------------------
def iter_tours(n: int):
    """Every undirected Hamiltonian cycle once: starts at 0, second < last."""
    if n < 3:
        return
    for p in itertools.permutations(range(1, n)):
        if p[0] > p[-1]:
            continue
        yield (0,) + p


def tour_cost(C: np.ndarray, t: Sequence[int]) -> int:
    m = len(t)
    return int(sum(int(C[t[i], t[(i + 1) % m]]) for i in range(m)))


def tour_edges(t: Sequence[int]) -> FrozenSet[FrozenSet[int]]:
    m = len(t)
    return frozenset(frozenset((t[i], t[(i + 1) % m])) for i in range(m))


def opt_tour(C: np.ndarray) -> Tuple[int, Tuple[int, ...]]:
    best = None
    for t in iter_tours(len(C)):
        c = tour_cost(C, t)
        if best is None or c < best[0]:
            best = (c, t)
    assert best is not None
    return best


# --------------------------------------------------------------------------
# 1. interface matrices (two independent implementations)
# --------------------------------------------------------------------------
def interface_matrix(C: np.ndarray, S: Sequence[int]) -> Dict[Tuple[int, int], int]:
    """M_S(i,j): cheapest Hamiltonian path of S from i to j (Held-Karp DP)."""
    S = list(S)
    if len(S) == 1:
        return {(S[0], S[0]): 0}
    out: Dict[Tuple[int, int], int] = {}
    for i in S:
        rest = [v for v in S if v != i]
        m = len(rest)
        dp = [[INF] * m for _ in range(1 << m)]
        for t, v in enumerate(rest):
            dp[1 << t][t] = int(C[i, v])
        for mask in range(1, 1 << m):
            row = dp[mask]
            for last in range(m):
                cur = row[last]
                if cur == INF:
                    continue
                vl = rest[last]
                for nxt in range(m):
                    if mask >> nxt & 1:
                        continue
                    cand = cur + int(C[vl, rest[nxt]])
                    nm = mask | (1 << nxt)
                    if cand < dp[nm][nxt]:
                        dp[nm][nxt] = cand
        full = (1 << m) - 1
        for t, j in enumerate(rest):
            out[(i, j)] = dp[full][t]
    return out


def interface_matrix_perm(C: np.ndarray, S: Sequence[int]) -> Dict[Tuple[int, int], int]:
    """M_S(i,j) by raw permutation enumeration — naive, stateless, independent."""
    S = list(S)
    if len(S) == 1:
        return {(S[0], S[0]): 0}
    out: Dict[Tuple[int, int], int] = {}
    for i, j in itertools.permutations(S, 2):
        best = INF
        for p in itertools.permutations([v for v in S if v not in (i, j)]):
            seq = (i,) + p + (j,)
            best = min(best, sum(int(C[seq[q], seq[q + 1]]) for q in range(len(seq) - 1)))
        out[(i, j)] = best
    return out


def mac_matrix(C: np.ndarray, S: Sequence[int]) -> Dict[FrozenSet[int], int]:
    """Mac_S({i,j}) = cheapest undirected spanning path of S with endpoints i,j."""
    M = interface_matrix(C, S)
    return {frozenset((i, j)): v for (i, j), v in M.items()}


# --------------------------------------------------------------------------
# 2. matching enumeration helpers
# --------------------------------------------------------------------------
def perfect_matchings(items: Sequence[int]) -> List[Pairing]:
    """All perfect matchings of ``items`` (even length), as frozensets of pairs."""
    items = list(items)
    if not items:
        return [frozenset()]
    a = items[0]
    out: List[Pairing] = []
    for idx in range(1, len(items)):
        b = items[idx]
        rest = [items[t] for t in range(1, len(items)) if t != idx]
        for r in perfect_matchings(rest):
            out.append(frozenset([frozenset((a, b))] + list(r)))
    return out


def path_cover_states(
    C: np.ndarray, S: Sequence[int], ports: Sequence[int]
) -> Dict[PortState, int]:
    """Exact port-homogeneous multi-port state by brute force over path covers.

    A *path cover* of ``S`` is an unordered set of vertex-disjoint simple paths
    covering every vertex once.  A port may occur only as an **endpoint** of its
    piece (degree 1); a port that forms a one-vertex piece is *degenerate*.  So

        PortState = (T, pairing),   T = ports that are degenerate,
                                    pairing = perfect matching of ports \\ T
                                              given by the non-degenerate pieces.

    Returns ``dict[PortState] -> cost`` (int).  Enumeration is
    (permutation, cut set), so each cover is seen several times; the minimum over
    all is exact.  Valid for |S| <= 9 in practice.
    """
    S = list(S)
    ports = list(ports)
    pset = set(ports)
    if len(S) < 2:
        raise ValueError("need |S| >= 2")
    best: Dict[PortState, int] = {}
    for perm in itertools.permutations(S):
        k = len(perm)
        for mask in range(1 << max(0, k - 1)):
            pieces = []
            start = 0
            for q in range(k - 1):
                if mask >> q & 1:
                    pieces.append(perm[start:q + 1])
                    start = q + 1
            pieces.append(perm[start:])
            cost = 0
            ok = True
            pairing_edges: List[FrozenSet[int]] = []
            degenerate: List[int] = []
            for pc in pieces:
                a, b = pc[0], pc[-1]
                if a == b:
                    if a in pset:
                        degenerate.append(a)
                    continue
                interior = pc[1:-1]
                if any(v in pset for v in interior):
                    ok = False
                    break
                cost += sum(int(C[pc[q], pc[q + 1]]) for q in range(len(pc) - 1))
                pends = [v for v in (a, b) if v in pset]
                if len(pends) == 2:
                    pairing_edges.append(frozenset(pends))
                elif len(pends) == 1:
                    ok = False    # port joined to a free non-port end: not a pairing
                    break
            if not ok:
                continue
            pairing = frozenset(pairing_edges)
            covered = set(degenerate)
            for e in pairing:
                covered |= e
            if covered != pset:
                continue
            key: PortState = (frozenset(degenerate), pairing)
            prev = best.get(key)
            if prev is None or cost < prev:
                best[key] = cost
    return best


def multiport_simple_closed(
    C: np.ndarray, S: Sequence[int], T: Sequence[int]
) -> Dict[FrozenSet[int], int]:
    """Cheapest partition of ``S`` into simple closed paths (each of length >= 3)
    whose vertex set is ``T u {e}`` for ``e`` a single non-port, one per port
    ``x`` of ``T``; returns ``{frozenset({x}): cost}``... no: see notes.

    Precisely: for a port ``x`` in ``T`` we need a simple **closed** walk
    (cycle) in ``S`` containing ``x`` as a distinguished vertex (degree 2 there)
    and otherwise using only non-ports, at least 3 vertices in total.  This is
    the structure lemma L5-A2-004 (case II): when the port must be interior, its
    two path neighbours must be non-ports unless a later merge makes an
    endpoint.  Returns ``dict[frozenset({x})] = cheapest such cycle cost`` for
    every ``x`` in ``T`` (cycles may share nothing? they are independent).
    """
    ports = list(T)
    non = [v for v in S if v not in set(ports)]
    out: Dict[FrozenSet[int], int] = {}
    for x in ports:
        best = INF
        for p in itertools.permutations(non):
            seq = (x,) + p + (x,)
            best = min(best, sum(int(C[seq[q], seq[q + 1]]) for q in range(len(seq) - 1)))
        out[frozenset({x})] = int(best)
    return out


def multiport_ports_only(
    C: np.ndarray, S: Sequence[int], ports: Sequence[int]
) -> Dict[int, int]:
    """Floor map ``|ports \\ T| -> cheapest state value`` over the exact states.

    Used for the "carry only the port count" experiment (X5-A2-004): the value
    is the minimum over all ``(T, pairing)`` states of ``multiport_brute`` with
    the given number of *paired* ports.
    """
    st = multiport_brute(C, S, ports)
    out: Dict[int, int] = {}
    for (T, pairing), v in st.items():
        k = 2 * len(pairing)
        if k not in out or v < out[k]:
            out[k] = v
    return out


# --------------------------------------------------------------------------
# 5. the merge
# --------------------------------------------------------------------------
def path_cost(C: np.ndarray, seq: Sequence[int]) -> int:
    return int(sum(int(C[seq[q], seq[q + 1]]) for q in range(len(seq) - 1)))


def terminal_merge_brute(
    C: np.ndarray, A: Sequence[int], B: Sequence[int]
) -> Dict[Tuple[int, int, int, int], int]:
    """Two-block merge of terminal states, brute force.

    Block ``A`` has terminals ``(a1, a2)``, block ``B`` terminals ``(b1, b2)``.
    For each choice of which A-terminal is the *entrance* (left external) and
    which is the *exit* (right external), the intra-block path is the spanning
    path of the block between its two terminals, and the merge is

        A-entrance ... A-exit --c(e)--> B-entrance ... B-exit

    Costs are added for the whole concatenated path, so all four merged values
    are returned keyed by ``(a_in, a_out, b_in, b_out)``.
    """
    a1, a2 = A
    b1, b2 = B
    MA = interface_matrix(C, list(A))
    MB = interface_matrix(C, list(B))
    out: Dict[Tuple[int, int, int, int], int] = {}
    for ai, ao in ((a1, a2), (a2, a1)):
        for bi, bo in ((b1, b2), (b2, b1)):
            out[(ai, ao, bi, bo)] = MA[(ai, ao)] + int(C[ao, bi]) + MB[(bi, bo)]
    return out


def terminal_merge_union(
    C: np.ndarray, A: Sequence[int], B: Sequence[int]
) -> Dict[Tuple[int, int, int, int], int]:
    """Same quantities as :func:`terminal_merge_brute`, computed by enumerating the
    merged vertex sequences directly (independent check)."""
    a1, a2 = A
    b1, b2 = B
    out: Dict[Tuple[int, int, int, int], int] = {}
    for ai, ao in ((a1, a2), (a2, a1)):
        for bi, bo in ((b1, b2), (b2, b1)):
            best = INF
            for pa in itertools.permutations([v for v in A if v not in (ai, ao)]):
                for pb in itertools.permutations([v for v in B if v not in (bi, bo)]):
                    seq = (ai,) + pa + (ao,) + (bi,) + pb + (bo,)
                    best = min(best, path_cost(C, seq))
            out[(ai, ao, bi, bo)] = best
    return out


def mac_merge_fixed(
    C: np.ndarray,
    MacA: Dict[FrozenSet[int], int],
    A: Sequence[int],
    MacB: Dict[FrozenSet[int], int],
    B: Sequence[int],
) -> Dict[FrozenSet[int], int]:
    """Homogeneous merge of interface matrices under the fixed order (A then B):

        (MacA (*)_c MacB)({x,y}) = min_{p in A, q in B} MacA({x,p}) + c(p,q) + MacB({q,y})

    for external endpoints ``x in A`` and ``y in B``.  Vertex-disjointness is
    automatic at this arity (the only shared vertex is used by ``p`` in A and by
    ``q`` in B, and ``p != q`` because the blocks are disjoint).
    """
    out: Dict[FrozenSet[int], int] = {}
    for x in A:
        for y in B:
            best = INF
            for p in A:
                if p == x:
                    continue
                for q in B:
                    if q == y:
                        continue
                    cand = MacA[frozenset((x, p))] + int(C[p, q]) + MacB[frozenset((q, y))]
                    best = min(best, cand)
            out[frozenset((x, y))] = best
    return out


def mac_interface(C: np.ndarray, S: Sequence[int]) -> Dict[FrozenSet[int], int]:
    return mac_matrix(C, S)


def merge_fixed_order(
    C: np.ndarray,
    MA: Dict[Tuple[int, int], int],
    A: Sequence[int],
    MB: Dict[Tuple[int, int], int],
    B: Sequence[int],
) -> Dict[Tuple[int, int], int]:
    """Oriented interface merge, ``M_AB(i,j) = min_{p in A, q in B} M_A(i,p) + c(p,q) + M_B(q,j)``.

    Keys are ``(i, j)`` with ``i in A``, ``j in B``; each value is a *directed*
    quantity only in the sense that the left external port is in ``A``.
    """
    out: Dict[Tuple[int, int], int] = {}
    for i in A:
        for j in B:
            best = INF
            for p in A:
                if p == i:
                    continue
                for q in B:
                    if q == j:
                        continue
                    best = min(best, MA[(i, p)] + int(C[p, q]) + MB[(q, j)])
            out[(i, j)] = best
    return out


def solve_ports_brute(C: np.ndarray, blocks: Sequence[Sequence[int]]) -> int:
    """Best tour over block orders x block directions (all tours visiting each
    block contiguously).  Independent of any DP."""
    k = len(blocks)
    best = INF
    for order in itertools.permutations(range(k)):
        for dirs in itertools.product((0, 1), repeat=k):
            seq = []
            for b in order:
                blk = list(blocks[b])
                seq.extend(blk if dirs[b] == 0 else blk[::-1])
            best = min(best, tour_cost(C, seq))
    return int(best)


def solve_ports_dp(C: np.ndarray, blocks: Sequence[Sequence[int]]) -> int:
    """Exact coarse optimum over contiguous-block tours, ``O(2^k k^2)`` DP.

    ``blocks`` must list the vertices of each block in the order they appear in
    the coarse tour (the internal order is fixed by the block's own optimum
    path; a block of size >= 3 has 2 admissible internal orders per port pair —
    here the caller supplies the block's *optimal* internal orders).

    State: (mask, b, side) = the block last visited and which of its two ports
    (``blocks[b][0]`` / ``blocks[b][-1]``) is the exit.  Block 0's entrance is
    fixed to its port 0 to kill rotation, so every closed block tour is
    enumerated exactly once up to direction.
    """
    k = len(blocks)
    inner = [sum(int(C[blk[q], blk[q + 1]]) for q in range(len(blk) - 1)) for blk in blocks]
    port0 = [blk[0] for blk in blocks]
    port1 = [blk[-1] for blk in blocks]
    dp = [[[INF, INF] for _ in range(k)] for _ in range(1 << k)]
    dp[1][0][1] = inner[0]
    for mask in range(1 << k):
        if not mask & 1:
            continue
        for b in range(k):
            if not mask >> b & 1:
                continue
            for side in (0, 1):
                cur = dp[mask][b][side]
                if cur == INF:
                    continue
                ex = port0[b] if side == 0 else port1[b]
                for nb in range(k):
                    if mask >> nb & 1:
                        continue
                    for nside in (0, 1):
                        ent = port1[nb] if nside == 0 else port0[nb]
                        cand = cur + int(C[ex, ent]) + inner[nb]
                        nm = mask | (1 << nb)
                        if cand < dp[nm][nb][nside]:
                            dp[nm][nb][nside] = cand
    full = (1 << k) - 1
    best = INF
    for b in range(k):
        for side in (0, 1):
            cur = dp[full][b][side]
            if cur == INF:
                continue
            ex = port0[b] if side == 0 else port1[b]
            best = min(best, cur + int(C[ex, port0[0]]))
    return int(best)


def naive_walk_product(
    C: np.ndarray,
    MA: Dict[Tuple[int, int], int],
    A: Sequence[int],
    MB: Dict[Tuple[int, int], int],
    B: Sequence[int],
) -> Dict[Tuple[int, int], int]:
    """The BRIEF's literal formula ``min_{p in A, q in B} M_A(i,p) + c(p,q) + M_B(q,j)``
    **as written**, i.e. with ``p = i`` and ``q = j`` allowed.

    With ``p = i`` the term is ``c(i,q) + M_B(q,j)`` (no A-path at all) and with
    ``q = j`` it is ``M_A(i,p) + c(p,j)``: the result is a *walk* that re-uses the
    ports ``i`` and ``j`` and is therefore a lower bound of the interface value,
    not equal to it (S1 of ``compute`` shows strict inequality).
    """
    out: Dict[Tuple[int, int], int] = {}
    for i in A:
        for j in B:
            best = INF
            for p in A:
                for q in B:
                    va = 0 if p == i else MA[(i, p)]
                    vb = 0 if q == j else MB[(q, j)]
                    best = min(best, va + int(C[p, q]) + vb)
            out[(i, j)] = best
    return out
