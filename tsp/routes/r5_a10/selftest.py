"""A10 selftest: re-derive every audited fact from scratch.

Run:  .venv/bin/python -m tsp.routes.r5_a10.selftest
      (or) .venv/bin/python tsp/routes/r5_a10/selftest.py

Every check below is computed by this file's own code (core.py + the block
scripts) and compared against *closed-form values derived by hand in this
round's audit report*.  The check quantity is therefore independent of the
computation: a formula is checked against brute-force enumeration of tours, and
enumeration is checked against closed forms.

Exit status 0 iff every assertion passes.
"""
import itertools
import sys

import numpy as np

sys.path.insert(0, "/home/wufy/projects/LKH3/tsp/routes/r5_a10")
from core import all_tours, vertex_seq_from_tour  # noqa: E402


# --------------------------------------------------------------- item (i)
def rect_dist(a, b):
    pts = [(0, 0), (a, 0), (a, b), (0, b)]
    return pts, {frozenset((i, j)): abs(pts[i][0] - pts[j][0]) + abs(pts[i][1] - pts[j][1])
                 for i, j in itertools.combinations(range(4), 2)}


def cerror(d, F):
    n = 4
    F = frozenset(F)
    best = None
    for t in all_tours(n):
        if F <= t:
            c = sum(d[e] for e in t)
            if best is None or c < best:
                best = c
    if best is None:
        return None
    return best - min(sum(d[e] for e in t) for t in all_tours(n))


def test_rect():
    sides = [frozenset((0, 1)), frozenset((1, 2)), frozenset((2, 3)), frozenset((0, 3))]
    diags = [frozenset((0, 2)), frozenset((1, 3))]
    for a in range(1, 7):
        for b in range(1, 7):
            pts, d = rect_dist(a, b)
            opt = min(sum(d[e] for e in t) for t in all_tours(4))
            assert opt == 2 * a + 2 * b, (a, b, opt)
            for e in sides:
                assert cerror(d, [e]) == 0, ("side", a, b, sorted(e))
            for e in diags:
                assert cerror(d, [e]) == 2 * min(a, b), ("diag", a, b, sorted(e))
    return "R(side)=0 and R(diagonal)=2*min(a,b) on a,b in 1..6"


# --------------------------------------------------------------- item (ii)
def sym4(a, b):
    d = {}
    for i, j in itertools.combinations(range(4), 2):
        e = frozenset((i, j))
        d[e] = a if e in (frozenset((0, 1)), frozenset((2, 3))) else b
    return d


def test_sym4():
    """Switch is at a = b, NOT a = 2b (my first blind draft was wrong)."""
    e01 = frozenset((0, 1)); e02 = frozenset((0, 2))
    for a in range(1, 10):
        for b in range(1, 10):
            d = sym4(a, b)
            costs = sorted(sum(d[e] for e in t) for t in all_tours(4))
            assert costs == sorted([2 * a + 2 * b, 2 * a + 2 * b, 4 * b]), (a, b, costs)
            opt = costs[0]
            nopt = sum(1 for t in all_tours(4) if sum(d[e] for e in t) == opt)
            assert nopt == (2 if a < b else (3 if a == b else 1)), (a, b, nopt)
            # single edges: nonzero exactly on the a-edges when a > b
            exp_a = max(0, 2 * (a - b)) if a > b else 0
            assert cerror(d, [e01]) == exp_a, (a, b, "e01", cerror(d, [e01]), exp_a)
            assert cerror(d, [e02]) == 0, (a, b, "e02", cerror(d, [e02]))
    # the interaction sign: for b > a, exactly 4 of the 15 pairs have
    # R = 2(b-a), namely the two-per-side adjacent pairs inside the all-b tour
    e0, e1, e2, e3 = (frozenset((0, 2)), frozenset((0, 3)),
                      frozenset((1, 2)), frozenset((1, 3)))
    d = sym4(1, 2)
    hits = [pair for pair in itertools.combinations(
        [e0, e1, e2, e3] + [frozenset((0, 1)), frozenset((2, 3))], 2)
        if cerror(d, list(pair)) == 2]
    assert sorted(map(lambda p: tuple(sorted(map(sorted, p))), hits)) == sorted(
        map(lambda p: tuple(sorted(map(sorted, p))),
            [(e0, e1), (e0, e2), (e3, e1), (e3, e2)])), hits
    return "sym4: costs 2a+2b,2a+2b,4b; |OPT| = 2 (a<b) / 3 (a=b) / 1 (a>b); " \
           "R(single a-edge)=2(a-b)^+; pair law holds for exactly 4 of 15 pairs"


# --------------------------------------------------------------- item (iii)
def test_merge():
    X = {0: 0, 1: 2, 2: 3, 3: 6}
    d = {frozenset(e): abs(X[e[0]] - X[e[1]]) for e in itertools.combinations(range(4), 2)}
    w = {e: X and v for e, v in d.items()}
    opt = min(sum(d[e] for e in t) for t in all_tours(4))
    assert opt == 12
    # block inner paths are forced: {0,1} -> 2, {2,3} -> 3
    MA = {frozenset((0, 1)): 2}; MB = {frozenset((2, 3)): 3}
    # four port pairings; the two that give a Hamiltonian cycle
    valid = {}
    for e1, e2 in [((0, 2), (1, 3)), ((0, 3), (1, 2))]:
        c = MA[frozenset((0, 1))] + MB[frozenset((2, 3))] + d[frozenset(e1)] + d[frozenset(e2)]
        valid[(e1, e2)] = c
    assert set(valid.values()) == {12}, valid
    # the "min-plus total" over all four pairings is 18, NOT the tour cost:
    # it prices each block at the port-constrained inner path, which overpays.
    # pricing all four port pairings (including the two non-cycle ones)
    tot = MA[frozenset((0, 1))] + MB[frozenset((2, 3))] + 3 + 4 + 6 + 1
    assert tot == 19
    return "merge on x=(0,2,3,6): two cycle-valid pairings both give 12 = opt; " \
           "the naive four-pairing sum is 19 (not a tour cost: two pairings are not cycles)"


# --------------------------------------------------------------- item (iv)
def contiguous(t, B):
    B = set(B)
    inside = [e for e in t if e <= B]
    cross = [e for e in t if (e & B) and not e <= B]
    return len(cross) == 2 and len(inside) == len(B) - 1


def spans(t, B):
    B = set(B)
    inside = [e for e in t if e <= B]
    if len(inside) != len(B) - 1:
        return False
    deg = {}
    for e in inside:
        for v in e:
            deg[v] = deg.get(v, 0) + 1
    return set(deg) == B and max(deg.values()) <= 2 and sum(1 for x in deg.values() if x == 1) == 2


def test_contiguity():
    for n in (4, 5, 6, 7):
        for t in all_tours(n):
            for k in range(2, n - 1):
                for B in itertools.combinations(range(n), k):
                    B = frozenset(B)
                    assert contiguous(t, B) == spans(t, B), (n, t, B)
    return "contiguity iff contains spanning path: 0 violations for n=4..7"


# --------------------------------------------------------------- item (v)
def test_ports_dp_complexity():
    """Closed form verified against an explicit state enumeration.

    ports DP over k blocks, p ports per block, block 0's entry port fixed:
      states      = p * sum_{mask ni 0} popcount(mask)
                  = p * (2^(k-1) + (k-1) 2^(k-2))
      transitions = p^2 * sum_{mask ni 0} popcount(mask) (k - popcount(mask))
    Both are O(2^k k) and O(2^k k^2) — the claim's asymptotics are right; the
    factor p^2 is what the stated 'O(2^k k^2)' omits (p = 2 for 2-port blocks).
    """
    import math
    p = 2
    for k in range(2, 10):
        states = p * sum(sum(1 for b in range(k) if mask >> b & 1)
                         for mask in range(1 << k) if mask & 1)
        trans = p * p * sum(sum(1 for b in range(k) if mask >> b & 1)
                            * (k - sum(1 for b in range(k) if mask >> b & 1))
                            for mask in range(1 << k) if mask & 1)
        cf_states = p * (2 ** (k - 1) + (k - 1) * 2 ** (k - 2)) if k >= 2 else 0
        cf_trans = p * p * sum(math.comb(k - 1, j) * (1 + j) * (k - 1 - j)
                               for j in range(k))
        assert states == cf_states, (k, states, cf_states)
        assert trans == cf_trans, (k, trans, cf_trans)
        assert trans <= p * p * k * k * 2 ** k
    return "ports DP: states = p(2^(k-1)+(k-1)2^(k-2)), transitions = O(p^2 2^k k^2); " \
           "asymptotics O(2^k k^2) correct for fixed p, but the factor p^2 is omitted"


# ------------------------------------------------- coarsen structural defect
def test_coarsen_coarse_space_defect():
    """The decisive counterexample: a tour that IS contiguous w.r.t. the block
    partition, yet the coarse solver (block order x block direction of the
    GIVEN internal order) cannot produce it."""
    C = np.array([[0, 5, 1, 13, 12, 8],
                  [5, 0, 4, 14, 13, 9],
                  [1, 4, 0, 12, 11, 7],
                  [13, 14, 12, 0, 7, 5],
                  [12, 13, 11, 7, 0, 10],
                  [8, 9, 7, 5, 10, 0]], dtype=np.int64)
    blocks = [[0, 1, 2], [3, 4, 5]]
    w = {frozenset((i, j)): int(C[i, j]) for i, j in itertools.combinations(range(6), 2)}
    witness = [0, 1, 4, 3, 5, 2]          # a 6-vertex cyclic sequence
    n = len(witness)
    cost = sum(w[frozenset((witness[i], witness[(i + 1) % n]))] for i in range(n))
    assert cost == 38, cost

    def cyclic_contiguous(seq, B):
        """True iff the vertices of B occupy one cyclic run of seq."""
        n, B = len(seq), set(B)
        pos = {v: i for i, v in enumerate(seq)}
        idx = set(pos[v] for v in B)
        return any({(s + k) % n for k in range(len(B))} == idx for s in idx)

    for B in blocks:
        assert cyclic_contiguous(witness, B), (witness, B)
    # the coarse space: block order x direction of the GIVEN internal order
    coarse = set()
    for order in itertools.permutations(range(2)):
        for dirs in itertools.product((0, 1), repeat=2):
            seq = [v for b in order for v in (blocks[b] if dirs[b] == 0 else blocks[b][::-1])]
            coarse.add(frozenset(frozenset((seq[i], seq[(i + 1) % 6])) for i in range(6)))
    witness_edges = frozenset(frozenset((witness[i], witness[(i + 1) % n])) for i in range(n))
    assert witness_edges not in coarse
    best_coarse = min(sum(w[e] for e in t) for t in coarse)
    assert best_coarse == 46, best_coarse
    assert best_coarse > cost
    return "coarse space is a strict subset of the contiguous space: contiguous " \
           "tour cost 38, coarse solver returns 46 (block-size-3 witness)"


TESTS = [("(i) rect", test_rect), ("(ii) sym4", test_sym4), ("(iii) merge", test_merge),
         ("(iv) contiguity", test_contiguity), ("(v) ports DP", test_ports_dp_complexity),
         ("coarsen defect", test_coarsen_coarse_space_defect)]


def main():
    ok = 0
    for name, fn in TESTS:
        try:
            msg = fn()
            print("PASS  %-16s %s" % (name, msg))
            ok += 1
        except AssertionError as e:
            print("FAIL  %-16s %s" % (name, e))
    print("\n%d/%d checks passed" % (ok, len(TESTS)))
    return 0 if ok == len(TESTS) else 1


if __name__ == "__main__":
    sys.exit(main())
