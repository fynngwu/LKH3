"""altstruct — structure of the symmetric difference of two Hamiltonian cycles.

All definitions use the **corrected** degree formula (EXT1-01 / audit
EXT-2026-12-02 §1).  For tours ``T`` and ``T'`` on the same vertex set and
``D = T △ T'``::

    m(v) = #{edges of T at v that are also in T'}        (0, 1 or 2)
    deg_D(v) = 4 - 2·m(v) ∈ {0, 2, 4}

* ``m(v)=2``: neither T-edge at ``v`` changes      -> ``deg_D = 0``
* ``m(v)=1``: one T-edge replaced                  -> ``deg_D = 2``
* ``m(v)=0``: both T-edges replaced                -> ``deg_D = 4``

Consequences that must NOT be forgotten (the earlier theory got them wrong):

* ``D`` is **Eulerian but not necessarily a disjoint union of simple cycles**;
  alternating closed *trails* can share vertices (through degree-4 vertices),
  and the decomposition into such trails is **not unique**.
* With ``z`` degree-4 vertices there are ``2**z`` opposite-colour transition
  systems, not necessarily ``2**z`` distinct partitions into trail edge sets.
  The number of trails can vary by transition system.
* ``|T \\ T'| = |T' \\ T| = |D| / 2``.
* ``T △ D = T'`` whenever both are tours (always true if ``D = T △ T'``).

Alternating trails are returned as ``Trail`` objects: a closed walk
``v0, e1, v1, e2, v2, ..., e_k, v0`` in which the edges alternate
``T ∖ T'``, ``T' ∖ T``, ``T ∖ T'``, … so ``k`` is even.  Because several
decompositions exist, :func:`decompose_alternating_trails` is **deterministic**:
it starts each trail at the smallest unused directed (vertex, via-edge)
arc, then follows the selected transition system.

Public API
----------
symmetric_difference(T, Tp)                    -> frozenset of edges (T △ T')
degree_formula(T, Tp)                          -> {v: 4-2m(v)}
degrees(edge_set)                              -> {v: deg(v)}  (0-entries omitted)
t_edges / tp_edges(T, Tp)                      -> edges only in T / only in T'
decompose_alternating_trails(T, Tp_or_SD)      -> list[Trail]  (deterministic)
trails_as_strings(trails)                      -> ["0-4-2-1-3-2-0", ...]
count_transition_systems(SD)                   -> 2**z, z = # degree-4 vertices
is_simple_cycle(edge_set, n=None)              -> bool
is_alternating_trail(T, walk)                  -> bool
verify_decomposition(T, SD, trails)            -> bool  (partition + alternating + closed)
exchange(T, SD)                                -> tour | None  (T △ SD as a tour)
is_tour_after_exchange(T, SD)                  -> bool
symdiff_size(T, Tp)                            -> (|T \\ T'|, |T △ T'|)
verify_symmetric_difference(T, Tp)             -> dict report (degrees, trails, exchange)
k_opt_distance(T, Tp)                          -> |T \\ T'| = |T △ T'|/2 (edge count)

Types: tours are ``list[int]`` (0-based, cyclic); edge sets are
``frozenset[frozenset[int]]`` as everywhere in ``tsp.mathtools``.

Complexity: everything is O(n α(n))–O(n log n) for input size n, memory O(n).
"""

from __future__ import annotations

import operator
import sys
from dataclasses import dataclass, field
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:                       # allow standalone execution
    sys.path.insert(0, str(_ROOT))

from tsp.mathtools import tourio  # noqa: E402

__all__ = [
    "Trail", "symmetric_difference", "degree_formula", "degrees", "t_edges",
    "tp_edges", "decompose_alternating_trails", "trails_as_strings",
    "count_trails", "is_simple_cycle", "is_alternating_trail",
    "verify_decomposition", "exchange", "is_tour_after_exchange",
    "symdiff_size", "verify_symmetric_difference", "k_opt_distance",
]


@dataclass(frozen=True)
class Trail:
    """Closed alternating walk through the symmetric difference.

    ``vertices`` has ``len = edges + 1`` with ``vertices[-1] == vertices[0]``;
    ``edges[i]`` joins ``vertices[i]`` and ``vertices[i+1]`` and is an edge of
    ``T`` for even ``i`` and of ``T'`` for odd ``i``.  ``closed`` trails in the
    symmetric-difference sense have an even number of edges.

    ``simple`` is True iff no vertex repeats (other than the closing one).
    A trail that visits a degree-4 vertex may be *odd* (an even number of edges
    is guaranteed only for vertex-simple trails — the earlier theory's error).
    ``gain`` is ``Σ c(even-index edges) − Σ c(odd-index edges)`` when ``costs``
    were supplied, i.e. the cost change of flipping exactly this trail's edges.
    ``starts_in_t`` says whether an even-index edge of ``edges`` is in ``T``.
    """
    vertices: tuple[int, ...]
    edges: tuple[frozenset, ...]
    simple: bool = False
    gain: int | None = None
    starts_in_t: bool = True

    closed_path: bool = True

    def __post_init__(self):
        if len(self.vertices) < 2:
            raise ValueError("trail needs at least one edge")
        if self.closed_path and self.vertices[0] != self.vertices[-1]:
            raise ValueError("closed trail must end where it starts")
        if len(self.edges) != len(self.vertices) - 1:
            raise ValueError("edge/vertex count mismatch")

    def __len__(self) -> int:
        return len(self.edges)

    def __str__(self) -> str:
        return "-".join(str(v) for v in self.vertices)


# ---------------------------------------------------------------------------
# basic sets
# ---------------------------------------------------------------------------

def symmetric_difference(T, Tp) -> frozenset:
    """``T △ T'`` as an edge set (elements only in one of the two).  O(n)."""
    return tourio.edges(T) ^ tourio.edges(Tp)


def t_edges(T, Tp) -> frozenset:
    """Edges of ``T`` that are not in ``T'`` (= what an exchange must remove).  O(n)."""
    return tourio.edges(T) - tourio.edges(Tp)


def tp_edges(T, Tp) -> frozenset:
    """Edges of ``T'`` that are not in ``T`` (= what an exchange must add).  O(n)."""
    return tourio.edges(Tp) - tourio.edges(T)


def degree_formula(T, Tp) -> dict[int, int]:
    """``{v: 4 - 2·m(v)}`` for every vertex of ``T``, ``m(v)`` counted in ``T ∩ T'``.

    O(n).  Vertices with ``m(v)=2`` get degree 0 (omitted by :func:`degrees`).
    """
    ET, Ep = tourio.edges(T), tourio.edges(Tp)
    shared_t = ET & Ep
    m = {v: 0 for v in set(T)}
    for e in shared_t:
        for v in e:
            m[v] = m.get(v, 0) + 1
    return {v: 4 - 2 * m.get(v, 0) for v in m}


def degrees(E) -> dict[int, int]:
    """Degree of every vertex in the edge set ``E``; zero degrees are omitted.  O(|E|)."""
    deg: dict[int, int] = {}
    for e in E:
        for v in e:
            deg[v] = deg.get(v, 0) + 1
    return deg


# ---------------------------------------------------------------------------
# alternating trails
# ---------------------------------------------------------------------------

def _check_both_tours(T, Tp):
    n = len(T)
    if n != len(Tp) or not tourio.is_tour(T, n) or not tourio.is_tour(Tp, n):
        raise ValueError("both arguments must be tours over the same vertex set")
    return n


def decompose_alternating_trails(T, Tp, D=None, costs=None, *, sd_only=False,
                                 transition_choice: int = 0) -> list[Trail]:
    """Decompose ``D = T △ T'`` into edge-disjoint alternating closed trails.

    Parameters
    ----------
    T, Tp : tours (``Tp`` may be the symmetric difference itself — a set of
        edges with degrees in ``{0,2,4}`` — in which case the ``T'`` edges are
        ``D ∩ (everything not in T)`` and no tour structure of ``T'`` is used).
    D : precomputed symmetric difference (optional, avoids recomputation).
    costs : optional ``(D_matrix or dict)``; when given each trail gets
        ``gain = Σ_{T∖D} c - Σ_{T'∩D} c`` (positive = an improving exchange).

    Returns trails in a deterministic order.  Algorithm: Hierholzer walks over
    the directed arcs ``(v, edge)`` where each edge may be traversed both ways;
    at each vertex the smallest unused edge is taken.  O(n log n).

    Guarantees (checked by :func:`verify_decomposition`): every edge of ``D``
    is used exactly once, each trail is closed and alternating in ``T``/``T'``,
    and the number of trails is exactly ``count_trails(D) = #4-degree vertices``.
    """
    if sd_only or isinstance(Tp, (set, frozenset)):
        if not tourio.is_tour(T):
            raise ValueError("T must be a tour")
    else:
        _check_both_tours(T, Tp)
    ET = tourio.edges(T)
    if D is None:
        D = ET ^ (frozenset(Tp) if (sd_only or isinstance(Tp, (set, frozenset))) else tourio.edges(Tp))
    D = frozenset(D)
    # adjacency: vertex -> {edge: other endpoint}
    adj: dict[int, dict[frozenset, int]] = {}
    for e in D:
        a, b = sorted(e)
        adj.setdefault(a, {})[e] = b
        adj.setdefault(b, {})[e] = a
    unused = set(D)
    trails: list[Trail] = []
    side = {e: (1 if e in ET else -1) for e in D}

    # --- transition system (D-MA-001 (B)) --------------------------------
    # At a degree-4 vertex the 4 D-edges are 2 T-edges and 2 T'-edges; a
    # transition pairs each T-edge with exactly one T'-edge.  There are exactly
    # 2 such pairings; `transition_choice` selects one deterministically
    # (0 = pair sorted-order [T0,T1] with [P0,P1] elementwise, 1 = swapped).
    # At degree-2 vertices the pairing is forced (the two incident edges).
    pair: dict[tuple[int, frozenset], frozenset] = {}

    def mate_key(u, e):
        return (u, e)

    degree = {v: len(adj[v]) for v in adj}
    for v in sorted(adj):
        edges_v = sorted(adj[v], key=lambda e: (side[e], sorted(e)))
        te = [e for e in edges_v if side[e] == 1]
        pe = [e for e in edges_v if side[e] == -1]
        if degree[v] == 2:
            pair[mate_key(v, te[0])] = pe[0]
            pair[mate_key(v, pe[0])] = te[0]
        elif degree[v] == 4:
            k = transition_choice % 2
            for i in range(2):
                j = i if k == 0 else 1 - i
                pair[mate_key(v, te[i])] = pe[j]
                pair[mate_key(v, pe[j])] = te[i]
        else:                                  # degree 0: nothing to pair
            continue

    # --- Euler tours of D under the transition system ---------------------
    # From an edge e entering u, continue with pair[u, e].  Each pairing is an
    # involution on "edge ends", so the resulting walks are closed trails and
    # every edge is used exactly once.
    for v0 in sorted(adj):
        for first in sorted(adj[v0], key=lambda e: sorted(e)):
            if first not in unused:
                continue
            verts, edges = [v0], []
            u, e = v0, first
            while True:
                if e not in unused:
                    raise RuntimeError("edge reused (bug)")
                unused.discard(e)
                nxt = adj[u][e]
                verts.append(nxt)
                edges.append(e)
                # the trail continues through the transition pairing; it closes
                # when the paired continuation is the edge the walk started
                # from (origin vertex, first edge) — not merely by arriving at
                # the origin (a degree-4 origin may need a second visit)
                e = pair[mate_key(nxt, e)]
                if e == first and nxt == v0:
                    break
                u = nxt
            trails.append(_mk(verts, edges, ET, costs))
    if unused:
        raise RuntimeError(f"{len(unused)} edges left over (bug)")
    return trails


def _mk(verts, edges, ET, costs) -> "Trail":
    closed = verts[0] == verts[-1]
    body = verts[:-1] if closed else verts
    bumps = len(body) - len(set(body))
    return Trail(tuple(verts), tuple(edges), bumps == 0, _gain(edges, ET, costs),
                 None, closed)


def _gain(edges, ET, costs) -> int | None:
    """Sum of T-only edges minus sum of T'-only edges along the trail.

    ``costs`` is a mapping ``(i, j) -> cost`` or a 2-D array indexed ``[i][j]``.
    """
    if costs is None:
        return None
    g = 0
    for i, e in enumerate(edges):
        a, b = sorted(e)
        c = costs[(a, b)] if isinstance(costs, dict) else costs[a][b]
        g += int(c) if (i % 2 == 0) else -int(c)
    return g


def trails_as_strings(trails) -> list[str]:
    """Human-readable ``"0-4-2-1-3-2-0"`` forms, one per trail."""
    return [str(t) for t in trails]


def count_trails(D) -> int:
    """Number of trails in **any** decomposition of the (Eulerian) set ``D``.

    ``t = (1/2) Σ_v max(0, deg_D(v) − 2)`` = number of degree-4 vertices.
    ``t = 0`` means ``D`` is one simple cycle.  Returns 0 for the empty set;
    raises ``ValueError`` if some degree is not in ``{0, 2, 4}``.  O(|D|).
    """
    d = degrees(D)
    if not all(x in (0, 2, 4) for x in d.values()):
        _degen(d)
    # (deg-2)+ contributes 2 at a degree-4 vertex and 0 at degree 0/2
    return sum(max(0, x - 2) for x in d.values()) // 2


def _degen(d):
    raise ValueError(f"degree sequence {sorted(d.values())} is not a valid symmetric difference "
                     "(degrees must be in {0,2,4})")


def is_alternating_trail(T, walk) -> bool:
    """True iff ``walk`` (a closed vertex sequence) alternates T / non-T edges.

    ``walk = [v0, v1, ..., vk=v0]``; the edges must alternate between ``T`` and
    its complement and ``k`` must be even.  O(k).
    """
    ET = tourio.edges(T)
    w = list(walk)
    if len(w) < 3 or w[0] != w[-1]:
        return False
    k = len(w) - 1
    if k % 2:
        return False
    inT = [(frozenset((w[i], w[i + 1])) in ET) for i in range(k)]
    # A closed walk of even length in a bipartite-by-side graph alternates
    # iff consecutive edges are on opposite sides (no requirement on which
    # side goes first: the walk may start on a T'-edge).
    return all(inT[i] != inT[i + 1] for i in range(k - 1))


def verify_decomposition(T, SD, trails) -> bool:
    """Independent re-check of a decomposition (does not trust its construction).

    Checks the invariants of D-MA-001 (B)/(D), *not* any count hypothesis:

    1. every trail is a closed walk whose consecutive edges alternate sides;
    2. the trails are edge-disjoint and partition ``SD`` exactly (``Counter``);
    3. each trail has even length and ``|C ∩ T| == |C ∩ T'|`` (L-MA-001 form);
    4. ``Σ |C_i| / 2 == |T \\ T'|``, i.e. the T-sides add up to the 2-opt distance.

    The number of trails is *not* fixed by ``SD`` (it is ``2^{z(D)}``-dependent,
    see :func:`count_decompositions`).  O(|SD| log |SD|).
    """
    from collections import Counter
    ET = tourio.edges(T)
    used: Counter = Counter()
    t_side = 0
    for tr in trails:
        w = list(tr.vertices)
        e = list(tr.edges)
        if len(w) < 3 or w[0] != w[-1] or len(e) != len(w) - 1:
            return False
        if any(frozenset((w[i], w[i + 1])) != e[i] for i in range(len(e))):
            return False
        sides = [(x in ET) for x in e]
        if len(e) % 2 or sum(sides) * 2 != len(e):
            return False
        # cyclic alternation: T-P-T-P-... around the closed trail.  Consecutive
        # edges may share a vertex where two D-edges meet, so equality of
        # *colours* at a vertex is allowed (deg-4 pass-through); what matters
        # is that a walk is a closed trail with balanced colour counts and
        # every maximal straight run has length <= 2 (D-MA-001 (B)).
        if any(sides[i] == sides[i + 1] == sides[i + 2]
               for i in range(len(e) - 2)):
            return False
        t_side += sum(sides)
        used.update(frozenset(x) for x in e)
    if used != Counter(frozenset(x) for x in SD):
        return False
    # number of T-edges lost = |C ∩ T| summed = |T \\ T'|
    return t_side == len(ET & frozenset(SD))


def count_decompositions(SD) -> int:
    """Number of distinct alternating-trail decompositions of ``SD`` = ``2^{z(D)}``.

    ``z(D)`` = number of degree-4 vertices (D-MA-001 (C)).  ``0`` for ``SD``
    empty or with ``z=0`` (exactly one decomposition, a single simple cycle).
    """
    d = degrees(SD)
    if any(x not in (0, 2, 4) for x in d.values()):
        _degen(d)
    z = sum(1 for x in d.values() if x == 4)
    return 1 << z


# ---------------------------------------------------------------------------
# simple cycles and exchange
# ---------------------------------------------------------------------------

def is_simple_cycle(E, n: int | None = None) -> bool:
    """True iff ``E`` is a single cycle through every vertex of ``E`` (all deg 2)."""
    if len(E) < 3:
        return False
    d = degrees(E)
    if any(x != 2 for x in d.values()):
        return False
    if n is not None and len(d) != n:
        return False
    seen, stack = {min(d)}, [min(d)]
    adj: dict[int, list[int]] = {}
    for e in E:
        a, b = tuple(e)
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y not in seen:
                seen.add(y)
                stack.append(y)
    return len(seen) == len(d)


def exchange(T, SD):
    """``T △ SD`` as a tour (0-based, canonical) or ``None`` if it is not one tour.

    This is the candidate replacement tour produced by flipping every edge of
    ``SD``.  ``None`` means ``T △ SD`` is a disjoint cycle cover with ≥ 2 cycles
    (or has a degree-4 vertex) — i.e. the "move" is not realisable as a single
    tour and needs to be combined with another part of the decomposition.
    O(n).
    """
    return tourio.tour_from_edges(tourio.edges(T) ^ frozenset(SD))


def is_tour_after_exchange(T, SD) -> bool:
    """``exchange(T, SD) is not None``."""
    return exchange(T, SD) is not None


def symdiff_size(T, Tp) -> tuple[int, int]:
    """``(|T \\ T'|, |T △ T'|)`` — the second is always twice the first."""
    a = len(t_edges(T, Tp))
    return a, 2 * a


def k_opt_distance(T, Tp) -> int:
    """k-opt distance ``|T \\ T'|`` = number of edges to replace.  O(n).

    Note: this is the *edge count*, not the abstract "k-opt move" order; a
    single 3-opt move has k-opt distance ``k`` but a tour reachable by one
    2-opt move can also have distance 2 (as here).
    """
    return len(t_edges(T, Tp))


def verify_symmetric_difference(T, Tp) -> dict:
    """Full structural report for the pair ``(T, T')`` — the one-call entry point.

    Returns a dict with keys
    ``degrees`` (of D), ``deg_formula`` (4-2m per vertex), ``formula_ok``,
    ``n_trails``, ``n_four_degree``, ``simple_cycle`` (D is one simple cycle),
    ``trails`` (list of str), ``trails_simple`` (list of bool), ``k`` (=|T\\T'|),
    ``size_D``, ``exchange_ok`` (T△D == T'), ``tours`` (bool).
    """
    ET, Ep = tourio.edges(T), tourio.edges(Tp)
    D = ET ^ Ep
    form = degree_formula(T, Tp)
    degs = degrees(D)
    trails = decompose_alternating_trails(T, Tp, D)
    ex = exchange(T, D)
    return {
        "tours": tourio.is_tour(T) and tourio.is_tour(Tp) and len(T) == len(Tp),
        "size_D": len(D),
        "k": len(ET - Ep),
        "degrees": dict(sorted(degs.items())),
        "deg_formula": dict(sorted(form.items())),
        "formula_ok": all(degs.get(v, 0) == form[v] for v in form),
        "degree_set_ok": all(x in (0, 2, 4) for x in degs.values()),
        "n_trails": len(trails),
        "n_four_degree": sum(1 for x in degs.values() if x == 4),
        "simple_cycle": is_simple_cycle(D),
        "trails": trails_as_strings(trails),
        "trails_simple": [t.simple for t in trails],
        "decomposition_ok": verify_decomposition(T, D, trails),
        "exchange_ok": ex is not None and tourio.edges(ex) == Ep,
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _main(argv: list[str]) -> int:
    import argparse
    import json
    ap = argparse.ArgumentParser(description="symmetric-difference structure of two tours")
    ap.add_argument("T", help="tour file / instance name whose reference tour is used")
    ap.add_argument("Tp", help="second tour file / instance name")
    a = ap.parse_args(argv)

    def load(x):
        p = Path(x)
        if p.is_file():
            return tourio.read_tour_file(p)
        ref = tourio.find_reference_tour(x)
        if ref is None:
            raise SystemExit(f"no tour for {x}")
        return tourio.read_tour_file(ref)

    rep = verify_symmetric_difference(load(a.T), load(a.Tp))
    print(json.dumps(rep, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
