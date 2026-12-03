"""descent — budgeted, deterministic move-count descents and the exit moves.

Why not reuse ``local.descend`` directly
----------------------------------------
The controlled migration experiment compares *different moves at a matched count
of elementary moves* (2-opt and Or-opt moves applied to the tour).  The stock
:func:`tsp.mathtools.local.descend` runs to a local optimum and does not expose
"stop after ``K`` moves", so this module wraps the **same** move generators of
:mod:`tsp.mathtools.local` (``two_opt_gain``/``or_opt_gain`` for the O(1) gains,
``two_opt``/``or_opt`` for application) in a count-budgeted descent.  Nothing is
re-derived: every move is emitted by ``local.two_opt_moves`` /
``local.or_opt_moves`` and every cost change by their gain functions.

Conventions
-----------
* a tour is a ``list[int]`` used cyclically; results are canonicalised with
  :func:`tsp.mathtools.tourio.canonical_tour` so equal tours compare equal;
* moves are 2-opt ``(i, j)`` and Or-opt ``(start, length, insert_pos, rev)``
  with ``length <= 3`` — i.e. the exact neighbourhoods of ``local``;
* descent = **best improvement**, ties broken by the move descriptor, computed
  over the exhaustive neighbourhoods.  (First improvement is available but not
  used in the experiment: the budget form below is defined on best improvement
  so that "stop after K moves" is independent of scan order.)
* a *cost-nonincreasing* descent accepts moves with ``gain <= 0`` (zero-gain
  moves are walked through); the budget counts every accepted move.

Everything is deterministic given the input tour (no randomness).

Public API
----------
best_move(D, T, families, max_seg)     -> (gain, descriptor) | None   (exhaustive)
descend_budget(D, T, families, budget) -> (T', accepted_moves, gain_slack)
descend(D, T, families)               -> T'   (to a local optimum, non-increasing)
cost(D, T) -> int
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from tsp.mathtools import local, tourio  # noqa: E402

__all__ = ["best_move", "descend_budget", "descend", "cost", "move_gain", "apply"]


def cost(D, T) -> int:
    return int(tourio.tour_cost(D, T))


def move_gain(D, T, mv) -> int:
    """Exact integer cost change ``c(T') - c(T)`` of a move descriptor."""
    if len(mv) == 2:
        return local.two_opt_gain(D, T, *mv)
    if len(mv) == 4 and isinstance(mv[3], bool):
        return local.or_opt_gain(D, T, *mv)
    raise ValueError(f"unsupported descriptor {mv!r}")


def apply(T, mv):
    if len(mv) == 2:
        return tourio.canonical_tour(local.two_opt(T, *mv))
    return tourio.canonical_tour(local.or_opt(T, *mv))


def best_move(D, T, families=("2opt", "oropt"), max_seg: int = 3, allow_zero: bool = False,
              forbid=frozenset()):
    """Best move (most negative gain) over the exhaustive neighbourhoods; O(n^2·3).

    ``allow_zero`` also admits gain-0 moves.  Moves whose *result* edge set is in
    ``forbid`` are skipped.  **Moves that do not change the tour are always
    skipped** (geometric degeneracy: two distinct positions can denote the same
    2-opt or the same reversal; e.g. ``local.or_opt([0,2,5,1,4,6,7,3], 2,1,0,0)``
    returns the input tour with gain 0 -- a self-loop that would otherwise be
    re-selected forever).  Returns ``(gain, descriptor)`` or ``None``.
    """
    T = list(T)
    kT = frozenset(tourio.edges(T))
    best = None

    def consider(g, desc, Tp):
        nonlocal best
        if forbid and frozenset(tourio.edges(Tp)) in forbid:
            return
        if best is None or g < best[0]:
            best = (g, desc)

    if "2opt" in families:
        for i, j in local.two_opt_moves(T):
            g = local.two_opt_gain(D, T, i, j)
            if g < 0 or (allow_zero and g == 0):
                Tp = local.two_opt(T, i, j)
                if frozenset(tourio.edges(Tp)) != kT:
                    consider(g, (i, j), Tp)
    if "oropt" in families:
        for m in local.or_opt_moves(T, max_seg):
            g = local.or_opt_gain(D, T, *m)
            if g < 0 or (allow_zero and g == 0):
                Tp = local.or_opt(T, *m)
                if frozenset(tourio.edges(Tp)) != kT:
                    consider(g, m, Tp)
    return best


def descend_budget(D, T, families=("2opt", "oropt"), budget: int = 10**9, max_seg: int = 3):
    """Best-improvement descent accepting non-increasing moves, at most ``budget`` moves.

    The walk is a **simple path**: a tour may be visited at most once (as soon as
    a non-improving move would revisit a tour, the next-best move is taken
    instead), so zero-gain plateaus are walked through but never cycled.  When
    no unused move exists the descent stops.

    Returns ``(T_final, moves_accepted, gain_slack)`` where ``gain_slack =
    c(T_start) - c(T_final) >= 0`` is the cost released by the descent.
    """
    T = tourio.canonical_tour(T)
    c0 = cost(D, T)
    seen = {frozenset(tourio.edges(T))}
    k = 0
    while k < budget:
        mv = best_move(D, T, families, max_seg, allow_zero=True, forbid=frozenset(seen))
        if mv is None:
            break
        T = apply(T, mv[1])
        seen.add(frozenset(tourio.edges(T)))
        k += 1
    return T, k, c0 - cost(D, T)


def descend(D, T, families=("2opt", "oropt"), max_seg: int = 3):
    """Downward-only (``gain < 0``) best-improvement descent to a local optimum."""
    T = tourio.canonical_tour(T)
    while True:
        mv = best_move(D, T, families, max_seg, allow_zero=False)
        if mv is None:
            return T
        T = apply(T, mv[1])
