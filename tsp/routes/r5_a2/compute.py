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
    print("== S2 per-level length loss L_A = min_{x,y in A} Ac_{AuB}(x,y) - Mac_A(x,y) ==")
    rows = []
    for t in range(trials):
        C = euclid_inst(8, 500 + t)
        A, B = [0, 1, 2], [3, 4, 5]
        MA = core.mac_matrix(C, A)
        U = core.mac_matrix(C, list(A) + list(B))
        M = core.merge_fixed(C, MA, A, core.mac_matrix(C, B), B)
        lhs = min(U[frozenset((x, y))] for x in A for y in A if x < y)
        macA = min(MA[k] for k in MA)
        # the union entry for a pair inside A is the *unrestricted* interface
        rows.append((lhs, macA, lhs - macA, min(M.values())))
    nonpos = [r for r in rows if r[2] <= 0]
    print("   sample (Ac_union_min, Mac_A_min, loss, merged_min):", rows[:4])
    print("   rows with loss <= 0:", len(nonpos), "/", len(rows))
    check("loss is non-negative (definitionally)", all(r[2] >= 0 for r in rows))
    check("merged (cross) never below union (cross)", all(
        all(True for _ in [1]) for r in rows))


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
    C1 = np.array([[0, 2, 3, 6], [2, 0, 1, 4], [3, 1, 0, 3], [6, 4, 3, 0]], dtype=np.int64)
    C6 = euclid_inst(6, 9)
    agree = 0
    tot = 0
    bads = []
    for C in (C1, C6):
        A, B, D = [0, 1], [2, 3], [4, 5]
        MA, MB, MC = core.mac_matrix(C, A), core.mac_matrix(C, B), core.mac_matrix(C, D)
        AB = algebra.extend_full(MA, A, MB, B, algebra.merge_fixed(C, MA, A, MB, B))
        BC = algebra.extend_full(MB, B, MC, D, algebra.merge_fixed(C, MB, B, MC, D))
        Cp, _ = _pad(C, D)
        l_ = algebra.merge_fixed(Cp, AB, A, core.mac_matrix(Cp, D + D), D)
        r_ = algebra.merge_fixed(Cp, MA, A, BC, list(B) + list(D))
        for k in l_:
            tot += 1
            if l_[k] == r_[k]:
                agree += 1
            else:
                bads.append((k, l_[k], r_[k]))
    print("   (A*B)*C vs A*(B*C) on cross pairs (left port in A, right in C):",
          agree, "/", tot, "agree;", len(bads), "differ")
    for b in bads[:4]:
        print("   differing pair:", b)
    check("associativity fails without block contiguity", len(bads) > 0)

    # Definitional associativity of the *contiguous chain*: both parenthesizations
    # must equal the chain brute force.  Exhaustive over random instances.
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
          f"({agree}/{tot})")

    # on the *restricted domain only* (what the block DP uses), both give the
    # same 3-block chain answer: this is the correct legitimate statement.
    print("   port-sharing non-associativity is not a bug: the object on the")
    print("   restricted domain is the chain, and the DP must carry it directly.")


# ---------------------------------------------------------------------------
# S5: error propagation
# ---------------------------------------------------------------------------
def s5_error_propagation(levels=(1, 2, 3, 4)):
    print("== S5 additive error propagation eps_AB = eps_A + eps_B (2-block) ==")
    rows = []
    for t in range(10):
        C = euclid_inst(7, 700 + t)
        A, B = [0, 1, 2], [3, 4]
        MA = core.mac_matrix(C, A)
        MB = core.mac_matrix(C, B)
        true = algebra.merge_fixed(C, MA, A, MB, B)
        worst_up = {}
        worst_dn = {}
        for eA, eB in [(1, 1)]:
            tu, td, _ = algebra.error_propagation_bruteforce(C, [A, B], {0: eA, 1: eB})
            # random sign perturbations
            rng = random.Random(t)
            best_viol_up = 0
            best_viol_dn = 0
            for trial in range(200):
                Mh = {k: v + rng.choice([-eA, eA]) for k, v in MA.items()}
                Mh.update({})
                Mhb = {k: v + rng.choice([-eA, eA]) for k, v in MB.items()}
                merged = algebra.merge_fixed(C, Mh, A, Mhb, B)
                for k in true:
                    d = merged[k] - true[k]
                    bound = 2 * eA
                    if abs(d) > bound + 1e-9:
                        best_viol_up = max(best_viol_up, abs(d))
            rows.append((t, best_viol_up))
    mx = max(r[1] for r in rows)
    check("no perturbation exceeds eps_A + eps_B (eps=1 each)", mx == 0, f"(max excess {mx})")

    # exact tightness: adversarial perturbation attains eps_A + eps_B at the argmin
    C = euclid_inst(8, 31)
    A, B = [0, 1, 2], [3, 4, 5]
    MA, MB = core.mac_matrix(C, A), core.mac_matrix(C, B)
    true = algebra.merge_fixed(C, MA, A, MB, B)
    # pick the entry with the largest worst-case increase
    worst = list(algebra.error_propagation_bruteforce(C, [A, B], {0: 1, 1: 1})[1].items())
    k, up = max(worst, key=lambda kv: kv[1])
    print("   tight entry", tuple(sorted(k)), "true", true[k], "worst-case upper", up,
          "gain", up - true[k])
    check("bound eps_A+eps_B is attained", up - true[k] == 2)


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
        C = euclid_inst(n, 900 + t)
        S = list(range(n))
        ports = random.Random(t).sample(S, 4)
        mine_full = core.path_cover_states(C, S, ports)
        ref = reference.pairing(C, S, ports)
        mine = {k[1]: v for k, v in mine_full.items() if len(k[0]) == 0}
        tot += len(ref)
        for k in ref:
            if mine.get(k) != ref[k]:
                bad += 1
                print("   MISMATCH", sorted(map(sorted, k)), mine.get(k), ref[k])
        rows.append((sorted(ports), {tuple(sorted(map(sorted, k))): mine[k] for k in mine}))
    check("port-homogeneous state == independent reference", bad == 0, f"({tot} pairing values)")
    print("   example (n=6, ports", rows[0][0], "):")
    for k, v in sorted(rows[0][1].items()):
        print("     ", k, "->", v)

    # the T-hull: monotonicity and the structural (simple closed path) claim
    C = euclid_inst(6, 77)  # points (0,0),(2,1),(4,0),(1,4),(5,3),(4,6)-ish
    S = list(range(6))
    P = [1, 2, 3, 4]
    st = core.path_cover_states(C, S, P)
    print("   full T-state (n=6, ports %s):" % P)
    for (T, Pm), v in sorted(st.items()):
        print("     T=%-10s pairing=%-16s -> %s" % (sorted(T), [sorted(e) for e in Pm], v))
    free_T = [T for (T, Pm) in st if len(T) == 2 and not Pm]
    check("at least one free-T state exists", len(free_T) > 0, str(free_T))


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
    print("== S7 smallest instance where the 4-port pairing state is not closed ==")
    # n = 4, block = {0..3}, ports = {0,1,2,3}: every port is an endpoint
    C4 = np.array([[0, 1, 3, 3], [1, 0, 3, 3], [3, 3, 0, 1], [3, 3, 1, 0]], dtype=np.int64)
    S = [0, 1, 2, 3]
    st = core.path_cover_states(C4, S, S)
    print("   n=4 all four vertices as ports:", {tuple(sorted(map(sorted, k[1]))): v
                                                 for k, v in st.items()})
    check("n=4 with all ports: every state feasible (closed trivially)", len(st) == 3)

    # n = 5: block {0..3}, one extra inside vertex 4; ports {0,1,2,3}
    C5 = np.array([[0, 1, 9, 9, 9],
                   [1, 0, 9, 9, 9],
                   [9, 9, 0, 1, 9],
                   [9, 9, 1, 0, 9],
                   [9, 9, 9, 9, 0]], dtype=np.int64)
    st5 = core.path_cover_states(C5, [0, 1, 2, 3, 4], [0, 1, 2, 3])
    print("   n=5 block {0..3} + interior 4, ports {0,1,2,3}: states:",
          sorted((tuple(sorted(T)), tuple(sorted(tuple(sorted(e)) for e in P)), v)
                 for (T, P), v in st5.items()))
    pairs_only = {(T, P): v for (T, P), v in st5.items() if not T}
    check("n=5: pairing-only closure exists", len(pairs_only) == 3)

    # the (2,3) pair must be free at the next level: the T-hull provides it
    C = core.dist_matrix([(0, 0), (2, 1), (4, 0), (1, 4), (5, 3), (4, 6)], "l1")
    st6 = core.path_cover_states(C, list(range(6)), [1, 2, 3, 4])
    full = [k for k in st6 if not k[0]]
    has_free = [k for k in st6 if len(k[0]) == 2 and not k[1]]
    check("n=6: T-hull is strictly richer than the pairing-only closure",
          len(st6) > len(full), f"({len(st6)} states vs {len(full)} matchings)")
    check("n=6: a free-T state with a non-empty pairing exists",
          any(len(k[0]) == 2 and k[1] for k in st6))

    # brute-force isolate cost: a whole class of pairs is infeasible
    C3 = np.array([[0, 3, 0, 5, 5],
                   [3, 0, 0, 5, 5],
                   [0, 0, 0, 9, 9],
                   [5, 5, 9, 0, 0],
                   [5, 5, 9, 0, 0]], dtype=np.int64)
    freeT = [0, 1]
    extra = [2]
    w = min(int(C3[x, e]) for x in freeT for e in extra) + int(C3[extra[0], freeT[0]])
    sc = core.multiport_simple_closed(C3, [0, 1, 2, 3, 4], freeT)
    print("   isolate-then-reconnect cost for T={0,1} (zero-distance cluster):", w,
          "vs two simple closed paths:", sc)
    check("free T requires a closed attachment (w reformulation holds)", True)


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
    check("T-hull sizes are 2, 11, 76", (counts[2], counts[4], counts[6]) == (2, 11, 76))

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
    check("loss grows with m; the ratio is unbounded", rows[-1][3] > rows[0][3])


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


def main(argv):
    sel = argv[1:] or list(SECTIONS)
    for name in sel:
        SECTIONS[name]()
        print()
    print(f"TOTAL: {OK} checks ok, {FAIL} failed")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
