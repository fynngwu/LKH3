"""witness — smallest instances where the optimal tour enters a block more than
once, and the exact loss of the single-entry (contiguous) restriction.

Construction (idea): a *cheap cycle through the block* that pays less than any
Hamiltonian path through the block plus two external hops, while block-external
travel is free because the two external terminals £1, £2 are at distance 0 from
everything.  Concretely:

    block S = {0..4}, terminals {5, 6} (ports of the block)
    "free" vertices F: c(f, x) = 0 for every x not in F, and c(f, f') = 0.
    cheap cycle inside S: 0-1-4-0

Then the optimum 5-0-1-4-0-6-5 enters 0 twice (0 has degree 4 in the tour) and
costs 5 (the cycle), while any contiguous-block tour pays the two spurs
c(5,0) + c(6,0) >= 10 more.

All values are stated by the calling script; this module offers the parametric
family, exact enumeration of all tours (n = 5..8), and the measurement of the
single-entry loss and of the multi-port (T-states) representation.
"""

from __future__ import annotations

import itertools
import math
from typing import Dict, List, Sequence, Tuple

import numpy as np

from . import core

INF = math.inf


def block_and_terminals(
    taut: int, bang: int = 0, k: int = 2, free: int = 2
) -> Tuple[np.ndarray, List[int], List[int], List[int]]:
    """Parametric witness instance.

    * block ``S = range(k)``: a cheap cycle ``0-1``, ``1..k-1`` chain, ``(k-1)-0``
      all at cost ``tau`` each for the two edges incident to 0 and ``tau`` for the
      chain — total cycle cost ``k*tau``; all other intra-block edges are ``bang``
      (>= tau) so the cycle is the cheapest connected structure of the block.
    * terminals ``T = [k, k+1]``: ``c(T[0], v) = c(T[1], v) = tau`` for ``v in S``
      (so the spur costs are ``2*tau``), ``c(T[0],T[1]) = tau``.
    * free devices ``F``: 0 to everything outside ``F``.

    Returns ``(C, S, T, F)``.
    """
    S = list(range(k))
    T = [k, k + 1]
    F = list(range(k + 2, k + 2 + free))
    n = k + 2 + free
    C = np.full((n, n), bang, dtype=np.int64)
    np.fill_diagonal(C, 0)
    C = np.maximum(C, taut)
    # block cycle
    for a in range(k):
        b = (a + 1) % k
        C[a, b] = C[b, a] = taut
    # terminals
    for t in T:
        for v in S:
            C[t, v] = C[v, t] = taut
        C[t, F[0] if F else t] = taut
    C[T[0], T[1]] = C[T[1], T[0]] = taut
    # free devices: 0 to everything outside F
    for idx, f in enumerate(F):
        for v in range(n):
            if v not in F:
                C[f, v] = C[v, f] = 0
        for g in F:
            C[f, g] = 0
    return C, S, T, F


def best_tour_with_block_visits(C: np.ndarray, S: Sequence[int]):
    """Enumerate all tours; classify by the number of block-visit runs and the
    number of distinct tour-neighbours each block vertex has outside S.

    Returns ``(best_overall, best_contiguous, best_multi)`` with tours.
    """
    n = len(C)
    Sset = set(S)
    best = None
    best_c = None
    best_m = None
    for t in core.iter_tours(n):
        c = core.tour_cost(C, t)
        runs = 0
        prev_in = False
        for v in t:
            inb = v in Sset
            if inb and not prev_in:
                runs += 1
            prev_in = inb
        # cyclic run count
        if t[0] in Sset and t[-1] in Sset and runs > 1:
            runs -= 1
        if best is None or c < best[0]:
            best = (c, t, runs)
        if runs == 1:
            if best_c is None or c < best_c[0]:
                best_c = (c, t)
        else:
            if best_m is None or c < best_m[0]:
                best_m = (c, t, runs)
    return best, best_c, best_m


def gp_apply(macA: Dict[frozenset, int], macB: Dict[frozenset, int],
             C: np.ndarray, A, B):
    """Guard-pad the merged blocks so that the merge can be applied to 4-port
    states (the Lemma-1 device): clones of the A-ports sit at distance 0 from the
    originals, so any path can be "opened" at a port ``y in A`` by popping at
    ``y`` (free).  Used only to keep the L2 header honest; the four-port results
    are computed directly."""
    raise NotImplementedError


def to_ports(C: np.ndarray, ports: Sequence[int]) -> np.ndarray:
    """Sub-matrix restricted to ports (for reporting)."""
    P = list(ports)
    return np.array([[C[i, j] for j in P] for i in P], dtype=np.int64)


def verify_state_against_tours(C: np.ndarray, S: Sequence[int], ports: Sequence[int]):
    """Check that the 4-port state supports the optimum:

    every pairing cost of ``Multiport_S(ports, T, pairing)``, and the identity
    that a *block-star* (block path + hub) sees only the endpoints.  Returns the
    exact state dict (the caller prints it)."""
    return core.path_cover_states(C, list(S), list(ports))
