"""Deterministic small-n checks for MC Round 3. No solver or references.

The direct oracle enumerates canonical cycles (or degree-bound DFS for n > 9)
then intersects edge sets over ordered tour pairs, including self-pairs. The
separate moment path counts edge/subset inclusions. All probabilities checked
by both paths use integer counts or Fraction, not floating-point sampling.
"""

import argparse
import itertools as it
import json
import math
import statistics
from collections import Counter
from fractions import Fraction
from pathlib import Path


ARTIFACTS = Path(__file__).resolve().parents[3] / "research/routes/MC/artifacts"


def edge(i, j):
    return (min(i, j), max(i, j))


def edges(order):
    return frozenset(edge(i, j) for i, j in zip(order, order[1:] + order[:1]))


def cost(weights, order):
    return sum(weights[i][j] for i, j in zip(order, order[1:] + order[:1]))


def all_cycles(n):
    for tail in it.permutations(range(1, n)):
        if tail[0] < tail[-1]:
            yield (0,) + tail


def bounded_cycles(weights, limit):
    """All canonical cycles at cost <= limit by a degree-stub lower bound."""
    n = len(weights)
    cheapest = [sorted(w for j, w in enumerate(row) if j != i)[:2]
                for i, row in enumerate(weights)]
    one = [p[0] for p in cheapest]
    two = [sum(p) for p in cheapest]
    path = [0]

    def visit(last, todo, paid, need):
        if not todo:
            total = paid + weights[last][0]
            if path[1] < last and total <= limit:
                yield total, tuple(path)
            return
        # Both endpoints need one unused incident edge; unvisited vertices
        # need two. Each completion edge is counted at both of its endpoints.
        if 2 * paid + one[0] + one[last] + need > 2 * limit:
            return
        for j in sorted(todo):
            path.append(j)
            yield from visit(j, todo - {j}, paid + weights[last][j], need - two[j])
            path.pop()

    yield from visit(0, set(range(1, n)), 0, sum(two[1:]))


def brute_optima(weights):
    values = [(cost(weights, order), order) for order in all_cycles(len(weights))]
    optimum = min(c for c, _ in values)
    return optimum, [edges(t) for c, t in values if c == optimum]


def hist_and_inclusions(tours, masses):
    """Check direct intersection counts against same-tour inclusion counts."""
    f, q, y1, y2, hist = (Counter() for _ in range(5))
    for t, w in zip(tours, masses):
        f.update({e: w for e in t})
        q.update({ef: w for ef in it.combinations(sorted(t), 2)})
    for (ta, wa), (tb, wb) in it.product(zip(tours, masses), repeat=2):
        overlap = ta & tb
        w = wa * wb
        hist[len(overlap)] += w
        y1.update({e: w for e in overlap})
        y2.update({ef: w for ef in it.combinations(sorted(overlap), 2)})
    assert y1 == Counter({e: c**2 for e, c in f.items()})
    assert y2 == Counter({ef: c**2 for ef, c in q.items()})
    z = sum(masses)
    assert sum(hist.values()) == z**2
    mu = Fraction(sum(k * v for k, v in hist.items()), z**2)
    mu2 = Fraction(sum(k**2 * v for k, v in hist.items()), z**2)
    assert mu == Fraction(sum(c**2 for c in f.values()), z**2)
    assert mu2 == mu + 2 * Fraction(sum(c**2 for c in q.values()), z**2)
    cov_offdiag = []
    for e, g in it.combinations(sorted(f), 2):
        ef = (e, g)
        c = Fraction(q[ef], z) - Fraction(f[e] * f[g], z**2)
        cy = Fraction(y2[ef], z**2) - Fraction(y1[e] * y1[g], z**4)
        assert cy == c * (Fraction(q[ef], z) + Fraction(f[e] * f[g], z**2))
        cov_offdiag.append(c)
    cov_diag = [Fraction(a * (z - a), z**2) for a in f.values()]
    assert sum(cov_diag) + 2 * sum(cov_offdiag) == 0
    max_off = max(map(abs, cov_offdiag), default=0)
    return dict(hist=dict(sorted(hist.items())), weight=z, mean=str(mu), second=str(mu2),
                variance=str(mu2 - mu**2), max_offdiag_same_tour_abs_cov=str(max_off),
                max_all_same_tour_abs_cov=str(max(max_off, *cov_diag)))


def nint_distance(a, b):
    d2 = sum((u - v)**2 for u, v in zip(a, b))
    q = math.isqrt(d2)
    return q + (d2 > q*q + q)


def grid_checks():
    cases = (
        ("sq3_n9", [(100*x, 100*y) for y in range(3) for x in range(3)],
         (0, 1, 2, 5, 8, 7, 6, 3, 4)),
        ("brick4x3_n12", [(100*x + 50*(x % 2), 100*y) for x in range(4) for y in range(3)],
         (0, 1, 2, 5, 8, 11, 10, 9, 6, 7, 4, 3)),
        ("sq4_n16", [(100*x, 100*y) for y in range(4) for x in range(4)],
         (0, 1, 2, 3, 7, 6, 5, 9, 10, 11, 15, 14, 13, 12, 8, 4)),
    )
    legacy = {r["name"]: r for r in json.loads((ARTIFACTS / "E-MC-006-m3.json").read_text())}
    out = {}
    for name, pts, witness in cases:
        weights = [[nint_distance(a, b) for b in pts] for a in pts]
        assert sorted(witness) == list(range(len(pts)))
        bound = cost(weights, witness)
        cycles = list(bounded_cycles(weights, bound))
        opt = min(c for c, _ in cycles)
        tours = [edges(t) for c, t in cycles if c == opt]
        assert len(set(tours)) == len(tours)
        if len(pts) <= 9:
            opt2, tours2 = brute_optima(weights)
            assert opt2 == opt and set(tours2) == set(tours)
        stats = hist_and_inclusions(tours, [1] * len(tours))
        r = legacy[name]
        assert r["m"] == len(tours)
        for old, new in (("EO", "mean"), ("EO2", "second"), ("Var", "variance"),
                         ("max_dev_from_independence", "max_all_same_tour_abs_cov")):
            assert math.isclose(r[old], float(Fraction(stats[new])), abs_tol=1e-12), (
                name, old, r[old], stats[new])
        m = len(tours)
        distinct = (m * Fraction(stats["mean"]) - len(pts)) / (m - 1)
        out[name] = dict(n=len(pts), m=m, witness_upper=bound, optimum=opt,
                         distinct_mean=str(distinct), **stats)
    return out


def switch_matrix(r, base):
    assert r >= 2 and base >= r + 2
    n = 3*r
    weights = [[0 if i == j else 2*base - 1 for j in range(n)] for i in range(n)]
    for i in range(r):
        a, b, j = r + 2*i, r + 2*i + 1, (i + 1) % r
        for u, v, w in ((i, a, base), (i, b, base + 1), (a, b, base),
                        (a, j, base), (b, j, base)):
            weights[u][v] = weights[v][u] = w
    return weights


def encode_switches(x):
    r = len(x)
    return tuple(v for i, b in enumerate(x) for v in (i, r+2*i+b, r+2*i+1-b))


def subset_inclusions(tours, masses, k):
    out = Counter()
    for t, w in zip(tours, masses):
        subsets = it.combinations(sorted(t), k)
        for s in subsets:
            out[s] += w
    return out


def check_two_classes(a, b):
    n = len(a)
    assert len(b) == n and a != b
    direct = hist_and_inclusions([a, b], [1, 1])
    o = [t & u for t, u in it.product([a, b], repeat=2)]
    c, d = len(a & b), len(a ^ b)
    assert direct["hist"] == {c: 2, n: 2}
    assert Fraction(direct["variance"]) == Fraction(d*d, 16)
    for e, f in it.product(sorted(a | b), repeat=2):
        row = []
        for st in ([a, b], o):
            k, j, both = (sum(e in t for t in st), sum(f in t for t in st),
                          sum(e in t and f in t for t in st))
            row.append(Fraction(both, len(st)) - Fraction(k * j, len(st)**2))
        if e in a & b or f in a & b:
            expected = [0, 0]
        elif (e in a) == (f in a):
            expected = [Fraction(1, 4), Fraction(3, 16)]
        else:
            expected = [-Fraction(1, 4), -Fraction(1, 16)]
        assert row == expected
    return dict(n=n, c=c, d=d, same_class_cov=["1/4", "3/16"],
                opposite_class_cov=["-1/4", "-1/16"], **direct)


def switch_checks():
    out = {}
    for r, base in ((2, 4), (3, 5), (4, 11), (5, 101)):
        n = 3*r
        weights = switch_matrix(r, base)
        assert all(weights[i][j] < weights[i][u] + weights[u][j]
                   for i, j, u in it.permutations(range(n), 3))
        opt = n*base
        limit = opt + r
        cycles = dict((edges(t), c) for c, t in bounded_cycles(weights, limit))
        if n <= 9:
            brute = {edges(t): cost(weights, t) for t in all_cycles(n) if cost(weights, t) <= limit}
            assert brute == cycles
        labels = list(it.product(range(2), repeat=r))
        tours = [edges(encode_switches(x)) for x in labels]
        assert len(set(tours)) == 2**r
        assert cycles == {t: opt + sum(x) for t, x in zip(tours, labels)}
        assert Counter(cycles.values())[opt] == 1
        masses_u = [1] * len(tours)
        masses_t = [3 if sum(x) % 2 == 0 else 1 for x in labels]  # tilt t = 1/2
        n_subset_checks = []
        for k in range(1, r):
            u = subset_inclusions(tours, masses_u, k)
            t = subset_inclusions(tours, masses_t, k)
            assert t == Counter({s: 2*c for s, c in u.items()})
            n_subset_checks.append(len(u))  # all omitted subsets have zero under both
        e_all = frozenset(edge(i, r + 2*i + 1) for i in range(r))
        p_u = Fraction(sum(e_all <= t for t in tours), sum(masses_u))
        p_t = Fraction(sum(w for t, w in zip(tours, masses_t) if e_all <= t), sum(masses_t))
        assert p_t - p_u == Fraction((-1)**r, 2**(r+1))
        u = hist_and_inclusions(tours, masses_u)
        t = hist_and_inclusions(tours, masses_t)
        differences = [sum(Fraction(v, t["weight"]**2) * k**s for k, v in t["hist"].items())
                       - sum(Fraction(v, u["weight"]**2) * k**s for k, v in u["hist"].items())
                       for s in range(1, r + 1)]
        assert differences == [0]*(r-1) + [Fraction(math.factorial(r), 4)]
        out[f"r{r}"] = dict(n=n, base=base, optimum=opt, eps=r, rel_eps=str(Fraction(r, opt)),
                            band_count=len(cycles), nonzero_subsets_checked=n_subset_checks,
                            witness_joint=[str(p_u), str(p_t)], unsigned_overlap=u,
                            tilted_overlap=t, first_differing_moment=r,
                            moment_difference=str(differences[-1]))
        if r == 2:
            even = [t for t, x in zip(tours, labels) if sum(x) % 2 == 0]
            odd = [t for t, x in zip(tours, labels) if sum(x) % 2 != 0]
            assert subset_inclusions(even, [1, 1], 1) == subset_inclusions(odd, [1, 1], 1)
            assert sum(e_all <= t for t in even) == 1 and sum(e_all <= t for t in odd) == 0
            # Two tours on each support, same p_e but different p_ef and same iid O law.
            out["two_class"] = check_two_classes(*even)
            assert check_two_classes(*odd)["hist"] == out["two_class"]["hist"]
    return out


def collinear_p(n, i, j):
    if i == 0 and j == n - 1:
        return Fraction(1, 2**(n - 3))
    return Fraction(1, 2**(j - i - (i == 0 or j == n - 1)))


def line_and_archive_checks():
    line = {}
    for n in range(3, 10):
        # A non-equally-spaced family independent of the old synthetic row data.
        x = [i*i + i for i in range(n)]
        opt, tours = brute_optima([[abs(a-b) for b in x] for a in x])
        assert opt == 2*(x[-1] - x[0]) and len(tours) == 2**(n-3)
        f = subset_inclusions(tours, [1]*len(tours), 1)
        assert all(Fraction(f[((i, j),)], len(tours)) == collinear_p(n, i, j)
                   for i, j in it.combinations(range(n), 2))
        line[str(n)] = dict(optimum=opt, m=len(tours))
    old = json.loads((ARTIFACTS / "void/E3-att532.COLLINEAR-BUG.json").read_text())["rows"]
    for r in old:
        n = r["n"]
        by_band = list(r["stats"].values())
        p2 = sum(collinear_p(n, i, j)**2 for i, j in it.combinations(range(n), 2))
        assert r["opt"] == 200*(n-1) and max(r["eps_abs"]) < 200
        assert all(s["m"] == 2**(n-3) and s["n_zero"] == 0
                   and Fraction(s["sum_p2"]) == p2 for s in by_band)
    by_family = {}
    for path in sorted(ARTIFACTS.glob("E3-*.json")):
        rows = json.loads(path.read_text())["rows"]
        by_n = {}
        grows = 0
        for r in rows:
            per_eps = list(r["stats"].values())
            assert not any(s["truncated"] for s in per_eps)
            assert r["eps_abs"] == [round(f * r["opt"]) for f in (0.01, 0.02)]
            by_n.setdefault(r["n"], set()).add(r["stats"]["0"]["m"])
            grows += any(s["m"] > r["stats"]["0"]["m"] for s in per_eps)
        p0 = [[100*s["band_edge_p0_fraction"] for s in group]
              for group in zip(*(r["stats"].values() for r in rows))]
        by_family[path.stem[3:]] = dict(rows=len(rows), grows=grows,
                                       m_by_n={n: sorted(ms) for n, ms in by_n.items()},
                                       p0_pct_min_median_max=[
                                           [round(f(a), 4) for f in (min, statistics.median, max)] for a in p0])
    active = json.loads((ARTIFACTS / "E-MC-005-avsb.json").read_text())["rows"]
    void = json.loads((ARTIFACTS / "void/E-MC-005-avsb.COLLINEAR-BUG.json").read_text())["rows"]
    avsb = dict(active_family_rows=dict(sorted(Counter(r["family"] for r in active).items())),
                rows_all_hit=sum(r["optima_hit"] == r["m"] for r in active),
                actual_lkh_runs=sum(r["solver_runs"] for r in active),
                rows_all_optimal=sum(r["all_optimal"] for r in active),
                rows_m1=sum(r["m"] == 1 for r in active),
                rows_missed_edges=sum(r["n_A_edges_with_q0"] > 0 for r in active),
                max_row_mean_edge_error=max(r["mean_abs_q_minus_p"] for r in active),
                void_att532_rows=sum(r["family"] == "att532" for r in void))
    return dict(line_brute_force=line, void_line_rows_matched=len(old),
                active_e3=by_family, e5_archive_metadata=avsb)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path, help="write the compact stable summary to this path")
    args = parser.parse_args()
    result = dict(grids=grid_checks(), switches=switch_checks(), archive=line_and_archive_checks())
    text = json.dumps(result, indent=2) + "\n"
    if args.json:
        args.json.write_text(text)
        print("PASS: 3 grid/brick, 4 switch, 7 line cases; archive metadata checked")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
