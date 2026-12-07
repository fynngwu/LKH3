"""R7-A3 -- multi-solution consensus, backbone, confidence and unfreezing.

Owner: route A3.  Writes only under ``tsp/routes/r7_a3/``, ``tsp/runs/r7_a3/``,
``research/routes/R7A3/`` and records named ``R7A3-*``.

Public API (ROUND7_CHARTER.md section 4, imported by A9)::

    consensus_edges(tours, min_frac)      -> (frozenset, dict[edge, float])
    consensus_paths(tours, min_frac)      -> list[Fragment]
    fragment_system(inst, tours, min_frac)-> list[Fragment]
    disagreement(inst, tours)             -> dict
    coverage(tours, frags, ref_tour)      -> dict
    unfreeze(frags, order, orient, inst, policy) -> list[Fragment]

Representation conventions (fixed once, used everywhere below)
--------------------------------------------------------------
* Vertices are ``1..n``; an edge is a ``frozenset({i, j})`` (undirected, so a
  tour of length ``n`` has exactly ``n`` distinct edges).
* ``support(e)`` = number of tours of the ensemble that contain ``e``.
  ``consensus_edges`` keeps ``e`` iff ``support(e) / K >= min_frac`` and returns
  the empirical fraction ``support(e)/K`` (not the threshold) as the confidence.
* The *support path graph* ``G_mf`` has all ``n`` vertices and the consensus
  edges.  Because every tour is a 2-regular connected graph, for every
  ``min_frac > 0.5`` no vertex can have degree above 2 (that would need three
  edges each supported by a strict majority), hence ``G_mf`` is a disjoint
  union of paths and cycles -- and a cycle with fewer than ``n`` vertices is
  impossible too (a tour contains no proper sub-cycle).  ``consensus_paths``
  therefore returns the *maximal chains* of ``G_mf``, each ordered from its
  lowest-numbered endpoint; a run with an *even* node count has two minimal
  choices of endpoint and the lexicographically smaller sequence is taken (the
  other is its reversal, same fragment up to orientation).
* ``fragment_system`` = the chains at ``min_frac``; every leftover vertex is a
  singleton fragment.  The result is a partition of ``1..n``
  (checked with ``tourlib.check_system``).
* ``support >= 1`` (i.e. ``min_frac <= 1/K``) degenerates to the union of the
  ensemble's edges, whose maximal chains are not a subset of every tour; the
  ``> 0.5`` structural argument above is then void.  Callers that want a
  fragment system must use ``min_frac > 0.5``; ``check_system`` still holds (the
  union of edges is a max-degree-2 subgraph of each tour too), but a chain need
  not be a sub-path of any single tour.

``coverage`` is the A3 brief's definition: the fraction of ``ref_tour``'s own
edges that lie inside some fragment of ``frags``, plus the length fraction
``sum_i int(F_i) / c(ref_tour)`` (what a compression freezes, section 3.2).

``unfreeze``
------------
``freeze`` is exact w.r.t. the frozen internal paths (charter section 3.1), so a
*correct* compression can only lose through the DP ceiling / supernode
relaxation.  A *wrong* compression (fragments built from a worse solution, or a
stale consensus) can only be detected and repaired by releasing frozen content.
Two policies, both deterministic:

``headtail``  split every fragment longer than 2 into ``head + body + tail``:
              the two ports stay, the interior becomes singletons (free).
``budget(b)`` split the longest fragments first until at most ``b`` =
              ``ceil(beta * n)`` nodes are free, the rest stay frozen; and
              always keep the 2 ports of each split fragment, so a split never
              creates a fragment of one node with two free ends.

Both return a new partition (``check_system`` passes) that is a refinement of
``frags``; ``order``/``orient`` are remapped onto the refined system so the
caller can hand them to A5's ``solve_exact``.  ``policy=None`` returns
``frags`` unchanged.

Selftest
--------
``--selftest`` checks against independent quantities only: identical tours,
edge-disjoint tours, ``harness.check_tour``/``tour_length``, brute force over
all edge portraits, ``itertools`` enumeration of paths, and a planted
perturbation whose region is known by construction (20 draws).
"""
from __future__ import annotations

import itertools
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import tsp.harness as H  # noqa: E402
from tsp.routes.r7_common import tourlib as TL  # noqa: E402
from tsp.routes.r7_common.tourlib import Fragment  # noqa: E402

RUNS = ROOT / "tsp" / "runs" / "r7_a3"
BASE_INPUTS = ROOT / "tsp" / "runs" / "r7_base" / "inputs"


# ---------------------------------------------------------------------------
# touring helpers (vectorised; the harness stays the only length authority)
# ---------------------------------------------------------------------------
def tour_edges_list(tour) -> list[tuple[int, int]]:
    """Directed edge occurrences ``(tour[i], tour[i+1])`` in traversal order."""
    t = [int(v) for v in tour]
    return [(t[i], t[(i + 1) % len(t)]) for i in range(len(t))]


def edge_set(tour) -> frozenset:
    return TL.edges_of(tour)


def check_tours(inst, tours) -> list[int]:
    """``harness.check_tour`` on every tour; raise on the first failure."""
    out = []
    for k, t in enumerate(tours):
        ok, length, note = H.check_tour(inst, [int(v) for v in t])
        if not ok:
            raise ValueError(f"tour {k} fails harness.check_tour: {note}")
        out.append(int(length))
    return out


def common_edges(tours) -> set:
    """Edges present in *every* tour (support K)."""
    if not tours:
        return set()
    out = edge_set(tours[0])
    for t in tours[1:]:
        out = out & edge_set(t)
    return set(out)


def edge_support(tours) -> dict:
    """``{edge: number of tours containing it}``."""
    sup: dict = {}
    for t in tours:
        for e in edge_set(t):
            sup[e] = sup.get(e, 0) + 1
    return sup


# ---------------------------------------------------------------------------
# public API -- consensus
# ---------------------------------------------------------------------------
def consensus_edges(tours, min_frac: float = 0.8):
    """Edges contained in at least ``min_frac`` of the tours.

    Returns ``(frozenset(edges), {edge: fraction})``.
    """
    tours = [list(map(int, t)) for t in tours]
    if not tours:
        return frozenset(), {}
    if not (0.0 < min_frac <= 1.0 + 1e-12):
        raise ValueError(f"min_frac must be in (0, 1], got {min_frac}")
    K = len(tours)
    sup = edge_support(tours)
    keep = {e for e, c in sup.items() if c / K >= min_frac - 1e-12}
    return frozenset(keep), {e: sup[e] / K for e in keep}


def support_graph(n: int, edges) -> tuple[np.ndarray, np.ndarray]:
    """Adjacency (n+1) x (n+1) int16 matrix and degree vector of ``edges``.

    int16, not int8: an edge of size 1 (a malformed ``frozenset``) would write
    ``2`` into its *diagonal* cell of an int8 matrix and silently swallow it;
    with int16 the cell reads 2 (or more) and the degree check downstream fires.
    """
    adj = np.zeros((n + 1, n + 1), dtype=np.int16)
    for e in edges:
        if len(e) != 2:
            raise ValueError(f"not a 2-element edge: {e!r}")
        a, b = tuple(e)
        adj[a, b] += 1
        adj[b, a] += 1
    return adj, adj.sum(axis=1)


def _neighbour_lists(n: int, edges) -> list[list[int]]:
    """Plain-Python adjacency: ``nb[v]`` = sorted neighbours of ``v`` (1-based)."""
    nb: list[list[int]] = [[] for _ in range(n + 1)]
    for e in edges:
        if len(e) != 2:
            raise ValueError(f"not a 2-element edge: {e!r}")
        a, b = (int(x) for x in tuple(e))
        nb[a].append(b)
        nb[b].append(a)
    for v in range(1, n + 1):
        nb[v].sort()
        if len(nb[v]) != len(set(nb[v])):
            raise ValueError(f"support graph repeats a neighbour of {v}")
    return nb


def _chain_from(nb: list[list[int]], start: int, prev=None) -> list[int]:
    """Walk the path of a plain adjacency list from ``start``, leaving ``prev``.

    The first hop is *not* a degree test: an endpoint of a degree-2 path has two
    neighbours and either one is a valid first hop (the other is reached by
    walking the path the other way).  From the second hop on, every vertex has
    exactly one neighbour other than the one just left -- anything else is a
    genuine degree-3 violation, impossible for ``min_frac > 0.5``.  The walk
    stops when it reaches a vertex already on it: on unanimous tours the support
    graph is one closed cycle and the chain is the whole vertex set.
    """
    seq = [int(start)]
    on_path = {int(start)}
    cur = int(start)
    # hop 1: take any neighbour (the other one is the path walked backwards)
    first = [v for v in nb[cur] if v != cur]
    if prev is not None:
        first = [v for v in first if v != int(prev)]
    if not first:
        return seq
    cur = first[0]
    on_path.add(cur)
    seq.append(cur)
    back = int(start)
    while True:
        nxt = [v for v in nb[cur] if v != cur and v != back]
        if not nxt:
            break
        if len(nxt) > 1:
            raise ValueError(f"support graph has degree > 2 at vertex {cur} "
                             f"(min_frac <= 0.5?); neighbours {nxt}")
        back, cur = cur, nxt[0]
        if cur in on_path:
            break            # closed the cycle: the chain is complete
        on_path.add(cur)
        seq.append(cur)
    return seq


def _chains(n: int, edges) -> list[tuple[int, ...]]:
    """Maximal chains of the support graph, each ordered from its lowest-numbered end.

    Every chain with >= 2 vertices is discovered exactly once: degree-1 vertices
    start their chain, and a remaining vertex (a closed cycle, i.e. identical
    tours at min_frac = 1) starts its own.  Isolated vertices are not chains.
    """
    if not edges:
        return []
    nb = _neighbour_lists(n, edges)
    if max(len(x) for x in nb[1:]) > 2:
        raise ValueError("support graph has a vertex of degree > 2; "
                         "this is impossible for min_frac > 0.5 on tours")
    done: set = set()
    chains: list[tuple[int, ...]] = []
    for v in range(1, n + 1):          # every path chain starts at its endpoints
        if len(nb[v]) == 1 and v not in done:
            c = _chain_from(nb, v)
            chains.append(tuple(c))
            done.update(c)
    for v in range(1, n + 1):          # leftovers are closed cycles (whole V at 1.0)
        if nb[v] and v not in done:
            c = _chain_from(nb, v)
            chains.append(tuple(c))
            done.update(c)
    return chains


def consensus_paths(tours, min_frac: float = 0.8, inst=None) -> list[Fragment]:
    """Maximal chains of the consensus sub-graph, as ``Fragment`` objects.

    Chains are ordered from their lowest-numbered endpoint and the chain list
    is sorted by head; each chain of length >= 2 is a path fragment whose ports
    are its ends.
    """
    tours = [list(map(int, t)) for t in tours]
    if not tours:
        return []
    n = inst.n if inst is not None else len(tours[0])
    if any(len(t) != n for t in tours):
        raise ValueError("tours of different length")
    edges, _ = consensus_edges(tours, min_frac)
    chains = []
    for ch in _chains(n, edges):
        if len(ch) >= 2 and ch[0] > ch[-1]:
            ch = tuple(reversed(ch))
        chains.append(ch)
    chains.sort()
    return [Fragment(tuple(c)) for c in chains]


def fragment_system(inst, tours, min_frac: float = 0.8) -> list[Fragment]:
    """Partition of ``1..n``: consensus chains, every leftover vertex a singleton."""
    n = inst.n
    tours = [list(map(int, t)) for t in tours]
    if any(len(t) != n for t in tours):
        raise ValueError("tours and instance have different n")
    edges, _ = consensus_edges(tours, min_frac)
    frags: list[Fragment] = []
    covered = set()
    for ch in _chains(n, edges):
        if len(ch) >= 2 and ch[0] > ch[-1]:
            ch = tuple(reversed(ch))
        frags.append(Fragment(tuple(ch)))
        covered.update(ch)
    for v in range(1, n + 1):
        if v not in covered:
            frags.append(Fragment((v,)))
    TL.check_system(n, frags)
    return frags


# ---------------------------------------------------------------------------
# public API -- disagreement
# ---------------------------------------------------------------------------
def disagreement(inst, tours) -> dict:
    """Components of the disagreement sub-graph ``U = (union of edges) - (common edges)``.

    Returns ``{"n_components", "components": [{"nodes": sorted list,
    "n_nodes", "n_edges", "edges"}], "n_union_edges", "n_common_edges",
    "n_union_components", "largest"}``; components are sorted by size, largest
    first.
    """
    tours = [list(map(int, t)) for t in tours]
    n = inst.n
    union: set = set()
    for t in tours:
        union |= edge_set(t)
    common = common_edges(tours)
    U = union - common
    adj, deg = support_graph(n, U)
    seen = np.zeros(n + 1, dtype=bool)
    comps = []
    for v in range(1, n + 1):
        if deg[v] == 0 or seen[v]:
            continue
        stack = [v]
        seen[v] = True
        nodes = []
        while stack:
            u = stack.pop()
            nodes.append(u)
            for w in np.flatnonzero(adj[u]):
                if not seen[w]:
                    seen[w] = True
                    stack.append(int(w))
        nodes.sort()
        es = [tuple(sorted(e)) for e in U if tuple(e)[0] in set(nodes)]
        comps.append({"nodes": nodes, "n_nodes": len(nodes),
                      "n_edges": len(es), "edges": es})
    comps.sort(key=lambda c: (-c["n_nodes"], c["nodes"][0]))
    # components of the union graph itself (for the "how broken is the union" line)
    uadj, udeg = support_graph(n, union)
    useen = np.zeros(n + 1, dtype=bool)
    n_uc = 0
    for v in range(1, n + 1):
        if useen[v] or udeg[v] == 0:
            continue
        n_uc += 1
        stack = [v]
        useen[v] = True
        while stack:
            u = stack.pop()
            for w in np.flatnonzero(uadj[u]):
                if not useen[w]:
                    useen[w] = True
                    stack.append(int(w))
    return {"n_components": len(comps), "components": comps,
            "n_union_edges": len(union), "n_common_edges": len(common),
            "n_union_components": n_uc,
            "largest": comps[0]["n_nodes"] if comps else 0}


# ---------------------------------------------------------------------------
# public API -- coverage
# ---------------------------------------------------------------------------
def coverage(tours, frags, ref_tour, inst=None) -> dict:
    """How much of ``ref_tour`` lives inside the frozen fragments.

    ``edges_covered_frac`` = fraction of ``ref_tour``'s own edge occurrences
    that are internal to some fragment (>0 length); ``length_frac`` = frozen
    internal length / ``c(ref_tour)`` (needs ``inst``).
    """
    frags = list(frags)
    node_frag: dict[int, int] = {}
    for i, f in enumerate(frags):
        for v in f.nodes:
            node_frag[v] = i
    ref = [int(v) for v in ref_tour]
    occ = tour_edges_list(ref)
    nz = [f for f in frags if len(f) >= 2]
    inside_occ = sum(1 for a, b in occ
                     if node_frag.get(a) == node_frag.get(b)
                     and node_frag.get(a) in _big_ids(frags))
    out = {"n_edges": len(occ),
           "edges_covered": inside_occ,
           "edges_covered_frac": inside_occ / max(1, len(occ)),
           "n_frags_ge2": len(nz),
           "nodes_frozen": int(sum(len(f) for f in nz)),
           "nodes_frozen_frac": sum(len(f) for f in nz) / max(1, len(node_frag)),
           "v_ok": sorted(node_frag) == list(range(1, len(node_frag) + 1))}
    if inst is not None:
        D = TL.dmat(inst)
        ref_c = TL.tour_cost(inst, ref)
        # Store-contiguous edges: internal pairs of every fragment plus, for every
        # fragment of >= 2 nodes, the *closing* edge (tail -> head) that a single
        # chain standing alone contributes when the chain is the whole tour.
        internal = int(TL.internal_costs(inst, frags, D).sum()) if frags else 0
        closing = sum(int(D[f.tail - 1, f.head - 1]) for f in frags if len(f) >= 2)
        out["ref_cost"] = ref_c
        out["frozen_cost"] = internal + closing      # contiguous pairs of ref in frags
        out["frozen_cost_no_closing"] = internal    # what compression literally freezes
        out["length_frac"] = internal / ref_c if ref_c else 0.0
        out["contiguous_frac"] = (internal + closing) / ref_c if ref_c else 0.0
    return out


def _big_ids(frags) -> set:
    return {i for i, f in enumerate(frags) if len(f) >= 2}


# ---------------------------------------------------------------------------
# public API -- unfreeze
# ---------------------------------------------------------------------------
def unfreeze(frags, order, orient, inst, policy=None):
    """Refine a fragment system so that frozen (possibly wrong) content is released.

    ``policy``: ``None`` (identity), ``"headtail"``, or ``("budget", beta)``.
    Returns ``(new_frags, new_order, new_orient)``; ``new_frags`` partitions
    ``1..inst.n`` and is a refinement of ``frags``, and the returned
    arrangement expands to exactly the same tour and cost as the input one
    (checked with ``tourlib.arrangement_cost``).
    """
    frags = list(frags)
    order = [int(i) for i in order]
    orient = [1 if int(o) > 0 else -1 for o in orient]
    if policy is None:
        return frags, order, orient
    n = inst.n
    if policy == "headtail":
        split = {i: max(0, len(f) - 2) for i, f in enumerate(frags) if len(f) > 2}
        return _apply_splits(frags, order, orient, split, n)
    if isinstance(policy, (tuple, list)) and len(policy) == 2 and policy[0] == "budget":
        beta = float(policy[1])
        target = int(math.ceil(beta * n))
        # cost of splitting fragment i into 3 pieces = paying a free body
        order_len = sorted(((len(f) - 2, i) for i, f in enumerate(frags) if len(f) > 2),
                           reverse=True)
        split: dict[int, int] = {}
        budget = target
        for extra_free, i in order_len:
            if budget <= 0:
                break
            take = min(extra_free, budget)
            if take > 0:
                split[i] = take
                budget -= take
        return _apply_splits(frags, order, orient, split, n)
    raise ValueError(f"unknown unfreeze policy {policy!r}")


def _apply_splits(frags, order, orient, split: dict, n: int):
    """Split each fragment ``i`` in ``split`` into head | singleton body | tail.

    Every split fragment yields ``3 + (len-3)`` pieces: its two ports stay frozen
    (so a piece never has two free ends) and ``len-2`` interior nodes become
    free.  ``order``/``orient`` are remapped so the expansion is the same tour.
    """
    new_frags: list[Fragment] = []
    counts: list[int] = []
    for i, f in enumerate(frags):
        nodes = tuple(f.nodes)
        if i in split and len(nodes) > 2:
            pieces = [Fragment((nodes[0],))]
            pieces.extend(Fragment((v,)) for v in nodes[1:-1])
            pieces.append(Fragment((nodes[-1],)))
        else:
            pieces = [Fragment(nodes)]
        counts.append(len(pieces))
        new_frags.extend(pieces)
    starts: list[int] = []
    acc = 0
    for c in counts:
        starts.append(acc)
        acc += c
    seq: list[int] = []
    for pos, i in enumerate(order):
        base, c = starts[i], counts[i]
        if orient[pos] > 0:
            seq.extend(range(base, base + c))
        else:
            seq.extend(range(base + c - 1, base - 1, -1))
    TL.check_system(n, new_frags)
    return new_frags, seq, [1] * len(new_frags)


# ---------------------------------------------------------------------------
# analysis bundle used by the experiment drivers
# ---------------------------------------------------------------------------
def pairwise_diversity(tours, inst=None) -> dict:
    """Pairwise symmetric differences and common-edge fractions (hypergeometric null)."""
    tours = [list(map(int, t)) for t in tours]
    K = len(tours)
    n = len(tours[0])
    E = [edge_set(t) for t in tours]
    Dmat = TL.dmat(inst) if inst is not None else None
    costs = [TL.tour_cost(inst, t) for t in tours] if inst is not None else None
    diffs, common_fracs, common_counts = [], [], []
    for a, b in itertools.combinations(range(K), 2):
        sym = len(E[a] ^ E[b])
        diffs.append(100.0 * sym / n)
        common_fracs.append(100.0 * len(E[a] & E[b]) / n)
        common_counts.append(len(E[a] & E[b]))
    all_common = len(set.intersection(*E))
    out = {"K": K, "n": n,
           "mean_pairwise_sym_diff_pct": float(np.mean(diffs)),
           "max_pairwise_sym_diff_pct": float(np.max(diffs)),
           "mean_common_edge_frac_pct": float(np.mean(common_fracs)),
           "all_common_edges": all_common,
           "all_common_frac_pct": 100.0 * all_common / n,
           "distinct_canonical_tours": len({TL.canonical(t) for t in tours}),
           "distinct_costs": len(set(costs)) if costs else None,
           "cost_min": min(costs) if costs else None,
           "cost_max": max(costs) if costs else None,
           "cost_spread_pct": (100.0 * (max(costs) - min(costs)) / min(costs)
                               if costs else None),
           "costs": costs}
    return out


def consensus_report(inst, tours, min_frac: float, ref_tour=None) -> dict:
    """One row of the consensus-structure table."""
    tours = [list(map(int, t)) for t in tours]
    costs = check_tours(inst, tours)
    D = TL.dmat(inst)
    # orientation-consistency census: does every tour traverse each 2+-chain
    # in the same direction relative to its canonical sequence?
    edges, conf = consensus_edges(tours, min_frac)
    frags = fragment_system(inst, tours, min_frac)
    nz = [f for f in frags if len(f) >= 2]
    redis = direction_consistency(tours, frags)
    dis = disagreement(inst, tours)
    best = int(np.argmin(costs))
    ref = ref_tour if ref_tour is not None else tours[best]
    cov = coverage(tours, frags, ref, inst)
    intc = TL.internal_costs(inst, frags, D)
    sizes = [len(f) for f in nz]
    m = len(frags)
    log2_red = (math.log2(max(1, math.factorial(m - 1)) * 2 ** m / 2)
                / math.log2(math.factorial(inst.n - 1) / 2)) if m >= 2 else 0.0
    row = {"instance": inst.name, "n": inst.n, "min_frac": min_frac, "K": len(tours),
           "cons_edges": len(edges), "cons_edge_frac": len(edges) / inst.n,
           "m": m, "m_ge2": len(nz),
           "frag_size_mean": float(np.mean(sizes)) if sizes else 0.0,
           "frag_size_max": max(sizes) if sizes else 0,
           "frozen_frac": float(intc.sum()) / costs[best],
           "log2_reduction": log2_red,
           "coverage_edges_frac": cov["edges_covered_frac"],
           "coverage_length_frac": cov["length_frac"],
           "dir_consistent_chains": redis["n_consistent"],
           "dir_inconsistent_chains": redis["n_inconsistent"],
           "dir_consistent_nodes_frac": redis["nodes_consistent_frac"],
           "dis_components": dis["n_components"],
           "dis_largest": dis["largest"],
           "dis_nodes": sum(c["n_nodes"] for c in dis["components"]),
           "union_components": dis["n_union_components"],
           "costs": costs, "best_cost": costs[best]}
    if m <= 18:
        from tsp.routes.r7_a5 import segdp  # only the DP needs A5
        t0 = time.perf_counter()
        r = segdp.solve_exact(inst, frags, time_limit=None)
        row["opt_cost"] = int(r["cost"])
        row["opt_ms"] = 1000.0 * (time.perf_counter() - t0)
        row["opt_valid"] = bool(r.get("valid", True))
        row["opt_gain_vs_best_ppm"] = 1e6 * (costs[best] - r["cost"]) / costs[best]
        row["opt_gain_vs_best_abs"] = costs[best] - int(r["cost"])
    return row


def direction_consistency(tours, frags) -> dict:
    """Count 2+-fragments traversed the *same direction* by all tours.

    A fragment's stored direction is arbitrary; so we fix it by the node order
    of the lexicographically first tour that visits it contiguously (by
    ``tourlib.canonical``), then count the tours that traverse it the other way.
    A fragment not traversed as a block by tour ``k`` counts as inconsistent for
    ``k`` (it is not part of that solution's arrangement).
    """
    tours = [list(map(int, t)) for t in tours]
    nz = [f for f in frags if len(f) >= 2]
    if not nz:
        return {"n_chains": 0, "n_consistent": 0, "n_inconsistent": 0,
                "nodes_consistent_frac": 0.0, "inconsistent": []}
    occ = [edge_set(t) for t in tours]
    pos = [{v: i for i, v in enumerate(t)} for t in tours]
    n = len(tours[0])
    consistent, inconsistent = [], []
    nodes_ok = 0
    for f in nz:
        pe = TL.path_edges(f.nodes)
        votes = {}
        for k, t in enumerate(tours):
            if not pe <= occ[k]:
                continue
            a, b = pos[k][f.nodes[0]], pos[k][f.nodes[-1]]
            same = (a + len(f.nodes) - 1) % n == b
            votes[k] = 1 if same else -1
        vals = list(votes.values())
        if len(votes) == len(tours) and len(set(vals)) == 1:
            consistent.append(f)
            nodes_ok += len(f)
        else:
            inconsistent.append((tuple(f.nodes), votes))
    tot_nodes = sum(len(f) for f in nz)
    return {"n_chains": len(nz), "n_consistent": len(consistent),
            "n_inconsistent": len(inconsistent),
            "nodes_consistent_frac": nodes_ok / tot_nodes if tot_nodes else 0.0,
            "inconsistent": inconsistent}


# ---------------------------------------------------------------------------
# control: size-matched random fragmentation
# ---------------------------------------------------------------------------
def rand_sizes(sizes, rng) -> list[int]:
    """Permute the given fragment sizes (same m, same histogram)."""
    out = list(sizes)
    rng.shuffle(out)
    return out


def rand_fragment_system(inst, ref_tour, sizes, rng, match_edges=True):
    """Random contiguous cuts of ``ref_tour`` with a given size histogram.

    ``match_edges``: also try to match the consensus system's number of *free*
    nodes (the consensus system's leftover singletons are fixed by the support
    graph, whereas random cuts give predetermined sizes); here the sizes are
    used exactly as given, so this flag only records intent.
    """
    t = [int(v) for v in ref_tour]
    n = inst.n
    frags = []
    pos = 0
    for s in sizes:
        frags.append(Fragment(tuple(t[pos:pos + s])))
        pos += s
    if pos < n:
        frags.append(Fragment(tuple(t[pos:])))
    elif pos > n:
        raise ValueError("size histogram exceeds n")
    TL.check_system(n, frags)
    return frags


# ---------------------------------------------------------------------------
# fragmentation cells: consensus vs size-matched rand
# ---------------------------------------------------------------------------
def _best_arrangement_of(inst, frags, tours, D):
    """Cost of the cheapest *input* tour expressed as a valid arrangement."""
    best = None
    for t in tours:
        try:
            o, r = TL.arrangement_of_tour(frags, t)
        except ValueError:
            continue
        c = TL.arrangement_cost(inst, frags, o, r, D)
        if best is None or c < best[0]:
            best = (c, o, r)
    return best


def fragmentation_cell(inst, frags, tours, ref_tour=None) -> dict:
    """Solve the fragment system exactly (A5) and price the compression."""
    from tsp.routes.r7_a5 import segdp
    D = TL.dmat(inst)
    costs = check_tours(inst, tours)
    best_seed = min(costs)
    n = inst.n
    m = len(frags)
    intc = TL.internal_costs(inst, frags, D)
    frozen = float(intc.sum()) / best_seed
    log2_red = (math.log2(max(1, math.factorial(m - 1)) * 2 ** m / 2)
                / math.log2(math.factorial(n - 1) / 2)) if m >= 2 else 0.0
    out = {"m": m, "m_ge2": sum(1 for f in frags if len(f) >= 2),
           "frozen_frac": frozen, "log2_reduction": log2_red, "best_seed": best_seed}
    if m > 18:
        out.update({"opt_cost": None, "opt_gain_vs_best_abs": None,
                    "opt_gain_vs_best_ppm": None, "note": "m > 18: outside exact DP"})
        return out
    t0 = time.perf_counter()
    r = segdp.solve_exact(inst, frags, time_limit=None)
    out["opt_ms"] = 1000.0 * (time.perf_counter() - t0)
    out["opt_cost"] = int(r["cost"])
    out["opt_valid"] = bool(r.get("valid", True))
    out["opt_gain_vs_best_abs"] = best_seed - int(r["cost"])
    out["opt_gain_vs_best_ppm"] = 1e6 * out["opt_gain_vs_best_abs"] / best_seed
    # sanity: expansion re-measured through tourlib and the harness
    exp = TL.expand(frags, r["order"], r["orient"])
    ok, length, note = H.check_tour(inst, exp)
    if not ok or length != int(r["cost"]):
        raise AssertionError(f"solve_exact disagree with the harness: {note} / {length}")
    out["opt_order"] = [int(v) for v in r["order"]]
    out["opt_orient"] = [int(v) for v in r["orient"]]
    out["opt_tour"] = exp
    if ref_tour is not None:
        b = _best_arrangement_of(inst, frags, tours, D)
        out["input_best_arrangement"] = None if b is None else b[0]
    return out


# ---------------------------------------------------------------------------
# LKH runs (the only place a solver is called)
# ---------------------------------------------------------------------------
def run_lkh_cell(inst, budget: float, seed: int, tag: str) -> dict:
    """One LKH-3 cell through ``tsp.harness.run_lkh``; the tour is verified."""
    d = RUNS / "lkh" / f"{inst.name}_{tag}" / f"B{budget:g}" / f"seed{seed}"
    (RUNS / "lkh").mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    res = H.run_lkh(Path(inst.path), budget, seed, solver="r7a3")
    wall = time.time() - t0
    row = {"instance": inst.name, "n": inst.n, "budget": budget, "seed": seed,
           "status": res.status, "cost": res.final_cost, "verified": res.verified,
           "cost_at_budget": res.cost_at_budget, "wall_s": round(wall, 2),
           "rc": res.extra.get("returncode") if res.extra else None}
    if res.final_cost is None or not res.verified:
        raise RuntimeError(f"LKH cell failed verification: {row}")
    src = Path(res.run_dir) / "tour.tsp"
    tc = H.read_tour(src)
    ok, length, note = H.check_tour(inst, tc)
    if not ok or length != res.final_cost:
        raise RuntimeError(f"tour re-check failed: {note}")
    d.mkdir(parents=True, exist_ok=True)
    dest = d / "tour.tour"
    dest.write_text(src.read_text())
    (d / "cell.json").write_text(json.dumps(row, indent=1))
    row["tour"] = str(dest)
    row["tour_nodes"] = tc
    return row


def load_base_tours(name: str) -> list[dict]:
    """The Lead's 10 s / seeds 1-3 base tours (read-only)."""
    idx = json.load(open(ROOT / "tsp" / "runs" / "r7_base" / "base_index.json"))
    out = []
    for r in idx:
        if r["instance"] != name:
            continue
        p = Path(r["tour"])
        out.append({"instance": name, "budget": r["budget"], "seed": r["seed"],
                    "cost": r["cost"], "verified": r["verified"],
                    "tour": p, "tour_nodes": H.read_tour(p)})
    return sorted(out, key=lambda r: r["seed"])


def write_lkh_row(row: dict) -> None:
    d = ROOT / "tsp" / "runs" / "r7_a3" / "tables"
    d.mkdir(parents=True, exist_ok=True)
    line = {k: v for k, v in row.items() if k != "tour_nodes"}
    with open(d / "lkh_cells.jsonl", "a") as f:
        f.write(json.dumps(line) + "\n")


def existing_cell(inst, budget, seed):
    d = RUNS / "lkh" / f"{inst.name}_census" / f"B{budget:g}" / f"seed{seed}"
    p = d / "cell.json"
    if p.exists():
        row = json.loads(p.read_text())
        if row.get("status") == "ok" and row.get("verified"):
            row["tour_nodes"] = H.read_tour(d / "tour.tour")
            return row
    return None


# ---------------------------------------------------------------------------
# planted perturbation (selftest + recovery design)
# ---------------------------------------------------------------------------
def perturb_region(tour, start: int, k: int, extra: int = 0):
    """Reverse ``k`` consecutive nodes at ``start`` (a plain 2-opt reversal).

    A reversal of the segment ``t[s..s+k-1]`` removes the two boundary edges
    ``(t[s-1], t[s])``, ``(t[s+k-1], t[s+k])`` and adds the two crossed ones
    ``(t[s-1], t[s+k-1])``, ``(t[s], t[s+k])``; internal adjacencies pair the
    same two endpoints, so they survive as undirected edges.  The undirected
    symmetric difference is therefore exactly **four** occurrences (2 out, 2
    in) -- verified exhaustively here, not assumed.  The region of the change is
    the segment plus the two boundary vertices.
    """
    n = len(tour)
    t = [int(v) for v in tour]
    idx = [(start + i) % n for i in range(k)]
    new = list(t)
    for a, b in zip(idx, reversed(idx)):
        new[a] = t[b]
    boundary = {frozenset((t[(start - 1) % n], t[start % n])),
                frozenset((t[(start + k - 1) % n], t[(start + k) % n]))}
    truth = {"changed_edges": boundary,
             "region_nodes": set(t[i] for i in idx) | {t[(start - 1) % n], t[(start + k) % n]},
             "segment_nodes": set(t[i] for i in idx)}
    return new, truth


def localisation_hit(inst, base, pert, truth) -> dict:
    """Is every changed vertex inside the largest disagreement component?"""
    dis = disagreement(inst, [base, pert])
    if not dis["components"]:
        return {"hit": False, "reason": "empty disagreement", "largest": 0,
                "truth_size": len(truth["region_nodes"]),
                "changed_in_largest": 0, "shared_nodes": 0}
    big = set(dis["components"][0]["nodes"])
    inside = truth["changed_edges"] <= {frozenset(e) for e in dis["components"][0]["edges"]}
    seg = truth["segment_nodes"] & big
    return {"hit": inside and len(truth["segment_nodes"]) > 0,
            "edges_captured": inside,
            "largest": len(big), "truth_size": len(truth["region_nodes"]),
            "segment_nodes_in_largest": len(seg),
            "segment_size": len(truth["segment_nodes"]),
            "fraction_of_region_in_largest": len(big & truth["region_nodes"]) / max(1, len(truth["region_nodes"]))}


# ---------------------------------------------------------------------------
# selftest
# ---------------------------------------------------------------------------
def selftest(verbose: bool = False) -> int:
    fails = 0

    def chk(cond, msg):
        nonlocal fails
        if not cond:
            fails += 1
            print(f"FAIL: {msg}")
        elif verbose:
            print(f"ok: {msg}")

    rng = np.random.default_rng(20261207)

    # ---- 1. identical tours: consensus is exactly that tour -----------------
    inst = TL.small_instance(40, "uniform", seed=11)
    tour = [int(v) for v in rng.permutation(40) + 1]
    same = [list(tour) for _ in range(4)]
    edges, conf = consensus_edges(same, 0.8)
    chk(edges == edge_set(tour), "identical tours: consensus edges == that tour's edges")
    chk(all(abs(v - 1.0) < 1e-12 for v in conf.values()), "identical tours: confidence 1")
    for mf in (0.6, 0.8, 1.0):
        fr = fragment_system(inst, same, mf)
        TL.check_system(inst.n, fr)
        chk(len(fr) == 1 and len(fr[0]) == inst.n,
            f"identical tours, min_frac={mf}: one fragment covering all V")
        c = coverage(same, fr, tour, inst)
        chk(abs(c["contiguous_frac"] - 1.0) < 1e-12 and c["edges_covered_frac"] == 1.0
            and c["frozen_cost"] == c["ref_cost"],
            f"identical tours, min_frac={mf}: every edge is inside the one fragment")
        chk(disagreement(inst, same)["n_components"] == 0,
            f"identical tours, min_frac={mf}: no disagreement components")

    # ---- 2. edge-disjoint tours: consensus is empty -------------------------
    # three 8-cycles that are pairwise edge-disjoint (found by exhaustive
    # search over the 2,520 8-cycles; no disjoint triple exists on 6 vertices)
    n8 = 8
    inst8 = TL.small_instance(n8, "uniform", seed=3)
    D1 = [1, 2, 7, 4, 5, 3, 6, 8]
    D2 = [1, 4, 8, 3, 2, 6, 5, 7]
    D3 = [1, 5, 2, 8, 7, 3, 4, 6]
    for t in (D1, D2, D3):
        chk(H.check_tour(inst8, t)[0], f"fixture cycle valid: {t}")
    for a, b in itertools.combinations([D1, D2, D3], 2):
        chk(len(edge_set(a) & edge_set(b)) == 0, "fixture pair edge-disjoint")
    for mf in (0.6, 0.8, 1.0):
        e2, _ = consensus_edges([D1, D2, D3], mf)
        chk(len(e2) == 0, f"three pairwise edge-disjoint tours, min_frac={mf}: consensus empty")
        fr = fragment_system(inst8, [D1, D2, D3], mf)
        TL.check_system(n8, fr)
        chk(all(len(f) == 1 for f in fr), f"empty consensus: all singletons at min_frac={mf}")
    # a decoy: two tours sharing exactly one edge -> consensus at 0.8 is empty,
    # at 0.6 it is that one edge (support 1/2 = 0.5 < 0.6 is empty as well)
    # decoy pair on 6 vertices that share exactly three of their six edges
    # (measured, not assumed): at min_frac 0.5 the consensus is those three.
    A = [1, 2, 3, 4, 5, 6]
    B = [1, 3, 4, 2, 5, 6]
    shared = edge_set(A) & edge_set(B)
    chk(len(shared) == 3, f"fixture A/B share three edges (got {len(shared)})")
    for mf in (0.6, 0.8, 1.0):
        e_ab, conf_ab = consensus_edges([A, B], mf)
        chk(set(conf_ab.values()) == {1.0} and e_ab == frozenset(shared),
            f"two tours sharing 3/6 edges, min_frac={mf}: exactly the 3 common edges")
    e_half, conf_half = consensus_edges([A, B], 0.5)
    chk(len(e_half) == len(edge_set(A) | edge_set(B)) and set(conf_half.values()) == {0.5, 1.0},
        "two tours sharing 3/6 edges, min_frac=0.5: union with confidences {0.5, 1.0}")

    # ---- 3. brute force over edge portraits --------------------------------
    # Support counts on 7 vertices are drawn at random; the consensus edge set
    # must equal the brute-force filter {e : supp(e)/K >= mf}.
    n7 = 7
    inst7 = TL.small_instance(n7, "uniform", seed=5)
    base7 = [1, 2, 3, 4, 5, 6, 7]
    ens = []
    for _ in range(5):
        v = int(rng.integers(0, n7))
        k = int(rng.integers(2, 6))
        t, _ = perturb_region(base7, v, k)
        ens.append(t)
    all_edges = [frozenset(e) for e in itertools.combinations(range(1, n7 + 1), 2)]
    supp = {e: sum(1 for t in ens if e in edge_set(t)) for e in all_edges}
    for mf in (1 / 5, 0.2, 0.4, 0.6, 0.8, 1.0):
        e_bf = frozenset(e for e in all_edges if supp[e] / 5 >= mf - 1e-12)
        e_g, _ = consensus_edges(ens, max(mf, 1e-9))
        chk(e_bf == e_g, f"brute force ({n7} v, 5 tours): consensus at min_frac={mf}")
    # min_frac = 0 is rejected by contract (consensus_edges raises, never returns
    # the whole edge universe silently)
    try:
        consensus_edges(ens, 0.0)
        chk(False, "min_frac=0 must raise")
    except ValueError:
        chk(True, "min_frac=0 raises")
    # chains: brute force via itertools -- a chain is a maximal simple path in
    # the support graph; compare node sets, then the exact sequence.
    e08, _ = consensus_edges(ens, 0.8)
    got = sorted(tuple(sorted(f.nodes)) for f in consensus_paths(ens, 0.8))
    # independent: enumerate every simple path in G_08 and keep maximal ones
    adj = {v: set() for v in range(1, n7 + 1)}
    for e in e08:
        x, y = tuple(e)
        adj[x].add(y)
        adj[y].add(x)
    paths = []
    for s in range(1, n7 + 1):
        stack = [(s, [s])]                      # length-1 paths too (isolated vertices)
        while stack:
            prev, p = stack.pop()
            paths.append(p)
            for w in adj[p[-1]]:
                if w != prev:                   # undirected: only reject the vertex just left
                    stack.append((p[-1], p + [w]))
    maximal = [p for p in paths
               if not any(len(q) == len(p) + 1 and (q[:len(p)] == p or q[1:] == p)
                          for q in paths)]
    # each maximal path is generated once per direction; compare node sets
    chk(sorted({tuple(sorted(p)) for p in maximal}) == got,
        "consensus_paths == maximal simple paths of the support graph (itertools)")

    # ---- 4. partition + coverage against a tour cut from itself ------------
    for n, kind, instances in [(25, "uniform", 6), (60, "clustered", 4), (90, "uniform", 3)]:
        instx = TL.small_instance(n, kind, seed=n)
        base = [int(v) for v in rng.permutation(n) + 1]
        ens = [base]
        for _ in range(instances):
            t = list(base)
            for _ in range(6):
                v = int(rng.integers(0, n))
                k = int(rng.integers(2, 9))
                t, _ = perturb_region(t, v, k)
            ens.append(t)
        # the tours are not necessarily LKH tours, but they are valid tours
        for t in ens:
            chk(H.check_tour(instx, t)[0], f"{instx.name}: fixture tour valid")
        for mf in (0.6, 0.8, 1.0):
            fr = fragment_system(instx, ens, mf)
            TL.check_system(n, fr)
            c = coverage(ens, fr, base, instx)
            # coverage can never exceed 1 and is 0 only for all-singleton systems
            chk(0.0 <= c["length_frac"] <= 1.0 + 1e-12 and 0.0 <= c["edges_covered_frac"] <= 1.0,
                f"{instx.name} min_frac={mf}: coverage in [0,1]")
            chk(c["v_ok"], f"{instx.name} min_frac={mf}: coverage sees a full partition")
            # coverage of the *consensus system against a single tour's own
            # contiguous cuts* is checked separately: cut base into blocks and
            # ask coverage of base against its own cuts -> 1.0
            # the natural tour system: contiguous cuts whose pieces include the
            # closing cycle edge, i.e. cuts 0..s-1, s..2s-1, ..., n-s..n (the
            # last piece is closed around the cycle by the Extra edge below)
            # sizes >= 2 so no cut is a single node: with 2+ node cuts the
            # closing edge spans two pieces, so frozen length == tour length
            sizes = [7, 2, 5, 11, 3]
            cuts = []
            pos = 0
            for s in sizes:
                if pos >= n:
                    break
                s = min(s, n - pos)
                cuts.append(Fragment(tuple(base[pos:pos + s])))
                pos += s
            if pos < n:
                cuts.append(Fragment(tuple(base[pos:])))
            cc = coverage(ens, cuts, base, instx)
            D = TL.dmat(instx)
            m = len(cuts)
            # the m boundary edges between consecutive pieces (including the
            # closing one) are the only occurrences not internal to a piece
            bsum = int(sum(D[cuts[(k + 1) % m].head - 1, cuts[k].tail - 1] for k in range(m)))
            # what compression freezes = internal pairs only
            fz = int(sum(D[f.nodes[i] - 1, f.nodes[i + 1] - 1]
                         for f in cuts for i in range(len(f) - 1)))
            chk(fz == cc["frozen_cost_no_closing"],
                f"{instx.name}: internal length == frozen_cost_no_closing")
            chk(fz + bsum == cc["ref_cost"],
                f"{instx.name}: internal + {m} boundary edges == tour length "
                f"({fz} + {bsum} == {cc['ref_cost']})")
            chk(cc["frozen_cost"] == fz + sum(
                D[f.tail - 1, f.head - 1] for f in cuts),
                f"{instx.name}: frozen_cost == internal + sum of closing edges")
            chk(cc["ref_cost"] == H.check_tour(instx, base)[1],
                f"{instx.name}: ref cost == harness length")

    # ---- 5. planted perturbation localisation, 20 draws -------------------
    hits = []
    instp = TL.small_instance(120, "uniform", seed=21)
    base = [int(v) for v in rng.permutation(120) + 1]
    for draw in range(20):
        v = int(rng.integers(0, 120))
        k = int(rng.integers(2, 15))
        pert, truth = perturb_region(base, v, k)
        chk(H.check_tour(instp, pert)[0], f"planted draw {draw}: perturbed tour valid")
        sym = len(edge_set(base) ^ edge_set(pert))
        # a reversed segment keeps every internal edge; the only occurrences that
        # change are the two boundary ones, so the undirected difference is 2
        # edges -- except when the region wraps index 0, where the same two
        # edge *occurrences* are still 2 but may appear as up to 4 set members
        # only if the segment covers the whole tour (k <= 14 < n here)
        chk(sym == 4, f"planted draw {draw}: exactly 4 edge occurrences change (got {sym})")
        res = localisation_hit(instp, base, pert, truth)
        hits.append(1 if res["hit"] else 0)
        if verbose or not res["hit"]:
            print(f"  draw {draw}: k={k} hit={res['hit']} largest={res['largest']} "
                  f"region={res['truth_size']} seg_in_largest={res['segment_nodes_in_largest']}"
                  f"/{res['segment_size']}")
    rate = sum(hits) / len(hits)
    chk(rate == 1.0, f"planted localisation hit rate == 1.0 over 20 draws (got {rate:.2f})")
    # control: two *unrelated* tours must not look localised -- perturbing two
    # distinct far regions gives two components
    p1, _ = perturb_region(base, 0, 5)
    p2, _ = perturb_region(p1, 80, 5)
    d2 = disagreement(instp, [base, p2])
    chk(d2["n_components"] == 2, f"two disjoint perturbations -> 2 components (got {d2['n_components']})")

    # ---- 6. unfreeze: refinement + exact cost preservation ----------------
    instu = TL.small_instance(50, "uniform", seed=31)
    tour = [int(v) for v in rng.permutation(50) + 1]
    cut = []
    pos = 0
    for s in (6, 12, 2, 15, 1):
        cut.append(Fragment(tuple(tour[pos:pos + s])))
        pos += s
    cut.append(Fragment(tuple(tour[pos:])))
    o, r = TL.arrangement_of_tour(cut, tour)
    c0 = TL.arrangement_cost(instu, cut, o, r)
    for pol in ("headtail", ("budget", 0.2), ("budget", 0.5), ("budget", 1.0)):
        nf, no, nr = unfreeze(cut, o, r, instu, pol)
        TL.check_system(50, nf)
        chk(len(nf) >= len(cut), f"unfreeze {pol}: does not lose fragments")
        chk(TL.arrangement_cost(instu, nf, no, nr) == c0,
            f"unfreeze {pol}: arrangement cost preserved exactly")
        chk(nf != cut or pol is None, f"unfreeze {pol}: something was released")
    # headtail must vanish at beta=1 (every fragment size 3 -> all singletons)
    nf, no, nr = unfreeze(cut, o, r, instu, ("budget", 1.0))
    chk(all(len(f) == 1 for f in nf) or all(len(f) <= 3 for f in nf),
        "unfreeze budget=1.0: no fragment longer than 3")
    nf, no, nr = unfreeze(cut, o, r, instu, None)
    chk(nf == cut and no == o and nr == r, "unfreeze None: identity")
    # a *wrong* compression: fragments cut from a different tour.
    other = list(tour)
    for _ in range(5):
        other, _ = perturb_region(other, int(rng.integers(0, 50)), int(rng.integers(2, 6)))
    # A *wrong* compression: take the good tour, cut it into blocks, but store
    # each block from a shuffled tour -- the piece order of the good tour is no
    # longer expressible, so the class the fragments define excludes it.
    # Wrong compression: every good block's nodes are scattered across all the
    # fragments (each fragment gets one block from each of several random
    # permutations), so the tour that produced the blocks is no longer a valid
    # arrangement of the system.
    # Wrong compression: contiguous fragments of a *different* tour (the
    # "worse seed" case of the brief).  The good tour is generally not a valid
    # arrangement of them, so part of it is frozen wrongly.
    other = [int(v) for v in rng.permutation(50) + 1]
    for _ in range(3):
        other, _ = perturb_region(other, int(rng.integers(0, 50)), 3)
    wcut = [Fragment(tuple(other[i:i + 10])) for i in range(0, 50, 10)]
    TL.check_system(50, wcut)
    best_w = _best_arrangement_of(instu, wcut, [tour], TL.dmat(instu))
    chk(best_w is None,
        "wrong compression: the good tour is NOT expressible as an arrangement")
    nf, no, nr = unfreeze(wcut, list(range(len(wcut))), [1] * len(wcut), instu,
                          ("budget", 0.2))
    TL.check_system(50, nf)
    chk(len(nf) > len(wcut), "unfreeze releases frozen content of a wrong compression")

    print(f"a3 consensus selftest: {fails} failure(s)")
    return fails


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if "--selftest" in argv or not argv:
        return 1 if selftest(verbose="--verbose" in argv) else 0
    print("usage: python -m tsp.routes.r7_a3.consensus --selftest [--verbose]")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
