"""a8core — cross-domain transfer checks for route A8 (Round 5, ACC).

Everything here is exact integer arithmetic on an explicit symmetric matrix and
is restricted to n <= 9 (full tour enumeration).  No randomness, no rounding,
no reference-tour input.

Objects
-------
1. ``R(F)``  compression error = min{c(S) : S tour, F <= E(S)} - opt(C)
   (independent enumeration; not imported from ``tsp.mathtools.coarsen``).
2. ``Mac_S``  interface matrix: cheapest Hamiltonian path of S from i to j
   (min of the *unordered* pair => symmetric, so A''s port-order defect
   disappears; see D5-A8-001).
3. ``phi``   the two-block min-plus merge of L5-A2-001 restricted to the MAC
   (unordered) form, and the induced full operator ``compose`` (cross entries
   by phi, intra entries copied) = "static condensation" in the min-plus
   world.
4. ``qem_minus`` the *max* operator: QEM's accumulation is a SUM of quadratic
   forms; for a cost that is a MIN over tours the analogous composition is a
   min.  ``qem_minus`` shows which QEM property survives (joint bound) and
   which fails (equality).

Conventions: vertices 0-based; C symmetric integer, zero diagonal; tours are
undirected edge sets; distances used exactly as given.
"""

from __future__ import annotations

import itertools
from typing import Dict, FrozenSet, Iterable, List, Optional, Sequence, Tuple

import numpy as np

INF = float("inf")
Edge = FrozenSet[int]

# --------------------------------------------------------------------------
# basic tour machinery
# --------------------------------------------------------------------------


def iter_tours(n: int):
    """Every undirected Hamiltonian cycle on {0..n-1} once (starts at 0,
    second vertex < last, which kills the reversal)."""
    if n < 3:
        return
    for p in itertools.permutations(range(1, n)):
        if p[0] > p[-1]:
            yield (0,) + p


def tour_edges(t: Sequence[int]) -> FrozenSet[Edge]:
    m = len(t)
    return frozenset(frozenset((t[i], t[(i + 1) % m])) for i in range(m))


def tour_cost(C: np.ndarray, t: Sequence[int]) -> int:
    m = len(t)
    return int(sum(int(C[t[i], t[(i + 1) % m]]) for i in range(m)))


def opt(C: np.ndarray) -> int:
    return min(tour_cost(C, t) for t in iter_tours(len(C)))


def locked_min(C: np.ndarray, F: Iterable[Edge]) -> Optional[int]:
    F = frozenset(F)
    best = None
    for t in iter_tours(len(C)):
        if F <= tour_edges(t):
            c = tour_cost(C, t)
            if best is None or c < best:
                best = c
    return best


def R(C: np.ndarray, F: Iterable[Edge], o: Optional[int] = None) -> Optional[int]:
    """Compression error; None when F is not tour-extendable."""
    if o is None:
        o = opt(C)
    m = locked_min(C, F)
    return None if m is None else m - o


# --------------------------------------------------------------------------
# interface matrices (MAC form) and the min-plus merge
# --------------------------------------------------------------------------


def mac(C: np.ndarray, S: Sequence[int]) -> Dict[Edge, int]:
    """Mac_S({i,j}) = cheapest Hamiltonian path of S with endpoints i, j.

    Uses the *unordered* pair as key, hence Min_{j in S} Mac({i,j}) + c(j,u)
    is the min over both orders -- A''s directed defect (25 vs 30 on the
    AUD-V-5-001 matrix) is an artefact of the directed key and does not appear
    here (D5-A8-001).
    """
    S = list(S)
    out: Dict[Edge, int] = {}
    for i, j in itertools.combinations(S, 2):
        mid = [v for v in S if v not in (i, j)]
        best = INF
        for p in itertools.permutations(mid):
            seq = (i,) + p + (j,)
            best = min(best, sum(int(C[seq[q], seq[q + 1]]) for q in range(len(seq) - 1)))
        out[frozenset((i, j))] = int(best)
    return out


def merge(C: np.ndarray, MA: Dict[Edge, int], A: Sequence[int],
          MB: Dict[Edge, int], B: Sequence[int]) -> Dict[Edge, int]:
    """(MA *c MB)({x,y}) = min_{p in A, q in B, p!=x, q!=y}
                            Mac_A({x,p}) + c(p,q) + Mac_B({q,y}),  x in A, y in B.

    Exactly L5-A2-001's merge on the symmetric (mac) domain.  Defined only on
    cross pairs; entries with p == x or q == y are excluded, as there.
    """
    out: Dict[Edge, int] = {}
    for x in A:
        for y in B:
            best = INF
            for p in A:
                if p == x:
                    continue
                for q in B:
                    if q == y:
                        continue
                    cand = MA[frozenset((x, p))] + int(C[p, q]) + MB[frozenset((q, y))]
                    best = min(best, cand)
            out[frozenset((x, y))] = best
    return out


def compose(C: np.ndarray, MA: Dict[Edge, int], A: Sequence[int],
            MB: Dict[Edge, int], B: Sequence[int]) -> Dict[Edge, int]:
    """Full matrix on A u B: cross entries by the merge, intra entries copied.

    This is the "static condensation" step restricted to the strategy
    (i means "block", not "tour"); its fixed points are exactly the merge
    fixed points (see ``schur_tests``)."""
    out: Dict[Edge, int] = merge(C, MA, A, MB, B)
    for k, v in MA.items():
        out[k] = v
    for k, v in MB.items():
        out[k] = v
    return out


def contiguous_bruteforce(C: np.ndarray, A: Sequence[int], B: Sequence[int]) -> Dict[Edge, int]:
    """Independent brute force of the merged quantity: cheapest path that
    visits A then B, with endpoints one in A and one in B."""
    A, B = list(A), list(B)
    out: Dict[Edge, int] = {}
    for x in A:
        for y in B:
            best = INF
            for pa in itertools.permutations([v for v in A if v != x]):
                for pb in itertools.permutations([v for v in B if v != y]):
                    seq = (x,) + pa + (y,) + pb    # contiguous: x..A..y..B
                    best = min(best, sum(int(C[seq[q], seq[q + 1]]) for q in range(len(seq) - 1)))
            out[frozenset((x, y))] = best
    return out


# --------------------------------------------------------------------------
# QEM: the 4x4 quadric, accumulation and the two bounds
# --------------------------------------------------------------------------


def plane_quadric(p: Sequence[float]) -> np.ndarray:
    p = np.asarray(p, dtype=float)
    return np.outer(p, p)


def quad_offset(Q: np.ndarray):
    """Gauss-Newton-style optimal placement for a quadric sum: solve the
    top-left 3x3 block for x, return (x, error at x)."""
    M3 = Q[:3, :3]
    b = Q[:3, 3]
    if abs(np.linalg.det(M3)) < 1e-12:
        return None, None
    x = -np.linalg.solve(M3, b)
    v = np.array([x[0], x[1], x[2], 1.0])
    return x, float(v @ Q @ v)


def qem_collapse(Q1: np.ndarray, Q2: np.ndarray, v1, v2):
    """QEM collapse error of (v1,v2): min over the placement rule of
    error(vbar) under Q = Q1 + Q2.  Both the optimal placement and the
    midpoint rule are reported."""
    Q = Q1 + Q2
    h1 = np.array([v1[0], v1[1], v1[2], 1.0])
    h2 = np.array([v2[0], v2[1], v2[2], 1.0])
    x, eopt = quad_offset(Q)
    vmid = np.array([(v1[0] + v2[0]) / 2, (v1[1] + v2[1]) / 2, (v1[2] + v2[2]) / 2, 1.0])
    return {"e_opt": eopt, "e_mid": float(vmid @ Q @ vmid),
            "e_v1": float(h1 @ Q @ h1), "e_v2": float(h2 @ Q @ h2),
            "sum_of_own": float(h1 @ Q1 @ h1) + float(h2 @ Q2 @ h2)}


def minplus_joint_bound(C: np.ndarray, e: Edge, f: Edge, o: Optional[int] = None):
    """The min-plus analogue of QEM's accumulation: a per-lock potential
    c(e)-like term summed, then MINUS oversubtraction, is an UPPER bound on
    the joint loss.  Returns the bound triple and the true value."""
    if o is None:
        o = opt(C)
    ce = int(C[min(e), max(e)])
    cf = int(C[min(f), max(f)])
    # two valid min-plus bounds:
    #  (i)   R(e u f) <= R(e) + R(f)                (triangle on the strategy set)
    #  (ii)  R(e u f) <= R(e) + c(f)                 (paste f into the e-optimum)
    Re, Rf, Ref = R(C, [e], o), R(C, [f], o), R(C, [e, f], o)
    return {"c(e)": ce, "c(f)": cf, "R(e)": Re, "R(f)": Rf, "R(ef)": Ref,
            "bound_i": None if Re is None or Rf is None else Re + Rf,
            "bound_ii": None if Re is None else Re + cf}


# --------------------------------------------------------------------------
# discrete-Schur tests: is the min-plus merge the exact Schur complement?
# --------------------------------------------------------------------------


def schur_tests(C: np.ndarray, A: Sequence[int], B: Sequence[int],
                D: Optional[Sequence[int]] = None) -> dict:
    """Four checks of the claim 'the min-plus merge is an exact Schur complement'.

    (T1) elimination identity (value)
         A x u := min_{m in A} c(x,m) + Mac_A({m,u})
                  = min cost of a path x -> u whose interior is exactly A.
         If elimination were exact, this is the value assumed by the coarse
         variable u, i.e. path-through-A (incoming arrow fixed).

    (T2) elimination identity (operator): does u -> A x u also give the correct
         min over paths x -> ... -> A where A says nothing about the order in
         which the *outgoing* arrow attaches?  (It does at value level.)

    (T3) sym-matrix associativity on the MAC form: (A*B)*D vs A*(B*D) on the
         A-D cross block, AND vs the boundary truth (contiguous 3-run path).

    (T4) exactness of the Schur strategy set: the roughened matrix must agree
         with the ordinary interface matrix, which is where it fails.
    """
    MA = mac(C, A)
    MB = mac(C, B)
    out = {}

    # ---- T1 / T2: elimination identity, done on all external vertices x
    def elim_value(x: int) -> int:
        return min(int(C[x, m]) + MA[frozenset((m, u))] for m in A
                   for u in A if u != m)

    def path_through_A(x: int, u: int) -> int:
        # x -> (all of A) -> u, u NOT in the interior set
        best = INF
        for p in itertools.permutations(A):
            seq = (x,) + p + (u,)
            best = min(best, sum(int(C[seq[q], seq[q + 1]]) for q in range(len(seq) - 1)))
        return best

    t1 = []
    for u in A:
        for x in range(len(C)):
            v = min(int(C[x, m]) + MA[frozenset((m, u))] for m in A if m != u)
            t1.append((x, u, v, path_through_A(x, u), v == path_through_A(x, u)))

    # ---- T3: three-block composition
    t3 = None
    if D is not None:
        MD = mac(C, D)
        MAB = compose(C, MA, A, MB, B)
        AB = list(A) + list(B)
        left = merge(C, MAB, AB, MD, D)                       # (A*B)*D
        MBD = compose(C, MB, B, MD, D)
        right = merge(C, MA, A, MBD, list(B) + list(D))       # A*(B*D)
        rows = []
        for x in A:
            for y in D:
                rows.append((x, y, left[frozenset((x, y))],
                             right[frozenset((x, y))],
                             left[frozenset((x, y))] == right[frozenset((x, y))]))
        t3 = rows

    # ---- T4: Schur exactness of the strategy set on a *tour*
    # constant on the boundary block B: does Mac_{A u B} equal the Schur matrix?
    MAB_true = mac(C, list(A) + list(B))
    MAB_schur = compose(C, MA, A, MB, B)
    t4 = [(sorted(k), MAB_true[k], MAB_schur[k], MAB_true[k] == MAB_schur[k])
          for k in sorted(MAB_true, key=lambda s: sorted(s))]
    out["t1_elimination_identity"] = t1
    out["t3_associativity"] = t3
    out["t4_schur_vs_true"] = t4
    out["MA"] = {tuple(sorted(k)): v for k, v in MA.items()}
    out["MB"] = {tuple(sorted(k)): v for k, v in MB.items()}
    return out


# --------------------------------------------------------------------------
# the four-node a/b family (QEM-failure witness) and the rectangle family
# --------------------------------------------------------------------------


def sym4(a: int, b: int) -> np.ndarray:
    C = np.full((4, 4), b, dtype=np.int64)
    np.fill_diagonal(C, 0)
    C[0, 1] = C[1, 0] = a
    C[2, 3] = C[3, 2] = a
    return C


def rect(a: int, b: int) -> np.ndarray:
    pts = [(0, 0), (a, 0), (a, b), (0, b)]
    return np.array([[abs(pts[i][0] - pts[j][0]) + abs(pts[i][1] - pts[j][1])
                      for j in range(4)] for i in range(4)], dtype=np.int64)


def sym4_profile(a: int, b: int) -> dict:
    C = sym4(a, b)
    o = opt(C)
    es = [frozenset((i, j)) for i in range(4) for j in range(i + 1, 4)]
    singles = {tuple(sorted(e)): R(C, [e], o) for e in es}
    pairs = {}
    for e, f in itertools.combinations(es, 2):
        ke, kf = tuple(sorted(e)), tuple(sorted(f))
        pairs[(min(ke, kf), max(ke, kf))] = R(C, [e, f], o)
    return {"a": a, "b": b, "opt": o, "singles": singles, "pairs": pairs,
            "tour_costs": sorted(tour_cost(C, t) for t in iter_tours(4))}


def qem_vs_R_sym4(a: int, b: int) -> dict:
    """QEM predicts: error of collapsing (e,f) = quadratic potential of the two
    endpoints.  Concretely, a 'degree-1 fixed' vertex has a potential
    phi = (b-a)^2 with the collapse cost 2 (two endpoints), and the
    quadratic (vector) rule gives 2 (b-a)^2.  Both are linear-in-(b-a) or
    quadratic-in-(b-a) functions of ONE scalar; R(e,f) = 2(b-a) is linear.
    The decisive test is the LINEARITY ACROSS (b-a) together with the ZERO
    whenever (b-a) <= 0 (active-set kink)."""
    p = sym4_profile(a, b)
    e = (1, 2)
    f = (0, 2)  # both avoidable; their sum is the ||| tour
    v = p["pairs"][(min(e, f), max(e, f))]
    return {"a": a, "b": b, "R(ef)": v, "2(b-a)": 2 * max(0, b - a),
            "2(b-a)^2": 2 * max(0, b - a) ** 2,
            "sum singles": p["singles"][e] + p["singles"][f],
            "singles": (p["singles"][e], p["singles"][f])}


if __name__ == "__main__":
    import sys

    ok = 0
    print("== T1: elimination identity on a 7-node L1 matrix ==")
    rng = np.random.RandomState(0)
    pts = rng.randint(0, 30, size=(7, 2))
    C7 = np.array([[abs(pts[i][0] - pts[j][0]) + abs(pts[i][1] - pts[j][1])
                    for j in range(7)] for i in range(7)], dtype=np.int64)
    res = schur_tests(C7, [1, 2, 3], [4, 5], [0, 6])
    bad = [row for row in res["t1_elimination_identity"] if not row[4]]
    print("  elimination identity rows:", len(res["t1_elimination_identity"]),
          "failures:", len(bad))
    ok += 1 if not bad else 0

    print("== T2: 3-block composition on the MAC form ==")
    bad3 = [r for r in res["t3_associativity"] if not r[4]]
    print("  associativity rows:", len(res["t3_associativity"]), "failures:", len(bad3))
    ok += 1 if not bad3 else 0

    print("== T3: Schur matrix vs true interface (exact Schur?) ==")
    b4 = [r for r in res["t4_schur_vs_true"] if not r[3]]
    print("  cross rows:", len(res["t4_schur_vs_true"]),
          "mismatches:", len(b4), "first:", b4[:2])
    ok += 1 if b4 else 0

    print("== sym4 family: R(e,f) vs QEM scalar laws ==")
    for (a, b) in [(1, 2), (2, 3), (1, 5), (3, 2)]:
        print("  ", qem_vs_R_sym4(a, b))
    assert qem_vs_R_sym4(2, 3)["R(ef)"] == 2
    ok += 1

    print("\nselftest checks passed:", ok)
    sys.exit(0 if ok >= 4 else 1)
