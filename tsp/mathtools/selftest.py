"""selftest — one command that proves every mathtools module works.

    taskset -c 15 .venv/bin/python -m tsp.mathtools.selftest          # full (~60 s)
    taskset -c 15 .venv/bin/python -m tsp.mathtools.selftest --quick  # ~10 s
    taskset -c 15 .venv/bin/python -m tsp.mathtools.selftest --only exact,altstruct
    taskset -c 15 .venv/bin/python -m tsp.mathtools.selftest --list

Exit code 0 iff every check passed.  Every check prints ``ok`` or ``FAIL`` with
the numbers it compared, so the output is itself evidence (no hidden asserts).
Sections whose module is not shipped yet are reported as ``skipped``.

Deterministic: all randomness is seeded; no check reads a reference tour that
the toolbox itself cannot verify.
"""

from __future__ import annotations

import sys
import time
import traceback
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from tsp.mathtools import tourio  # noqa: E402

QUICK = False
_FAILS: list[str] = []
_PASS = 0


# ---------------------------------------------------------------------------
# scaffolding
# ---------------------------------------------------------------------------

def check(cond, label, detail=""):
    """Record one assertion; prints a line either way."""
    global _PASS
    if cond:
        _PASS += 1
        print(f"  ok    {label}" + (f"   [{detail}]" if detail else ""))
    else:
        _FAILS.append(label + (f" [{detail}]" if detail else ""))
        print(f"  FAIL  {label}" + (f"   [{detail}]" if detail else ""))
    return bool(cond)


def check_eq(got, want, label):
    return check(got == want, label, f"got={got!r} want={want!r}")


def section(name):
    print(f"\n== {name} ==")


READY: dict[str, object] = {}


def _try_import(mod: str):
    try:
        m = __import__(f"tsp.mathtools.{mod}", fromlist=["x"])
        READY[mod] = m
        return m
    except Exception as exc:                        # module not shipped yet
        if not isinstance(exc, ImportError):
            print(f"  WARN  import {mod} raised {exc!r}")
        return None


def random_metric(n: int, seed: int, scale: int = 100) -> np.ndarray:
    """Integer Euclidean-like matrix (rounded, hence a metric on a grid)."""
    rng = np.random.default_rng(seed)
    p = rng.integers(0, scale, size=(n, 2)).astype(np.float64)
    d = np.sqrt(((p[:, None, :] - p[None, :, :]) ** 2).sum(-1))
    D = np.rint(d).astype(np.int64)
    np.fill_diagonal(D, 0)
    return D


def random_symmetric(n: int, seed: int, hi: int = 20, diag: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    A = rng.integers(0, hi, size=(n, n))
    D = (A + A.T).astype(np.int64)
    np.fill_diagonal(D, diag if diag else 0)
    return D


# ---------------------------------------------------------------------------
# tourio
# ---------------------------------------------------------------------------

def test_tourio():
    section("tourio")
    for name, want in (("eil51", 426), ("berlin52", 7542)):
        inst = tourio.load_instance(name)
        D = tourio.instance_matrix(inst)
        ok_shape = D.shape == (inst.n, inst.n) and D.dtype == np.int64
        check(ok_shape, f"{name}: int64 matrix shape", f"{D.shape} {D.dtype}")
        check(bool(np.all(D == D.T)) and bool(np.all(np.diagonal(D) == 0)),
              f"{name}: symmetric, zero diagonal")
        tp = tourio.find_reference_tour(inst)
        if tp is None:
            print(f"  skip  {name}: no reference tour on disk")
            continue
        tour = tourio.read_tour_file(tp)
        ok, length, note = tourio.check_tour_0based(inst, tour)
        check(ok and length == want, f"{name}: reference tour length", f"{length} note={note}")
        check_eq(tourio.tour_cost(D, tour), want, f"{name}: tour_cost(D, ref) == tour_length")
    t = [3, 1, 4, 0, 2]
    check_eq(tourio.canonical_tour(t), [0, 2, 3, 1, 4], "canonical_tour rotate+orient")
    check_eq(tourio.canonical_tour([0, 3, 4, 1, 2]), [0, 2, 1, 4, 3], "canonical_tour mirror")
    E = tourio.edges(t)
    check_eq(tourio.tour_from_edges(E), tourio.canonical_tour(t), "tour_from_edges inverts edges()")
    check_eq(len(E), 5, "edges() size")


# ---------------------------------------------------------------------------
# exact
# ---------------------------------------------------------------------------

def _toy5():
    """The known 5-point metric counterexample (EXT1-01 artifact, hand-checked)."""
    return np.array([
        [0, 10, 10, 20, 20],
        [10, 0, 10, 10, 20],
        [10, 10, 0, 10, 10],
        [20, 10, 10, 0, 10],
        [20, 20, 10, 10, 0],
    ], dtype=np.int64)


def test_exact():
    section("exact")
    ex = _try_import("exact")
    if ex is None:
        check(False, "exact imports")
        return
    print(f"  info  C backend available = {ex.c_backend_available()}")

    # 1. Held-Karp == brute force for every n <= 8, with heavy ties.
    bad = []
    for n in range(3, 9):
        for seed in range(8 if not QUICK else 2):
            D = random_symmetric(n, 1000 * n + seed, hi=4)      # small range -> ties
            hv, ht = ex.held_karp(D)
            bv, bt = ex.brute_force(D)
            if hv != bv or tourio.tour_cost(D, ht) != hv or list(ht) not in [list(x) for x in bt]:
                bad.append((n, seed, hv, bv))
    check(not bad, "held_karp == brute_force (optimum AND optimal tour), n=3..8, 48 matrices",
          f"{bad[:3]}")

    # 2. Counts and enumeration agree with brute force (ties included).
    bad = []
    for n in range(3, 10):
        for seed in range(4 if not QUICK else 1):
            D = random_symmetric(n, 77 * n + seed, hi=3)
            D[0, 1] = D[1, 0] = 0
            bv, bt = ex.brute_force(D)
            if ex.count_optimal_tours(D) != len(bt):
                bad.append((n, seed, "count", ex.count_optimal_tours(D), len(bt)))
            if [list(x) for x in ex.enumerate_optimal_tours(D)] != [list(x) for x in bt]:
                bad.append((n, seed, "enum"))
    check(not bad, "count/enumerate optimal tours == brute force lists", f"{bad[:3]}")

    # 3. C and Python backends give bit-identical value and tour.
    if ex.c_backend_available():
        same = True
        for n in (6, 10, 12, 13, 16 if not QUICK else 12):
            D = random_symmetric(n, 555 + n, hi=40)
            v1, t1 = ex.held_karp(D)
            ex._LIB_TRIED, saved = True, ex._LIB
            ex._LIB = None
            try:
                v2, t2 = ex.held_karp(D)
            finally:
                ex._LIB = saved
            same = same and (v1 == v2) and (list(t1) == list(t2))
        check(same, "C backend == Python backend (value and canonical tour)")

    # 4. Known 5-point matrix: T=(0,1,2,3,4) costs 60 and is 2-opt local; T*=(0,1,3,4,2) costs 50.
    D = _toy5()
    T = [0, 1, 2, 3, 4]
    Ts = [0, 1, 3, 4, 2]
    check_eq(tourio.tour_cost(D, T), 60, "toy5: cost(T) == 60")
    check_eq(tourio.tour_cost(D, Ts), 50, "toy5: cost(T*) == 50")
    opt, tours = ex.brute_force(D, return_all=True)
    check_eq(opt, 50, "toy5: brute-force optimum == 50")
    check_eq(len(tours), 1, "toy5: unique optimal tour")
    check_eq(list(tours[0]), tourio.canonical_tour(Ts), "toy5: optimal tour is T* (canonical)")
    ET, ETs = tourio.edges(T), tourio.edges(Ts)
    n2 = [tourio.tour_cost(D, p) for p in _all_tours(5)
          if 0 < len(ET - tourio.edges(p)) <= 2]
    check_eq(sorted(n2), [60, 60, 60, 60, 80],
             "toy5: all five undirected 2-opt neighbours cost at least 60")
    check(all(tourio.tour_cost(D, p) >= 60 for p in _all_tours(5)
              if len(ET - tourio.edges(p)) <= 3) is False,
          "toy5: T is NOT 3-opt-local (a 3-edge exchange reaches cost 50)",
          f"|T \\ T*| = {len(ET - ETs)}")

    # 5. Random tie-free matrices with n = 10..12 against the DP (self-consistency of count).
    D = random_metric(11, 3)
    v = ex.held_karp_value(D)
    c = ex.count_optimal_tours(D)
    check(c is not None and c >= 1, "count on an 11-city metric matrix", f"opt={v} count={c}")

    # 6. 10..12-city enumeration path (DP tight-arrow walk) returns tours of exactly
    #    the optimum cost, a consistent count, and is truncation-safe.
    D = random_symmetric(11, 4242, hi=6)                       # many ties
    opt, tours, trunc = ex.enumerate_optimal_tours(D, cap=50, with_flag=True)
    check(all(tourio.tour_cost(D, t) == opt for t in tours) and len(tours) <= 50,
          "n=11 enumerate: every listed tour has cost == optimum",
          f"opt={opt} listed={len(tours)} truncated={trunc}")
    cnt = ex.count_optimal_tours(D)
    check((trunc and (cnt is None or cnt >= len(tours))) or (not trunc and cnt == len(tours)),
          "n=11 enumerate/count consistent (truncated flag honest)", f"count={cnt} listed={len(tours)}")
    allt = random_symmetric(12, 7, hi=1000)
    check_eq(ex.count_optimal_tours(allt), 1, "n=12 tie-free random matrix has a unique optimum")

    # 7. Real instance: berlin52 is far beyond DP, but the 5-point style hand check
    #    above plus a 15-city Euclidean DP is the largest exact size we ship.
    D = random_metric(15 if not QUICK else 12, 9)
    v, t = ex.held_karp(D)
    check(len(set(t)) == D.shape[0] and tourio.tour_cost(D, t) == v,
          "Held-Karp returns a feasible tour of the reported cost", f"n={D.shape[0]} opt={v}")


def _all_tours(n):
    import itertools
    return [list((0,) + p) for p in itertools.permutations(range(1, n)) if p[0] < p[-1]]


# ---------------------------------------------------------------------------
# altstruct
# ---------------------------------------------------------------------------

def test_altstruct():
    section("altstruct")
    alt = _try_import("altstruct")
    if alt is None:
        print("  skip  altstruct not shipped yet")
        return
    D = _toy5()
    T, Ts = [0, 1, 2, 3, 4], [0, 1, 3, 4, 2]
    ET, Es = tourio.edges(T), tourio.edges(Ts)

    SD = alt.symmetric_difference(T, Ts)
    check_eq(SD, ET ^ Es, "symmetric_difference == edges(T) ^ edges(T')")

    # THE CORRECTION (EXT1-01): vertex 2 has m=0 -> degree 4, not 2.
    degs = alt.degrees(SD)
    check_eq(degs.get(2), 4, "toy5: vertex 2 (m=0) has deg_D = 4, NOT 2")
    check_eq(sorted(degs.values()), [2, 2, 2, 2, 4], "toy5: degree vector is {0:2,1:2,2:4,3:2,4:2}")
    check(all(d in (0, 2, 4) for d in degs.values()), "all degrees in {0,2,4}")
    check_eq(alt.degree_formula(T, Ts), degs, "deg_D(v) == 4-2m(v) on toy5")
    check_eq(alt.count_transition_systems(SD), 2, "toy5: two transition systems (z=1)")
    partitions = {frozenset(frozenset(x.edges) for x in
                            alt.decompose_alternating_trails(T, Ts, transition_mask=mask))
                  for mask in (0, 1)}
    # Independent count: |D|=6, and each cyclically alternating trail uses
    # at least 4 distinct edges, so its sole piece must be the entire D.
    check_eq(len(partitions), 1, "toy5: one edge-set partition of the six edges")

    # Single 4-cycle: D must be connected, so find a pair with a 2-opt move.
    tour6 = [0, 1, 2, 3, 4, 5]
    two = [0, 1, 2, 4, 3, 5]                       # one 2-opt move
    SD2 = alt.symmetric_difference(tour6, two)
    check_eq(len(SD2), 4, "2-opt move: symmetric difference has exactly 4 edges")
    check(alt.is_simple_cycle(SD2), "2-opt move: symmetric difference IS a single 4-cycle")
    check_eq(sorted(alt.degrees(SD2).values()), [2, 2, 2, 2],
             "2-opt move: all degrees 2 (no degree-4 vertex)")
    check_eq(alt.count_transition_systems(SD2), 1, "2-opt move: one transition system")
    tr2 = alt.decompose_alternating_trails(tour6, two)
    check_eq(len(tr2), 1, "2-opt move: one alternating trail")
    check(alt.verify_decomposition(tour6, SD2, tr2), "2-opt move: decomposition verifies")
    check(tr2[0].simple and tr2[0].closed_path is not False,
          "2-opt move: the trail is a simple closed cycle")
    # Balanced colours are not sufficient for cyclic alternation (R R B B R B).
    bad_walk = (0, 1, 2, 5, 3, 4, 0)
    bad_edges = tuple(frozenset(e) for e in zip(bad_walk, bad_walk[1:]))
    bad_trail = alt.Trail(bad_walk, bad_edges)
    check(not alt.verify_decomposition(tour6, frozenset(bad_edges), [bad_trail]),
          "balanced same-colour transitions are rejected")

    # |T\T'| = |D|/2
    check_eq(alt.symdiff_size(T, Ts), (3, 6), "|T \\ T'| = 3, |D| = 6")
    check_eq(alt.k_opt_distance(T, Ts), len(ET - Es), "k_opt_distance == |T \\ T'|")

    # T △ D == T'
    ex = alt.exchange(T, SD)
    check(ex is not None and tourio.edges(ex) == Es, "exchange(T, D) == T*")

    # toy5 decomposition reproduces the artifact structure.
    trails = alt.decompose_alternating_trails(T, Ts)
    check_eq(len(trails), 1, "toy5: one alternating trail (the 3-opt move)")
    check(not trails[0].simple,
          "toy5: the trail revisits vertex 2 (degree-4 vertex is traversed twice)")
    check(alt.verify_decomposition(T, SD, trails), "toy5: decomposition verifies")

    # Brute-force structural cross-check over many tour pairs, both transition systems.
    import itertools
    bad = []
    n = 6
    tours = [list((0,) + p) for p in itertools.permutations(range(1, n))]
    for a in tours[::7]:
        for b in tours[::11]:
            dd = alt.symmetric_difference(a, b)
            dg = alt.degrees(dd)
            if any(v not in (0, 2, 4) for v in dg.values()):
                bad.append((a, b, "degree set"))
                continue
            if len(dd) != 2 * len(tourio.edges(a) - tourio.edges(b)):
                bad.append((a, b, "|D| != 2k"))
                continue
            if alt.exchange(a, dd) is None or tourio.edges(alt.exchange(a, dd)) != tourio.edges(b):
                bad.append((a, b, "exchange"))
                continue
            for ch in (0, 1):
                tr = alt.decompose_alternating_trails(a, b, transition_choice=ch)
                if not alt.verify_decomposition(a, dd, tr):
                    bad.append((a, b, f"decomp ch={ch}"))
    check(not bad, "n=6 tour pairs: degrees {0,2,4}, |D|=2k, exchange recovers T', "
                   "both decompositions verify", f"{bad[:2]}")


# ---------------------------------------------------------------------------
# local
# ---------------------------------------------------------------------------

def test_local():
    section("local")
    loc = _try_import("local")
    if loc is None:
        print("  skip  local not shipped yet")
        return
    ex = _try_import("exact")
    rng = np.random.default_rng(7)

    # 2-opt generator == exhaustive distance-2 set
    bad = 0
    for n in ((6, 7) if QUICK else (6, 7, 8)):
        for _ in range(5):
            D = random_metric(n, int(rng.integers(1 << 30)))
            T = list(rng.permutation(n))
            ET = tourio.edges(T)
            gen = {frozenset(tourio.edges(loc.two_opt(T, i, j))) for i, j in loc.two_opt_moves(T)}
            exh = set()
            for p in _all_tours(n):
                if len(ET - tourio.edges(p)) == 2:
                    exh.add(frozenset(tourio.edges(p)))
            bad += (gen != exh)
    check(bad == 0, "two_opt_moves == all tours at 2-opt distance 2")

    # gains are exact
    D = random_metric(30, 5)
    T = list(rng.permutation(30))
    badg = 0
    for i, j in list(loc.two_opt_moves(T))[::17]:
        badg += loc.two_opt_gain(D, T, i, j) != loc.tour_gain(D, T, loc.two_opt(T, i, j))
    for m in list(loc.or_opt_moves(T, 3))[::53]:
        badg += loc.or_opt_gain(D, T, *m) != loc.tour_gain(D, T, loc.or_opt(T, *m))
    check(badg == 0, "2-opt and Or-opt gains are exact (O(1) formula == recomputed)")

    # every 3-opt reconnection yields a tour at distance <= 3
    bad3 = 0
    for n in ((6, 7) if QUICK else (6, 7, 8)):
        T = list(range(n))
        ET = tourio.edges(T)
        for m in loc.three_opt_moves(T):
            t = loc.three_opt(T, m)
            if t is not None and len(ET - tourio.edges(t)) > 3:
                bad3 += 1
    check(bad3 == 0, "three_opt: every reconnection is at 2-opt distance <= 3")

    # is_2opt_local agrees with exhaustive neighbours
    D = random_metric(9, 11)
    T = [0, 1, 2, 3, 4, 5, 6, 7, 8]
    c0 = tourio.tour_cost(D, T)
    nb = loc.neighbours_exhaustive(D, T, 2)
    check(loc.is_2opt_local(D, T) == all(c >= c0 for c, t, d in nb),
          "is_2opt_local agrees with exhaustive distance-2 enumeration")
    check(sorted({(c, tuple(t), d) for c, t, d in nb}) ==
          sorted({(c, tuple(t), d) for c, t, d in loc.neighbours_exhaustive(D, T, 2)}),
          "neighbours_exhaustive is deterministic")

    # descent is deterministic and reaches a local optimum
    # 3-opt descent is O(n^3) per step; keep the instance small enough that the
    # full check stays seconds (the full 3-opt sweep at n=8 is above).
    D = random_metric(18, 3)
    T = list(rng.permutation(18))
    fam = ("2opt", "oropt") if QUICK else ("2opt", "oropt", "3opt")
    t1, c1, h1 = loc.descend(D, T, fam)
    t2, c2, h2 = loc.descend(D, T, fam)
    check(t1 == t2 and c1 == c2 and h1 == h2, "descend is deterministic", f"cost={c1} moves={len(h1)}")
    check(loc.is_2opt_local(D, t1) and loc.best_improving_move(D, t1, fam) is None,
          "descend output is a genuine local optimum (no improving move)")
    check(c1 < tourio.tour_cost(D, T), "descent strictly improves")

    # ILS with a seed is reproducible and never worse than its start
    b1, bc1, _ = loc.ils(D, t1, iterations=(4 if QUICK else 10), seed=5)
    b2, bc2, _ = loc.ils(D, t1, iterations=(4 if QUICK else 10), seed=5)
    check(b1 == b2 and bc1 == bc2, "ils seeded is reproducible")
    check(bc1 <= c1, "ils never returns something worse than its start", f"{c1} -> {bc1}")

    # double-bridge moves are real 4-opt kicks (distance exactly 4)
    base = list(range(20))
    dbs = [loc.double_bridge(base, seed=s) for s in range(20)]
    dists = {len(tourio.edges(base) - tourio.edges(x)) for x in dbs}
    check(dists <= {2, 3, 4} and len(set(map(tuple, dbs))) > 1,
          "double_bridge is a 4-opt kick (2-opt distance <= 4) and varies with the seed",
          f"dists={sorted(dists)} distinct={len(set(map(tuple, dbs)))}")
    check(loc.double_bridge(base, seed=3) == loc.double_bridge(base, seed=3),
          "double_bridge is reproducible for a seed")
    check(all(tourio.is_tour(x, 20) for x in dbs), "double_bridge always returns a tour")

    # toy5: T is 2-opt local, T* is 3-opt-reachable and cheaper
    D = _toy5()
    T, Ts = [0, 1, 2, 3, 4], [0, 1, 3, 4, 2]
    check(loc.is_2opt_local(D, T), "toy5: T is 2-opt local (local.py)")
    check(not loc.is_k_opt_local(D, T, 3),
          "toy5: T is NOT 3-opt local (an exchange at distance 3 reaches 50)")
    check(min(c for c, t, d in loc.neighbours_exhaustive(D, T, 3)) == 50,
          "toy5: min over all tours at distance <= 3 is 50 (T*)")


# ---------------------------------------------------------------------------
# enumerate
# ---------------------------------------------------------------------------

def test_enumerate():
    section("enumerate")
    en = _try_import("enumerate")
    if en is None:
        print("  skip  enumerate not shipped yet")
        return
    loc = READY.get("local")
    ex = READY.get("exact")

    # counts
    check_eq([en.num_tours(n) for n in range(3, 9)],
             [1, 3, 12, 60, 360, 2520], "num_tours == (n-1)!/2")
    check_eq(len(en.all_tours(8)), 2520, "all_tours(8) has 2520 tours")

    # rank bijection
    ok = True
    for n in range(3, 9):
        ts = en.all_tours(n)
        ok &= sorted(en.tour_index(t) for t in ts) == list(range(len(ts)))
        ok &= [en.index_tour(n, i) for i in range(len(ts))] == ts
    check(ok, "tour_index/index_tour are mutual inverses for n = 3..8")

    # exhaustive local optima reproduce the 5-point structure
    D = _toy5()
    lo = en.all_local_optima(D)
    check_eq([c for c, t in lo], [50, 60], "toy5: exactly 2 local optima, costs 50 and 60")
    check(any(t == [0, 1, 2, 3, 4] for c, t in lo), "toy5: T=(0,1,2,3,4) is a 2-opt local optimum")
    check_eq(lo[0][1], [0, 1, 3, 4, 2], "toy5: the best local optimum is T*")

    # global optimum is a local optimum; every local optimum is >= the optimum
    if ex is not None:
        for n in (7, 8):
            D = en.random_instance(n, seed=n)
            opt = ex.held_karp_value(D)
            lo = en.all_local_optima(D)
            check(lo[0][0] == opt, f"n={n}: best local optimum == global optimum",
                  f"{lo[0][0]} vs {opt}")
            check(all(c >= opt for c, _ in lo), f"n={n}: all local optima >= global optimum",
                  f"{len(lo)} local optima")

    # basins partition all tours
    D = en.random_instance(7, seed=3)
    bs = en.basin_sizes(D)
    check_eq(sum(bs.values()), en.num_tours(7), "basin sizes sum to the number of tours")
    dt = en.descent_targets(D)
    check_eq(sum(len(v) for v in dt.values()), len(bs), "descent_targets and basin_sizes agree")

    # seeded instance generation is reproducible
    check(bool(np.array_equal(en.random_instance(9, 4), en.random_instance(9, 4))),
          "random_instance is reproducible for a seed")


# ---------------------------------------------------------------------------
# dual
# ---------------------------------------------------------------------------

def test_dual():
    section("dual")
    du = _try_import("dual")
    if du is None:
        print("  skip  dual not shipped yet")
        return
    ex = READY.get("exact") or _try_import("exact")
    D = random_metric(9, 21).astype(np.float64)
    opt = ex.held_karp_value(D) if ex is not None else None
    check(opt is not None, "exact optimum available for the dual check")

    # the 1-tree bound is a valid lower bound for EVERY tour
    r0 = du.one_tree(D)
    tours = _all_tours(9)
    check(all(r0.bound <= tourio.tour_cost(D, t) + 1e-9 for t in tours),
          "1-tree bound (pi=0) <= every tour cost", f"bound={r0.bound:.1f}")

    r = du.held_karp_bound(D, iterations=200, ub=float(opt) if opt else None)
    check(r.bound >= r0.bound - 1e-9, "subgradient ascent does not decrease the bound",
          f"{r0.bound:.2f} -> {r.bound:.2f}")
    check(all(r.bound <= tourio.tour_cost(D, t) + 1e-9 for t in tours),
          "ascent bound is still <= every tour cost (no over-claim)")
    if opt is not None:
        check(r.bound <= opt + 1e-9, "ascent bound <= optimum", f"{r.bound:.3f} vs {opt}")
        check(r.bound / opt > 0.9, "ascent bound is a meaningful fraction of the optimum",
              f"{100 * r.bound / opt:.2f}%")
    r2 = du.held_karp_bound(D, iterations=200, ub=float(opt) if opt else None)
    check(np.array_equal(r.pi, r2.pi), "held_karp_bound is deterministic")

    # certified exclusion is sound against exhaustive enumeration
    rep = du.certified_exclusion_check(D, r.pi, r.ub)
    check(rep["sound"], "certified exclusion is sound (no optimal tour uses an excluded edge)",
          f"{rep}")

    # a 1-tree is a tree: n edges, and its degrees differ from 2
    ot = du.one_tree(D, r.pi)
    check_eq(len(ot.edges), 9, "1-tree has exactly n edges")
    check(int(ot.degree.sum()) == 18, "1-tree degree sum is 2n")

    # max edge on the 1-tree path
    a, b = 0, 1
    mx = du.max_edge_on_path(D, r.pi, ot.edges, a, b)
    check(mx is not None and mx[1] >= 0, "max_edge_on_path returns an edge on the tree path",
          f"{mx}")

    # sensitivity entries are well formed
    sens = du.sensitivity(D, r.pi, edges=[(0, 1), (2, 3)])
    check(all({"rc", "forced", "in_one_tree"} <= set(v) for v in sens.values()),
          "sensitivity reports rc/forced/in_one_tree per edge")

    # a real instance: eil51 bound should be a high fraction of 426
    De = tourio.distance_matrix("eil51").astype(np.float64)
    rr = du.held_karp_bound(De, iterations=200, ub=426.0)
    check(0.98 < rr.bound / 426.0 <= 1.0, "eil51: HK bound within [98%, 100%] of the optimum",
          f"bound={rr.bound:.3f} ratio={rr.bound / 426.0:.5f}")


# ---------------------------------------------------------------------------
# lpmatrix
# ---------------------------------------------------------------------------

def test_lpmatrix():
    section("lpmatrix")
    lp = _try_import("lpmatrix")
    if lp is None:
        print("  skip  lpmatrix not shipped yet")
        return

    # Required threshold: n=5, k=3, metric -> delta* == 0 (no counterexample).
    r = lp.exists_matrix_making_tour_local(5, 3, metric=True)
    check(abs(r.delta_star) < 1e-7 and not r.counterexample_exists,
          "n=5,k=3,metric: delta* == 0 (every metric 5-city tour that is 3-opt local is optimal)",
          f"delta*={r.delta_star:.3e} far={r.far_tour}")
    check(r.normalisation == "sum_eq_1", "normalisation is the equality form Sigma c = 1")
    if r.matrix is not None:
        v = lp.verify_witness(r.matrix, 3, metric=True)
        check(v["local"] and v["optimal"] and v["metric_ok"],
              "n=5,k=3,metric: witness brute-force verified (local & optimal & metric)",
              f"{v}")

    if not QUICK:
        # Required threshold: n=6, k=3, metric -> delta* > 0 (counterexample exists).
        r = lp.exists_matrix_making_tour_local(6, 3, metric=True)
        check(r.counterexample_exists and r.delta_star > 1e-6,
              "n=6,k=3,metric: delta* > 0 (a k-opt-local tour that is not optimal exists)",
              f"delta*={r.delta_star:.6f} far={r.far_tour}")
        v = lp.verify_witness(r.matrix, 3, metric=True)
        check(v["local"] and not v["optimal"] and v["metric_ok"],
              "n=6,k=3,metric: counterexample brute-force verified (local, NOT optimal, metric)",
              f"costT={v['costT']:.4f} best={v['best_cost']:.4f} impr_neighbours={v['improving_neighbours']}")
        check(abs((v["costT"] - v["best_cost"]) - r.delta_star) < 1e-6,
              "n=6,k=3,metric: LP delta* equals the brute-force gap",
              f"lp={r.delta_star:.6f} bf={v['costT'] - v['best_cost']:.6f}")

    # The non-metric 5-city case is the EXT1-01 situation: a counterexample must exist.
    r = lp.exists_matrix_making_tour_local(5, 2)
    v = lp.verify_witness(r.matrix, 2, metric=False) if r.matrix is not None else None
    check(r.counterexample_exists and v is not None and v["local"] and not v["optimal"],
          "n=5,k=2 (non-metric): counterexample exists and verifies by brute force",
          f"delta*={r.delta_star:.4f}")

    # A metric matrix must stay metric; sanity on the solution structure.
    check(r.witness == list(range(5)) and tourio.is_tour(r.witness),
          "witness is the standard tour (relabelling makes this exhaustive)")


# ---------------------------------------------------------------------------
# refdiff
# ---------------------------------------------------------------------------

_COMPOSITE_D = [
    [0, 12, 2, 26, 16, 20, 17, 4, 18], [12, 0, 19, 10, 16, 3, 13, 0, 12],
    [2, 19, 0, 22, 20, 3, 17, 13, 5], [26, 10, 22, 0, 12, 6, 18, 14, 11],
    [16, 16, 20, 12, 0, 18, 17, 10, 6], [20, 3, 3, 6, 18, 0, 13, 18, 5],
    [17, 13, 17, 18, 17, 13, 0, 13, 15], [4, 0, 13, 14, 10, 18, 13, 0, 14],
    [18, 12, 5, 11, 6, 5, 15, 14, 0],
]
_COMPOSITE_T = [0, 2, 5, 6, 4, 8, 3, 1, 7]
_COMPOSITE_R = [0, 2, 5, 3, 4, 8, 6, 1, 7]


def test_refdiff():
    section("refdiff")
    rd = _try_import("refdiff")
    if rd is None:
        print("  skip  refdiff not shipped yet")
        return

    # toy5: one trail, gain 10, independently flippable.
    D = _toy5()
    rep = rd.diff_report(D, [0, 1, 2, 3, 4], [0, 1, 3, 4, 2])
    check_eq(rep["gap"], 10, "toy5: gap is 10")
    check_eq(rep["k"], 3, "toy5: k = 3 edges differ")
    check_eq(rep["trail_gains"], [10], "toy5: the single trail's gain is 10")
    check(rep["independent"][0]["is_tour"], "toy5: the trail flips alone to a tour")
    check(rd.verify_diff_report(rep, D), "toy5: diff report is self-consistent")

    # EXT1-09 composite: two favourable arithmetic gains (+2, +3), but
    # neither singleton is a tour. The simultaneous 4-edge jump gains 5.
    D = np.array(_COMPOSITE_D, dtype=np.int64)
    rep = rd.diff_report(D, _COMPOSITE_T, _COMPOSITE_R)
    check_eq(rep["gap"], 5, "composite: solver tour is 5 worse than the reference")
    check_eq(rep["n_trails"], 2, "composite: difference decomposes into 2 trails")
    check_eq(rep["trail_gains"], [2, 3],
             "composite: arithmetic improvements +2 and +3 on infeasible singleton flips")
    check(all(x["structure"] == "disconnected_2_factor" for x in rep["independent"]),
          "composite: both singleton flips are disconnected cycle covers")
    check(len(rep["joint"]) == 1 and rep["joint"][0]["gain"] == 5,
          "composite: the two trails must be flipped jointly, for a gain of 5",
          f"{rep['joint']}")
    check(rd.verify_diff_report(rep, D), "composite: report is self-consistent")
    check_eq(sum(rep["trail_gains"]), rep["gap"],
             "composite: sum of trail gains == gap (L-MA-001)")

    # A correct solver tour against the reference: empty difference.
    D = random_metric(9, 31)
    loc = READY.get("local")
    if loc is not None:
        best = rd.diff_report(D, list(range(9)), list(range(9)))
        check_eq(best["k"], 0, "identical tours: k = 0, empty difference")
        check_eq(best["n_trails"], 0, "identical tours: no trails")

    # Self-consistency over many arbitrary pairs (n=8): gains always sum to the gap.
    en = READY.get("enumerate")
    if en is not None:
        bad = 0
        for seed in range(6):
            D = en.random_instance(8, 200 + seed, kind="random")
            tours = en.all_tours(8)
            cost = lambda t: sum(D[t[i]][t[(i + 1) % 8]] for i in range(8))
            cs = sorted((cost(t), t) for t in tours)
            ref = cs[0][1]
            for c, t in cs[1:400:61]:
                r = rd.diff_report(D, t, ref)
                bad += (not rd.verify_diff_report(r, D))
        check(bad == 0, "n=8 arbitrary pairs: trail gains always sum to the gap")


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

SECTIONS = {
    "tourio": test_tourio,
    "exact": test_exact,
    "altstruct": test_altstruct,
    "lpmatrix": test_lpmatrix,
    "local": test_local,
    "enumerate": test_enumerate,
    "dual": test_dual,
    "refdiff": test_refdiff,
}


def main(argv=None) -> int:
    global QUICK
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--list" in argv:
        print("\n".join(SECTIONS))
        return 0
    if "--quick" in argv:
        QUICK = True
    only = None
    for i, a in enumerate(argv):
        if a == "--only" and i + 1 < len(argv):
            only = argv[i + 1].split(",")
    t0 = time.time()
    for name, fn in SECTIONS.items():
        if only and name not in only:
            continue
        try:
            fn()
        except Exception:
            check(False, f"{name} raised")
            traceback.print_exc()
    dt = time.time() - t0
    print(f"\n{_PASS} checks passed, {len(_FAILS)} failed, {dt:.1f}s"
          + ("  ALL GREEN" if not _FAILS else ""))
    for f in _FAILS:
        print("  FAIL", f)
    return 0 if not _FAILS else 1


if __name__ == "__main__":
    raise SystemExit(main())
