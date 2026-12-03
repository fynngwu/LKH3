"""a8_qem — the one computed core case that decides the QEM analogy.

Claim under test (BRIEF item 1): the Quadric Error Metric is *additive and
accumulable*.  Two properties are being conflated:

  (P1) SUM OF QUADRATIC POTENTIALS.  Q(v) = sum_faces p_f p_f^T, error(v) =
       v^T Q v, and the error of a collapse is Q1 + Q2 evaluated at the new
       vertex.  This is what makes one pass O(#faces) and the merge O(1) per
       vertex.  Concretely: a corner (two planes) is a rank-2 quadric with
       error 2 at the unit block diagonal vertex; a plane is rank 1 with error
       0 on itself; a boundary vertex carries the extra "boundary plane"
       quadric and costs 25 at distance 5 out of plane.
  (P2) EXACT COMPOSITION.  error(A collapsed with B) = error(A) + error(B), so
       a whole simplification sequence's error is the sum of its steps and is
       independent of the order in which the collapses are performed.

This script verifies (P1) exactly and shows what (P2) really means: the
collapse error is NOT a sum of the two vertices' own errors (it is
vbar (Q1+Q2) vbar, which depends on the new position vbar), and the sequence
error is the sum of the QEM-step errors *because* each original quadric term
is counted once per step in which it is involved -- i.e. (P2) is a
COUNTING IDENTITY over surviving terms, not a decomposition over the new
objects (a collapsed vertex is one new vector vbar, not the pair v1, v2).
Then it builds the combinatorial analogue on the 4-node
family c01=c23=a, others b, where the tour costs are 2a+2b, 2a+2b and 4b:
every single edge has R(e)=0, every pair of edges inside the all-b tour has
R(e,f)=2(b-a)^+, so the joint loss is NOT the sum of the single losses, NOT a
max, and NOT a quadratic in (b-a) except at the three data points a,b<=2
where 2(b-a) and 2(b-a)^2 coincide.

Command: .venv/bin/python -m tsp.routes.r5_a8.a8_qem
"""

from __future__ import annotations

import itertools
from typing import Dict, List

import numpy as np


# ---------------------------------------------------------------- QEM proper
def plane(p):
    p = np.asarray(p, float)
    return np.outer(p, p)


def qval(Q, v):
    h = np.array([v[0], v[1], v[2], 1.0])
    return float(h @ Q @ h)


def qem_witness():
    out = {}
    Q_plane = plane([0, 0, 1, 0])                      # z = 0
    Q_corner = plane([1, 0, 0, 0]) + plane([0, 1, 0, 0])   # x = 0 and y = 0
    Q_bdy = Q_corner + plane([0, 0, 1, 0])             # three planes
    out["plane_error_at_(3,4,0)"] = qval(Q_plane, (3, 4, 0))
    out["corner_error_at_(1,1,0)"] = qval(Q_corner, (1, 1, 0))
    out["boundary_error_at_(0,0,5)"] = qval(Q_bdy, (0, 0, 5))
    out["corner_rank"] = int(np.linalg.matrix_rank(Q_corner))
    out["plane_rank"] = int(np.linalg.matrix_rank(Q_plane))
    # (P1) accumulation is associative and O(1)
    Qa, Qb, Qc = Q_corner, Q_bdy, Q_plane
    out["accumulation_assoc"] = bool(np.allclose((Qa + Qb) + Qc, Qa + (Qb + Qc)))
    # collapse v1=(1,0,0), v2=(0,1,0) with two corner quadrics, midpoint rule
    Q = Q_corner + Q_corner
    out["collapse_error_mid"] = qval(Q, (0.5, 0.5, 0))
    out["sum_of_own_errors"] = qval(Q_corner, (1, 0, 0)) + qval(Q_corner, (0, 1, 0))
    return out


def qem_counting_identity():
    """Why (P2) holds for QEM: the accumulated quadric is the sum over
    *surviving* original face terms, and each collapse step touches each
    surviving term exactly once.  Therefore sum_steps [error added by step] =
    sum_faces [final error term] -- a counting identity over the ORIGINAL
    terms.  The order dependence enters only through how many terms a step
    touches, not through the algebra."""
    # two independent collapses on two disjoint plane clusters: order-free
    Qa = plane([0, 0, 1, 0]); Qb = plane([0, 1, 0, 0])
    v = (1.0, 1.0, 0.0)
    both = qval(Qa + Qb, v)
    seq1 = qval(Qa, v) + qval(Qb, v)     # count terms, not objects
    return {"joint_after_both_collapses": both,
            "sum_of_terms": seq1,
            "identity_holds": abs(both - seq1) < 1e-12,
            "note": "the identity is over the SUM OF TERMS of the shared quadric; "
                    "the two collapses must both be evaluated at the SAME point v, "
                    "which is exactly what a TSP lock does not have"}
# ---------------------------------------------------------------- the TSP analogue
def sym4(a, b):
    C = np.full((4, 4), b, dtype=np.int64)
    np.fill_diagonal(C, 0)
    C[0, 1] = C[1, 0] = a
    C[2, 3] = C[3, 2] = a
    return C


def tours4():
    return [(0, 1, 2, 3), (0, 1, 3, 2), (0, 2, 1, 3)]


def cost(C, t):
    return int(sum(C[t[i], t[(i + 1) % 4]] for i in range(4)))


def edges(t):
    return {frozenset((t[i], t[(i + 1) % 4])) for i in range(4)}


def R(C, F):
    o = min(cost(C, t) for t in tours4())
    vals = [cost(C, t) - o for t in tours4() if all(e in edges(t) for e in F)]
    return min(vals) if vals else None


def tsp_analogue(a, b):
    C = sym4(a, b)
    e = frozenset((1, 2))       # edges of the all-b tour 0-2-1-3
    f = frozenset((0, 2))
    return {"a": a, "b": b,
            "tour_costs": sorted(cost(C, t) for t in tours4()),
            "R(e)": R(C, [e]), "R(f)": R(C, [f]), "R(e,f)": R(C, [e, f]),
            "2(b-a)+": 2 * max(0, b - a),
            "2(b-a)^2": 2 * max(0, b - a) ** 2}


if __name__ == "__main__":
    w = qem_witness()
    print("== QEM (P1): the quadric is a sum of rank-1 plane terms ==")
    for k, v in w.items():
        print("  %-32s %s" % (k, v))
    assert w["plane_error_at_(3,4,0)"] == 0.0
    assert w["corner_error_at_(1,1,0)"] == 2.0
    assert w["boundary_error_at_(0,0,5)"] == 25.0
    assert w["accumulation_assoc"]

    print("\n== QEM (P2): why the accumulation is exact ==")
    print(" ", qem_counting_identity())

    print("\n== the combinatorial analogue: 4-node family c01=c23=a, else b ==")
    tab = [tsp_analogue(a, b) for (a, b) in [(1, 2), (2, 3), (1, 5), (3, 2), (2, 2)]]
    for r in tab:
        print("  %s" % r)
    r = tsp_analogue(1, 5)
    assert r["R(e)"] == 0 and r["R(f)"] == 0 and r["R(e,f)"] == 8
    print("\n  -> the joint loss is not the sum of parts (0+0 != 8) and not a max")
    print("     (max = 0 != 8); the quadratic form 2(b-a)^2 overshoots by the")
    print("     factor (b-a) unless b-a in {0,1}.")
