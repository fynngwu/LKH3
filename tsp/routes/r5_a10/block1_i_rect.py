"""Block 1 item (i): R(F) for the Manhattan rectangle family.

BLIND derivation (written before reading any Round-5 route file).

Setup.  Rectangle corners with L1 (= Manhattan) distances, corners
    P = (0,0)   Q = (a,0)   R = (0,b)   S = (a,b)
    d(PQ)=a  d(RS)=a  d(PR)=b  d(QS)=b  d(PS)=a+b  d(QR)=a+b
(WLOG a <= b by interchanging the names of the horizontal/vertical axes; the
distance matrix is symmetric under a <-> b.)

n = 4, so there are exactly 3 undirected Hamiltonian cycles:
    T1 = P-Q-S-R-P : {PQ, QS, SR, RP}   the perimeter
    T2 = P-Q-R-S-P : {PQ, QR, RS, SP}   uses diagonal QR
    T3 = P-R-Q-S-P : {PR, RQ, QS, SP}   uses diagonal RQ, QR

Costs:
    c1 = a + b + a + b       = 2a + 2b
    c2 = a + (a+b) + a + (a+b) = 4a + 2b   ... wait: PQ=a, QR=a+b, RS=a, SP=a+b
         -> c2 = 2a + 2(a+b) = 4a + 2b
    c3 = b + (a+b) + b + (a+b) = 2b + 2(a+b) = 2a + 4b
With a <= b:  c1 = 2a+2b <= c2 = 4a+2b (diff 2a >= 0) and c1 <= c3 (diff 2a).
c2 <= c3 iff 2a <= 2b iff a <= b.  So the unique optimum is T1 whenever a < b;
at a = b all three tie (Pauli/equilateral case).

Hence R(any single tour) = 1 for a < b, and the "interaction" R(pair) etc are
trivial.  The nontrivial object is the *family* R over direction classes; see
the family computations below.

Claim under test (from the BRIEF):  R(diagonal) = 2*min(a,b).
Evidence:  none of the three tours above gives this.  What is 2*min(a,b)?  It is
the *dep* of the best tour containing a given diagonal relative to the optimum:
    min over tours containing PS:  T2 or T3, both cost min(c2,c3) = 2a+4b if a<=b
    wait -- T2 contains SP and T3 contains SP; both contain PS.
    min_{T ni PS} c(T) = min(c2, c3) = c2 if a<=b = 4a+2b
    dep = cost - c* = (4a+2b) - (2a+2b) = 2a = 2 min(a,b).   <-- matches
    min_{T ni PQ (a side)} c(T) = c1 = 2a+2b, so dep(side) = 0.
So "R(diagonal) = 2 min(a,b)" is true exactly if R := dep, not if R := P(opt).
We compute both and report which reading is consistent.
"""
import json
import sys
from fractions import Fraction

sys.path.insert(0, "/home/wufy/projects/LKH3/tsp/routes/r5_a10")
from core import *  # noqa: F403


def rect_case(a, b):
    names = ["P", "Q", "R", "S"]
    coords = {"P": (0, 0), "Q": (a, 0), "R": (0, b), "S": (a, b)}
    d = {}
    for u, v in itertools.combinations(names, 2):
        d[frozenset((u, v))] = abs(coords[u][0] - coords[v][0]) + abs(coords[u][1] - coords[v][1])
    f = lambda u, v: frozenset((u, v))  # noqa: E731
    T1 = frozenset([f("P", "Q"), f("Q", "S"), f("S", "R"), f("R", "P")])
    T2 = frozenset([f("P", "Q"), f("Q", "R"), f("R", "S"), f("S", "P")])
    T3 = frozenset([f("P", "R"), f("R", "Q"), f("Q", "S"), f("S", "P")])
    ts = [T1, T2, T3]
    c = [sum(d[e] for e in t) for t in ts]
    return dict(edges=d, tours=ts, c=c, T1=T1, T2=T2, T3=T3)


def analyse(a, b):
    r = rect_case(a, b)
    c = r["c"]
    cstar = min(c)
    out = {
        "a": a, "b": b,
        "c1_perimeter": c[0], "c2": c[1], "c3": c[2],
        "c_formula_check": [2 * a + 2 * b, 4 * a + 2 * b, 2 * a + 4 * b] == c,
    }
    # dep values (cost of best tour containing / excluding an edge, minus c*)
    for nm in ["P", "Q", "R", "S"]:
        for m2 in names_after(nm):
            e = frozenset((nm, m2))
            dep_in = min(cc for t, cc in zip(r["tours"], c) if e in t) - cstar
            dep_out = min((cc for t, cc in zip(r["tours"], c) if e not in t), default=None)
            out[f"dep_has_{nm}{m2}"] = dep_in
            out[f"dep_lacks_{nm}{m2}"] = None if dep_out is None else dep_out - cstar
    # the two readings of R(PS) (a diagonal) and R(PQ) (a side)
    PS = frozenset(("P", "S"))
    PQ = frozenset(("P", "Q"))
    best_idx = [i for i, v in enumerate(c) if v == cstar]
    out["R_P(opt)_diagPS"] = str(Fraction(sum(1 for i in best_idx if PS in r["tours"][i]),
                                         len(best_idx)))
    out["R_P(opt)_sidePQ"] = str(Fraction(sum(1 for i in best_idx if PQ in r["tours"][i]),
                                         len(best_idx)))
    out["2min(a,b)"] = 2 * min(a, b)
    out["dep_diagPS"] = out["dep_has_PS"]
    out["dep_sidePQ"] = out["dep_has_PQ"]
    return out


def names_after(nm):
    return [x for x in ["P", "Q", "R", "S"] if x != nm]


if __name__ == "__main__":
    rows = []
    for a, b in [(1, 2), (1, 3), (2, 3), (3, 5), (1, 10), (4, 4), (2, 2)]:
        rows.append(analyse(a, b))
    print(json.dumps(rows, indent=1, default=str))
