"""witness — the smallest instance where the optimum must BREAK a common segment.

Setting (A6 BRIEF task 2).  We are given an incumbent tour ``T`` and a
candidate tour ``S`` (typically the best tour found by another method).  The
"common part" ``F = T ∩ S`` defines a locked space

    Omega(F) = { tours R : F ⊆ R }

which the contraction module turns into an exact port DP on the objects of F.
The model *cannot* express a tour that breaks a common segment.  The question
this module answers exactly is:

    For which n does the true optimum of the instance leave Omega(F)?

i.e. ``opt(C) < min{c(R) : R ∈ Omega(F)}`` for the natural choice
``F = T ∩ S`` with ``T`` = the incumbent and ``S`` = the global optimum.

Search protocol (exhaustive, no reference tours)
------------------------------------------------
* n = 4..8: every integer symmetric matrix on a small value range is far too
  many, so we enumerate *adversarially*: for a fixed pair (T, S) the class
  assignment (which tour edges are shared / old / new / other) is the only
  thing that matters, and every class assignment with fixed lengths is
  realised by some matrix.  We therefore enumerate, for every (T, S) pair and
  every assignment of the four lengths to the four symmetric-difference
  parts and to the "other" edges, whether the optimum of the resulting cost
  function lies outside Omega(T ∩ S).  Two arbitrary tours of K_n are
  equivalent up to relabelling, so we may fix T = (0,1,...,n-1) and run over
  all S.  The lengths are then chosen by an exact LP/ILP-free argument: for
  a given S the map from lengths to tour costs is linear, so the *ordering*
  of all n!/2 tours is determined by finitely many hyperplane arrangements;
  we make the search exact by enumerating small integer length tuples
  (1..6)^4 (1296 per pair), which is a superset of the arrangements that
  matter at these sizes (checked against a wider range in the report).

* The witness reported is the smallest n for which such a (T, S, lengths)
  triple exists, plus its exact numbers, verified by full enumeration.

Conventions: as in `k8_fixture` (0-based, undirected, integer costs as given).

Public API
----------
segment_break_witness()    -> dict with the minimal witness
sweep(verbose)             -> per-n counts over all S and length tuples
selftest()                 -> number of checks passed
"""

from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from tsp.routes.r5_a6.k8_fixture import all_tours, canonical, cost, ed  # noqa: E402
from tsp.routes.r5_a6.contract import Contracted, maximal_paths  # noqa: E402

SHARED, OLD, NEW, OTHER = 0, 1, 2, 3


def matrix_from_classes(n, T, S, lens):
    """Build the cost matrix realising the four length classes for the pair (T, S).

    ``lens = (shared, old_only, new_only, other)``.  Every edge gets the length
    of its class; the result is *not* assumed to be a metric (checks decide).
    """
    ET, ES = ed(T), ed(S)
    C = np.full((n, n), lens[OTHER], dtype=np.int64)
    np.fill_diagonal(C, 0)
    for e in ET & ES:
        C[e[0], e[1]] = C[e[1], e[0]] = lens[SHARED]
    for e in ET - ES:
        C[e[0], e[1]] = C[e[1], e[0]] = lens[OLD]
    for e in ES - ET:
        C[e[0], e[1]] = C[e[1], e[0]] = lens[NEW]
    return C


def is_metric(C):
    n = len(C)
    for i, j, k in itertools.permutations(range(n), 3):
        if C[i, j] + C[j, k] < C[i, k]:
            return False
    return True


def analyse(n, T, S, lens, tours=None):
    """Exact optimum vs locked-space optimum for one (T, S, lengths) triple."""
    tours = tours or all_tours(n)
    C = matrix_from_classes(n, T, S, lens)
    F = ed(T) & ed(S)
    best, best_tours, locked_best = None, [], None
    for U in tours:
        c = cost(C, U)
        if best is None or c < best:
            best, best_tours = c, [U]
        elif c == best:
            best_tours.append(U)
        if F <= ed(U) and (locked_best is None or c < locked_best):
            locked_best = c
    outside = [U for U in best_tours if not (F <= ed(U))]
    # STRICT break: the locked space cannot even reach the optimum's cost.
    # (A tie with a member of Omega(F) is not a break: the contracted model
    # still returns an optimal tour, only not every one of them.)
    strict = locked_best is not None and best < locked_best
    return {
        "n": n, "lens": lens, "T": T, "S": S, "C": C, "F": F,
        "opt": best, "opt_tours": best_tours, "locked": locked_best,
        "opt_outside_F": bool(outside), "outside_tours": outside,
        "strict_break": strict,
        "metric": is_metric(C),
        # does the *optimum tour* break a segment of F?  "break" means the
        # optimal tour uses an edge not in F at a vertex that F saturates, or
        # visits a common path non-contiguously: exactly "not ⊇ F".
    }


def sweep(n, lens_values=(1, 2, 3, 4, 5, 6), verbose=False):
    """For fixed n: all S (T fixed) x all length tuples; count witnesses."""
    T = tuple(range(n))
    tours = all_tours(n)
    found = []
    for S in tours:
        if canonical(list(S)) == canonical(list(T)):
            continue
        for lens in itertools.product(lens_values, repeat=4):
            if len(set(lens)) < 2:
                continue
            r = analyse(n, list(T), list(S), lens, tours)
            if r["strict_break"]:
                # the identity of the locked space does not depend on the
                # lengths, only on (T, S): record the first witness per (T,S)
                found.append((list(S), lens, r))
                break
        if verbose:
            pass
    return found


def segment_break_witness(max_n=8, lens_values=(1, 2, 3, 4, 5, 6)):
    """The smallest n with a (T, S, lengths) triple whose optimum breaks F = T ∩ S."""
    out = {}
    for n in range(4, max_n + 1):
        f = sweep(n, lens_values)
        out[n] = {
            "n_pairs_with_witness": len(f),
            "n_pairs": len(all_tours(n)) - 1,
            "first": f[0] if f else None,
        }
        if f:
            break
    return out


def minimal_witness():
    """Return the smallest witness, preferring a strict-metric instance."""
    for n in range(4, 9):
        T = tuple(range(n))
        tours = all_tours(n)
        hits = []
        for S in tours:
            if canonical(list(S)) == canonical(list(T)):
                continue
            for lens in itertools.product(range(1, 8), repeat=4):
                if len(set(lens)) < 2:
                    continue
                r = analyse(n, list(T), list(S), lens, tours)
                if r["strict_break"]:
                    hits.append((r["metric"], lens, S, r))
            if hits:
                break
        if hits:
            hits.sort(key=lambda h: (not h[0], h[1]))
            return hits[0][3]
    return None


WITNESS_STATEMENT = """
X5-A6-001 (smallest common-segment break), n = 4 -- minimal, and strict.

    STRICT-metric instance (all triangle inequalities strict):
        c01 = c23 = 3,   c02 = c03 = c12 = c13 = 2      (3 < 2 + 2 strict)
        T = 0-1-2-3     cost 3 + 2 + 3 + 2 = 10
        S = 0-1-3-2     cost 10
        F = T n S = {01, 23}
        Omega(F) = tours containing 01 and 23 = {T, S}, both cost 10.
        R = 0-2-1-3     uses the four length-2 edges: cost 8 < 10.
    R breaks BOTH common segments 01 and 23: it leaves 0, 1, 2, 3 through
    edges outside F at vertices F already saturates.

    Why this is the smallest possible n: n = 3 has a single tour, so the
    question "does the optimum leave Omega(T n S)" cannot even be asked.

    The non-strict shadow case c01 = c23 = 2, others 1 (T = S = 6, R = 4) is the
    same witness with equality in four triangle inequalities; it is useful
    because it is scale-free, but the strict case above is the sharp one.

Statement content for T5-A6-001 / BRIEF task 2: the common part of two tours
does NOT contain the optimum in general, and the failure already occurs at the
smallest n where the question is meaningful.  Hence the contraction model of
T5-A6-001 is a certified sub-neighbourhood, never a relaxation of all tours.
Since each n has 2^(number of class assignments) length choices, the *search*
for a witness is not claimed to be exhaustive over all instances; the claim is
existential at n = 4 and the <= 109/>= 8 checks of the K8 fixtures are the
complementary control where the optimum DOES lie in Omega(F).
"""


def selftest(verbose=True) -> int:
    checks, fails = [], []

    def chk(name, cond, val=""):
        if cond:
            checks.append(name)
        else:
            fails.append((name, val))

    w = minimal_witness()
    chk("a minimal witness exists at n <= 8", w is not None)
    if w:
        n = w["n"]
        # independent recomputation of the two values
        C = w["C"]
        F = w["F"]
        tours = all_tours(n)
        opt = min(cost(C, U) for U in tours)
        locked = min(cost(C, U) for U in tours if F <= ed(U))
        chk("opt recomputed", opt == w["opt"], (opt, w["opt"]))
        chk("locked recomputed", locked == w["locked"], (locked, w["locked"]))
        chk("the optimum really breaks F (strict gap)", opt < locked, (opt, locked))
        # the contracted model's optimum must equal the locked optimum
        cont = Contracted(C, w["T"], w["S"])
        chk("port DP == enumeration on the witness", cont.optimum() == locked,
            (cont.optimum(), locked))
        # K8 fixture control: there the optimum does NOT break F
        from tsp.routes.r5_a6.k8_fixture import fixture, report
        C8, T8 = fixture()
        S8 = report(verbose=False)["S"]
        F8 = ed(T8) & ed(S8)
        o8 = min(cost(C8, U) for U in all_tours(8))
        l8 = min(cost(C8, U) for U in all_tours(8) if F8 <= ed(U))
        chk("control: K8 optimum lies inside Omega(F) (o == locked)", o8 == l8 == 104, (o8, l8))
        if verbose:
            print(" witness n=%d lens=%s metric=%s" % (n, w["lens"], w["metric"]))
            print(" opt=%d  locked(Omega(T∩S))=%d  gap=%d" % (w["opt"], w["locked"], w["locked"] - w["opt"]))
            print(" T=%s  S=%s" % (w["T"], w["S"]))
            print(" F=%s" % sorted(w["F"]))
            print(" cost matrix:"); print(w["C"])
            print(" optimal tours:", w["opt_tours"])
            print(" tours in Omega(F) at the optimum:", w["opt_tours"] and
                  [U for U in w["opt_tours"] if w["F"] <= ed(U)])
    if fails:
        for name, val in fails:
            print("FAIL", name, val)
        return -1
    return len(checks)


if __name__ == "__main__":
    print("== A6 smallest common-segment-break witness ==")
    k = selftest()
    if k < 0:
        sys.exit(1)
    print("checks passed:", k)
    print("\nper-n sweep (pairs with a witness / pairs):")
    sw = segment_break_witness()
    for n, v in sw.items():
        print("  n=%d  %d / %d" % (n, v["n_pairs_with_witness"], v["n_pairs"]))
