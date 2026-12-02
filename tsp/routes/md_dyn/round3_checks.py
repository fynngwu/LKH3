#!/usr/bin/env python3
"""Read-only M-D Round 3 certificates (synthetic tours, no reference files).

`cached` re-aggregates the Round 2 CSVs; `kicks` builds reconnections instead
of scanning all tours; `witness` independently checks an integer metric.
`--compare-engine` also checks those reconnections against the NumPy engine.
"""
import argparse
import csv
import itertools as it
import json
import math
from collections import Counter, deque
from fractions import Fraction
from pathlib import Path
from statistics import mean

DATA = Path(__file__).resolve().parent / "data"


def canonical(t):
    i = t.index(0)
    r = t[i:] + t[:i]
    return min(r, r[:1] + r[:0:-1])


def tours(n):
    return [(0,) + p for p in it.permutations(range(1, n)) if p[0] < p[-1]]


def edges(t):
    return frozenset(tuple(sorted(pair)) for pair in zip(t, t[1:] + t[:1]))


def paths_after_cuts(t, cut):
    i, j, k, l = cut
    return t[i+1:j+1], t[j+1:k+1], t[k+1:l+1], t[l+1:] + t[:i+1]


def reconnect(paths):
    for perm in it.permutations(range(1, 4)):
        for orientation in it.product((1, -1), repeat=4):
            yield canonical(tuple(v for j in (0, *perm) for v in paths[j][::orientation[j]]))


def changed_support_connected(change):
    reached = set(next(iter(change)))
    for _ in range(len(change)):
        old_size = len(reached)
        for u, v in change:
            if u in reached or v in reached:
                reached.update((u, v))
        if len(reached) == old_size:
            break
    return all(u in reached and v in reached for u, v in change)


def four_edge_classes(t, cut):
    e = edges(t)
    paths = paths_after_cuts(t, cut)
    exchanges, connected, simple = set(), set(), set()
    deleted = frozenset(tuple(sorted((t[i], t[(i+1) % len(t)]))) for i in cut)
    for u in set(reconnect(paths)):
        eu = edges(u)
        if e - eu != deleted:
            continue
        exchanges.add(u)
        change = e ^ eu
        assert len(change) == 8
        if changed_support_connected(change):
            connected.add(u)
            if len({v for edge in change for v in edge}) == 8:
                simple.add(u)
    return exchanges, connected, simple


def segment_kicks(t):
    for cut in it.combinations(range(len(t)), 4):
        if any((i+1) % len(t) in cut for i in cut):
            continue
        a, b, c, d = paths_after_cuts(t, cut)
        yield cut, canonical(a + d + c + b)


def check_kicks(compare_engine=False):
    old = [15, 91, 292, 702, 1425]
    masks = {}
    for n, legacy_count in zip(range(6, 11), old):
        t = tuple(range(n))
        classes = [set(), set(), set()]
        for cut in it.combinations(range(n), 4):
            group = four_edge_classes(t, cut)
            mask = tuple(len(p) > 1 for p in paths_after_cuts(t, cut))
            sizes = tuple(map(len, group))
            r = sum(mask)
            opposite = r == 2 and mask[0] == mask[2]
            expected = {1: (0, 0, 0), 2: (3, 3, 0) if opposite else (1, 1, 0),
                        3: (8, 8, 0), 4: (25, 20, 20)}
            assert sizes == expected[r] and masks.setdefault(mask, sizes) == sizes
            for dest, new in zip(classes, group):
                assert dest.isdisjoint(new), "exact removed edges must identify a unique cut"
                dest.update(new)
        standard = {u for _, u in segment_kicks(t)}
        assert classes[2] <= classes[1] <= classes[0]
        assert standard <= classes[0] - classes[1]  # two alternating squares, not connected
        m = lambda j: math.comb(n-5, j)  # math.comb returns zero if j > n-5
        assert len(standard)*4 == n*m(3)
        assert len(classes[2]) == 20*len(standard)
        assert len(classes[1]) == legacy_count
        assert 4*len(classes[1]) == n*(10*m(1)+32*m(2)+20*m(3))
        if compare_engine:
            import descent
            assert set(descent.double_bridge_kicks(t, n)) == classes[1]
        print(f"n={n}: exact four / connected / simple / segment =",
              *map(len, classes), len(standard))
        if n in (6, 8):
            u = min(classes[1] - classes[2] if n == 6 else classes[2] - standard)
            print("  separation witness:", u, "change degrees:",
                  sorted(Counter(v for edge in edges(u) ^ edges(t) for v in edge).values()))
    for r in range(1, 5):
        groups = [sizes for mask, sizes in masks.items() if sum(mask) == r]
        assert len(groups) == math.comb(4, r)
        print(f"r={r} non-singleton paths: mask sizes {dict(Counter(groups))}")


def check_witness():
    n = 9
    weights = (31, 25, 41, 48, 26, 30, 32, 25, 26, 46, 29, 47, 36, 32, 28, 35, 39, 47,
               36, 33, 37, 33, 36, 32, 31, 36, 35, 32, 34, 48, 41, 38, 32, 43, 39, 38)
    weight = dict(zip(it.combinations(range(n), 2), weights, strict=True))
    assert 0 < min(weights) and max(weights) < 2*min(weights)  # strict metric
    a = (0, 5, 8, 1, 2, 7, 3, 4, 6)
    b = (0, 2, 7, 3, 6, 4, 1, 8, 5)
    universe = {t: edges(t) for t in tours(n)}
    assert len(universe) == 20160
    cost = {t: sum(weight[e] for e in eset) for t, eset in universe.items()}
    assert (cost[a], cost[b]) == (271, 268)

    def walk(t, verify_unique=False):
        trace = []
        while True:
            e = universe[t]
            ordered = [canonical(t[:i+1]+t[i+1:j+1][::-1]+t[j+1:])
                       for i, j in it.combinations(range(n), 2)
                       if j > i+1 and (i, j) != (0, n-1)]
            assert len(ordered) == 27 and set(ordered) == {
                u for u in universe if len(e - universe[u]) == 2
            }  # independent check of the entire move set at every visited state
            nxt, runner_up = sorted(ordered, key=cost.__getitem__)[:2]  # stable move order
            best, second = cost[nxt], cost[runner_up]
            trace.append((t, cost[t], best, second))
            if best >= cost[t]:
                if verify_unique:
                    assert best > cost[t]  # strict local minima even with ties elsewhere
                return t, trace
            if verify_unique:
                assert best < second
            t = nxt

    cut_to_kick = dict(segment_kicks(a))
    assert len(cut_to_kick) == len(set(cut_to_kick.values())) == 9
    assert all(len(universe[a] - universe[u]) == 4 for u in cut_to_kick.values())
    matched = {cut: u for cut, u in cut_to_kick.items() if cost[u] == 299}
    cu, cv = (0, 2, 4, 7), (1, 3, 5, 7)
    assert set(matched) == {cu, cv}
    for cut, u in matched.items():
        exact, connected, _ = four_edge_classes(a, cut)
        assert u in exact - connected  # these are not Round 2 kicks
    result = {cut: walk(u, verify_unique=True) for cut, u in matched.items()}
    assert result[cu][0] == a and result[cv][0] == b
    for cut, (_, trace) in result.items():
        print(f"cut {cut}: (tour, cost, best-neighbour cost, second-best cost)")
        for record in trace:
            print(*record)
    rows = Counter(walk(u)[0] for u in cut_to_kick.values())
    print("uniform segment-kick Q(a,*), out of 9:", dict(sorted(rows.items())))
    print("conditional on c(kick)=299: return=1/2, improve=1/2; delta=299-271=28")


def load_csv(name):
    with (DATA / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def check_cached():
    d = load_csv("descent_stats.csv")
    t = load_csv("transition_stats.csv")
    b = load_csv("barrier_stats.csv")
    best = [r for r in d if r["op"] == "best"]
    paired = {(r["instance"], r["op"]): r for r in d}
    assert len(paired) == len(d) == 300 and len(best) == len(t) == 150 and len(b) == 60
    assert all(r["K_attractors"] == paired[r["instance"], "first"]["K_attractors"] for r in best)
    assert all(int(r["n_multi_component_basins"]) == 0 for r in d)
    assert sum(int(r["K_attractors"]) for r in d) == 1420
    n_diff = sum(r["optimal_basin_mass"] != paired[r["instance"], "first"]["optimal_basin_mass"]
                 for r in best)
    print(f"K agrees in 150/150; 0 disconnected out of 1420 basins in 300 cells; "
          f"optimum-basin mass differs in {n_diff}/150")
    for op in ("best", "first"):
        u = [r for r in d if r["op"] == op and r["family"] == "uniform"]
        worst = min(u, key=lambda r: float(r["optimal_basin_mass"]))
        print(op, "uniform mean mass n=6..10:", *(
            f'{mean(float(r["optimal_basin_mass"]) for r in u if int(r["n"]) == n):.6f}'
            for n in range(6, 11)))
        print("  minimum cell:", worst["instance"],
              Fraction(float(worst["optimal_basin_mass"])).limit_denominator(int(worst["n_states"])))
    for n in range(6, 11):
        u = [r for r in best if r["family"] == "uniform" and int(r["n"]) == n]
        dist = Counter(int(r["K_attractors"]) for r in u)
        print(f"n={n} K histogram:", dict(sorted(dist.items())),
              "mean", Fraction(sum(k*c for k, c in dist.items()), len(u)))
        for fam in ("uniform", "clustered", "collinear"):
            p = [float(r["self_loop_frac"]) for r in t if int(r["n"]) == n and
                 r["family"] == fam and int(r["K"]) > 1]
            print(" ", fam, "conditional self-loop mean:", f"{mean(p):.6f} ({len(p)})" if p else "n/a")
    # Round 2 used the upper triangle of the *directed* BFS matrix; its row mean
    # of values in {1,2} is enough to recover its number of distance-one pairs.
    p = direct = varying_d = varying_beta = equal_phi = 0
    for r in b:
        pairs = int(r["n_pairs"])
        assert pairs == math.comb(int(r["K"]), 2)  # no omitted upper-triangle pairs
        assert float(r["kickdist_max"]) in {1, 2}
        raw_direct = pairs*(2 - float(r["kickdist_mean"]))
        nearest = round(raw_direct)
        assert abs(raw_direct - nearest) < 1e-8
        p += pairs
        direct += nearest
        varying_d += 0 < nearest < pairs
        varying_beta += not math.isclose(float(r["beta_mean"]), float(r["beta_max"]),
                                         abs_tol=1e-12, rel_tol=0)
        equal_phi += math.isclose(float(r["opt_bottleneck_out"]), float(r["beta_max"]),
                                  abs_tol=1e-12, rel_tol=0)
    assert (direct, p, varying_d) == (17004, 21688, 10)
    assert all(int(r["n_components"]) == 1 for r in t)  # weak, not strong
    print(f"upper-triangle directed d: {direct}/{p} = {direct/p:.6%} adjacent, "
          f"varies in {varying_d}/60; beta varies in {varying_beta}/60; phi_out=beta_max {equal_phi}/60")
    print("defined rho:", [(r["instance"], r["spearman_beta_vs_kickdist"]) for r in b
                           if math.isfinite(float(r["spearman_beta_vs_kickdist"]))])
    print("cached per-size mean beta_max:", *(
        f'{mean(float(r["beta_max"]) for r in b if int(r["n"]) == n):.6f}'
        for n in range(6, 11)))


def check_small_barrier():
    iid = "uniform_n7_s18"
    coords = next(r["coords"] for r in json.loads((DATA / "instances.json").read_text())
                  if r["id"] == iid)
    ts = {t: edges(t) for t in tours(len(coords))}
    dist = {e: math.dist(coords[e[0]], coords[e[1]])
            for e in it.combinations(range(len(coords)), 2)}
    costs = {t: math.fsum(dist[e] for e in es) for t, es in ts.items()}
    adj = {t: [u for u in ts if len(es - ts[u]) == 2] for t, es in ts.items()}
    eps = 1e-12
    a, b = [t for t in ts if min(costs[u] for u in adj[t]) >= costs[t] - eps]

    def connected(theta):
        seen = {a}
        queue = deque([a])
        while queue:
            u = queue.popleft()
            for v in adj[u]:
                if v not in seen and costs[v] <= theta:
                    if v == b:
                        return True
                    seen.add(v)
                    queue.append(v)
        return False

    h = next(theta for theta in sorted(set(costs.values()))
             if theta >= max(costs[a], costs[b]) and connected(theta))
    beta = h - max(costs[a], costs[b])
    width = max(costs.values()) - min(costs.values())
    old = next(r for r in load_csv("barrier_stats.csv") if r["instance"] == iid)
    assert abs(beta - float(old["beta_max"])) < 1e-12
    assert beta/width > 0.03  # refutes the old per-instance bound
    print(f"{iid}: exact threshold BFS on 360 tours (float costs): "
          f"height={h:.12f}, beta={beta:.12f}, range={width:.12f}, ratio={beta/width:.6%}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("check", choices=("cached", "barrier", "kicks", "witness", "all"))
    p.add_argument("--compare-engine", action="store_true", help="also compare kick sets with descent.py")
    args = p.parse_args()
    for name, check in (("cached", check_cached), ("barrier", check_small_barrier),
                        ("kicks", lambda: check_kicks(args.compare_engine)), ("witness", check_witness)):
        if args.check in {name, "all"}:
            check()


if __name__ == "__main__":
    main()
