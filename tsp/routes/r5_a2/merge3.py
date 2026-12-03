"""merge3 — three-block chain restriction, and the counterexample showing the
fixed-order merge is **not** associative on full matrices (L5-A2-003(a)).

Restriction for three blocks in the order A then B then C, with the "cut the
tour at any vertex" gauge fixed to "the external vertex lies in A": a path
through A, B, C contiguously, with its left external endpoint in A and its
right external endpoint in C, and exactly two crossing edges.  This is the
object that block DP actually needs (:func:`core.solve_ports`-style), and it is
what the naive min-plus associativity claim is about.

We compute

    L3(i,j)  = min over p in A, q in B, r in B, s in C, .. of
               M_A(i,p) + c(p,q) + M_B(q,r) + c(r,s) + M_C(s,j)

by *enumerating vertex sequences directly*, which is the definition, and also
by the two parenthesizations

    (A*B)*C :  min_{q in B, s in C} M_AB(i,q) + c(q,s) + M_C(s,j)
    A*(B*C) :  min_{p in A, r in B} M_A(i,p) + c(p,r) + M_BC(r,j)

and record where they differ.  They differ exactly when the optimal visit of B
in the chain is not contiguous (B entered more than once): a concrete instance
is X5-A2-001.
"""

from __future__ import annotations

import itertools
import math
from typing import Dict, List, Sequence, Tuple

import numpy as np

from . import core

INF = math.inf


class ChainRestriction:
    """Three contiguous blocks A -> B -> C, external endpoint left in A right in C."""

    def __init__(self, C: np.ndarray, A, B, C3):
        self.C = C
        self.A = list(A)
        self.B = list(B)
        self.C3 = list(C3)

    def brute(self, i: int, j: int) -> int:
        """Cheapest path from i in A to j in C visiting A, B, C contiguously."""
        C = self.C
        best = INF
        for pa in itertools.permutations([v for v in self.A if v != i]):
            for pb in itertools.permutations(self.B):
                for pc in itertools.permutations([v for v in self.C3 if v != j]):
                    seq = (i,) + pa + pb + pc + (j,)
                    best = min(best, core.path_cost(C, seq))
        return best

    def all_values(self) -> Dict[Tuple[int, int], int]:
        return {(i, j): self.brute(i, j) for i in self.A for j in self.C3}

    def left_paren(self) -> Dict[Tuple[int, int], int]:
        """(A*B)*C where A*B is restricted to /B is entered once/."""
        C = self.C
        MAB = core.merge_fixed_order(C, core.interface_matrix(C, self.A), self.A,
                                     core.interface_matrix(C, self.B), self.B)
        MC = core.interface_matrix(C, self.C3)
        out = {}
        for i in self.A:
            for j in self.C3:
                best = INF
                for q in self.B:
                    if q == j:
                        continue
                    for s in self.C3:
                        if s == j:
                            continue
                        v = MAB.get((i, q))
                        if v is None:
                            continue
                        best = min(best, v + int(C[q, s]) + MC[(s, j)])
                out[(i, j)] = best
        return out

    def right_paren(self) -> Dict[Tuple[int, int], int]:
        """A*(B*C): A entered once."""
        C = self.C
        MA = core.interface_matrix(C, self.A)
        MBC = core.merge_fixed_order(C, core.interface_matrix(C, self.B), self.B,
                                     core.interface_matrix(C, self.C3), self.C3)
        out = {}
        for i in self.A:
            for j in self.C3:
                best = INF
                for p in self.A:
                    if p == i:
                        continue
                    for r in self.B:
                        v = MBC.get((r, j))
                        if v is None:
                            continue
                        best = min(best, MA[(i, p)] + int(C[p, r]) + v)
                out[(i, j)] = best
        return out

    def compare(self):
        b = self.all_values()
        lp = self.left_paren()
        rp = self.right_paren()
        bad_l = [(k, b[k], lp[k]) for k in b if b[k] != lp[k]]
        bad_r = [(k, b[k], rp[k]) for k in b if b[k] != rp[k]]
        return bad_l, bad_r


def search_nonassociative(max_tries: int = 2000, seed: int = 1):
    """Find the smallest instance on which (A*B)*C != A*(B*C) with 1-vertex
    blocks (indices re-used as ports), i.e. the fixed block chain restriction
    is not recovered by either parenthesization.

    Blocks are singletons, so every block is trivially contiguous and both
    parenthesizations must equal the brute-force chain value.  Non-equality then
    comes from the *port* convention (an internal block entered through two
    different vertices of itself — impossible for a singleton).  Hence for
    singleton blocks associativity is a theorem (L5-A2-003(c)); the honest
    counterexample needs |B| >= 2, where B can be entered twice overall.
    """
    raise NotImplementedError
