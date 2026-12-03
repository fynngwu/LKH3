"""zero_gain — the zero-gain graph over near-equal-cost tours (BRIEF step 1).

Objects
-------
For an instance matrix ``D`` (exact integer), a level ``theta`` (a floor cost)
and a declared elementary-move family ``F`` (subset of ``{"2opt", "oropt"}``,
Or-opt segments of length 1..3), define

* the **level set**   ``L = {T : c(T) <= theta}`` (``theta`` = optimal cost gives
  the optimum set; a larger ``theta`` gives the near-equal-cost set),
* the **zero-gain graph** ``G_F(L)``: vertices ``L``, edge ``{T, T'}`` iff some
  move of ``F`` maps ``T`` to ``T'`` with ``c(T') - c(T) == 0`` (undirected: the
  reverse move is in ``F`` because 2-opt and Or-opt are involutions).

The BRIEF's instruction "do not assume equal cost implies connectivity" is
enforced literally: ``G_F`` is built from the *moves*, never from the costs.

Measured (all exact, exhaustive over the enumerated tour space)
--------------------------------------------------------------
``components(...)``  -> connected components of ``G_F(L)`` (sizes, sorted)
``zero_edge_count(...)`` -> number of zero-gain move pairs inside the level set
``three_opt_connects(...)`` -> whether {2-opt} components are merged by 3-opt
                               zero-gain moves that are not 2-opt moves
``strict_moves(...)`` -> an edge set ``F`` with ``R(F) == 0`` that no single
                          move of a family contains (X5-A7-* witness hunter).

Cost conventions: 2-opt and Or-opt gains are O(1) integer functions of ``D``
(``tsp.mathtools.local.two_opt_gain`` / ``or_opt_gain``); 3-opt tours are built
with ``tsp.mathtools.local.three_opt`` (validated there) and differenced exactly.
No floating point enters any decision.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from tsp.mathtools import enumerate as E, local, tourio  # noqa: E402

__all__ = [
    "level_tours", "zero_moves", "graph", "components", "component_sizes",
    "three_opt_zero_edges", "analyse_entry",
]

FAM_ALL = ("2opt", "oropt")


def level_tours(D, theta):
    """Every tour with ``c(T) <= theta``: ``[(cost, tour), ...]`` sorted.  Exhaustive, n <= 10."""
    return [(c, t) for c, t in ((int(tourio.tour_cost(D, T)), list(T)) for T in E.all_tours(D.shape[0]))
            if c <= theta]


def _edge_key(T):
    return frozenset(tourio.edges(T))


def zero_moves(D, T, families=FAM_ALL, max_seg: int = 3):
    """All gain-0 moves of ``families`` at ``T``: ``[(descriptor, T'), ...]`` (canonical ``T'``)."""
    out = []
    if "2opt" in families:
        for i, j in local.two_opt_moves(T):
            if local.two_opt_gain(D, T, i, j) == 0:
                out.append((("2opt", i, j), tourio.canonical_tour(local.two_opt(T, i, j))))
    if "oropt" in families:
        for m in local.or_opt_moves(T, max_seg):
            if local.or_opt_gain(D, T, *m) == 0:
                out.append((("oropt",) + tuple(m), tourio.canonical_tour(local.or_opt(T, *m))))
    return out


def graph(D, theta, families=FAM_ALL, max_seg: int = 3):
    """``G_F(L)`` as ``{edge_key: set(edge_key)}`` over the level set ``L``.

    Built from moves only: a neighbour is inserted only if it is itself in
    ``L`` *and* the move gain is 0 (both checks are independent -- one is a cost
    comparison, the other an exact move gain; a disagreement is a bug, and the
    selftest checks the two agree).
    """
    lev = level_tours(D, theta)
    keys = [_edge_key(t) for _, t in lev]
    idx = {k: i for i, k in enumerate(keys)}
    adj = {k: set() for k in keys}
    for c, T in lev:
        for desc, Tp in zero_moves(D, T, families, max_seg):
            kp = _edge_key(Tp)
            if kp in idx:
                cp = int(tourio.tour_cost(D, Tp))
                assert cp == c, f"zero-gain move changed cost: {desc} {c} -> {cp}"
                adj[_edge_key(T)].add(kp)
                adj[kp].add(_edge_key(T))
    return adj


def components(adj):
    """Connected components of the undirected adjacency dict, as lists of sizes (desc)."""
    seen, sizes, comps = set(), [], []
    for s in adj:
        if s in seen:
            continue
        stack, comp = [s], []
        seen.add(s)
        while stack:
            x = stack.pop()
            comp.append(x)
            for y in adj[x]:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        comps.append(comp)
        sizes.append(len(comp))
    sizes.sort(reverse=True)
    return sizes, comps


def component_sizes(D, theta, families=FAM_ALL, max_seg: int = 3):
    adj = graph(D, theta, families, max_seg)
    sizes, _ = components(adj)
    return sizes


def three_opt_zero_edges(D, T):
    """3-opt moves from ``T`` with exact gain 0: ``[(descriptor, T'), ...]``.

    3-opt is enumerable at these sizes (``local.three_opt`` validates the
    reconnection); a 2-opt move reappears as a 3-opt move of equivalent effect,
    so callers must compare *effects*, not descriptors (see X5-A7 witnesses).
    """
    c0 = int(tourio.tour_cost(D, T))
    out = []
    for m in local.three_opt_moves(T):
        Tp = local.three_opt(T, m)
        if Tp is None:
            continue
        if int(tourio.tour_cost(D, Tp)) - c0 == 0:
            out.append((m, Tp))
    return out


def analyse_entry(D, theta, families=FAM_ALL, max_seg: int = 3):
    """The census row of the BRIEF for one instance and one declared family set."""
    lev = level_tours(D, theta)
    adj = graph(D, theta, families, max_seg)
    sizes, comps = components(adj)
    n_zero_pairs = sum(len(v) for v in adj.values()) // 2
    return {
        "theta": int(theta),
        "level_size": len(lev),
        "zero_move_pairs": int(n_zero_pairs),
        "components": [int(s) for s in sizes],
        "n_components": len(sizes),
        "_adj": adj,
    }
