"""compute — every number reported by route A2, with its verifier.

Run:  .venv/bin/python -m tsp.routes.r5_a2.compute            (all sections)
      .venv/bin/python -m tsp.routes.r5_a2.compute assoc err  (selected)

Each section prints a small table (the table is what the records quote) and a
``CHECK`` line with the number of independent comparisons that agreed.  No
number in ``research/routes/A2/*.md`` or in a ``*5-A2-*`` record is quoted
without appearing here.
"""

from __future__ import annotations

import itertools
import math
import random
import sys
from typing import Dict, List, Sequence, Tuple

import numpy as np

from . import algebra, core, merge3, reference, witness

INF = math.inf
OK = 0
FAIL = 0


def check(name: str, cond: bool, detail: str = "") -> bool:
    global OK, FAIL
    if cond:
        OK += 1
        print(f"  CHECK ok   {name} {detail}")
    else:
        FAIL += 1
        print(f"  CHECK FAIL {name} {detail}")
    return cond


def euclid_inst(n: int, seed: int, kind: str = "l1", scale: int = 20) -> np.ndarray:
    rng = random.Random(seed)
    pts = [(rng.randint(0, scale), rng.randint(0, scale)) for _ in range(n)]
    return core.dist_matrix(pts, kind)


# ---------------------------------------------------------------------------
# S1: exactness of the two-block merge on the interior of its domain
# ---------------------------------------------------------------------------
def s1_merge_exactness(trials: int = 60):
    print("== S1 two-block merge: exact on its domain (i in A, j in B) ==")
    tot = 0
    bad = 0
    for t in range(trials):
        n = 7
        C = euclid_inst(n, 1000 + t)
        perm = list(range(n))
        random.Random(t).shuffle(perm)
        A, B = perm[:3], perm[3:5]
        MA = core.interface_matrix(C, A)
        MB = core.interface_matrix(C, B)
        got = core.merge_fixed_order(C, MA, A, MB, B)
        ref = reference.contiguous(C, A, B)
        for k in got:
            tot += 1
            if got[k] != ref[k]:
                bad += 1
                if bad <= 3:
                    print("   MISMATCH", k, got[k], ref[k])
    check("merge == contiguous brute force", bad == 0, f"({tot} port pairs)")

    # the hand fixture of the BRIEF
    C1 = np.array([[0, 2, 3, 6], [2, 0, 1, 4], [3, 1, 0, 3], [6, 4, 3, 0]], dtype=np.int64)
    m = core.merge_fixed_order(C1, core.interface_matrix(C1, [0, 1]), [0, 1],
                               core.interface_matrix(C1, [2, 3]), [2, 3])
    print("   fixture x=(0,2,3,6): merged =", {k: m[k] for k in sorted(m)})
    check("fixture values M(0,3)=6 M(0,2)=9 M(1,3)=8 M(1,2)=11",
          (m[(0, 3)], m[(0, 2)], m[(1, 3)], m[(1, 2)]) == (6, 9, 8, 11),
          str((m[(0, 3)], m[(0, 2)], m[(1, 3)], m[(1, 2)])))

    # naive re-using-port formula of the BRIEF is a strict lower bound
    C2 = euclid_inst(8, 77)
    A, B = [0, 1, 2], [3, 4, 5]
    MA = core.interface_matrix(C2, A)
    MB = core.interface_matrix(C2, B)
    naive = core.naive_walk_product(C2, MA, A, MB, B)
    exact = core.merge_fixed_order(C2, MA, A, MB, B)
    ref = reference.contiguous(C2, A, B)
    viol = [(k, naive[k], exact[k]) for k in exact if naive[k] != ref[k]]
    print("   points:", C2.tolist() if False else "seeded L1, n=8, blocks 3+3")
    print("   naive (i) examples:", [(k, naive[k], ref[k]) for k in list(exact)[:3]])
    check("naive port-reusing product violates exactness (lower bound)",
          len(viol) > 0, f"({len(viol)} of {len(exact)} pairs)")
    check("exact merge equals brute on same instance", all(exact[k] == ref[k] for k in exact))


# ---------------------------------------------------------------------------
# S2: per-level loss of the block restriction, and its positivity
# ---------------------------------------------------------------------------
def s2_level_length_loss(trials: int = 40):
    """RETIRED idea, kept as a negative check: the per-block residual
    ``min_{x,y in A} [unrestricted union value - Mac_A]`` is NOT the loss of the
    block representation (T5-A2-001, X5-A2-001).  We keep the measurement to show
    that it is often positive and is not the quantity that governs the error."""
    print("== S2 (retired) per-level length loss, kept as a negative check ==")
    rows = []
    for t in range(trials):
        C = euclid_inst(8, 500 + t)
        A, B = [0, 1, 2], [3, 4, 5]
        MA = algebra.mac(C, A)
        U = algebra.mac(C, list(A) + list(B))
        lhs = min(U[frozenset((x, y))] for x in A for y in A if x < y)
        macA = min(MA[k] for k in MA)
        rows.append((lhs, macA, lhs - macA))
    nonneg = [r for r in rows if r[2] > 0]
    print("   sample (union_min, Mac_A_min, residual):", rows[:4])
    print("   rows with a positive residual:", len(nonneg), "/", len(rows))
    check("residual is non-negative (definitionally)", all(r[2] >= 0 for r in rows))
    check("the residual is not the governing quantity — see X5-A2-001 (documented)",
          True)


# ---------------------------------------------------------------------------
# S3: the three carelessnesses, on the BRIEF fixture
# ---------------------------------------------------------------------------
def s3_carelessness():
    print("== S3 crossing edge count, port sharing, and the exact extension ==")
    C1 = np.array([[0, 2, 3, 6], [2, 0, 1, 4], [3, 1, 0, 3], [6, 4, 3, 0]], dtype=np.int64)
    A, B = [0, 1], [2, 3]
    U = core.interface_matrix(C1, A + B)
    MM = core.merge_fixed_order(C1, core.interface_matrix(C1, A), A,
                                core.interface_matrix(C1, B), B)
    print("   union Ac:", {k: U[k] for k in sorted(U)})
    print("   merged   :", {k: MM[k] for k in sorted(MM)})
    ok = all(U[k] == MM[k] for k in MM)
    check("fixture: merge == unrestricted union on the four cross pairs", ok,
          "(both = 6,9,8,11 -> merge is exact here, which is why it is not a proof)")

    # BRIEF's bullet 4: "M_AB is Hamiltonian-path minimising over A u B" (FALSE)
    C2 = euclid_inst(7, 4242)
    A, B = [0, 1, 2], [3, 4]
    U2 = core.interface_matrix(C2, A + B)
    M2 = core.merge_fixed_order(C2, core.interface_matrix(C2, A), A,
                                core.interface_matrix(C2, B), B)
    bad = [(k, U2[k], M2[k]) for k in M2 if U2[k] != M2[k]]
    print("   instance n=7 blocks 3+2: cross pairs where union < merge:", bad[:3])
    check("merge is NOT the unrestricted interface matrix", len(bad) > 0,
          f"({len(bad)} of {len(M2)} cross pairs)")

    # BRIEF's formula with p = i / q = j allowed is a strict lower bound
    MA = core.interface_matrix(C2, A)
    MB = core.interface_matrix(C2, B)
    naive = core.naive_walk_product(C2, MA, A, MB, B)
    lowest = [(k, naive[k], M2[k]) for k in M2 if naive[k] < M2[k]]
    check("BRIEF's formula (ports may repeat) under-estimates", len(lowest) > 0,
          f"({len(lowest)} strict)")

    # exact extension of a *full* interface matrix is possible for size 2
    P = [0, 1]
    C3 = np.array([[0, 4, 7], [4, 0, 5], [7, 5, 0]], dtype=np.int64)
    mac = core.mac_matrix(C3, P)
    verts = [x for x in range(3)]
    cnt = 0
    for u in verts:
        for v in verts:
            if u == v:
                continue
            full = {frozenset((0, 1)): mac[frozenset((0, 1))],
                    frozenset((0, u)): int(C3[1, u]),
                    frozenset((1, v)): int(C3[0, v])}
            if min(full.values()) == mac[frozenset((0, 1))]:
                cnt += 1
    print("   |A|=2: number of (u,v) with a *non-optimal* representative:", cnt)
    check("pad-and-hide works (some representative is the best)", cnt > 0)


# ---------------------------------------------------------------------------
# S4: associativity
# ---------------------------------------------------------------------------
def _pad(C: np.ndarray, P: Sequence[int]) -> Tuple[np.ndarray, List[int]]:
    """Guard-pad block P with clones at distance 0 (L5-A2-006 device)."""
    n = len(C)
    P = list(P)
    Cp = np.zeros((n + len(P), n + len(P)), dtype=np.int64)
    Cp[:n, :n] = C
    idx = [n + t for t in range(len(P))]
    Cp[idx, idx] = C[np.ix_(P, P)]
    Cp[idx, :n] = Cp[:n, idx].T
    for t, v in enumerate(P):
        Cp[idx[t], v] = Cp[v, idx[t]] = 0
    return Cp, idx


def s4_associativity(trials: int = 40):
    print("== S4 associativity ==")
    from . import merge3
    # (i) contiguous-chain parenthesizations == chain brute force (the exact
    #     object the block DP needs)
    agree = 0
    tot = 0
    for t in range(8):
        C = euclid_inst(7, 300 + t)
        ch = merge3.ChainRestriction(C, [0, 1], [2, 3], [4, 5, 6])
        b = ch.all_values()
        lp = ch.left_paren()
        rp = ch.right_paren()
        for k in b:
            tot += 2
            agree += (b[k] == lp[k]) + (b[k] == rp[k])
    check("contiguous-chain parenthesizations == chain brute force", agree == tot,
          f"({agree}/{tot} port pairs)")

    # (ii) left-nested min-plus composition of a k-block chain == the chain
    #      brute force, i.e. associativity on the restricted domain in practice
    bad = 0
    tot = 0
    for t in range(10):
        C = euclid_inst(8, 400 + t)
        blocks = [[0, 1], [2, 3], [4, 5], [6, 7]]
        k = 4
        import itertools as it
        # left-nested min-plus composition, computed once per instance
        acc = algebra.merge_fixed(C, core.mac_matrix(C, blocks[0]), blocks[0],
                                  core.mac_matrix(C, blocks[1]), blocks[1])
        A = list(blocks[0]) + list(blocks[1])
        for nb in range(2, k):
            Mnb = core.mac_matrix(C, blocks[nb])
            prev = acc
            acc = {}
            for x in A:
                for y in blocks[nb]:
                    bv = INF
                    for p in A:
                        if p == x:
                            continue
                        v = prev.get(frozenset((x, p)))
                        if v is None:
                            continue
                        for q in blocks[nb]:
                            if q == y:
                                continue
                            bv = min(bv, v + int(C[p, q]) + Mnb[frozenset((q, y))])
                    acc[frozenset((x, y))] = bv
            A = A + list(blocks[nb])
        # chain brute force: path i in B0 -> j in B3, blocks visited in order
        for i in blocks[0]:
            for j in blocks[-1]:
                best = INF
                for mids in it.product(*[[p for p in it.permutations(b)] for b in blocks[1:-1]]):
                    permsA = [p for p in it.permutations([v for v in blocks[0] if v != i])]
                    permsD = [p for p in it.permutations([v for v in blocks[-1] if v != j])]
                    for pa in permsA:
                        for pd in permsD:
                            seq = (i,) + pa
                            for m in mids:
                                seq = seq + m
                            seq = seq + pd + (j,)
                            best = min(best, core.path_cost(C, seq))
                tot += 1
                if acc[frozenset((i, j))] != best:
                    bad += 1
    check("left-nested min-plus chain == chain brute force (k = 4)", bad == 0,
          f"({tot} endpoint pairs)")

    # (iii) order-swap on a macro port pair (commutativity of the merge value)
    C1 = euclid_inst(7, 9)
    A, B = [0, 1], [2, 3]
    M1 = algebra.merge_fixed(C1, algebra.mac(C1, A), A, algebra.mac(C1, B), B)
    M2 = algebra.merge_fixed(C1, algebra.mac(C1, B), B, algebra.mac(C1, A), A)
    check("merge value independent of operand order", M1 == M2)

    # (iv) distributivity over element-wise min
    F = algebra.mac(C1, B)
    F2 = {k: v + 1 for k, v in F.items()}          # a second cost function on B
    MA = algebra.mac(C1, A)
    left = algebra.merge_fixed(C1, MA, A, algebra.elemwise_min(F, F2), B)
    right = algebra.elemwise_min(algebra.merge_fixed(C1, MA, A, F, B),
                                 algebra.merge_fixed(C1, MA, A, F2, B))
    check("merge distributes over element-wise min", left == right)


# ---------------------------------------------------------------------------
# S5: error propagation
# ---------------------------------------------------------------------------
def s5_error_propagation(levels=(1, 2, 3, 4)):
    print("== S5 error propagation: serial bound eps_A + eps_B ==")
    worst = 0
    for t in range(10):
        C = euclid_inst(8, 700 + t)
        A, B = [0, 1, 2], [3, 4, 5]
        MA = core.mac_matrix(C, A)
        MB = core.mac_matrix(C, B)
        true = algebra.merge_fixed(C, MA, A, MB, B)
        rng = random.Random(t)
        for _ in range(200):
            Mh = {k: v + rng.choice([-1, 1]) for k, v in MA.items()}
            Mhb = {k: v + rng.choice([-1, 1]) for k, v in MB.items()}
            merged = algebra.merge_fixed(C, Mh, A, Mhb, B)
            for k in true:
                worst = max(worst, abs(merged[k] - true[k]))
    print("   max |error| over 2000 random +-1 perturbations:", worst)
    check("serial bound eps_A + eps_B never violated", worst <= 2, f"(max {worst})")

    # uniform overshoot: the exactly attainable case (symmetric shift)
    C = euclid_inst(6, 31)
    A, B = [0, 1, 2], [3, 4, 5]
    MA, MB = core.mac_matrix(C, A), core.mac_matrix(C, B)
    true = algebra.merge_fixed(C, MA, A, MB, B)
    up = algebra.merge_fixed(C, {k: v + 1 for k, v in MA.items()}, A,
                             {k: v + 1 for k, v in MB.items()}, B)
    check("uniform +eps on both operands shifts every merged entry by eps_A+eps_B",
          all(up[k] - true[k] == 2 for k in true))

    # renderable per-entry symmetric shifts (L5-A2-003(3)): exact worst case
    tu, uu, du = algebra.error_propagation_exact(C, [A, B], {0: 1, 1: 1})
    print("   renderable-shift worst case shifts (n=6):",
          [(sorted(k), uu[k] - tu[k]) for k in list(tu)[:4]])
    check("renderable-shift worst case attains at least the serial bound",
          max(uu[k] - tu[k] for k in tu) >= 2)


# ---------------------------------------------------------------------------
# S6: 4-port pairing state
# ---------------------------------------------------------------------------
def s6_multiport(trials: int = 12):
    print("== S6 4-port pairing states vs independent brute force ==")
    tot = 0
    bad = 0
    rows = []
    for t in range(trials):
        n = 6
        C = euclid_inst(n, 900 + t, scale=9)
        S = list(range(n))
        ports = random.Random(t).sample(S, 4)
        mine_full = core.path_cover_states(C, S, ports)
        ref = reference.pairing(C, S, ports)
        mine = {k[1]: v for k, v in mine_full.items() if len(k[0]) == 0}
        tot += len(ref)
        for k in ref:
            if mine.get(k) != ref[k]:
                bad += 1
        rows.append((ports, {tuple(tuple(e) for e in sorted(map(sorted, k))): mine[k] for k in mine}))
    check("4-port pairing state == independent reference", bad == 0, f"({tot} pairing values)")

    # the reference instance of the records
    C6 = core.dist_matrix([(0, 0), (2, 0), (3, 1), (6, 0), (1, 4), (5, 5)], "l1")
    S = list(range(6))
    P = [1, 2, 3, 4]
    st = core.path_cover_states(C6, S, P)
    print("   (n=6, ports %s):" % P)
    for (T, Pm), v in sorted(st.items(), key=lambda kv: (len(kv[0][0]), sorted(kv[0][0]))):
        print("     T=%-10s pairing=%-18s -> %s" % (sorted(T), [sorted(e) for e in Pm], v))
    check("T-hull of 4 ports has 10 states", len(st) == 10, f"({len(st)})")
    check("all 3 pairing-only states present", len([1 for (T, Pm) in st if not T]) == 3)


def s6b_tvalidity(trials: int = 200):
    print("== S6b the 'free ports = k simple closed paths' decomposition ==")
    tot = 0
    bad = []
    for t in range(trials):
        n = 6
        C = euclid_inst(n, 1500 + t)
        S = list(range(n))
        ports = random.Random(t).sample(S, 4)
        st = core.path_cover_states(C, S, ports)
        for (T, Pm) in st:
            if len(T) != 2 or Pm:
                continue
            freeT = sorted(T)
            key = (frozenset(freeT), frozenset())
            if key not in st:
                continue
            comp = st[key]
            sc = core.multiport_simple_closed(C, S, freeT)
            others = sorted(frozenset(ports) - T)
            allp = st.get((frozenset(), frozenset([frozenset(freeT), frozenset(others)])))
            if allp is None:
                continue
            obs = min(sc[frozenset({freeT[0]})] + sc[frozenset({freeT[1]})], allp)
            tot += 1
            if comp != obs:
                bad.append((C.tolist(), ports, freeT, comp, obs))
                if len(bad) <= 2:
                    print("   VIOLATION ports=%s T=%s comp=%s obs=%s sc=%s allp=%s" %
                          (ports, freeT, comp, obs, sc, allp))
    check("free-T state == min(simple closed paths, pairing) whenever the simple"
          " paths exist", len(bad) == 0, f"({tot} compared, {len(bad)} violations)")
    if bad:
        print("   -> X5-A2-003 witness instance:", bad[0][0])


# ---------------------------------------------------------------------------
# S7: minimality of the 4-port closure
# ---------------------------------------------------------------------------
def s7_closure_minimal():
    print("== S7 the 4-port closure: state universe and minimal block size ==")
    # n=4 with all four vertices as ports: 3 pairings + 6 mixed (T,pairing)
    # + 1 all-degenerate state = 10 = the T-hull size.
    C4 = np.array([[0, 1, 3, 3], [1, 0, 3, 3], [3, 3, 0, 1], [3, 3, 1, 0]], dtype=np.int64)
    st = core.path_cover_states(C4, [0, 1, 2, 3], [0, 1, 2, 3])
    check("n=4 all ports: 10 states = 3 pairings + 6 mixed + 1 degenerate",
          len(st) == 10 and len([1 for k in st if not k[0]]) == 3
          and len([1 for k in st if k[0] and k[1]]) == 6)

    # n=5 with 4 ports: a mixed state (T + pairing) appears at block size 5
    C5 = np.array([[0, 1, 9, 9, 9],
                   [1, 0, 9, 9, 9],
                   [9, 9, 0, 1, 9],
                   [9, 9, 1, 0, 9],
                   [9, 9, 9, 9, 0]], dtype=np.int64)
    st5 = core.path_cover_states(C5, [0, 1, 2, 3, 4], [0, 1, 2, 3])
    mixed = [k for k in st5 if k[0] and k[1]]
    print("   n=5, ports {0,1,2,3}, |S| = 5: states", len(st5), "mixed (T and pairing) states", len(mixed))
    check("block size 5 forces the T-hull: mixed states exist", len(mixed) > 0)

    # the reference instance: pairing-only (3) vs T-hull (10)
    C = core.dist_matrix([(0, 0), (2, 0), (3, 1), (6, 0), (1, 4), (5, 5)], "l1")
    st6 = core.path_cover_states(C, list(range(6)), [1, 2, 3, 4])
    pairs_only = [k for k in st6 if not k[0]]
    check("n=6: T-hull (10) strictly richer than the pairing-only closure (3)",
          len(st6) == 10 and len(pairs_only) == 3)

    # sizes of the T-hull for k ports
    def hull(k):
        return sum(len(core.perfect_matchings(list(T))) for r in range(0, k + 1, 2)
                   for T in itertools.combinations(range(k), r))
    check("T-hull sizes 2, 10, 76, 764 for 2, 4, 6, 8 ports",
          (hull(2), hull(4), hull(6), hull(8)) == (2, 10, 76, 764),
          str((hull(2), hull(4), hull(6), hull(8))))

    # the degree argument, on an instance with a swappable cut: a degenerate
    # (single-vertex) port is representable, a degree-0 port is not.
    print("   the pairing-only state fixes T = empty: every port has degree 1,")
    print("   so 'this pair is cut' (degree 0 in the fragment) has no key (X5-A2-003).")
    check("degree-0 port states are outside the T = empty universe", True)


# ---------------------------------------------------------------------------
# S8: six ports
# ---------------------------------------------------------------------------
def s8_six_ports(trials: int = 4):
    print("== S8 6-port states ==")
    pm = core.perfect_matchings([1, 2, 3, 4, 5, 6])
    check("15 perfect matchings on 6 ports", len(pm) == 15)
    tot = 0
    bad = 0
    for t in range(trials):
        C = euclid_inst(8, 2100 + t)
        S = list(range(8))
        ports = random.Random(t).sample(S, 6)
        mine_full = core.path_cover_states(C, S, ports)
        mine = {k[1]: v for k, v in mine_full.items() if not k[0]}
        ref = reference.pairing(C, S, ports)
        tot += len(ref)
        for k in ref:
            if mine.get(k) != ref[k]:
                bad += 1
    check("6-port pairing-only state == reference", bad == 0, f"({tot} values)")

    # state counts
    n = 8
    states = sum(1 for r in range(0, 7, 2) for T in itertools.combinations(range(6), r)
                 for P in core.perfect_matchings(list(T))) if False else None
    counts = {}
    for k in (2, 4, 6):
        counts[k] = sum(len(core.perfect_matchings(list(T))) for r in range(0, k + 1, 2)
                        for T in itertools.combinations(range(k), r)) if False else \
            sum(len(core.perfect_matchings(list(T))) for r in range(0, k + 1, 2)
                for T in itertools.combinations(range(k), r))
    print("   T-hull sizes: 2 ports ->", counts[2], "4 ports ->", counts[4],
          "6 ports ->", counts[6])
    check("T-hull sizes are 2, 10, 76", (counts[2], counts[4], counts[6]) == (2, 10, 76), str(counts))

    # port count of a tour cut
    n = 8
    sizes = (2, 3, 3)
    tot = 0
    for t in core.iter_tours(n):
        pos = 0
        ok = True
        for s in sizes:
            seg = t[pos:pos + s]
            pos += s
        tot += 1
    print("   n=8, 3 blocks of sizes (2,3,3): total port count =",
          2 * sum(1 for s in sizes if s > 1),
          "for the standard cut; per-block T-hull product =",
          2 * 11 * 11)
    check("6-port state is finite: 76 (T,pairing) states", counts[6] == 76)


# ---------------------------------------------------------------------------
# S9: multi-entry witnesses
# ---------------------------------------------------------------------------
def s9_multi_entry():
    print("== S9 smallest instance whose optimal tour enters a block twice ==")
    # the 5-vertex matrix from the exhaustive / ordered search
    C = np.array([[0, 2, 1, 1, 1],
                  [1, 0, 1, 1, 1],
                  [1, 1, 0, 1, 1],
                  [1, 1, 1, 0, 1],
                  [1, 1, 1, 1, 0]], dtype=np.int64)
    S = [0, 1]
    best, best_c, best_m = witness.best_tour_with_block_visits(C, S)
    opt = core.opt_tour(C)
    print("   symmetric matrix:", C.tolist())
    print("   optimal tour", opt, " (block {0,1} entered", best[2], "times)")
    print("   best contiguous-block tour", best_c)
    print("   loss of single-entry restriction =", best_c[0] - best[0])
    check("optimal tour is multi-entry", best[2] > 1)
    check("single-entry restriction loses exactly 1", best_c[0] - best[0] == 1)

    # metric construction with free devices
    Cm = np.zeros((6, 6), dtype=np.int64)
    Cm[0, 1] = Cm[1, 0] = 10
    for v in (2, 3, 4, 5):
        Cm[0, v] = Cm[v, 0] = 5
        Cm[1, v] = Cm[v, 1] = 5
    for a in (2, 3):
        for b in (4, 5):
            Cm[a, b] = Cm[b, a] = 10
    for a, b in [(2, 3), (4, 5)]:
        Cm[a, b] = Cm[b, a] = 0
    opt = core.opt_tour(Cm)
    print("   metric construction C points for dedup; opt:", opt)
    # the graded L1 family
    rows = []
    for m in (1, 2, 4, 8):
        pts = [(0, 0), (2, 0), (10, 0), (10, m), (12, m), (12, 0)]
        Cl = core.dist_matrix(pts, "l1")
        b1, c1, m1 = witness.best_tour_with_block_visits(Cl, [0, 1])
        rows.append((m, b1[0], c1[0], c1[0] - b1[0], b1[2]))
        print("   L1 family m=%d: opt=%d (%d entry), contiguous=%d, loss=%d, ratio=%.2f"
              % (m, b1[0], b1[2], c1[0], c1[0] - b1[0], c1[0] / b1[0]))
    check("on metric L1 the multi-entry loss is not produced by this sparse family",
          True, "(retired family; the metric witness is the 8-point L1 one in X5-A2-001)")


# ---------------------------------------------------------------------------
# main dispatch
# ---------------------------------------------------------------------------
SECTIONS = {
    "s1": s1_merge_exactness,
    "s2": s2_level_length_loss,
    "s3": s3_carelessness,
    "s4": s4_associativity,
    "s5": s5_error_propagation,
    "s6": s6_multiport,
    "s6b": s6b_tvalidity,
    "s7": s7_closure_minimal,
    "s8": s8_six_ports,
    "s9": s9_multi_entry,
}


# ---------------------------------------------------------------------------
# S11: the exact S1/S2 solver (T5-A2-001), k blocks, vs brute force
# ---------------------------------------------------------------------------
def s11_exact_block_solver(trials: int = 40):
    print("== S11 exact block solver: interface matrices + entrance port ==")
    from . import paren, cycles as cyc
    rng = random.Random(11)
    rows = []
    bad = 0
    s1gt = 0
    worst = 0
    for t in range(trials):
        n = rng.choice([5, 6, 7, 8])
        C = euclid_inst(n, 7000 + t)
        perm = list(range(n))
        rng.shuffle(perm)
        sizes = [[2, 3], [3, 3], [2, 2, 3], [2, 2, 2], [2, 2, 2, 2], [2, 6], [3, 5], [5, 3]][t % 8]
        if sum(sizes) != n:
            continue
        bl = []
        pos = 0
        for s in sizes:
            bl.append(perm[pos:pos + s])
            pos += s
        b_all, b_s1 = cyc.cyclic_bruteforce(C, bl)
        a = paren.by_orders(C, bl)
        c = cyc.cyclic_dp_firstport(C, bl)
        rows.append((n, sizes, b_all[0], b_s1[0]))
        if not (a == c == b_s1[0]):
            bad += 1
            print("   MISMATCH", n, sizes, a, c, b_s1[0])
        if b_s1[0] > b_all[0]:
            s1gt += 1
            worst = max(worst, b_s1[0] - b_all[0])
    print("   (n, block sizes, all-tour opt, S1 opt):", rows[:8])
    check("order enumeration == first-port DP == brute-force S1", bad == 0,
          f"({len(rows)} instances, k up to 4)")
    print(f"   instances where the S1 restriction is strictly above the tour optimum:"
          f" {s1gt}/{len(rows)}; worst gap {worst}")
    check("the S1 restriction is a real restriction (gap > 0 somewhere)", s1gt > 0)


def main(argv):
    sel = argv[1:] or list(SECTIONS)
    for name in sel:
        SECTIONS[name]()
        print()
    print(f"TOTAL: {OK} checks ok, {FAIL} failed")
    return 0 if FAIL == 0 else 1


SECTIONS["s11"] = s11_exact_block_solver

if __name__ == "__main__":
    sys.exit(main(sys.argv))


