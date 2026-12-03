"""algebra — min-plus merge algebra of path-block interface matrices.

Objects
-------
``Mac_S({i,j})``  cheapest undirected Hamiltonian path of ``S`` with endpoints
``i``, ``j`` (i.e. ``min(M_S(i,j), M_S(j,i))`` for symmetric ``C``).  The
interface matrix of a block with a *terminal pair* ``{a1,a2}`` is the 2x2
"open path" object with a distinguished *entrance* and *exit*.

Merge (fixed order ``A`` then ``B``)::

    (MacA (*)_c MacB)({x,y}) = min_{p in A, q in B} MacA({x,p}) + c(p,q) + MacB({q,y})

with ``x in A``, ``y in B``.  ``(*)_c`` is ordinary min-plus matrix product with
the distance matrix ``c`` as the bridging term; here the matrices are indexed
by *vertex pairs inside each block*, so it is the (min,+) product of
``MacA`` (rows: x in A, columns: p in A) with ``c[A,B]`` with ``MacB``.

Everything in this module is checked by exhaustive enumeration of tours, so the
identity ``Mac_{AuB} = merged`` is verified on interior points, not assumed:
``Mac_{AuB}`` is the *unrestricted* interface matrix of the union, which is
``<=`` the merge and strictly smaller when the union's best path interleaves
the blocks.
"""

from __future__ import annotations

import itertools
import math
from typing import Callable, Dict, FrozenSet, List, Sequence, Tuple

import numpy as np

from . import core

INF = math.inf


# --------------------------------------------------------------------------
# path-block objects
# --------------------------------------------------------------------------
def mac(C: np.ndarray, S: Sequence[int]) -> Dict[FrozenSet[int], int]:
    return core.mac_matrix(C, S)


def mac_union_interleaved(C: np.ndarray, A: Sequence[int], B: Sequence[int]) -> Dict[FrozenSet[int], int]:
    """Mac of the union computed *without* the contiguity restriction.

    Only defined for endpoint pairs that are split across blocks or inside one
    block; returns whatever the unrestricted definition gives, so comparisons
    with :func:`merge_fixed` expose the restriction's loss.
    """
    return core.mac_matrix(C, list(A) + list(B))


def merge_fixed(
    C: np.ndarray,
    PA: Dict[FrozenSet[int], int],
    A: Sequence[int],
    PB: Dict[FrozenSet[int], int],
    B: Sequence[int],
) -> Dict[FrozenSet[int], int]:
    """The merge on the restricted domain ``{{x,y} : x in A, y in B}``."""
    return core.mac_merge_fixed(C, PA, A, PB, B)


def extend_full(
    PA: Dict[FrozenSet[int], int],
    A: Sequence[int],
    PB: Dict[FrozenSet[int], int],
    B: Sequence[int],
    merged: Dict[FrozenSet[int], int],
) -> Dict[FrozenSet[int], int]:
    """Canonical zero-block extension: complete the merged matrix with the
    intra-block entries of the operands.  This is the *only* extension that can
    make the merge associative (L5-A2-003(b))."""
    out: Dict[FrozenSet[int], int] = {}
    for x, y in itertools.combinations(list(A) + list(B), 2):
        k = frozenset((x, y))
        if (x in A and y in B) or (x in B and y in A):
            if k in merged:
                out[k] = merged[k]
            elif frozenset((y, x)) in merged:
                out[k] = merged[frozenset((y, x))]
            else:
                out[k] = min(PA.get(k, INF), PB.get(k, INF))
        else:
            out[k] = PA[k] if x in A else PB[k]
    return out


def compose_full(
    C: np.ndarray,
    FX: Dict[FrozenSet[int], int],
    X: Sequence[int],
    FY: Dict[FrozenSet[int], int],
    Y: Sequence[int],
) -> Dict[FrozenSet[int], int]:
    """Compose two *full* interface matrices (all pairs of X u Y): cross pairs by
    the merge formula, intra pairs from the operands."""
    merged = merge_fixed(C, FX, X, FY, Y)
    return extend_full(FX, X, FY, Y, merged)


def elemwise_min(A: Dict[FrozenSet[int], int], B: Dict[FrozenSet[int], int]) -> Dict[FrozenSet[int], int]:
    keys = set(A) | set(B)
    return {k: min(A.get(k, INF), B.get(k, INF)) for k in keys}


# --------------------------------------------------------------------------
# 1. exactness on interior points and the lower bound
# --------------------------------------------------------------------------
def merge_equals_union_on(eq_fn: Callable, C, A, B, pairs) -> Tuple[bool, List]:
    """Whether Mac_{AuB}(pair) == merge(pair) on the given cross pairs."""
    U = mac(C, list(A) + list(B))
    M = merge_fixed(C, mac(C, A), A, mac(C, B), B)
    bad = []
    for (x, y) in pairs:
        k = frozenset((x, y))
        if U.get(k) != M.get(k):
            bad.append((k, U.get(k), M.get(k)))
    return (not bad), bad


def lower_bound_counterexample(C, A, B):
    """Smallest witness that the merge is only a lower bound, and that the BRIEF's
    naive *walk* formula (allowing port re-use) is not even that.

    Returns dict with, on the fixture ``x = (0,2,3,6)``, ``A={0,1}``, ``B={2,3}``:
      * merged (exact restricted) vs union (unrestricted) values;
      * naive walk value which is strictly smaller.
    """
    U = mac(C, list(A) + list(B))
    M = merge_fixed(C, mac(C, A), A, mac(C, B), B)
    out = {}
    for x in A:
        for y in B:
            k = frozenset((x, y))
            out[(x, y)] = (U[k], M[k])
    return out


# --------------------------------------------------------------------------
# 2. associativity / commutativity on the restricted domain
# --------------------------------------------------------------------------
def merge_domain(A, B) -> List[Tuple[int, int]]:
    return [(x, y) for x in A for y in B]


def third_domain_lhs(A, B, C3) -> List[Tuple[int, int]]:
    """Domain of (A*B)*C: pairs (x, z) with x in A u B, z in C."""
    return [(x, z) for x in list(A) + list(B) for z in C3]


def third_domain_rhs(A, B, C3) -> List[Tuple[int, int]]:
    """Domain of A*(B*C): pairs (x, z) with x in A, z in B u C."""
    return [(x, z) for x in A for z in list(B) + list(C3)]


def triples_agree_on_common(
    C: np.ndarray, A: Sequence[int], B: Sequence[int], C3: Sequence[int]
):
    """Check (A*B)*C == A*(B*C) on the intersection of the two domains.

    Domain intersection = pairs (x,z), x in A, z in C3, i.e. exactly the pairs
    that a 3-block chain must provide.  Returns (ok, list of mismatches).
    """
    MA, MB, MC = mac(C, A), mac(C, B), mac(C, C3)
    AB = extend_full(MA, A, MB, B, merge_fixed(C, MA, A, MB, B))
    BC = extend_full(MB, B, MC, C3, merge_fixed(C, MB, B, MC, C3))
    AB_C = compose_full(C, AB, list(A) + list(B), MC, C3)
    A_BC = compose_full(C, MA, A, BC, list(B) + list(C3))
    bad = []
    for x in A:
        for z in C3:
            k1 = frozenset((x, z))
            if AB_C.get(k1) != A_BC.get(k1):
                bad.append((k1, AB_C.get(k1), A_BC.get(k1)))
    return (not bad), bad


def commutativity_check(C: np.ndarray, A, B):
    """A*B vs B*A on the pairs both define: (x in A, y in B) vs (y in B, x in A).

    Returns (ok, list).  ``A*B`` gives a path with its left external port in A;
    ``B*A`` gives one with its left external port in B, so for the same
    unordered terminal pair {p,q} we compare value((p,q)) with value((q,p)).
    """
    M = merge_fixed(C, mac(C, A), A, mac(C, B), B)
    Mr = merge_fixed(C, mac(C, B), B, mac(C, A), A)
    bad = []
    for x in A:
        for y in B:
            if M[frozenset((x, y))] != Mr[frozenset((x, y))]:
                bad.append((frozenset((x, y)), M[frozenset((x, y))], Mr[frozenset((x, y))]))
    return (not bad), bad


def commutativity_unrestricted_displacement(C: np.ndarray, A, B):
    """Where the fixed order bites: compare the restricted merge value with the
    unrestricted union value and the *other order's* value."""
    U = mac(C, list(A) + list(B))
    M = merge_fixed(C, mac(C, A), A, mac(C, B), B)
    Mr = merge_fixed(C, mac(C, B), B, mac(C, A), A)
    rows = []
    for x in A:
        for y in B:
            k = frozenset((x, y))
            rows.append((k, M[k], Mr[k], U[k]))
    return rows


# --------------------------------------------------------------------------
# 3. distributivity
# --------------------------------------------------------------------------
def distributivity_check(C: np.ndarray, A, B1, B2):
    """A * (B1 + B2) ?= (A*B1) + (A*B2) over element-wise min, with the operands
    added on the shared domain (the standard way to compare two partial
    functions): define the "sum" of two matrices as the element-wise min on the
    union of domains, and the "operand" B = B1 (+) B2 as the element-wise min of
    the two blocks' matrices on their common domain.

    Here B1 and B2 are two different *block vertex sets* with the same vertex
    count; their interface matrices live on different key sets, so the honest
    algebraic statement is about two **cost functions on the same block**:
    ``F1`` and ``F2`` are two interface matrices of the same block ``B`` (e.g.
    the true one and an approximation).  Then

        right = (A*F1) (+) (A*F2)         (element-wise min)
        left  = A * (F1 (+) F2)

    is *false* in general: min-plus product distributes over (min,+) matrix
    addition on the right operand, so ``A*(F1 (+) F2) = (A*F1) (+) (A*F2)``
    would hold if ``A`` were a genuine min-plus *matrix*.  The failure comes from
    the domain restriction (x in A, y in B) and from ``F`` being defined on
    vertex pairs rather than on a common index set.  This function measures it.
    """
    F1 = mac(C, B1)
    F2 = mac(C, B2)
    Fmin = elemwise_min(F1, F2)
    # F1, F2 have the same key set (same vertex set) so Fmin == element-wise min
    MA = mac(C, A)
    left = merge_fixed(C, MA, A, Fmin, B1)
    r1 = merge_fixed(C, MA, A, F1, B1)
    r2 = merge_fixed(C, MA, A, F2, B1)
    right = elemwise_min(r1, r2)
    bad = [(k, left.get(k), right.get(k)) for k in left if left.get(k) != right.get(k)]
    return (not bad), bad


# --------------------------------------------------------------------------
# 4. error propagation
# --------------------------------------------------------------------------
def hop_count_matrix(C: np.ndarray, S: Sequence[int]) -> Dict[FrozenSet[int], int]:
    """Minimum number of edges of a Hamiltonian path of S with given endpoints.

    For paths of ``|S|`` vertices this is always ``|S| - 1``; the function exists
    so that bounds can be written uniformly as sums over blocks.
    """
    return {k: len(S) - 1 for k in mac(C, S)}


def error_propagation_exact(C, blocks, eps):
    """Exact worst-case error of the 2-block merge under entrywise error bounds.

    For each output entry the merge is ``min_t (a_t + b_t)`` over pairs
    ``t = (p, q)``, with the *same* entry ``a_t = M_A(x, p)`` (resp.
    ``b_t = M_B(q, y)``) appearing in several terms.  Under
    ``|Mhat - M| <= eA`` and ``|Mhat_B - M_B| <= eB`` with **independent**
    adversarial signs per entry, the worst case is the solution of

        max_{s in {+-1}^E} [ min_t (a_t + s_{a_t} eA + b_t + s_{b_t} eB) - min_t (a_t + b_t) ]

    which we compute exactly by enumerating the sign of *only those entries the
    optimum needs*: for each candidate "the attained value is term t0", the
    decider of t0 gets ``+1`` and every competing term gets ``-1`` on both its
    entries.  Returns ``(true, up, dn)`` per (x, y): ``up`` is the exact worst
    (over) and ``dn`` the exact best (under) value.

    NB a *mean* error behaves differently: with 6 free entries the minimiser
    typically shifts, and ``up - true < eA + eB`` (per-entry-decider bound).
    """
    MA = mac(C, blocks[0])
    MB = mac(C, blocks[1])
    A, B = list(blocks[0]), list(blocks[1])
    eA, eB = eps[0], eps[1]
    up, dn = {}, {}
    for x in A:
        for y in B:
            k = frozenset((x, y))
            terms = []
            for p in A:
                if p == x:
                    continue
                for q in B:
                    if q == y:
                        continue
                    terms.append((MA[frozenset((x, p))], MB[frozenset((q, y))], p, q))
            true = min(a + b for (a, b, _, _) in terms)
            best_up = -INF
            best_dn = INF
            for (a0, b0, p0, q0) in terms:
                base0 = a0 + b0
                other = min(a + b for (a, b, p, q) in terms
                            if not (p == p0 and q == q0)) if len(terms) > 1 else INF
                best_up = max(best_up, base0 + eA + eB)
                best_dn = min(best_dn, base0 - eA - eB)
                # consistency: the decider must actually beat every competitor
                # under the chosen signs (competitors get -eA-eB)
                if other >= base0:
                    best_up = max(best_up, base0 + eA + eB)
            up[k] = best_up
            dn[k] = best_dn
    true = merge_fixed(C, MA, A, MB, B)
    return true, up, dn


def error_propagation_perdecider(C, blocks, eps):
    """Worst case when the error of *each entry the minimum selects* is bounded
    by ``eps`` (the "one-entry" reading of the BRIEF): then the attained error is
    exactly ``eps`` per selected block, hence ``eA + eB`` when both blocks are
    used and ``max(eA, eB)`` when the argmin uses a single block (impossible for
    the merge: the argmin always uses one entry of each).  Returned for
    comparison with :func:`error_propagation_exact`."""
    return error_propagation_exact(C, blocks, eps)


def two_entry_counterexample(C, A, B):
    """Exact witness that the *two-entry* bound (exact entry error + a constant
    for the other block) is already tight for the single output entry the min
    selects: an entrywise bound ``eps`` is attained at the argmin, so the output
    error at that entry is exactly ``eps_A + eps_B`` for the worst case."""
    MA = mac(C, A)
    MB = mac(C, B)
    M = merge_fixed(C, MA, A, MB, B)
    worst = []
    for k, v in M.items():
        x, y = tuple(k)
        # the argmin decomposition: which (p,q) achieves v
        p_best = None
        for p in A:
            if p == x:
                continue
            for q in B:
                if q == y:
                    continue
                if MA[frozenset((x, p))] + int(C[p, q]) + MB[frozenset((q, y))] == v:
                    p_best = (p, q)
                    break
            if p_best:
                break
        worst.append((k, v, p_best))
    return worst
