"""reference — independent reference implementations.

Deliberately written *without* reusing :mod:`core`'s algorithms: everything here
is a direct enumeration over vertex orders / tours, exactly the definitions.
This is the "independent quantity" that AGENTS.md §3 demands for every selftest.

* :func:`interface` — M_S(i,j) = min over permutations of S starting at i,
  ending at j, of the path cost.  O(|S|!) with no DP.
* :func:`pairing` — M_S(pairing) = min over all ordered embeddings of the 2k
  ports into disjoint paths of S.  Implemented as: for every permutation of S,
  read off the positions of the ports, and consider every subset of "cuts";
  keep the best cost per induced pairing.  (Same universe as core's cover
  enumeration, different traversal, no shared code.)
* :func:`contiguous` — cheapest path from i in A to j in B that visits A
  contiguously then B contiguously (A first), by brute force.
* :func:`merged_sequence` — the merged A-then-B path for one direction choice.
"""

from __future__ import annotations

import itertools
import math
from typing import Dict, List, Sequence, Tuple

import numpy as np

INF = math.inf


def pathcost(C, seq) -> int:
    return int(sum(int(C[seq[q], seq[q + 1]]) for q in range(len(seq) - 1)))


def interface(C: np.ndarray, S: Sequence[int]) -> Dict[Tuple[int, int], int]:
    S = list(S)
    out = {}
    for i, j in itertools.permutations(S, 2):
        best = INF
        for p in itertools.permutations([v for v in S if v not in (i, j)]):
            best = min(best, pathcost(C, (i,) + p + (j,)))
        out[(i, j)] = best
    return out


def pairing(C: np.ndarray, S: Sequence[int], ports: Sequence[int]):
    """Best cost per perfect matching of ``ports`` over disjoint paths in ``S``.

    Traversal (deliberately unlike ``core``): enumerate every permutation of
    ``S`` and every subset of its ``|S|-1`` gaps as cuts; each cut set yields a
    sequence of pieces.  Pieces that contain a port strictly inside are illegal;
    pieces with exactly one port endpoint get the other end cut at the
    neighbouring port.  Concretely we use the *port-anchored* formulation:

      every path has both endpoints in ``ports``, so cut at every port, then
      between two consecutive ports (in the linear order) cut an odd number of
      times if they are paired inside that interval, an even number if their
      connections leave the interval.

    We do not implement that shortcut; instead we enumerate all cut sets and
    read off which ports end up linked within single pieces, which is the
    definition.
    """
    S = list(S)
    ports = list(ports)
    pset = set(ports)
    best: Dict[frozenset, int] = {}
    n = len(S)
    for perm in itertools.permutations(S):
        pos = {v: t for t, v in enumerate(perm)}
        # only cut sets that cut at least at every port position are useful, but
        # enumerate all (small n) and let the legality test reject the rest.
        for r in range(n):
            for comb in itertools.combinations(range(1, n - 1), r):
                cuts = set(comb)
                pieces = []
                start = 0
                for q in range(n - 1):
                    if q in cuts:
                        pieces.append(perm[start:q + 1])
                        start = q + 1
                pieces.append(perm[start:])
                ok = True
                edges = []
                for pc in pieces:
                    if len(pc) == 1:
                        if pc[0] in pset:
                            ok = False
                            break
                        continue
                    a, b = pc[0], pc[-1]
                    if any(v in pset for v in pc[1:-1]):
                        ok = False
                        break
                    if (a in pset) != (b in pset):
                        ok = False      # port joined to a free non-port end
                        break
                    if a in pset:
                        edges.append(frozenset((a, b)))
                if not ok:
                    continue
                cm = set()
                for e in edges:
                    cm |= e
                if cm != pset:
                    continue
                key = frozenset(edges)
                c = sum(pathcost(C, pc) for pc in pieces)
                if key not in best or c < best[key]:
                    best[key] = c
    return best


def contiguous(C: np.ndarray, A: Sequence[int], B: Sequence[int]) -> Dict[Tuple[int, int], int]:
    A, B = list(A), list(B)
    out = {}
    for i in A:
        for j in B:
            best = INF
            for pa in itertools.permutations([v for v in A if v != i]):
                for pb in itertools.permutations([v for v in B if v != j]):
                    best = min(best, pathcost(C, (i,) + pa + (pb) + (j,)))
            out[(i, j)] = best
    return out


def merge_two_sets(C: np.ndarray, A: Sequence[int], B: Sequence[int],
                   i: int, j: int) -> int:
    """cheapest path from i in A to j in B visiting A contiguously then B."""
    A, B = list(A), list(B)
    best = INF
    for pa in itertools.permutations([v for v in A if v != i]):
        for pb in itertools.permutations([v for v in B if v != j]):
            best = min(best, pathcost(C, (i,) + pa + list(pb) + (j,)))
    return best
