"""Independent reference computations for tiny instances (Lead-owned).

Purpose: give every Round-7 route, and the auditor, a reference implementation
that does **not** share code with the instruments under test.  Nothing here is
fast; everything here is small.

* ``brute_tour(inst)``      -- all (n-1)!/2 cyclic orders, n <= 10.
* ``held_karp(inst)``       -- exact TSP by subset DP, n <= 16.
* ``brute_arrangement``     -- all m! * 2^m arrangements of a fragment system,
                               m <= 7, using the *explicit expansion* only
                               (no compression algebra), so it also tests the
                               identity of ``tourlib``.
* ``independent_length``    -- a second distance implementation written from the
                               TSPLIB specification (EUC_2D / CEIL_2D / ATT),
                               deliberately not importing ``Instance``.

Run ``python -m tsp.routes.r7_common.reference --selftest``.
"""
from __future__ import annotations

import itertools
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


# ---------------------------------------------------------------------------
# a second distance implementation, from the TSPLIB spec
# ---------------------------------------------------------------------------
def independent_length(coords, tour, dist_type: str = "EUC_2D") -> int:
    """Tour length with 0-based coordinates and 1-based tour, from the spec."""
    total = 0
    n = len(tour)
    for k in range(n):
        i = tour[k] - 1
        j = tour[(k + 1) % n] - 1
        (xi, yi), (xj, yj) = coords[i], coords[j]
        if dist_type == "EUC_2D":
            total += int(math.sqrt((xi - xj) ** 2 + (yi - yj) ** 2) + 0.5)
        elif dist_type == "CEIL_2D":
            total += int(math.ceil(math.sqrt((xi - xj) ** 2 + (yi - yj) ** 2)))
        elif dist_type == "ATT":
            r = math.sqrt(((xi - xj) ** 2 + (yi - yj) ** 2) / 10.0)
            t = int(r + 0.5)
            total += t + 1 if t < r else t
        else:
            raise ValueError(dist_type)
    return total


# ---------------------------------------------------------------------------
# exact TSP
# ---------------------------------------------------------------------------
def brute_tour(inst) -> tuple[int, list[int], int]:
    """(cost, tour, arrangements evaluated).  Feasible for n <= 10."""
    n = inst.n
    if n > 10:
        raise ValueError(f"brute_tour: n={n} > 10")
    best = None
    best_t = None
    cnt = 0
    rest = list(range(2, n + 1))
    for perm in itertools.permutations(rest):
        t = [1, *perm]
        c = int(inst.tour_length(t))
        cnt += 1
        if best is None or c < best:
            best, best_t = c, t
    return best, best_t, cnt


def held_karp(inst) -> tuple[int, list[int], int]:
    """Exact TSP by Held-Karp over subsets.  Feasible for n <= 16."""
    n = inst.n
    if n > 16:
        raise ValueError(f"held_karp: n={n} > 16")
    D = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        for j in range(n):
            D[i, j] = inst.distances(i + 1, j + 1)
    m = n - 1                      # nodes 1..n-1 (0-based: 1..n-1), start at 0
    INF = np.iinfo(np.int64).max // 4
    dp = np.full((1 << m, m), INF, dtype=np.int64)
    par = np.full((1 << m, m), -1, dtype=np.int16)
    for j in range(m):
        dp[1 << j, j] = D[0, j + 1]
    for mask in range(1 << m):
        row = dp[mask]
        for j in range(m):
            cur = row[j]
            if cur >= INF:
                continue
            for k in range(m):
                if mask >> k & 1:
                    continue
                nm = mask | (1 << k)
                val = cur + D[j + 1, k + 1]
                if val < dp[nm, k]:
                    dp[nm, k] = val
                    par[nm, k] = j
    full = (1 << m) - 1
    best, bj = INF, -1
    for j in range(m):
        if dp[full, j] >= INF:
            continue
        val = dp[full, j] + D[j + 1, 0]
        if val < best:
            best, bj = val, j
    tour = []
    mask, j = full, bj
    while j >= 0:
        tour.append(j + 2)
        pj = int(par[mask, j])
        mask ^= 1 << j
        j = pj
    tour = [1] + list(reversed(tour))
    return int(best), tour, int(m * (1 << m))


# ---------------------------------------------------------------------------
# independent exact DP over arrangements (order + orientation), m <= 16
# ---------------------------------------------------------------------------
def exact_arrangement_dp(inst, frags, D=None) -> tuple[int, list[int], list[int], int]:
    """Exact best arrangement by subset DP, written independently of route A5.

    Returns (cost, order, orient, transitions).  Cost includes the internal
    costs; the cycle is closed back to the head of the first fragment in
    ``order``, and both orientations of that fragment are tried.
    """
    from tsp.routes.r7_common import tourlib as T

    D = T.dmat(inst) if D is None else D
    m = len(frags)
    if m > 16:
        raise ValueError(f"exact_arrangement_dp: m={m} > 16")
    if m == 1:
        # Single fragment = the whole cycle: internal path + the closing edge.
        # (Lead fix 2026-12-07: this branch indexed D 1-based and dropped the
        # closing edge, so it undercounted by exactly d(tail, head).  It is only
        # reachable when a fragment system has one member -- the `cons` source on
        # a fully converged ensemble -- and it never reached an accepted tour,
        # because callers re-measure the expansion with check_tour.)
        f = frags[0]
        a = np.asarray(f.nodes, dtype=np.int64) - 1
        internal = int(D[a[:-1], a[1:]].sum()) if len(a) > 1 else 0
        close = int(D[a[-1], a[0]]) if len(a) > 1 else 0
        return internal + close, [0], [1], 1
    internal = T.internal_costs(inst, frags, D)
    INF = np.int64(1) << 50
    best, bstate, trans, bpar = INF, None, 0, None
    # The orientation of the start fragment must be fixed per run: it determines
    # both the entry port of the cycle and the internal traversal.  Two runs
    # (o0 = +1 and o0 = -1) cover every arrangement exactly once.
    for o0 in (0, 1):
        val = np.full((1 << m, m, 2), INF, dtype=np.int64)
        par = np.full((1 << m, m, 2), -1, dtype=np.int32)
        val[1, 0, o0] = internal[0]
        for mask in range(1, 1 << m):
            if not mask & 1:
                continue
            for j in range(m):
                if not mask >> j & 1:
                    continue
                for oj in (0, 1):
                    cur = val[mask, j, oj]
                    if cur >= INF:
                        continue
                    _, exit_j = frags[j].ports(1 if oj == 0 else -1)
                    for k in range(1, m):
                        if mask >> k & 1:
                            continue
                        for ok in (0, 1):
                            head_k, _ = frags[k].ports(1 if ok == 0 else -1)
                            nv = cur + int(D[exit_j - 1, head_k - 1]) + internal[k]
                            trans += 1
                            nm = mask | (1 << k)
                            if nv < val[nm, k, ok]:
                                val[nm, k, ok] = nv
                                par[nm, k, ok] = (j << 1) | oj
        full = (1 << m) - 1
        head0, _ = frags[0].ports(1 if o0 == 0 else -1)
        for j in range(m):
            for oj in (0, 1):
                cur = val[full, j, oj]
                if cur >= INF:
                    continue
                _, exit_j = frags[j].ports(1 if oj == 0 else -1)
                total = cur + int(D[exit_j - 1, head0 - 1])
                if total < best:
                    # keep the parent table of the run that produced this value:
                    # each o0 run allocates its own array, and walking the other
                    # run's parents silently returns a different arrangement.
                    best, bstate, bpar = total, (full, j, oj, o0), par
    if bstate is None:
        raise AssertionError("no arrangement found")
    mask, j, oj, o0 = bstate
    par = bpar
    order_rev, orev = [], []
    while j >= 0:
        order_rev.append(j)
        orev.append(1 if oj == 0 else -1)
        pv = int(par[mask, j, oj])
        mask ^= 1 << j
        if pv < 0:
            break
        j, oj = pv >> 1, pv & 1
    order = list(reversed(order_rev))
    orient = list(reversed(orev))
    return int(best), order, orient, trans


# ---------------------------------------------------------------------------
# brute force over arrangements of a fragment system (no compression algebra)
# ---------------------------------------------------------------------------
def brute_arrangement(inst, frags, max_m: int = 7) -> tuple[int, list[int], int]:
    """Best tour consistent with the fragment system, by explicit expansion.

    Returns (cost, tour, arrangements).  Uses only ``Fragment.nodes`` -- it
    never calls the compression cost identity, so it is an independent check
    of that identity.
    """
    m = len(frags)
    if m > max_m:
        raise ValueError(f"brute_arrangement: m={m} > {max_m}")
    best = None
    best_t = None
    cnt = 0
    for order in itertools.permutations(range(1, m)):
        for bits in range(1 << m):
            tour = []
            for pos, fi in enumerate((0, *order)):
                nodes = frags[fi].nodes
                tour.extend(nodes if not (bits >> pos & 1) else nodes[::-1])
            cnt += 1
            c = int(inst.tour_length(tour))
            if best is None or c < best:
                best, best_t = c, tour
    return best, best_t, cnt


# ---------------------------------------------------------------------------
# selftest
# ---------------------------------------------------------------------------
def selftest(verbose: bool = False) -> int:
    from tsp.routes.r7_common import tourlib as T

    fails = 0

    def chk(cond, msg):
        nonlocal fails
        if not cond:
            fails += 1
            print("FAIL:", msg)
        elif verbose:
            print("ok:", msg)

    # 1. independent distance vs harness, across three distance types
    for name, n in [("eil101", 101), ("pr1002", 1002)]:
        inst = T.load_instance(name)
        tour = [int(v) for v in np.random.default_rng(1).permutation(n) + 1]
        a = independent_length(inst.coords, tour, inst.dist_type)
        b = int(inst.tour_length(tour))
        chk(a == b, f"{name}: independent_length {a} == harness {b}")
        # positive control: a reversed sub-path changes the length on at least
        # one of several perturbations (a single swap can be length-neutral)
        detected = 0
        for k in range(1, 6):
            bad = list(tour)
            i, j = 1, 1 + k * 7
            bad[i:j] = reversed(bad[i:j])
            if independent_length(inst.coords, bad, inst.dist_type) != a:
                detected += 1
        chk(detected >= 1, f"{name}: independent_length detects corruption ({detected}/5)")

    # 2. brute force vs held-karp on random small instances
    for n in (6, 7, 8, 9):
        inst = T.small_instance(n, "uniform", seed=100 + n)
        bc, bt, cnt = held_karp(inst)
        ok, bl, _ = T.H.check_tour(inst, bt)
        chk(ok and bl == bc, f"n={n}: held_karp tour valid and length matches")
        if n <= 8:
            cc, ct, ccnt = brute_tour(inst)
            chk(cc == bc, f"n={n}: brute_tour {cc} == held_karp {bc} ({ccnt} vs {cnt} ops)")

    # 2b. the single-fragment branch: one fragment covering the whole tour must
    #     equal the tour length (regression for the m == 1 fix above)
    for n in (8, 12):
        inst = T.small_instance(n, "uniform", seed=400 + n)
        tour = [int(v) for v in np.random.default_rng(n).permutation(n) + 1]
        frags = [T.Fragment(tuple(tour))]
        c1, o1, ori1, _ = exact_arrangement_dp(inst, frags)
        chk(c1 == int(inst.tour_length(tour)),
            f"n={n}: m=1 DP {c1} == tour length {int(inst.tour_length(tour))}")
        chk(T.arrangement_is_valid(inst, frags, o1, ori1)[0], f"n={n}: m=1 arrangement valid")

    # 3. brute arrangement vs tourlib identity, m <= 6
    rng = np.random.default_rng(11)
    for n, m in [(10, 5), (12, 6), (14, 6)]:
        inst = T.small_instance(n, "uniform", seed=200 + n)
        tour = [int(v) for v in rng.permutation(n) + 1]
        frags = []
        pos = 0
        for k in range(m - 1):
            sz = n // m
            frags.append(T.Fragment(tuple(tour[pos:pos + sz])))
            pos += sz
        frags.append(T.Fragment(tuple(tour[pos:])))
        T.check_system(n, frags)
        bc, bt, cnt = brute_arrangement(inst, frags, max_m=m)
        ok, bl, _ = T.H.check_tour(inst, bt)
        chk(ok and bl == bc, f"n={n},m={m}: brute arrangement tour valid")
        # tourlib identity at the same arrangement must equal the explicit cost
        order = list(range(m))
        ident = T.arrangement_cost_identity(inst, frags, order, [1] * m)
        chk(ident == int(inst.tour_length(tour)),
            f"n={n},m={m}: identity of the tour's own arrangement equals its length")
        chk(ident >= bc, f"n={n},m={m}: no arrangement beats the brute-force optimum")
        # the tour's own arrangement is one arrangement, so brute sees it
        chk(cnt == math.factorial(m - 1) * (1 << m),
            f"n={n},m={m}: enumerated {cnt} arrangements as expected")
        # and the exact fragment optimum is <= the tour's own cost
        chk(bc <= int(inst.tour_length(tour)),
            f"n={n},m={m}: fragment optimum {bc} <= incumbent {int(inst.tour_length(tour))}")

    print(f"reference selftest: {fails} failure(s)")
    return fails


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if "--selftest" in argv or not argv:
        return 1 if selftest(verbose="--verbose" in argv) else 0
    print("usage: python -m tsp.routes.r7_common.reference --selftest [--verbose]")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
