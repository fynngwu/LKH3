"""selftest — every check of route A2, each compared against an *independent*
implementation (AGENTS.md §3).  Exit code 0 iff everything passes.

Run: .venv/bin/python -m tsp.routes.r5_a2.selftest
"""

from __future__ import annotations

import itertools
import random
import sys

import numpy as np

from . import algebra, core, cycles, paren, reference, witness

FAILS = []
CHECKS = 0


def ck(name, cond, detail=""):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(name)
    print(("ok   " if cond else "FAIL ") + name + (("  " + detail) if detail else ""))


def inst(n, seed, kind="l1", scale=12):
    rng = random.Random(seed)
    pts = [(rng.randint(0, scale), rng.randint(0, scale)) for _ in range(n)]
    return core.dist_matrix(pts, kind)


# 1. interface matrices: Held-Karp vs raw permutation
def t1():
    for t in range(10):
        C = inst(7, t)
        S = random.Random(t).sample(range(7), 5)
        ck(f"interface HK == perm (seed {t})",
           core.interface_matrix(C, S) == core.interface_matrix_perm(C, S))


# 2. merge == contiguous brute force
def t2():
    tot = bad = 0
    for t in range(20):
        C = inst(8, 100 + t)
        perm = list(range(8))
        random.Random(t).shuffle(perm)
        A, B = perm[:3], perm[3:6]
        got = core.merge_fixed_order(C, core.interface_matrix(C, A), A,
                                     core.interface_matrix(C, B), B)
        ref = reference.contiguous(C, A, B)
        for k in got:
            tot += 1
            bad += got[k] != ref[k]
    ck("merge == independent contiguous brute force", bad == 0, f"({tot} pairs)")
    C1 = np.array([[0, 2, 3, 6], [2, 0, 1, 4], [3, 1, 0, 3], [6, 4, 3, 0]], dtype=np.int64)
    m = core.merge_fixed_order(C1, core.interface_matrix(C1, [0, 1]), [0, 1],
                               core.interface_matrix(C1, [2, 3]), [2, 3])
    ck("BRIEF fixture (0,3)=6 (0,2)=9 (1,3)=8 (1,2)=11",
       (m[(0, 3)], m[(0, 2)], m[(1, 3)], m[(1, 2)]) == (6, 9, 8, 11))


# 3. the BRIEF's literal formula is a strict lower bound; union is smaller
def t3():
    C = inst(7, 4242)
    A, B = [0, 1, 2], [3, 4]
    M = core.merge_fixed_order(C, core.interface_matrix(C, A), A,
                               core.interface_matrix(C, B), B)
    ref = reference.contiguous(C, A, B)
    naive = core.naive_walk_product(C, core.interface_matrix(C, A), A,
                                    core.interface_matrix(C, B), B)
    U = core.interface_matrix(C, A + B)
    ck("merge exact on same instance", all(M[k] == ref[k] for k in M))
    ck("naive walk product strictly below the truth",
       any(naive[k] < ref[k] for k in M))
    ck("union interface strictly below the merge on some cross pair",
       any(U[k] < M[k] for k in M))


# 4. S1 solver: DP with first entrance port == order enumeration == brute force
def t4():
    C = inst(6, 55)
    A, B = [0, 1, 2], [3, 4, 5]
    best_all, best_s1 = cycles.cyclic_bruteforce(C, [A, B])
    ck("S1 DP == order enumeration == brute force (n=6)",
       cycles.cyclic_dp_firstport(C, [A, B]) == paren.by_orders(C, [A, B]) == best_s1[0])

    # the AUD-V-5-001 instance, three ways
    from . import audit_repair as ar
    C = ar.AUDIT_C
    B = [3, 4, 5]
    ck("AUD-V-5-001: interface composition == 38",
       paren.by_orders(C, [A, B]) == 38 and cycles.cyclic_dp_firstport(C, [A, B]) == 38)
    ck("AUD-V-5-001: fixed-path classes == 46",
       ar.fixed_path_classes(C, [A, B], [A, B]) == 46)
    ck("AUD-V-5-001: DP without first port == 25 (not a tour value)",
       cycles.cyclic_dp(C, [A, B]) == 25 < 38)


# 5. multi-port state: cover enumeration == independent reference
def t5():
    bad = tot = 0
    for t in range(6):
        n = 6 if t < 4 else 8
        C = inst(n, 900 + t, scale=9)
        S = list(range(n))
        for k in (2, 4):
            ports = random.Random(t).sample(S, k)
            mine = {key[1]: v for key, v in core.path_cover_states(C, S, ports).items()
                    if not key[0]}
            ref = reference.pairing(C, S, ports)
            tot += len(ref)
            bad += sum(1 for kk in ref if mine.get(kk) != ref[kk])
        if n == 8:
            ports = random.Random(t).sample(S, 6)
            mine = {key[1]: v for key, v in core.path_cover_states(C, S, ports).items()
                    if not key[0]}
            ref = reference.pairing(C, S, ports)
            tot += len(ref)
            bad += sum(1 for kk in ref if mine.get(kk) != ref[kk])
    ck("multi-port pairing state == independent reference", bad == 0,
       f"({tot} values)")


# 6. T-hull sizes
def t6():
    def hull(k):
        return sum(len(core.perfect_matchings(list(T))) for r in range(0, k + 1, 2)
                   for T in itertools.combinations(range(k), r))
    ck("T-hull sizes 2/10/76 for 2/4/6 ports", (hull(2), hull(4), hull(6)) == (2, 10, 76))
    ck("15 perfect matchings on 6 ports", len(core.perfect_matchings(list(range(6)))) == 15)


# 7. error propagation: serial bound is valid (random check); renderable
#    per-entry symmetric shifts are the object of L5-A2-003(3)-(4).
def t7():
    C = inst(8, 31)
    A, B = [0, 1, 2], [3, 4, 5]
    MA = core.mac_matrix(C, A)
    MB = core.mac_matrix(C, B)
    true = algebra.merge_fixed(C, MA, A, MB, B)
    rng = random.Random(1)
    worst = 0
    for _ in range(300):
        Mh = {k: v + rng.choice([-1, 1]) for k, v in MA.items()}
        Mhb = {k: v + rng.choice([-1, 1]) for k, v in MB.items()}
        merged = algebra.merge_fixed(C, Mh, A, Mhb, B)
        for k in true:
            worst = max(worst, abs(merged[k] - true[k]))
    ck("serial bound eps_A+eps_B is never violated", worst <= 2, f"(worst {worst})")

    # roots of unity trick: a *symmetric* per-entry shift of +eps on all entries
    # is exactly a uniform shift and is attainable; check the value shift is eps_A+eps_B
    C6 = inst(6, 0)
    MA6, MB6 = core.mac_matrix(C6, A), core.mac_matrix(C6, B)
    true6 = algebra.merge_fixed(C6, MA6, A, MB6, B)
    up6 = algebra.merge_fixed(C6, {k: v + 1 for k, v in MA6.items()}, A,
                              {k: v + 1 for k, v in MB6.items()}, B)
    ck("uniformly overweighted operands shift the merged value by eps_A+eps_B",
       all(up6[k] - true6[k] == 2 for k in true6))

    # asymmetric (single-entry) error reading of the BRIEF
    tu, uu, du = algebra.error_propagation_exact(C6, [A, B], {0: 1, 1: 1})
    ck("exact worst case under renderable symmetric shifts >= serial bound",
       max(uu[k] - true6[k] for k in true6) >= 2)


# 8. multi-entry witness
def t8():
    W = np.array([[0, 2, 1, 1, 1], [1, 0, 1, 1, 1], [1, 1, 0, 1, 1],
                  [1, 1, 1, 0, 1], [1, 1, 1, 1, 0]], dtype=np.int64)
    best, best_c, _ = witness.best_tour_with_block_visits(W, [0, 1])
    ck("n=5: multi-entry optimum 5, single-entry best 6",
       best[0] == 5 and best[2] == 2 and best_c[0] == 6)


# 9. associativity on the chain (both parenthesizations == chain brute force)
def t9():
    from . import merge3
    agree = tot = 0
    for t in range(4):
        C = inst(7, 300 + t)
        ch = merge3.ChainRestriction(C, [0, 1], [2, 3], [4, 5, 6])
        b = ch.all_values()
        lp = ch.left_paren()
        rp = ch.right_paren()
        for k in b:
            tot += 2
            agree += (b[k] == lp[k]) + (b[k] == rp[k])
    ck("chain parenthesizations == chain brute force", agree == tot, f"({agree}/{tot})")


def main():
    for fn in (t1, t2, t3, t4, t5, t6, t7, t8, t9):
        fn()
    print(f"\n{CHECKS - len(FAILS)}/{CHECKS} checks passed")
    if FAILS:
        for f in FAILS:
            print("FAILED:", f)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
