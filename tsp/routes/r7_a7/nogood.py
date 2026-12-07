"""R7 route A7 -- sound nogood learning (template clauses), propagation, pruning rate.

The definition (inherited from K6-B8-002 / K6-B8-003, unmodified)
-----------------------------------------------------------------
Fix a threshold ``theta`` (exact integer distance units) and the domain of tours

    Omega_theta = { S : c(S) < theta }.

A set of edges ``A`` is a **nogood on Omega_theta** iff no tour in Omega_theta
contains all of ``A``.  A nogood *certifies* the deletion of an edge ``e`` iff
every tour through ``e`` is a nogood witness for some recorded nogood, i.e. the
recorded clauses cover the completion space of every tour through ``e``.

Clause families, both **sound by exhaustive extension**
-------------------------------------------------------
``S1`` anchoring.  ``A = E(T*) \\ {a}``: the only tour containing ``A`` is
``T*``; a nogood on ``Omega_theta`` iff ``c(T*) >= theta``.

``S4`` template.  ``A = E(T*) \\ {a, b}`` with two tour edges two positions
apart.  Anchor path ``T* = u_0 .. u_{n-1}``, ``a = u_i u_{i+1}``,
``b = u_j u_{j+1}`` (``0 <= i``, ``i + 2 <= j <= n - 2``).  The kept edges form
``P2 = u_{i+1} .. u_j`` (ends ``y1, y2``) and its complement (ends ``x1 =
u_{j+1}``, ``x2 = u_i``).  A Hamiltonian cycle containing all of ``A`` joins
``{x1, x2, y1, y2}`` with two edges: ``{x1x2, y1y2}`` (= ``T*``) or the 4-cycle
``x1-y1-x2-y2`` (the 2-opt rejoin).  Two completions, so

    extmin(T*, i, j) = min( c(T*) - d(a),  d(u_i u_{i+2}) + d(u_j u_{j+2}) )

is exact; ``A`` is a nogood iff ``extmin >= theta``.  This is K6-B8-002's S4
condition with the candidate list ``K`` replaced by an exhaustive enumeration
of *all* completions, so "not exhausted within K" (its measured 0/2160) cannot
arise; only the inequality can fail.  Adjacent pairs have no Hamiltonian
completion and are not checks (counted as ``impossible``).

``forced`` (unit propagation).  Clauses anchored on one tour make
``A = E(T*) \\ {a, b}`` a pair predicate ``P(a,b) = {S : a, b in E(S)}``.  A
tour ``S`` through an edge ``e`` off ``E(T*)`` differs from ``E(T*)`` by an
alternating cycle ``{e, t1, ..., tk}``, ``t_l`` anchor edges (``k = 1`` for a
2-opt exchange, ``k <= n/2``).  ``S`` is covered iff one anchor pair
``{e, t_l}`` is certified, since ``P`` is downward closed.  ``propagate``
deletes ``e`` only if every alternating cycle is covered or has no completion
below the bound: exact (checked against exhaustive enumeration in
``--selftest``), never a statistical criterion.

``union`` -- deliberately unsound positive control (never used for a claim):
nearest-neighbour facility tours with ``c < theta``; certifies ``{a, b}`` iff
no facility tour uses both.  Tours with ``c < theta`` outside the facility set
exist, so the family fires often and is wrong; the selftest requires the
exhaustive checker to *catch* it.

Public API (charter §4)
-----------------------
``template_clauses(inst, tour, theta) -> list[tuple]``
``learn(inst, tours, theta) -> dict``
``propagate(inst, clauses, ub) -> dict``
plus ``main``: ``--selftest`` (exhaustive soundness at n <= 12 + positive
control) and ``--experiment`` (the maturity curve on eil101 / u1k / c1k).

Clause tuple
------------
``(anchor_key, theta, edges, kind, fid)``: ``anchor_key`` = canonical anchor
tour, ``edges`` = ``frozenset`` of sorted ``(u, v)`` pairs (``n-1`` entries for
``'S1'``, ``n-2`` for ``'S4'``/``'union'``, ``n`` for ``'FAC'``), ``kind`` in
``{'S1', 'S4', 'union', 'FAC'}``.  Exact integer distances throughout.
"""
from __future__ import annotations

import itertools
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import tsp.harness as H  # noqa: E402
from tsp.routes.r7_common.tourlib import (  # noqa: E402
    canonical,
    dmat,
)

_RUNS = Path(__file__).resolve().parents[2] / "runs" / "r7_a7"
INPUTS = _RUNS / "inputs"
RESULTS = _RUNS / "results"
RESULTS.mkdir(parents=True, exist_ok=True)
INPUTS.mkdir(parents=True, exist_ok=True)

INF = 1 << 60
THETAS = (1.00, 1.01, 1.05)


# ---------------------------------------------------------------------------
# basics on 1-based ids
# ---------------------------------------------------------------------------
def theta_int(cost: int, mult: float) -> int:
    """Exact integer threshold ``theta = cost + ceil(mult * cost)``."""
    return int(cost) + max(int(np.ceil(mult * cost)), 0)


def nrm(u: int, v: int) -> tuple[int, int]:
    return (u, v) if u < v else (v, u)


def cyc_edges(cyc) -> list[tuple[int, int]]:
    n = len(cyc)
    return [nrm(cyc[i], cyc[(i + 1) % n]) for i in range(n)]


def path_edges(nodes) -> list[tuple[int, int]]:
    """Edges of an open path (no wrap-around closing edge)."""
    return [nrm(nodes[i], nodes[i + 1]) for i in range(len(nodes) - 1)]


def closed_cost(D: np.ndarray, cyc) -> int:
    c = [int(v) - 1 for v in cyc]
    n = len(c)
    return int(sum(int(D[c[i], c[(i + 1) % n]]) for i in range(n)))


def cerr(inst: H.Instance, cyc) -> int:
    """Harness-verified closed-tour cost (permutation + length)."""
    ok, length, note = H.check_tour(inst, [int(v) for v in cyc])
    if not ok:
        raise ValueError(f"bad tour: {note}")
    return int(length)


# ---------------------------------------------------------------------------
# anchor cut tables
# ---------------------------------------------------------------------------
class Anchor:
    """An anchor tour plus the cut tables of its path ``T*[:-1]``.

    ``cutA[i] = d(u_i, u_{i+1})``, ``cutB[i] = d(u_i, u_{i+2})`` on the path
    ``u_0 .. u_{n-1}`` with ``u_n = u_0``, ``u_{n+1} = u_1``.
    """

    __slots__ = ("cyc", "path", "key", "cutA", "cutB", "cutC", "cost", "edges",
                 "pos", "n")

    def __init__(self, inst: H.Instance, cyc):
        """Anchor on the cycle ``cyc`` with kept path ``u_0 .. u_{n-1} = cyc[:-1]``.

        Indices are the ``n`` cut positions ``0..n-1`` of the closed cycle
        (``u_n = u_0``): edge ``b_j = u_j u_{j+1}`` for every ``j``.  A template
        pair ``{b_i, b_j}`` is kept (``pair_valid``) iff ``i < j``,
        ``j - i >= 2`` and ``j <= n-2``, which leaves ``i < j-1`` and ``i >= 1``
        when ``j = n-1`` is used as the closing edge.
        """
        D = dmat(inst)
        self.cyc = [int(v) for v in cyc]
        self.n = len(self.cyc)
        self.path = self.cyc[:-1]
        self.key = canonical(self.cyc)
        u = [v - 1 for v in self.cyc]                  # u_j and u_n = u_0
        uw = u + u[:2]                                 # u_j, u_{j+1}, u_{j+2}
        nn = self.n
        self.cutA = np.array([int(D[uw[j], uw[j + 1]]) for j in range(nn)],
                             dtype=np.int64)            # d(u_j, u_{j+1})
        self.cutB = np.array([int(D[uw[j], uw[j + 2]]) for j in range(nn)],
                             dtype=np.int64)            # d(u_j, u_{j+2})
        self.cutC = np.array(D[np.ix_(u, u)], dtype=np.int64)   # [i,j] = d(u_i,u_j)
        self.cost = int(self.cutA.sum())                # c(T*)
        self.edges = cyc_edges(self.cyc)                # E(T*)
        self.pos = {v: k for k, v in enumerate(self.cyc)}   # position in cycle


def _ij(bits: int) -> tuple[int, int]:
    j = bits.bit_length() - 1
    return (bits ^ (1 << j)).bit_length() - 1, j


def extmin(A: Anchor, bits: int) -> int:
    """Exact extension minimum (two completions); see the module docstring."""
    i, j = _ij(bits)
    # completion 1 keeps E(T*) minus a,b and adds the freed edges p=u_i q=u_{i+1}
    a1 = A.cost - int(A.cutA[i]) - int(A.cutA[j]) + int(A.cutC[i, j])
    a2 = int(A.cutB[i]) + int(A.cutB[j])
    return a1 if a1 < a2 else a2


def pair_valid(A: Anchor, i: int, j: int) -> bool:
    return A.n > 4 and 0 <= i and i + 2 <= j <= A.n - 2


def family_bits(A: Anchor, theta: int) -> list[tuple[int, int]]:
    """All certified template pairs at ``theta`` (exact integer test)."""
    if A.cost < theta:
        return []
    n = A.n
    s = A.cost - theta            # a2 must be <= s  (a2 - a1 is the 2-opt gain)
    out = []
    for i in range(n - 2):
        bi = int(A.cutB[i])
        if bi > s:
            continue
        for j in range(i + 2, n - 1):
            if bi + int(A.cutB[j]) <= s:
                out.append((i, j))
    return out


def certified_pairs(inst: H.Instance, tour, theta) -> set[tuple[tuple[int, int], tuple[int, int]]]:
    """Node-edge pairs certified as nogoods by ``tour`` at ``theta``."""
    A = Anchor(inst, tour)
    ed = A.edges
    return {(ed[i], ed[j]) for i, j in family_bits(A, int(theta))}


# ---------------------------------------------------------------------------
# public API 1: template_clauses
# ---------------------------------------------------------------------------
def template_clauses(inst: H.Instance, tour, theta) -> list[tuple]:
    """All ``S4`` (plus the ``S1``) nogoods anchored on ``tour`` at ``theta``."""
    A = Anchor(inst, tour)
    th = int(theta)
    if A.cost < th:
        return []
    ed = A.edges
    out = [(A.key, th, frozenset(ed), "S1", -1)]
    for i, j in family_bits(A, th):
        drop = {ed[i], ed[j]}
        out.append((A.key, th, frozenset(e for e in ed if e not in drop), "S4", -1))
    return out


def anchors_of(inst: H.Instance, tours) -> tuple[list[Anchor], int]:
    """Deduplicated anchors (canonical form), plus the duplicate count."""
    seen = set()
    out = []
    dups = 0
    for t in tours:
        a = Anchor(inst, t)
        if a.key in seen:
            dups += 1
            continue
        seen.add(a.key)
        out.append(a)
    return out, dups


# ---------------------------------------------------------------------------
# public API 2: learn
# ---------------------------------------------------------------------------
def facility_tours(inst: H.Instance, theta: int, cap: int = 40) -> list[list[int]]:
    """Nearest-neighbour tours from every start with ``c < theta`` (control arm)."""
    D = dmat(inst)
    n = inst.n
    order = np.argsort(D, axis=1)
    out = []
    for start in range(n):
        used = np.zeros(n, dtype=bool)
        cyc = [start]
        used[start] = True
        cur = start
        for _ in range(n - 1):
            for w in order[cur]:
                w = int(w)
                if not used[w]:
                    cyc.append(w)
                    used[w] = True
                    cur = w
                    break
        if closed_cost(D, [v + 1 for v in cyc]) < theta:
            out.append([v + 1 for v in cyc])
            if len(out) >= cap:
                break
    return out


def learn(inst: H.Instance, tours, theta, control: bool = True) -> dict:
    """Learn the clause pool on ``tours`` at ``theta`` and count firings.

    Firing-rate denominator: the valid template checks (pairs ``(i, j)`` with
    ``i + 2 <= j <= n-2``) on the anchors with ``c(T*) >= theta``.  ``eval`` is
    the prefilter hit count (``d(a) <= s``).  ``union_*`` is the deliberately
    unsound control family with the number of its firings that are *wrong*
    (a completion below ``theta`` exists).
    """
    th = int(theta)
    t0 = time.perf_counter()
    anch, dups = anchors_of(inst, tours)
    checks = eval_ = fired = impossible = singletons = 0
    for A in anch:
        n = A.n
        impossible += n
        if A.cost < th:
            continue
        singletons += 1
        checks += n * (n - 1) // 2 - n
        s = A.cost - th
        for i in range(n - 2):
            bi = int(A.cutB[i])
            if bi > s:
                continue
            eval_ += n - 2 - i
            for j in range(i + 2, n - 1):
                if bi + int(A.cutB[j]) <= s:
                    fired += 1
    pool: list[tuple] = []
    for A in anch:
        if A.cost < th:
            continue
        ed = A.edges
        pool.append((A.key, th, frozenset(ed), "S1", -1))
        for i, j in family_bits(A, th):
            drop = {ed[i], ed[j]}
            pool.append((A.key, th, frozenset(e for e in ed if e not in drop), "S4", -1))
    union_fired = union_wrong = 0
    n_fac = 0
    if control and singletons:
        fac = facility_tours(inst, th, cap=20)
        n_fac = len(fac)
        fak = [set(cyc_edges(f)) for f in fac]
        for A in anch:
            if A.cost < th:
                continue
            n = A.n
            ed = A.edges
            s = A.cost - th
            for i in range(n - 2):
                if int(A.cutB[i]) > s:
                    continue
                for j in range(i + 2, n - 1):
                    cert = int(A.cutB[i]) + int(A.cutB[j]) <= s
                    for fe in fak:
                        if ed[i] not in fe and ed[j] not in fe:
                            union_fired += 1
                            union_wrong += 0 if cert else 1
                            break
    dt = time.perf_counter() - t0
    return {
        "theta": th, "n_anchors": len(anch), "duplicates": dups,
        "checks": checks, "eval": eval_, "fired": fired, "impossible": impossible,
        "singletons": singletons, "edges": sum(len(A.edges) for A in anch),
        "clauses": len(pool),
        "fired_per_1000": (1000.0 * fired / checks) if checks else 0.0,
        "union_fired": union_fired, "union_wrong": union_wrong,
        "n_facility": n_fac, "time_s": dt, "pool": pool,
    }


# ---------------------------------------------------------------------------
# NOTE (status, route A7, Round 7)
# ---------------------------------------------------------------------------
# The functions above are the *sound* core and are what I claim in HANDOFF.md:
#   theta_int, Anchor, extmin, pair_valid, family_bits, certified_pairs,
#   template_clauses, anchors_of, facility_tours, learn
# They are written but were NOT yet exercised by a selftest when the Lead
# stopped the route (concurrency cap).  `propagate` is NOT implemented (the
# propagation/forced-edge layer described in the module docstring is a design
# only); calling it raises NotImplementedError rather than returning an
# unverified number.  `two_opt_neighbours` / `overlap_generator` /
# `separated_completions` (the exhaustive-space machinery the propagation test
# needs) are not present either.  See research/routes/R7A7/HANDOFF.md.
def propagate(inst, clauses, ub):
    """NOT IMPLEMENTED -- see the module status note.  Raises."""
    raise NotImplementedError(
        "A7 propagate() is not implemented; see research/routes/R7A7/HANDOFF.md")


__all__ = ["template_clauses", "learn", "propagate"]
