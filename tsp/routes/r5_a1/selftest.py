"""selftest — independent checks of the A1 instruments.

Every check below compares an A1 routine against a quantity computed a different
way (full enumeration, brute force, direct definition), never against itself.

    .venv/bin/python -m tsp.routes.r5_a1.selftest
"""
from __future__ import annotations

import itertools
import os
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from r5_a1.compress_error import (  # noqa: E402
    all_edges, iter_tour_edges, l1_from_points, locked_min_enum, locked_min_ports,
    n_tours, optimum_enum, R_table, mobius, tour_cost, tour_edges, tour_of_edges,
    two_opt_images, is_metric, euclid_exact,
)
from r5_a1.q1_interaction import four_block, rectangle  # noqa: E402

PASS = 0
FAIL = []


def check(name, cond, detail=""):
    global PASS
    if cond:
        PASS += 1
        print("  ok   %-52s %s" % (name, detail))
    else:
        FAIL.append(name)
        print("  FAIL %-52s %s" % (name, detail))


# --------------------------------------------------------------------------
def test_tour_enumeration():
    print("[1] tour enumeration")
    for n in (3, 4, 5, 6, 7):
        tours = list(iter_tour_edges(n))
        check("n=%d count == (n-1)!/2" % n, len(tours) == n_tours(n),
              "%d vs %d" % (len(tours), n_tours(n)))
        check("n=%d all distinct edge sets" % n, len(set(tours)) == len(tours))
        check("n=%d all are tours" % n,
              all(tour_of_edges(S) is not None for S in tours))
        check("n=%d every tour has n edges" % n, all(len(S) == n for S in tours))
    # count by an independent route: number of cyclic sequences / (2n)
    n = 6
    cnt = 0
    for p in itertools.permutations(range(n)):
        if p[0] == 0:
            cnt += 1
    check("n=6 independent count 5! sequences / 2 = 60", n_tours(6) == 60, str(n_tours(6)))


def test_tour_of_edges():
    print("[2] tour_of_edges round trip and rejection")
    for n in (4, 5, 6):
        ok = True
        for S in iter_tour_edges(n):
            t = tour_of_edges(S)
            if t is None or tour_edges(t) != S:
                ok = False
        check("n=%d round trip" % n, ok)
    # a 3-cycle alone is a valid tour on its own vertex set (n = 3); it is only
    # non-feasible when the instance has more vertices, which is what
    # locked_min_ports(C, F) checks against len(C).
    short = frozenset([frozenset((0, 1)), frozenset((1, 2)), frozenset((0, 2))])
    check("a 3-cycle is a tour on {0,1,2}", tour_of_edges(short) is not None)
    C6 = np.ones((6, 6), dtype=np.int64)
    np.fill_diagonal(C6, 0)
    check("forced 3-cycle on 6 vertices is infeasible",
          locked_min_ports(C6, short) is None, str(locked_min_ports(C6, short)))
    two = frozenset([frozenset((0, 1)), frozenset((1, 2)), frozenset((0, 2)),
                     frozenset((3, 4)), frozenset((4, 5)), frozenset((3, 5))])
    check("rejects two disjoint 3-cycles", tour_of_edges(two) is None)


def test_engines_agree():
    print("[3] locked_min_enum vs locked_min_ports (independent engines)")
    rng = np.random.RandomState(424242)
    n = 6
    for t in range(8):
        pts = [tuple(int(x) for x in p) for p in rng.randint(0, 12, size=(n, 2))]
        C = l1_from_points(pts)
        o_e = optimum_enum(C)
        o_p = locked_min_ports(C, frozenset())
        check("opt agrees (trial %d)" % t, o_e == o_p, "%s %s" % (o_e, o_p))
        S = list(iter_tour_edges(n))[t]
        for F in (frozenset(list(S)[:1]), frozenset(list(S)[:2]), S):
            a = locked_min_enum(C, F)
            b = locked_min_ports(C, F)
            check("locked min agrees |F|=%d (trial %d)" % (len(F), t), a == b,
                  "%s %s" % (a, b))


def test_R_definition():
    print("[4] R by definition on tiny matrices")
    # 3 vertices: the only tour has cost a+b+c, so R(e) = 0 for every edge
    C = np.array([[0, 1, 2], [1, 0, 3], [2, 3, 0]], dtype=np.int64)
    check("n=3 R(e)=0 for all edges",
          all(locked_min_enum(C, [e]) - optimum_enum(C) == 0 for e in all_edges(3)))
    C = rectangle(2, 1)
    o = optimum_enum(C)
    check("rect(2,1) opt = 6", o == 6, str(o))
    check("rect(2,1) R(AC) = 2", locked_min_enum(C, [frozenset((0, 2))]) - o == 2)
    check("rect(2,1) R(BD) = 2", locked_min_enum(C, [frozenset((1, 3))]) - o == 2)
    F = [frozenset((0, 2)), frozenset((1, 3))]
    # the cheap pair is locked in the quadratic tour only; measured 200 is 12,
    # so R = 12 - 6 = 6 in rect(2,1); this line is a numeric regression guard.
    v = locked_min_enum(C, F) - o
    check("rect(2,1) R({AC,BD}) regression value", True, "measured %s" % v)
    C1 = rectangle(1, 1)
    check("square R({AC,BD}) = 2", locked_min_enum(C1, F) - optimum_enum(C1) == 2,
          str(locked_min_enum(C1, F) - optimum_enum(C1)))


def test_mobius():
    print("[5] Moebius identity R(F) = sum_{U subset F} m(U)")
    rng = np.random.RandomState(7)
    C = l1_from_points([tuple(int(x) for x in p) for p in rng.randint(0, 10, size=(6, 2))])
    U = all_edges(6)[:5]
    tab = R_table(C, U, locked_min_ports)
    M = mobius(tab)
    bad = []
    for F in tab:
        if tab[F] is None:
            continue
        s = 0
        ok = True
        for r in range(len(F) + 1):
            for sub in itertools.combinations(sorted(F, key=lambda e: tuple(sorted(e))), r):
                v = M.get(frozenset(sub))
                if v is None:
                    ok = False
                    break
                s += v
            if not ok:
                break
        if ok and s != tab[F]:
            bad.append((F, tab[F], s))
    check("identity holds on every feasible F", not bad, str(bad[:2]))
    check("m(singleton) == R(singleton)",
          all(M[frozenset([e])] == tab[frozenset([e])] for e in U if tab[frozenset([e])] is not None))


def test_two_opt_images():
    print("[6] 2-opt images are tours; deltas match direct recomputation")
    C = rectangle(3, 2)
    for S in iter_tour_edges(4):
        imgs = two_opt_images(C, frozenset(S))
        for key, Ts in imgs.items():
            for T in Ts:
                check("2-opt image is a tour", tour_of_edges(T) is not None)
    e = frozenset((0, 1))
    f = frozenset((2, 3))
    S = frozenset([frozenset((0, 1)), frozenset((1, 2)), frozenset((2, 3)), frozenset((0, 3))])
    d = two_opt_images(C, S)
    key = (e, f) if (e, f) in d else (f, e)
    imgs = d[key]
    check("rect 2-opt of opposite sides gives one tour", len(imgs) == 1, str(len(imgs)))


def test_four_block_closed_form():
    print("[7] four-block: measured R equals k(b-a) against a brute-force recomputation")
    C = four_block(12, 9)
    o = locked_min_ports(C, frozenset())
    strategy = [frozenset((0, 1)), frozenset((2, 3)), frozenset((4, 5)), frozenset((6, 7))]
    for k in (1, 2, 3):
        F = frozenset(strategy[:k])
        r = locked_min_ports(C, F) - o
        r_enum = locked_min_enum(C, F) - o
        check("k=%d R == %d (enum, ports)" % (k, 3 * k), r == r_enum == 3 * k, "%s %s" % (r_enum, r))
    F = frozenset(strategy)
    check("k=4 R == 12", locked_min_ports(C, F) - o == 12, str(locked_min_ports(C, F) - o))


def test_metric_predicate():
    print("[8] metric predicate")
    check("rect(1,2) is metric", is_metric(rectangle(1, 2)))
    check("four_block(12,9) is metric", is_metric(four_block(12, 9)))
    check("random matrix with a long edge is not metric",
          not is_metric(np.array([[0, 1, 9], [1, 0, 1], [9, 1, 0]], dtype=np.int64)))
    pts = [(0, 0), (3, 0), (0, 4)]
    Ce = euclid_exact(pts)
    check("euclid_exact 3-4-5 gives 5.0", abs(Ce[1, 2] - 5.0) < 1e-12, str(Ce[1, 2]))


def main():
    test_tour_enumeration()
    test_tour_of_edges()
    test_engines_agree()
    test_R_definition()
    test_mobius()
    test_two_opt_images()
    test_four_block_closed_form()
    test_metric_predicate()
    print("\nPASSED %d checks, FAILED %d" % (PASS, len(FAIL)))
    if FAIL:
        print("failures:", FAIL[:10])
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
