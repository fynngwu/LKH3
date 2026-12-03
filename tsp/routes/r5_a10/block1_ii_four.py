"""Block 1 item (ii): symmetric 4-node family  c01 = c23 = a, all other edges b.

BLIND derivation (before reading the Lead's R5 state file).

Vertex order 0,1,2,3.  Edges:
    d01 = a   d23 = a
    d02 = d03 = d12 = d13 = b
(hypothesis: the two "a"-edges are disjoint; the family is the "domino" pair.)

Three undirected tours and their costs:
    T1 = 0-1-3-2-0 : {01, 13, 32, 20}  -> a + b + a + b = 2a + 2b
    T2 = 0-1-2-3-0 : {01, 12, 23, 30}  -> a + b + a + b = 2a + 2b
    T3 = 0-2-1-3-0 : {02, 21, 13, 30}  -> 4b
So:
    a < 2b  => optimum set = {T1, T2}          (two optimal tours, cost 2a+2b)
    a = 2b  => optimum set = {T1, T2, T3}      (three optimal tours)
    a > 2b  => unique optimum T3               (cost 4b, uses no a-edge)
Direction classes for the tour polytope on {0..3}:
    F_p : tours containing both a-edges = {T1, T2}
    F_q : tours containing no a-edge    = {T3}
Exact R values as fractions of the optimal set:
    a < 2b :  R(a-edge 01) = 1, R(a-edge 23) = 1, R(b-edge 02) = 1/2,
              R(b-edge 03) = 1/2, R(b-edge 12) = 1/2, R(b-edge 13) = 1/2
              R(F_p) = 1, R(T3) = 0
    a = 2b :  R(each a-edge) = 2/3, R(each b-edge) = 2/3
              R(F_p) = 2/3, R(T3) = 1/3
    a > 2b :  R(each a-edge) = 0, R(each b-edge) = 1, R(T3) = 1

"Interaction" between the two a-edges: the pair probability vs the product of
the marginals.  P(01 and 23 both optimal) = 1 for a<2b, product = 1 -> zero
interaction.  P(01 optimal AND 23 excluded) is impossible, so at a = 2b the
maximal negative dependence  P(both) - P(01)P(23) = 2/3 - 4/9 = 2/9 >= 0 still
(no positive association is attainable in this family).
A *positive* interaction requires the two a-edges to be mutually *supporting*
(i.e. the optimum containing both must be preferred).  In this family the
support direction is the opposite: adding a cheap edge pair can only make T1/T2
cheaper *relative to* T3, i.e. the two a-edges are positively correlated in the
optimum set for every a < 2b (P(both)=1 while either marginal is 1).  The exact
sign condition is derived symbolically and checked numerically below.
"""
import itertools
import json
import sys
from fractions import Fraction

sys.path.insert(0, "/home/wufy/projects/LKH3/tsp/routes/r5_a10")
from core import *  # noqa: F403

NAMES = [0, 1, 2, 3]
TOURS = all_tours(4)


def w_family(a, b):
    w = {}
    for u, v in itertools.combinations(NAMES, 2):
        w[frozenset((u, v))] = a if frozenset((u, v)) in (frozenset((0, 1)), frozenset((2, 3))) else b
    return w


def row(a, b):
    from fractions import Fraction as Fr
    a, b = Fr(a), Fr(b)
    w = w_family(a, b)
    best, arg = optima(4, w)
    n = len(arg)

    def pr(pred):
        return Fr(sum(1 for t in arg if pred(t)), n)

    out = {"a": str(a), "b": str(b), "cstar": str(best),
           "n_opt": n,
           "opt_tours": [" ".join(sorted("".join(map(str, sorted(e))) for e in t)) for t in arg],
           "R_edge01": str(pr(lambda t: frozenset((0, 1)) in t)),
           "R_edge23": str(pr(lambda t: frozenset((2, 3)) in t)),
           "R_edge02": str(pr(lambda t: frozenset((0, 2)) in t)),
           "R_edge03": str(pr(lambda t: frozenset((0, 3)) in t)),
           "R_edge12": str(pr(lambda t: frozenset((1, 2)) in t)),
           "R_edge13": str(pr(lambda t: frozenset((1, 3)) in t)),
           "R_F_both_a": str(pr(lambda t: frozenset((0, 1)) in t and frozenset((2, 3)) in t)),
           "R_F_no_a": str(pr(lambda t: frozenset((0, 1)) not in t and frozenset((2, 3)) not in t)),
           }
    p1 = Fr(out["R_edge01"]); p2 = Fr(out["R_edge23"]); pboth = Fr(out["R_F_both_a"])
    out["assoc_excess"] = str(pboth - p1 * p2)
    out["regime"] = "a<2b" if a < 2 * b else ("a=2b" if a == 2 * b else "a>2b")
    return out


if __name__ == "__main__":
    rows = [row(*x) for x in [(1, 1), (1, 2), (1, 3), (2, 3), (2, 5), (3, 5), (1, 10), (5, 10),
                              (1, 4), (2, 7)]]
    key = ["a", "b", "regime", "n_opt", "R_edge01", "R_edge23", "R_edge02", "R_F_both_a",
           "R_F_no_a", "assoc_excess"]
    print("\t".join(key))
    for r in rows:
        print("\t".join(str(r[k]) for k in key))
