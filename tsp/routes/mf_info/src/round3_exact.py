#!/usr/bin/env python3
"""MF Round 3: finite, exact checks for entropy, overlaps and record nulls."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations, product
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FAMILIES = ("circle", "clustered", "convex", "grid", "jittered_grid", "tie_rich", "uniform")


def tour_edges(tour):
    return frozenset(tuple(sorted((a, b))) for a, b in zip(tour, tour[1:] + tour[:1]))


def cycles(n):
    for tail in permutations(range(1, n)):
        if tail[0] < tail[-1]:
            yield (0,) + tail


def occ_stats(tours):
    edge_sets = [tour_edges(t) for t in tours]
    m, n = len(tours), len(tours[0])
    assert len(set(edge_sets)) == m and all(len(e) == n for e in edge_sets)
    p = [Fraction(c, m) for c in Counter(e for t in edge_sets for e in t).values()]
    assert sum(p) == n
    occ = -math.fsum(float(x) * math.log(x) for x in p)
    binary = occ - math.fsum(float(1-x) * math.log(1-x) for x in p if x < 1)
    self_overlap = sum(x*x for x in p)
    off_diag = None
    if m > 1:
        off_diag = Fraction(sum(len(x & y) for x, y in combinations(edge_sets, 2)),
                            math.comb(m, 2))
        assert off_diag == (m*self_overlap-n)/(m-1)
    assert occ/n <= math.log(m) + 1e-12 <= binary + 2e-12
    return occ, binary, self_overlap, off_diag


def grid_fixture():
    n = 9
    points = [(100*x, 100*y) for y in range(3) for x in range(3)]
    def rounded(a, b):
        k = sum((u-v)**2 for u, v in zip(a, b))
        r = math.isqrt(k)
        return r + (4*k > (2*r+1)**2)
    dist = {(i, j): rounded(points[i], points[j]) for i, j in combinations(range(n), 2)}
    scored = [(sum(dist[e] for e in tour_edges(t)), t) for t in cycles(n)]
    best = min(x for x, _ in scored)
    tours = {t for x, t in scored if x == best}
    assert (len(scored), best, len(tours)) == (20160, 941, 8)
    return tours


def entropy_checks():
    art = ROOT / "research/routes/MC/artifacts"
    multi, single = [], 0
    for family in FAMILIES:
        for row in json.loads((art / f"E3-{family}.json").read_text())["rows"]:
            st, n = row["stats"]["0"], row["n"]
            tours, m = list(map(tuple, st["tours_digest"])), st["m"]
            assert not st["truncated"] and len(tours) == m
            occ, binary, iid, distinct = occ_stats(tours)
            assert math.isclose(binary, st["H_marg"], abs_tol=1e-10)
            assert math.isclose(iid, st["sum_p2"], abs_tol=1e-10)
            if m == 1:
                assert occ == binary == 0 and distinct is None
                single += 1
                continue
            assert math.isclose(distinct, st["pair_mean_overlap"], abs_tol=1e-10)
            multi.append((occ, binary, n, m))
            if family == "grid" and n == 9 and row["seed"] == 1:
                grid = dict(occ=occ, binary=binary, joint=math.log(m),
                            mean_overlap_iid=str(iid), mean_overlap_distinct=str(distinct))
                assert set(tours) == grid_fixture()
    assert (single, len(multi)) == (90, 21)
    def extrema(xs):
        return [round(min(xs), 10), round(max(xs), 10)]
    grid["uniform_tour_mean_defect_iid"] = "27/4"
    k4 = list(cycles(4))
    assert occ_stats(k4)[2:] == (Fraction(8, 3), Fraction(2))
    disjoint = [(0, 1, 2, 3, 4), (0, 2, 4, 1, 3)]
    occ, _, iid, pairs = occ_stats(disjoint)
    assert math.isclose(occ, 5*math.log(2)) and (iid, pairs) == (Fraction(5, 2), 0)
    return dict(rows=single+len(multi), singleton_rows=single, multi_rows=len(multi),
                occupation_neff_over_m=extrema([math.exp(o/n)/m for o, b, n, m in multi]),
                binary_neff_over_m=extrema([math.exp(b/n)/m for o, b, n, m in multi]),
                occupation_over_n_log_m=extrema([o/(n*math.log(m)) for o, b, n, m in multi]),
                grid3x3=grid)


def records(word):
    # Intentionally compare directly to the entire earlier prefix.
    return tuple(i+1 for i, x in enumerate(word) if all(x < y for y in word[:i]))


def late_tail(t, r, a):
    """P(first minimum >= a), given t costs, r copies of the minimum."""
    return Fraction(math.comb(t-a+1, r), math.comb(t, r))


def record_checks():
    # Atomless order law: enumerate the 7! equally likely orders, not draws.
    t = 7
    patterns = Counter(records(w) for w in permutations(range(t)))
    assert len(patterns) == 2**(t-1)
    for times, count in patterns.items():
        assert Fraction(count, math.factorial(t)) == math.prod(
            Fraction(1 if i in times else i-1, i) for i in range(1, t+1))

    # Three integer costs with masses (1/6, 2/6, 3/6), all ordered words.
    p = tuple(Fraction(k, 6) for k in (1, 2, 3))
    event_rates = []
    for t in range(1, 8):
        groups = defaultdict(Counter)
        mass_record = 0
        for w in product(range(3), repeat=t):
            when = records(w)
            assert when[-1] == w.index(min(w))+1
            groups[tuple(sorted(w))][when[-1]] += 1
            if t in when:
                mass_record += math.prod(p[x] for x in w)
        assert mass_record == sum(p[j] * sum(p[j+1:])**(t-1) for j in range(3))
        event_rates.append(str(mass_record))
        for bag, counts in groups.items():
            for a in range(1, t+1):
                frac = Fraction(sum(k for i, k in counts.items() if i >= a), sum(counts.values()))
                assert frac == late_tail(t, bag.count(bag[0]), a)

    # Optional stopping: independently enumerate full latent paths and stopped bags.
    stop_groups = defaultdict(Counter)
    naive_reject = 0
    for w in product(range(2), repeat=5):
        t = w.index(0)+1 if 0 in w else len(w)
        seen = w[:t]
        mass = Fraction(1, 3)**w.count(0) * Fraction(2, 3)**w.count(1)
        naive = late_tail(t, seen.count(min(seen)), records(seen)[-1])
        if naive <= Fraction(1, 2):
            naive_reject += mass
        stop_groups[tuple(sorted(seen))][records(seen)[-1]] += mass
    assert naive_reject == Fraction(130, 243) > Fraction(1, 2)
    assert all(len(g) == 1 for g in stop_groups.values())  # replay-corrected p = 1
    compatible = [w for w in permutations((0, 1, 2)) if w.index(0) == 2]
    assert Counter(map(lambda w: len(records(w)), compatible)) == {2: 1, 3: 1}
    return dict(atomless_orders=math.factorial(7), integer_horizon_max=7,
                integer_strict_record_rates=event_rates,
                naive_stopped_reject_at_half=str(naive_reject),
                replay_stopped_reject_at_half="0", replay_count_tail_example="1/2")


if __name__ == "__main__":
    print(json.dumps({"entropy": entropy_checks(), "records": record_checks()}, indent=2))
