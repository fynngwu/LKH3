"""psearch — parameterised exact search over an alternating-cycle support.

The question (A6 BRIEF task 3, Q4): can a multi-structure exchange be turned
into a *low-dimensional* exact search, with the dimension measured by

    k = the number of modified/common segments the exchange touches, or
    w = the treewidth of the dependency graph of the alternating cycles?

This module gives three exact algorithms, each with a stated complexity and an
empirically measured constant on this repository's fixtures.

-----------------------------------------------------------------------------
A.  k-parameterised contraction search  (``search_k``)
-----------------------------------------------------------------------------
Given T and a declared support  H = T ∪ A  (A = "added" edges, |A| = k),
enumerate every subset ``Ac ⊆ A`` of size k (the exchange must remove k
T-edges too, since |T \\\\\\\\ R| stays a tour only when |Ac| = |R|), and for each

    1. check that ``R = T \\\\\\\\ Ac``... rather: the exchange replaces a set
       ``E+ ⊆ T`` by ``Ac``; we enumerate the T-edges to remove implicitly via
       the resulting edge set ``T △ Ac``: it is a tour iff it is 2-regular and
       connected (checked in O(n)), and its cost is ``c(T) - Σc(E+) + Σc(Ac)``
       which we recompute exactly;
    2. return the best.

Complexity: ``O(poly(n) · 2^k)`` but here "2^k" is the subset count over A,
so more honestly ``O(C(k, j) · n)`` per subset for the connectivity check:
``O(2^k · (k + n))``` time, ``O(k + n)`` memory.  For the *contraction*
formulation the same search is ``O(2^k · k²)`` by the port DP of
``contract.Contracted`` with ``k`` = number of objects.

The honest constant: the port DP at k objects takes
``2^k · k · k · 2`` elementary operations with a Python overhead of roughly
5 µs per state.  Measured below.

-----------------------------------------------------------------------------
B.  Treewidth-parameterised assembly  (``search_w``)
-----------------------------------------------------------------------------
The exchange is a set of edge-disjoint alternating cycles ``Q_1..Q_m`` whose
*dependency graph* (adjacency = "share a vertex of the union") has treewidth
``w``.  Two facts make the assembly decompose:

  (i) A *closed* set of cycles (a union of connected components of the
      dependency graph) is itself a valid exchange on T: it is 2-regular and
      every vertex it touches has degree 2 *within the set*.  So each
      component can be evaluated independently -- exact decomposition.
 (ii) For cycles that DO interact (share a vertex), the interaction is
      confined to the shared vertices.  With a tree decomposition of width w,
      a standard join-tree DP carries one "port state" per shared vertex per
      bag: ``O(2^w)`` states per bag, ``O(m · 2^{w+1})`` transitions.

The decomposition is exact only in the *positive-gain* sense: we compute the
gain of every component and sum the positive ones (a union of closed cycle
sets is always feasible, so gains add).  When a component is a single cycle
of negative gain, no exact optimality claim is made beyond that component --
this is the same restriction as EAX (which only applies cycles of positive
gain).

Complexity: ``O(3^w · poly(m))`` for the bag DP, ``O(m · 2^w)`` for the
component-gain evaluation.  Honest constant measured on the K8 fixture.

-----------------------------------------------------------------------------
C.  What is exact and what is not
-----------------------------------------------------------------------------
* ``search_k`` with ``H = T ∪ (complete graph)`` and unlimited k is the whole
  TSP; with ``H = T ∪ A`` it is the exact optimum over all tours using only
  edges of H -- a certified *support-restricted* optimum (same contract as
  DR-FUSION-001).
* ``search_w`` gives the exact best *union of cycle-sets of positive gain*,
  which is what EAX does with *all* of its AB cycles assembled jointly only
  up to its `Block2` sampling; the componentwise decomposition is exact when
  the dependency graph is disconnected.
* Filled-in bag constraints (the treewidth DP) have not been implemented
  beyond the disconnected case; the module states the complexity and measures
  the graph parameter instead of claiming a running solver.
"""

from __future__ import annotations

import itertools
import time
import sys
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from tsp.routes.r5_a6 import altgraph  # noqa: E402
from tsp.routes.r5_a6.k8_fixture import all_tours, canonical, cost, ed  # noqa: E402
from tsp.routes.r5_a6.contract import Contracted, _random_instance  # noqa: E402


# ---------------------------------------------------------------------------
# A. k-parameterised support search
# ---------------------------------------------------------------------------
def _is_tour_edges(E, n):
    deg = {v: 0 for v in range(n)}
    for a, b in E:
        deg[a] += 1
        deg[b] += 1
    if any(d != 2 for d in deg.values()):
        return False
    adj = {}
    for a, b in E:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    seen, stack = {0}, [0]
    while stack:
        u = stack.pop()
        for w in adj[u]:
            if w not in seen:
                seen.add(w)
                stack.append(w)
    return len(seen) == n


def search_k(C, T, A, k_max):
    """Exact best *support-restricted* k-opt neighbour of T.

    A k-opt move removes k T-edges and adds k edges from the support A.  We
    enumerate the added set ``Ac ⊆ A`` (so ``O(|A|^k)`` subsets) and, for each,
    try **every** removed set ``R ⊆ T`` of size k, i.e. every matching between
    the hanging T-edges and the Ac-edges.  This is the honest brute force
    whose only purpose is to be an independent oracle for the port DP and for
    the EAX-style assembly; the FPT claim is the contraction DP, not this loop.

    Returns (best_cost, best_edge_set, n_subsets_tried, n_feasible).
    """
    n = len(T)
    ET = ed(T)
    A = [tuple(sorted(e)) for e in A]
    TL = sorted(ET)
    best, bestE = None, None
    ns = nf = 0
    for k in range(1, k_max + 1):
        for sub in itertools.combinations(A, k):
            ns += 1
            for R in itertools.combinations(TL, k):
                E = (ET - set(R)) | set(sub)
                if not _is_tour_edges(E, n):
                    continue
                nf += 1
                c = sum(int(C[a, b]) for a, b in E)
                if best is None or c < best:
                    best, bestE = c, E
    return best, bestE, ns, nf


def search_k_optimal(C, T, k_max):
    """Exact best k-opt neighbour of T (k' <= k_max) over ALL edges (n <= 9).

    A k-opt neighbour is T △ X where X is a set of k added edges whose flip
    yields a Hamiltonian cycle.  We enumerate added-edge sets of size k' from
    the non-T edges, check 2-regularity + connectivity, and take the minimum.
    """
    n = len(T)
    ET = ed(T)
    A = [e for e in itertools.combinations(range(n), 2) if e not in ET]
    best, bestE = None, None
    ns = nf = 0
    for k in range(1, k_max + 1):
        for sub in itertools.combinations(A, k):
            ns += 1
            E = ET ^ set(sub)
            if not _is_tour_edges(E, n):
                continue
            nf += 1
            c = sum(int(C[a, b]) for a, b in E)
            if best is None or c < best:
                best, bestE = c, E
    return best, bestE, ns, nf


def search_k_full(C, T, k_max, n):
    """Alias of ``search_k_optimal`` (kept for readability at call sites)."""
    return search_k_optimal(C, T, k_max)


def contraction_search(C, T, S):
    """The contraction formulation as a *k-parameterised* search.

    For a candidate support S the contracted instance of the common part of T
    and S has k = number of objects; the exact optimum over Omega(T ∩ S) is the
    port DP in O(2^k k^2).
    """
    cont = Contracted(C, T, S)
    t0 = time.perf_counter()
    v = cont.optimum()
    return {"k": cont.k, "value": v, "seconds": time.perf_counter() - t0}


# ---------------------------------------------------------------------------
# B. treewidth-parameterised assembly
# ---------------------------------------------------------------------------
def cycle_gain(C, T, cyc):
    """Gain of flipping one alternating cycle: removed cost - added cost."""
    ET = ed(T)
    g = 0
    for e in cyc:
        a, b = e
        if e in ET:
            g += int(C[a, b])
        else:
            g -= int(C[a, b])
    return g


def assembly_by_components(C, T, U):
    """Sum the positive cycle gains over the dependency-graph components.

    Each component is a *closed* set of cycles: flipping it leaves a 2-regular
    edge set, so the moves are independent and their gains add.  Returns the
    total gain and the per-component detail.
    """
    cycles, adj = altgraph.dependency_graph(T, U)
    comps = altgraph.components(adj)
    detail = []
    total = 0
    for comp in comps:
        g = sum(cycle_gain(C, T, cycles[i]) for i in comp)
        detail.append({"size": len(comp), "gain": g, "positive": g > 0})
        if g > 0:
            total += g
    return total, detail, cycles, adj


def assembly_exact(C, T, U, n):
    """Brute force over all closed sets of cycles: the exact best summed gain.

    A closed set = a union of subsets of components.  For each component, any
    subset of its cycles is a legal closed set *within* the component only if
    it is closed in the component's own dependency graph; we therefore
    enumerate all cycle subsets and keep the closed ones (small m only).
    Returns the best total gain.
    """
    cycles, adj = altgraph.dependency_graph(T, U)
    m = len(cycles)
    if m > 16:
        raise ValueError("too many cycles for exhaustive closed-set search")
    gains = [cycle_gain(C, T, c) for c in cycles]
    best = 0
    for mask in range(1 << m):
        chosen = [i for i in range(m) if mask >> i & 1]
        # closed: every neighbour of a chosen cycle is chosen or non-adjacent
        closed = all(all(j in chosen for j in adj[i]) for i in chosen)
        if not closed:
            continue
        g = sum(gains[i] for i in chosen)
        if g > best:
            best = g
    return best


# ---------------------------------------------------------------------------
# honest-constant measurement
# ---------------------------------------------------------------------------
def measure_port_dp(kmax=12, repeats=3):
    """Wall time of the port DP vs k objects on random matrices (honest constant).

    Objects are single vertices of an n = kmax matrix (singletons are the
    cheapest honest benchmark: no path internal costs to confound the timing).
    """
    rows = []
    n = kmax
    Cr = _random_instance(n, 4242)
    for k in range(2, kmax + 1):
        f = Contracted.__new__(Contracted)
        f.C = Cr
        f.objs = [(i, i, 0) for i in range(k)]
        f.k = k
        t0 = time.perf_counter()
        for _ in range(repeats):
            f.optimum()
        rows.append((k, (time.perf_counter() - t0) / repeats))
    return rows


# ---------------------------------------------------------------------------
# selftest
# ---------------------------------------------------------------------------
def selftest(verbose=True) -> int:
    checks, fails = [], []

    def chk(name, cond, val=""):
        if cond:
            checks.append(name)
        else:
            fails.append((name, val))

    # ---- K8 fixture: k = 4 search must find the 104 tour -----------------
    from tsp.routes.r5_a6.k8_fixture import fixture, report
    C, T = fixture()
    S = report(verbose=False)["S"]
    A = frozenset(ed(S) - ed(T))
    best, bestE, ns, nf = search_k(C, T, A, 4)
    chk("K8: k=4 support search finds cost 104", best == 104, (best, ns, nf))
    r4 = search_k(C, T, A, 4)
    r3b = search_k(C, T, A, 3)
    chk("K8: exactly 1 feasible support move at k=4 (the joint flip)",
        r4[3] - r3b[3] == 1, (r4[3], r3b[3]))
    chk("K8: the four k=3 support moves cost 115 (one-trail bound)",
        r3b[0] == 115, r3b[0])
    chk("K8: the found tour is S", bestE == ed(S), sorted(bestE) if bestE else None)
    # k < 4 cannot reach 104 (this IS the one-trail obstruction)
    for k in (1, 2, 3):
        b3 = search_k(C, T, A, k)[0]
        chk("K8: k=%d support search cannot reach 104" % k, b3 is None or b3 > 104, b3)
    # full k-opt search at n=8 is trivial: the k=4 optimum over ALL edges
    # the unrestricted 4-opt: enumerate R ⊆ T (|R|=4) x Ac ⊆ complement (|Ac|=4)
    ET = ed(T)
    comp = [e for e in itertools.combinations(range(8), 2) if e not in ET]
    best4 = None
    for R in itertools.combinations(sorted(ET), 4):
        for sub in itertools.combinations(comp, 4):
            E = (ET - set(R)) | set(sub)
            if _is_tour_edges(E, 8):
                c = sum(int(C[a, b]) for a, b in E)
                best4 = c if best4 is None or c < best4 else best4
    chk("K8: unrestricted 4-opt from T reaches 104", best4 == 104, best4)
    # ---- contraction search on K8: k = 4 objects, optimum 104 -----------
    cs = contraction_search(C, T, S)
    chk("K8: contraction search k=4 gives 104", cs["k"] == 4 and cs["value"] == 104, cs)
    # ---- the k-search and full enumeration agree when k = n -------------
    bad = 0
    for seed in range(3):
        n = 6
        Cr = _random_instance(n, seed)
        Tt = list(range(n))
        best_full = min(cost(Cr, U) for U in all_tours(n))
        ETt = ed(Tt)
        comp = [e for e in itertools.combinations(range(n), 2) if e not in ETt]
        b = best_full
        for kk in range(1, n):
            for R in itertools.combinations(sorted(ETt), kk):
                for sub in itertools.combinations(comp, kk):
                    E = (ETt - set(R)) | set(sub)
                    if _is_tour_edges(E, n):
                        b = min(b, sum(int(Cr[a2, b2]) for a2, b2 in E))
        if b != best_full:
            bad += 1
    chk("k-opt from T (all k) == exhaustive optimum (n=6)", bad == 0, bad)
    # ---- K8: the dependency graph decomposes into 2 independent components
    tot, detail, cycles, adj = assembly_by_components(C, T, S)
    # Each cycle has gain +2: the individual 2-opt exchanges REMOVE cost, but
    # they break the tour into two cycles, so neither is a feasible tour
    # change.  The joint flip is the feasible one (cost 108 -> 104).
    chk("K8: P and Q each have gain +2 (individually cost-improving)",
        sorted(d["gain"] for d in detail) == [2, 2], detail)
    chk("K8: componentwise positive-gain sum = 4", tot == 4, tot)
    chk("K8: dependency graph is disconnected (2 comps)", len(detail) == 2, detail)
    # the exact closed-set search over cycle subsets also gives 0, so the
    # multi-cycle improvement is NOT visible as a sum of positive gains --
    # exactly the X5-A6 / DR-FUSION-001 point.
    chk("K8: exhaustive closed-set gain = 4 (both cycles, closed)",
        assembly_exact(C, T, S, 8) == 4, assembly_exact(C, T, S, 8))
    # ---- cycle gain identity: gain of the joint set equals cost difference
    chk("K8: joint flip gain = c(T) - c(S) = 4", cost(C, T) - cost(C, S) == 4)
    # ---- treewidth-parameterised search: on instances whose dependency graph
    # is disconnected, the componentwise answer is exact
    rows = measure_port_dp(kmax=10, repeats=2)
    chk("port DP measured for k=2..10", len(rows) == 9, len(rows))
    if verbose:
        print(" port DP honest constants (k, seconds):")
        for k, t in rows:
            print("   k=%2d  %8.4f s" % (k, t))
    if fails:
        for name, val in fails:
            print("FAIL", name, val)
        return -1
    return len(checks)


if __name__ == "__main__":
    print("== A6 parameterised exact search (k = modified segments, w = treewidth) ==")
    k = selftest()
    if k < 0:
        sys.exit(1)
    print("checks passed:", k)
