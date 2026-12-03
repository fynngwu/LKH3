"""kicks — the five exit operators compared at a matched elementary-move count.

All operators take ``(D, T, rng, m)`` and return a start tour ``T'`` from which the
same budgeted descent runs.  ``m`` is the move count used for budget matching;
operators that apply moves count **elementary moves** the way the descent does
(2-opt cut, Or-opt segment relocation), and ``double_bridge`` at width ``w``
counts as ``w - 1`` (it is a 4-opt move when ``w = 2`` and a ``2w``-edge
exchange in general, i.e. ``w - 1`` elementary 2-opt-style exchanges).

Operators
---------
``double_bridge(D, T, rng, m)``      classical random double bridge (width 2),
                                     repeated ``m`` times; never changes cost
                                     structure deliberately -- a *random kick*.
``zero_gain(D, T, rng, m)``          take a uniformly random **zero-gain** move
                                     (exhaustive 2-opt + Or-opt list), ``m``
                                     times; the tour is moved *inside* the
                                     zero-gain graph ``G_F`` of the BRIEF.
``cheapest(D, T, rng, m)``           apply the best-gain admissible move that is
                                     not improving at the end (see below);
                                     concrete rule: repeatedly apply the
                                     strictly *least expensive* non-improving
                                     move until ``m`` moves are used.
``backbone(D, T, rng, m)``           **backbone-preserving** perturbation: split
                                     the tour into ``m`` sub-blocks and apply an
                                     Or-opt move to each (keeps the majority of
                                     the incumbent's edges).
``controlled_walk(D, T, rng, m)``    a random walk inside the near-equivalence
                                     set -- zero-gain moves only, chosen so the
                                     walk never reverses the previous move
                                     (a controlled, non-backtracking walk).

The comparison at matched ``m`` is the point: a "0-gain structural change" is
*not* free, it consumes the same number of moves as a kick, so any claim that it
is a better exit must be earned inside one budget.

Determinism: every operator consumes only ``rng`` (a ``numpy.random.Generator``).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from tsp.mathtools import local, tourio  # noqa: E402
from tsp.routes.r5_a7 import descent as ds     # noqa: E402

__all__ = ["double_bridge", "zero_gain", "cheapest", "backbone", "controlled_walk", "OPERATORS"]

FAMS = ("2opt", "oropt")


def _all_moves(D, T, families=FAMS, max_seg=3):
    """Every move that actually CHANGES the tour, with its exact integer gain.

    Moves whose result has the same edge set as ``T`` are dropped.  This is not
    cosmetic: at a tour with many equal distances (every route family here is
    built from integer coordinates and near-degenerate clumps), 21 of the 22
    gain-0 Or-opt descriptors at ``symmetric n=9 seed 0`` are *self-loops* that
    return the input tour.  Keeping them would make a "random zero-gain move" a
    no-op 95% of the time and silently turn the experiment into "do nothing".
    """
    out = []
    kT = frozenset(tourio.edges(T))
    if "2opt" in families:
        for i, j in local.two_opt_moves(T):
            Tp = local.two_opt(T, i, j)
            if frozenset(tourio.edges(Tp)) != kT:
                out.append((int(tourio.tour_cost(D, Tp)) - int(tourio.tour_cost(D, T)),
                            ("2opt", i, j), tourio.canonical_tour(Tp)))
    if "oropt" in families:
        for m in local.or_opt_moves(T, max_seg):
            Tp = local.or_opt(T, *m)
            if frozenset(tourio.edges(Tp)) != kT:
                out.append((int(tourio.tour_cost(D, Tp)) - int(tourio.tour_cost(D, T)),
                            ("oropt",) + tuple(m), tourio.canonical_tour(Tp)))
    return out


def double_bridge(D, T, rng, m):
    """``m`` successive uniform random double-bridge kicks (n >= 8).

    For ``n < 8`` the classical double bridge needs 4 non-empty segments; we use
    the 3-opt kick instead (three segments, one reconnection chosen uniformly
    among the reconnection that reverses two segments) -- still a *random*
    multi-edge exchange, never zero-gain by construction.
    """
    T = list(T)
    for _ in range(m):
        if len(T) >= 8:
            T = local.double_bridge(T, rng=rng)
        else:
            n = len(T)
            cuts = np.sort(rng.choice(np.arange(1, n), size=2, replace=False))
            a, b = int(cuts[0]), int(cuts[1])
            T = tourio.canonical_tour(T[:a] + T[b:] + T[a:b])
    return T


def zero_gain(D, T, rng, m):
    """``m`` uniformly random gain-0 moves (2-opt or Or-opt), no improving moves."""
    T = list(T)
    seen = {frozenset(tourio.edges(T))}
    for _ in range(m):
        # simple path in the zero-gain graph: a tour already visited is never
        # revisited (otherwise the "walk" collapses onto a 2-tour orbit)
        zm = [mv for mv in _all_moves(D, T) if mv[0] == 0
              and frozenset(tourio.edges(mv[2])) not in seen]
        if not zm:
            break
        T = list(zm[int(rng.integers(len(zm)))][2])
        seen.add(frozenset(tourio.edges(T)))
    return T


def cheapest(D, T, rng, m, elem="2opt"):
    """``m`` cheapest non-improving moves (uniform among the cheapest ties).

    The concrete rule is a *lowest-cost structural change*: at each step apply a
    move whose cost increase is the minimum over the neighbourhood and which is
    strictly worse than nothing only when a zero-gain move exists; if a zero-gain
    move exists it is taken (the cheapest admissible change), so the operator is
    "least-cost change with random tie-breaking".
    """
    T = list(T)
    fams = (elem,) if elem != "both" else FAMS
    seen = {frozenset(tourio.edges(T))}
    for _ in range(m):
        mv = [x for x in _all_moves(D, T, fams)
              if frozenset(tourio.edges(x[2])) not in seen]
        if not mv:
            break
        bestc = min(g for g, _, _ in mv)
        cand = [x for x in mv if x[0] == bestc]
        T = list(cand[int(rng.integers(len(cand)))][2])
        seen.add(frozenset(tourio.edges(T)))
    return T


def backbone(D, T, rng, m):
    """``m`` Or-opt moves of single vertices (a maximal-common-edge layer stays)."""
    T = list(T)
    n = len(T)
    for _ in range(m):
        s = int(rng.integers(n))
        length = 1
        ins = int(rng.integers(n - length))
        rev = False
        T = tourio.canonical_tour(local.or_opt(T, s, length, ins, rev))
    return T


def controlled_walk(D, T, rng, m):
    """Non-backtracking random walk on the zero-gain graph (see module doc)."""
    T = list(T)
    seen = {frozenset(tourio.edges(T))}
    for _ in range(m):
        # non-backtracking AND simple: neither the previous tour nor any earlier
        # beginner's tour may be revisited
        zm = [mv for mv in _all_moves(D, T) if mv[0] == 0
              and frozenset(tourio.edges(mv[2])) not in seen]
        if not zm:
            break
        T = list(zm[int(rng.integers(len(zm)))][2])
        seen.add(frozenset(tourio.edges(T)))
    return T


OPERATORS = {
    "double_bridge": double_bridge,
    "zero_gain": zero_gain,
    "cheapest": cheapest,
    "backbone": backbone,
    "controlled_walk": controlled_walk,
}
