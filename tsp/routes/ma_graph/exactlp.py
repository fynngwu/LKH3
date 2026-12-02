#!/usr/bin/env python3
"""MA Round 3: bounded all-target certificates and exact tour/overlay checks.

HiGHS only proposes LP solutions. Every reported optimum has a Fraction primal
and dual check for EACH far target. No denominator repair that changes the
objective, no sample of targets, no classification from an LP failure. This
is a mathematical instrument, not an evaluated TSP solver.

  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 8 \
    .venv/bin/python tsp/routes/ma_graph/exactlp.py --all

Add --write to refresh exactlp.json, or --certificates for sparse full LP
certificates on stdout (without changing the tracked summary).
"""
from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
import json
from math import factorial, lcm
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

from altcycle import all_tours, edge_list, is_simple_cycle, n_components
from repro_ext1 import C5, TS5

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tsp.mathtools.lpmatrix import verify_witness


def label(t):
    return "".join(map(str, t))


def tour(s):
    return tuple(map(int, s))


def histogram(values):
    return dict(sorted(Counter(values).items()))


class Tours:
    def __init__(self, n):
        self.n = n
        self.t = tuple(range(n))
        self.all = all_tours(n)
        self.edges = {u: frozenset(edge_list(u)) for u in self.all}
        self.base = self.edges[self.t]
        self.other = self.all[1:]
        self.diff = {u: self.base ^ self.edges[u] for u in self.other}
        self.k = {u: len(self.diff[u]) // 2 for u in self.other}
        self.e = tuple(combinations(range(n), 2))
        assert self.all[0] == self.t and len(self.all) == factorial(n - 1) // 2
        assert len(set(self.edges.values())) == len(self.all)

    def split(self, k):
        return ([u for u in self.other if self.k[u] <= k],
                [u for u in self.other if self.k[u] > k])

    def supported(self, s, close):
        return [u for u in close if self.diff[u] <= self.diff[s]]

    def partition(self, s, close):
        """Integral cover only; None is *not* a proof of no fractional cover."""
        allowed = self.supported(s, close)

        def cover(left):
            if not left:
                return ()
            e = min(left)
            for u in allowed:
                part = self.diff[u]
                if e in part and part <= left:
                    rest = cover(left - part)
                    if rest is not None:
                        return (u, *rest)
            return None

        return cover(self.diff[s])

    def matrix(self, values):
        mat = [[0] * self.n for _ in range(self.n)]
        for (a, b), w in zip(self.e, values, strict=True):
            mat[a][b] = mat[b][a] = int(w)
        return mat

    def incidence(self, u):
        return tuple(int(e in self.base) - int(e in self.edges[u]) for e in self.e)

    def cost(self, c, u):
        return sum(c[a][b] for a, b in edge_list(u))

    def triangles(self):
        return [(f"{a}{b}<={a}{x}+{b}{x}",
                 tuple(int(e == (a, b)) - int(x in e and e != (a, b)
                       and (a in e or b in e)) for e in self.e))
                for a, b in self.e for x in range(self.n) if x not in (a, b)]

    def verify(self, c, close, s, positive=True):
        ts = self.cost(c, self.t)
        vals = {u: self.cost(c, u) for u in self.all}
        b = min(vals.values())
        minimum = min((vals[u] - ts for u in close), default=None)
        metric_ok = all(c[a][b] <= c[a][x] + c[x][b]
                        for a, b in self.e for x in range(self.n) if x not in (a, b))
        if positive:
            assert min(c[a][b] for a, b in self.e) > 0
            assert metric_ok
        assert (minimum is None or minimum >= 0) and vals[s] < ts
        return {"T_cost": ts, "target_cost": vals[s], "min_neighbour_gain": minimum,
                "optima": [label(u) for u in self.all if vals[u] == b],
                "triangle_ok": metric_ok}


def rational(values):
    return tuple(F(float(x)).limit_denominator(10000) for x in values)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def residual(d, cols, y, beta):
    # maximize d.c, G c <= 0.  Exact bound: d - G^T y <= beta * 1.
    return tuple(beta - x + dot(col, y) for x, col in zip(d, cols, strict=True))


def optimum(d, rows, cols, g):
    m = len(d)
    sol = linprog(-np.array(d), A_ub=g if rows else None,
                  b_ub=np.zeros(len(rows)) if rows else None,
                  A_eq=np.ones((1, m)), b_eq=[1.], bounds=(0, None), method="highs")
    if not sol.success:
        raise RuntimeError(sol.message)
    p = rational(sol.x)
    y = rational(-sol.ineqlin.marginals)
    beta, = rational(-sol.eqlin.marginals)
    slack = residual(d, cols, y, beta)
    if not (min(p) >= 0 and sum(p) == 1 and all(dot(row, p) <= 0 for row in rows)
            and all(x >= 0 for x in y) and min(slack) >= 0 and dot(d, p) == beta):
        raise ArithmeticError("HiGHS proposal did not certify in exact arithmetic")
    return beta, p, y, slack


def zero_on_optimal_face(d, rows, cols, g, beta, p, y, slack):
    """Return one edge index forced to 0 by an exact optimal dual, or fail closed."""
    for i, v in enumerate(slack):
        if v > 0:
            return i, y
    # Degenerate dual returned without strict slack: seek a different dual on
    # the same bound face. The cap is only a discovery budget, not a proof.
    for i, v in enumerate(p):
        if v:
            continue
        sol = linprog(-g[:, i], A_ub=np.vstack((-g.T, np.ones((1, len(rows))))),
                      b_ub=[*(float(beta) - np.array(d)), 100.],
                      bounds=(0, None), method="highs")
        if sol.success:
            alternative = rational(sol.x)
            checks = residual(d, cols, alternative, beta)
            if min(alternative) >= 0 and min(checks) >= 0 and checks[i] > 0:
                return i, alternative
    raise ArithmeticError("no exact zero-edge certificate reconstructed on optimal face")


def sparse_dual(names, y):
    return {s: str(w) for s, w in zip(names, y, strict=True) if w}


def row_results(space, k, triangle, verbose_certificates):
    close, far = space.split(k)
    out = {"n": space.n, "k_at_most": k, "triangle_cone": triangle,
           "close": len(close), "far": len(far)}
    if not far:
        return out | {"delta_star": None}
    constraints = [(label(u), space.incidence(u)) for u in close]
    if triangle:
        constraints += space.triangles()
    names, rows = zip(*constraints, strict=True)
    cols = tuple(zip(*rows, strict=True))
    g = np.array(rows, dtype=int)
    outputs = {s: optimum(space.incidence(s), rows, cols, g) for s in far}
    s = max(far, key=lambda u: (outputs[u][0], min(outputs[u][1])))
    bound, p, _, _ = outputs[s]
    out["delta_star"] = str(bound)
    out["by_distance_and_bound"] = histogram(f"{space.k[u]}:{cert[0]}" for u, cert in outputs.items())
    if space.n <= 6:
        out["all_far_bounds"] = {label(u): str(cert[0]) for u, cert in outputs.items()}
    if bound > 0:
        weights = [int(x * lcm(*(v.denominator for v in p))) for x in p]
        c = space.matrix(weights)
        out["maximizer"] = {"target": label(s), "upper_triangle": weights} | space.verify(c, close, s, positive=False)
        assert bound == F(space.cost(c, space.t) - space.cost(c, s), sum(weights))
        if triangle:
            result = verify_witness(c, k, metric=True)
            expected = {"local": True, "optimal": False, "metric_ok": True}
            assert all(result[f] == v for f, v in expected.items())
            out["maximizer"]["lpmatrix.verify_witness"] = expected
            out["positive_metric_attainment"] = min(weights) > 0
            if min(weights) == 0:
                zero_edges = {}
                for u, (beta, cu, y, slack) in outputs.items():
                    if beta == bound:
                        i, alternative = zero_on_optimal_face(space.incidence(u), rows, cols, g,
                                                               beta, cu, y, slack)
                        zero_edges[label(u)] = label(space.e[i])
                        if verbose_certificates:
                            print(json.dumps({"n": space.n, "k": k, "far": label(u),
                                              "triangle": True, "beta": str(beta),
                                              "zero_edge": label(space.e[i]),
                                              "dual": sparse_dual(names, alternative)}))
                out["forced_zero_edge_by_maximizing_target"] = zero_edges
    if verbose_certificates:
        for u, (b, c, y, _) in outputs.items():
            print(json.dumps({"n": space.n, "k": k, "far": label(u), "triangle": triangle,
                              "beta": str(b), "p": list(map(str, c)), "dual": sparse_dual(names, y)}))
    return out


def structure_tables(spaces):
    data = {}
    for n, sp in spaces.items():
        data[n] = {"tours": len(sp.all), "distance": histogram(sp.k.values()),
                   "simple": histogram(sp.k[u] for u in sp.other if is_simple_cycle(sp.diff[u])),
                   "trail": histogram(sp.k[u] for u in sp.other if n_components(sp.diff[u]) == 1)}
        assert data[n]["trail"] == data[n]["distance"]  # independent graph walk; n<=7
    s6 = spaces[6]
    close, far = s6.split(3)
    cases = {}
    for s in far:
        supported = s6.supported(s, close)
        p = s6.partition(s, close)
        if p:
            assert all(u in close for u in p)
            assert Counter(e for u in p for e in s6.diff[u]) == Counter(s6.diff[s])
            cases[label(s)] = [label(u) for u in p]
        else:
            miss = s6.diff[s] - set().union(*(s6.diff[u] for u in supported))
            assert len(supported) == 1 and s6.k[supported[0]] == 2 and s6.k[s] == 4
            e = min(miss - s6.base)
            c = hinge_metric(s6, s, {e})
            cases[label(s)] = {"only_supported": label(supported[0]), "uncovered_added": label(e)}
            s6.verify(c, close, s)  # all 60 tour costs on each missing-direction witness
    assert Counter((s6.k[tour(s)], isinstance(cert, list)) for s, cert in cases.items()) == {
        (4, True): 3, (4, False): 12, (5, True): 12, (6, True): 3}
    s7 = spaces[7]
    close, far = s7.split(5)
    for s in far:
        p = s7.partition(s, close)
        assert p is not None and Counter(e for u in p for e in s7.diff[u]) == Counter(s7.diff[s])
    return {"families": data, "K6_all_far_k_at_most_3": cases,
            "K7_k_at_most_5_partition_count": histogram(s7.k[u] for u in far)}


def hinge_metric(sp, s, discounted):
    """Strict metric: reward agreement, penalize extras, discount selected blue edges."""
    assert discounted <= sp.edges[s] - sp.base
    p = len(discounted) + 1
    f = sp.base & sp.edges[s]
    union = sp.base | sp.edges[s]
    return sp.matrix([3*p + 1 - p*(e in f) + p*(e not in union) - (e in discounted) for e in sp.e])


def exact_examples(spaces):
    s5, s6 = spaces[5], spaces[6]
    z = tour("02413")
    close, _ = s5.split(2)
    assert Counter(e for u in close for e in s5.diff[u]) == Counter({e: 2 for e in s5.diff[z]})
    assert len(close) == 5 and s5.partition(z, close) is None and s5.k[z] == 5
    exact_three = [u for u in s5.other if s5.k[u] == 3]
    C = s5.matrix([1, 2, 1, 2, 1, 2, 2, 2, 1, 1])
    five = s5.verify(C, exact_three, tour("01243"))
    S = tour("013542")
    C = hinge_metric(s6, S, {(0, 2)})
    six = s6.verify(C, s6.split(3)[0], S)
    assert six["optima"] == [label(S)] and s6.k[S] == 4
    assert not is_simple_cycle(s6.diff[S]) and n_components(s6.diff[S]) == 1
    # Independently check the double-subtour exchange and the list of supported tours.
    s8 = Tours(8)
    z8 = tour("05634127")
    P = frozenset(((0, 1), (4, 5), (0, 5), (1, 4)))
    Q = frozenset(((2, 3), (6, 7), (2, 7), (3, 6)))
    assert P.isdisjoint(Q) and s8.diff[z8] == P | Q
    for part in (P, Q):
        flipped = s8.base ^ part
        assert Counter(v for e in flipped for v in e) == Counter({v: 2 for v in range(8)})
        assert n_components(flipped) == 2
    close8 = [u for u in s8.other if n_components(s8.diff[u]) == 1]
    assert s8.supported(z8, s8.other) == [z8] and z8 not in close8
    c8 = hinge_metric(s8, z8, s8.edges[z8] - s8.base)
    eight = s8.verify(c8, close8, z8)
    return {"K5_fractional_only": {"target": label(z), "twice_cover": [label(u) for u in close]},
            "K5_exactly_three": five, "K6_supported_but_no_cover": six,
            "K8_two_subtours": eight | {"tours": len(s8.all), "trail_neighbours": len(close8)}}


def splice(t, a, b, x):
    p = next(i for i in range(len(t)) if set((t[i], t[(i + 1) % len(t)])) == {a, b})
    return t[:p + 1] + (x,) + t[p + 1:]


def padding_examples(spaces):
    # Failed all-spokes-big construction, even when the chosen base edge is shared.
    s5, s6, s7 = (spaces[i] for i in (5, 6, 7))
    tplus = splice(s5.t, 0, 1, 5)
    all_big = [row + [100] for row in C5] + [[100]*5 + [0]]
    assert len(set(edge_list(tplus)) - s6.base) == 2 and s6.t[:-1] == s5.t
    assert s6.cost(all_big, tplus) == 250 and s6.cost(all_big, s6.t) == 240
    # Forced shared 01 subdivision, then renumber only conceptually (verify at actual base).
    c = [row + [1000] for row in C5] + [[1000]*5+[0]]
    for a in (0, 1):
        c[a][5] = c[5][a] = 0
    target = splice(TS5, 0, 1, 5)
    tp = set(edge_list(tplus))
    forced_close = [u for u in s6.all if is_simple_cycle(tp ^ s6.edges[u])]
    assert min(s6.cost(c, u) for u in forced_close) >= s6.cost(c, tplus)
    assert s6.cost(c, tplus) - s6.cost(c, target) == 10
    # Metric leaf clone on 01 of a K6 N<=3 witness whose target DOES contain 01;
    # clone gains and k contraction checked for every 7-city tour.
    s = tour("013542")
    c = hinge_metric(s6, s, {(0, 2)})
    tplus = splice(s6.t, 1, 2, 6)
    target = splice(s, 1, 3, 6)  # not a shared edge: clone is at vertex 1
    cp = [r + [c[i][1] + 1] for i, r in enumerate(c)]
    cp.append([v + 1 for v in c[1]] + [0])
    tp = set(edge_list(tplus))
    assert all(cp[a][b] <= cp[a][x] + cp[x][b] for a, b in s7.e
               for x in range(7) if x not in (a, b))
    for u in s7.all:
        u0 = tuple(v for v in u if v != 6)
        dplus = len(tp - s7.edges[u])
        assert len(s6.base - set(edge_list(u0))) <= dplus
        assert s7.cost(cp, u) >= s6.cost(c, u0) + 2
        if 0 < dplus <= 3:
            assert s7.cost(cp, tplus) <= s7.cost(cp, u)
    assert s7.cost(cp, tplus) == s6.cost(c, s6.t) + 2
    assert s7.cost(cp, tplus) - s7.cost(cp, target) == 1
    return {"all_spokes_100_fails": [250, 240], "forced_shared_01_gap": 10,
            "n7_metric_clone_gap": 1, "n7_collapses_checked": len(s7.all)}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    modes = ap.add_mutually_exclusive_group()
    modes.add_argument("--all", action="store_true", help="include the n=7 N<=4 LP row (default)")
    modes.add_argument("--grid4to6", "--quick", action="store_true", help="omit the n=7 LP row")
    modes.add_argument("--selftest", action="store_true", help="same checks as --grid4to6")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--certificates", action="store_true")
    args = ap.parse_args()
    spaces = {n: Tours(n) for n in range(4, 8)}
    summary = structure_tables(spaces)
    summary["distinguishers"] = exact_examples(spaces)
    summary["padding"] = padding_examples(spaces)
    grid = [(4, 2), (5, 2), (5, 3), (6, 2), (6, 3), (6, 4)]
    if not (args.grid4to6 or args.selftest):
        grid += [(7, 4), (7, 5)]
    summary["unit_sum_bounds"] = [row_results(spaces[n], k, triangle, args.certificates)
                                  for n, k in grid for triangle in (False, True)]
    print("structure: K6 N<=3 far 30 (18 forced, 12 missed); K7 N<=5 far 93 (93 integral covers)")
    for r in summary["unit_sum_bounds"]:
        print(f"n={r['n']} k<={r['k_at_most']} triangle={r['triangle_cone']} "
              f"far={r['far']} delta*={r['delta_star']}")
    if args.write:
        Path(__file__).with_suffix(".json").write_text(json.dumps(summary, indent=1) + "\n")
    print("all exact checks passed")


if __name__ == "__main__":
    main()
