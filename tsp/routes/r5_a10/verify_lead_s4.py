"""Block 1 verification of the Lead's RESEARCH_STATE_ROUND5.md §4 claims.

Each check re-derives the Lead's number with auditor code (core.py) and, where
useful, with the Lead's own instrument (tsp.mathtools.coarsen) as a *rerun*, not
as an independent control.

Definitions: the Lead's `compression_error(C, F)` := min{c(T) : T tour, F <= T}
- opt(C).  It is an INTEGER, not a probability.  The auditor's item (i)-(ii)
guesses "R = P(optimal)" were wrong readings of the symbol; the audit report
records this and evaluates the claims under the Lead's definition (compression
error), which is the only reading under which the numbers 0 / 2 / 2(b-a)^+ are
consistent.
"""
import itertools
import json
import sys

import numpy as np

sys.path.insert(0, "/home/wufy/projects/LKH3")
sys.path.insert(0, "/home/wufy/projects/LKH3/tsp/routes/r5_a10")
from core import all_tours, cost, vertex_seq_from_tour  # noqa: E402


def ecost(C, e):
    a, b = tuple(e)
    return int(C[a, b])


def tcost(C, t):
    return sum(ecost(C, e) for e in t)


def cerror(C, F):
    """Auditor's compression_error: independent of coarsen.py."""
    n = len(C)
    w = {frozenset(e): int(C[e[0], e[1]]) for e in itertools.combinations(range(n), 2)}
    F = frozenset(F)
    best = None
    for t in all_tours(n):
        if F <= t:
            c = sum(w[e] for e in t)
            if best is None or c < best:
                best = c
    if best is None:
        return None
    o = min(sum(w[e] for e in t) for t in all_tours(n))
    return best - o


def rect(a, b):
    pts = [(0, 0), (a, 0), (a, b), (0, b)]     # A,B,C,D  == coarsen._rect
    C = np.zeros((4, 4), dtype=np.int64)
    for i in range(4):
        for j in range(4):
            C[i, j] = abs(pts[i][0] - pts[j][0]) + abs(pts[i][1] - pts[j][1])
    return C


def sym4(a, b):
    C = np.full((4, 4), b, dtype=np.int64)
    np.fill_diagonal(C, 0)
    C[0, 1] = C[1, 0] = a
    C[2, 3] = C[3, 2] = a
    return C


def claude(cases):
    out = []
    # --- A1 clause 1: rectangle opt = 2a+2b, every side has R = 0, R(AC)=R(BD)=2min(a,b)
    sides = [frozenset((0, 1)), frozenset((1, 2)), frozenset((2, 3)), frozenset((3, 0))]
    diags = [frozenset((0, 2)), frozenset((1, 3))]
    bad = []
    for a in range(1, 6):
        for b in range(1, 6):
            C = rect(a, b)
            o = min(tcost(C, t) for t in all_tours(4))
            if o != 2 * a + 2 * b:
                bad.append(("opt", a, b, o))
            for e in sides:
                if cerror(C, [e]) != 0:
                    bad.append(("side", a, b, sorted(e), cerror(C, [e])))
            for e in diags:
                if cerror(C, [e]) != 2 * min(a, b):
                    bad.append(("diag", a, b, sorted(e), cerror(C, [e])))
    out.append({"claim": "rect opt=2a+2b; sides R=0; R(AC)=R(BD)=2min(a,b) on a,b in 1..5",
                "result": "PASS" if not bad else "FAIL", "counterexamples": bad[:5]})

    # --- A2 clause: sym4 every single edge R = 0; R(e,f)=2(b-a)^+ for a pair in all-b tour
    pairs_in_all_b = [frozenset((0, 2)), frozenset((0, 3)), frozenset((1, 2)), frozenset((1, 3))]
    alla = [frozenset((0, 1)), frozenset((2, 3))]
    bad = []
    for a in range(1, 9):
        for b in range(1, 9):
            C = sym4(a, b)
            for e in alla + pairs_in_all_b:
                if cerror(C, [e]) != 0:
                    bad.append(("single", a, b, sorted(e), cerror(C, [e])))
            for e, f in itertools.combinations(pairs_in_all_b, 2):
                got = cerror(C, [e, f])
                if got != max(0, 2 * (b - a)):
                    bad.append(("pair", a, b, sorted(e), sorted(f), got,
                                max(0, 2 * (b - a))))
            for e in alla:
                for f in pairs_in_all_b:
                    got = cerror(C, [e, f])
                    want = max(0, 2 * (b - a))  # predicted by additivity I = 0 here
                    if got != want:
                        bad.append(("mixed-pair", a, b, sorted(e), sorted(f), got, want))
    out.append({"claim": "sym4: every single-edge R=0; every b-b pair R=2(b-a)^+; "
                         "interaction I=+2(b-a)^+ > 0 iff b>a",
                "result": "PASS" if not bad else "FAIL", "counterexamples": bad[:5],
                "note": "checked a,b in 1..8 over all 6 pairs (4 all-b pairs and the "
                        "4 mixed a-b pairs); b-b pairs are the only pairs inside the "
                        "all-b tour, which is the Lead's stated scope"})

    # --- A2 clause: "three tours cost 2a+2b, 2a+2b, 4b"
    from core import all_tours as at
    C = sym4(2, 3)
    cs = sorted(tcost(C, t) for t in at(4))
    out.append({"claim": "sym4 tour costs are 2a+2b, 2a+2b, 4b",
                "result": "PASS" if cs == sorted([2 * 2 + 2 * 3, 2 * 2 + 2 * 3, 4 * 3]) else "FAIL",
                "observed": cs})

    # --- A2 clause: "the joint failure needs b > a strictly"   (the sign condition)
    # R(e,f) > 0 iff 2(b-a) > 0 iff b > a : TRUE.  But is the *sign* the right
    # partition?  Check the opposite regime: what does R look like for b <= a.
    sign = []
    for a in range(1, 6):
        for b in range(1, 6):
            C = sym4(a, b)
            for e, f in itertools.combinations(pairs_in_all_b, 2):
                got = cerror(C, [e, f])
                if (got > 0) != (b > a):
                    sign.append((a, b, got))
    out.append({"claim": "positive interaction iff b > a strictly",
                "result": "PASS" if not sign else "FAIL", "counterexamples": sign[:5]})

    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    claude([])
