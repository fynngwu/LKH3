"""a3selftest — selftest for the route-A3 code.

Every check is against an *independent* quantity (AGENTS.md §3):

  1. the S1/S2 witness is a hand-computed 6-point instance;
  2. ``a3core.dp_locked`` (ports DP) is checked against full tour enumeration;
  3. the three S2 solvers (enumeration, explicit-order min-plus, Held–Karp DP)
     are checked against each other on random instances;
  4. the L1/L2 contiguity ⇔ path-lock identity is checked tour-by-tour as a
     *set* identity, not a value identity;
  5. the degenerate lock shapes (Hamiltonian path, two-object split, forced
     sub-cycle, degree-3) are checked against enumeration, including the two
     shapes that once broke ``coarsen.locked_min_ports``;
  6. the A1 joint-lock witness (R(e) = R(f) = 0 but R(e,f) > 0) is checked.

Run:  cd <repo> && PYTHONPATH=. .venv/bin/python -m tsp.routes.r5_a3.a3selftest
"""
from __future__ import annotations

import itertools
import random
import sys

import numpy as np

from tsp.routes.r5_a3 import a3core as A
from tsp.routes.r5_a3 import a3lemma as Lm
from tsp.routes.r5_a3 import a3loss as G
from tsp.routes.r5_a3 import a3strat as S

FAIL = []


def check(name, cond, detail=""):
    status = "OK  " if cond else "FAIL"
    print("  [%s] %s %s" % (status, name, detail))
    if not cond:
        FAIL.append(name)


def t_witness():
    w = S.f3_s1_s2_witness()
    check("6-point witness opt=38", w["opt"] == 38, w)
    check("6-point witness S2=38", w["s2"] == 38)
    check("6-point witness S1=46", w["s1"] == 46)


def t_dp_locked():
    rng, npr = random.Random(4242), np.random.RandomState(4242)
    bad = 0
    for it in range(200):
        n = rng.choice([4, 5, 6, 7, 8])
        C = A.mat_l1(npr.randint(0, 12, size=(n, 2)))
        # random degree<=2 set drawn as a union of paths/cycles
        vs = list(range(n))
        rng.shuffle(vs)
        i, E = 0, set()
        while i < len(vs):
            m = rng.choice([1, 2, 3, 4, 6])
            ch = vs[i:i + m]
            i += m
            if len(ch) < 2:
                continue
            if len(ch) >= 3 and rng.random() < 0.3:
                ch = ch + [ch[0]]
            for q in range(len(ch) - 1):
                E.add(A.e(ch[q], ch[q + 1]))
        F = frozenset(E)
        if A.enum_locked(C, F) != A.dp_locked(C, F):
            bad += 1
    check("dp_locked == enumeration on 200 random lock sets", bad == 0, "mismatches=%d" % bad)


def t_s2_solvers():
    from tsp.routes.r5_a3.a3exp import s2_by_dp
    rng, npr = random.Random(99), np.random.RandomState(99)
    bad = 0
    N = 120
    for it in range(N):
        n = rng.choice([6, 7, 8])
        C = A.mat_l1(npr.randint(0, 12, size=(n, 2)))
        blocks = A.random_partition(rng, n, rng.choice([(2, 3), (2, 2), (3,), (2,)]))
        if sum(len(b) for b in blocks) != n:
            continue
        a, b = G.s2_min(C, blocks), s2_by_dp(C, blocks)
        c = G.minplus_block_cycle(C, blocks)
        if not (a == b == c):
            bad += 1
    check("three S2 solvers agree on %d instances" % N, bad == 0, "mismatches=%d" % bad)


def t_l1_l2():
    rng, npr = random.Random(7), np.random.RandomState(7)
    bad = 0
    for it in range(12):
        n = rng.choice([6, 7])
        C = A.mat_l1(npr.randint(0, 10, size=(n, 2)))
        blocks = A.random_partition(rng, n, (2, 3))
        prod = 1
        for b in blocks:
            if len(b) > 2:
                prod *= max(1, len(Lm.class_paths(b)))
        if prod > 4000 or sum(len(b) for b in blocks) != n:
            continue
        b1, _ = Lm.check_L1_L2(C, blocks)
        if b1:
            bad += 1
    check("L1/L2 contiguity ⇔ path lock (tour-by-tour)", bad == 0, "bad=%d" % bad)


def t_degenerate():
    """The two shapes that broke coarsen.locked_min_ports, plus two more."""
    n = 6
    C = A.mat_l1([(0, 0), (3, 0), (5, 2), (1, 4), (6, 6), (2, 7)])
    hp = frozenset([A.e(0, 1), A.e(1, 2), A.e(2, 3), A.e(3, 4), A.e(4, 5)])
    sub = frozenset([A.e(0, 1), A.e(1, 2), A.e(2, 0)])
    deg3 = frozenset([A.e(0, 1), A.e(0, 2), A.e(0, 3)])
    two = frozenset([A.e(0, 1), A.e(1, 2), A.e(3, 4)])
    for name, F, want in (("Hamiltonian path", hp, "feasible"),
                          ("forced sub-cycle", sub, "infeasible"),
                          ("degree-3 vertex", deg3, "infeasible"),
                          ("path + edge (k=2)", two, "feasible")):
        e = A.enum_locked(C, F)
        d = A.dp_locked(C, F)
        check("degenerate: %s" % name, e == d and ((d is None) == (want == "infeasible")),
              "enum=%s dp=%s want=%s" % (e, d, want))


def t_joint_lock():
    r = S.f1_local_cheapest_but_decisive()
    check("A1 fixture: R(e)=R(f)=0 but R({e,f})=2(b-a)>0",
          r["R_single"] == [0, 0] and r["R_joint"] == 2 * (r["b"] - r["a"]),
          r)
    # direct check of the A1 scalar law with the original labelling
    a, b = 2, 3
    C = np.full((4, 4), b, dtype=np.int64)
    np.fill_diagonal(C, 0)
    C[0, 1] = C[1, 0] = a
    C[2, 3] = C[3, 2] = a
    o = A.opt_enum(C)
    # the pair that lies inside the all-b tour (0,1,2,3): (1,2) and (0,2)
    e1, e2 = A.e(1, 2), A.e(0, 2)
    check("A1 law: R(e)=R(f)=0, R({e,f})=2(b-a)>0",
          A.enum_locked(C, [e1]) == o and A.enum_locked(C, [e2]) == o
          and A.enum_locked(C, [e1, e2]) - o == 2 * (b - a),
          "R=%s" % ([A.enum_locked(C, [e1]) - o, A.enum_locked(C, [e2]) - o,
                     A.enum_locked(C, [e1, e2]) - o],))


def main():
    print("=== A3 selftest ===")
    t_witness()
    t_dp_locked()
    t_s2_solvers()
    t_l1_l2()
    t_degenerate()
    t_joint_lock()
    print()
    if FAIL:
        print("FAILED:", FAIL)
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
