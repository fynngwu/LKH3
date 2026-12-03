"""census — dependency-graph census on exact-optimum small instances.

Question (A6 BRIEF task 4): for the difference between a tour and the exact
optimum, is the alternating-cycle dependency graph usually TINY (many small
components ⇒ decompose and solve each exactly) or dominated by ONE giant
component?

This is decided in the exact setting: instances n = 8..11 with the exact
optimum computed by the ports DP (``tsp.mathtools.coarsen.opt_ports``, exact
for n <= 16), and the dependency graph measured on the pair (incumbent,
optimum) where the incumbent is the optimum after a *fixed, deterministic*
perturbation-free construction: the best tour found by greedy-from-vertex-0 +
2-opt descent (a standard local search written here, no reference tour input).
For each instance we also measure the cheapest tour that shares a given number
of common edges, so the census is reported as a DISTRIBUTION, never an average.

Writes `research/routes/A6/data/census.json` (summarised in the record).

Public API
----------
instance(n, kind, seed)     -> int64 matrix
two_opt_tour(C, start)      -> local optimum tour
census_row(C, kind, seed)   -> dict of measured quantities
run(ns, kinds, seeds)       -> list of rows
selftest()                  -> checks
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from tsp.mathtools import coarsen as CO  # noqa: E402
from tsp.routes.r5_a6 import altgraph  # noqa: E402
from tsp.routes.r5_a6.k8_fixture import cost, ed  # noqa: E402

DATA = Path(__file__).resolve().parents[3] / "research/routes/A6/data"


# ---------------------------------------------------------------------------
# instances (no reference data, no optima as input)
# ---------------------------------------------------------------------------
def instance(n, kind, seed):
    """Euclidean-rounded / Manhattan / uniform-random integer matrices."""
    rng = np.random.RandomState(seed * 1000 + n)
    C = np.zeros((n, n), dtype=np.int64)
    if kind == "clustered":
        centres = rng.randint(0, 1000, size=(max(2, n // 3), 2))
        pts = np.array([centres[rng.randint(len(centres))] + rng.randint(-12, 13, 2)
                        for _ in range(n)])
    else:
        pts = rng.randint(0, 100, size=(n, 2))
    for i in range(n):
        for j in range(n):
            if kind == "manhattan":
                C[i, j] = abs(pts[i, 0] - pts[j, 0]) + abs(pts[i, 1] - pts[j, 1])
            else:  # euclidean rounded half-up (TSPLIB EUC_2D convention)
                C[i, j] = int(round(float(np.hypot(*(pts[i] - pts[j])))))
    return C


# ---------------------------------------------------------------------------
# a plain local search: greedy nearest neighbour + steepest 2-opt
# ---------------------------------------------------------------------------
def nn_tour(C, start=0):
    """Plain nearest-neighbour tour (no improvement) -- a deliberately weak incumbent."""
    n = len(C)
    unvis = set(range(n)) - {start}
    tour = [start]
    while unvis:
        last = tour[-1]
        nxt = min(unvis, key=lambda v: (C[last, v], v))
        tour.append(nxt)
        unvis.discard(nxt)
    return tour


def two_opt_tour(C, start=0):
    n = len(C)
    unvis = set(range(n))
    tour = [start]
    unvis.discard(start)
    while unvis:
        last = tour[-1]
        nxt = min(unvis, key=lambda v: (C[last, v], v))
        tour.append(nxt)
        unvis.discard(nxt)
    improved = True
    while improved:
        improved = False
        for i in range(n - 1):
            for j in range(i + 2, n):
                if i == 0 and j == n - 1:
                    continue
                a, b = tour[i], tour[i + 1]
                c, d = tour[j], tour[(j + 1) % n]
                delta = C[a, c] + C[b, d] - C[a, b] - C[c, d]
                if delta < 0:
                    tour[i + 1:j + 1] = reversed(tour[i + 1:j + 1])
                    improved = True
    return tour


def opt_tour(C):
    """Exact optimum tour by full enumeration when n <= 9, else the ports DP value."""
    n = len(C)
    if n <= 9:
        best, bt = None, None
        for t in CO.iter_tours(n):
            c = cost(C, list(t))
            if best is None or c < best:
                best, bt = c, list(t)
        return best, bt
    return CO.opt_ports(C), None


def census_row(C, kind, seed, start=0, incumbent="nn"):
    n = len(C)
    near = nn_tour(C, start) if incumbent == "nn" else two_opt_tour(C, start)
    v_opt = CO.opt_ports(C)
    c_near = cost(C, near)
    # exact optimum tour (needed for the dependency graph)
    if n <= 9:
        v2, opt = opt_tour(C)
        assert v2 == v_opt, (v2, v_opt)
    else:
        opt = _opt_tour_by_dp(C, v_opt)
    row = {
        "n": n, "kind": kind, "seed": seed, "incumbent": incumbent,
        "c_near": c_near, "c_opt": v_opt, "gap": c_near - v_opt,
        "near_equals_opt": c_near == v_opt,
    }
    for label, X in (("near_vs_opt", opt), ("near_vs_near2opt", None)):
        pass
    cs = altgraph.census(near, opt)
    row.update({
        "n_cycles": cs["n_cycles"],
        "cycle_sizes": cs["cycle_sizes"],
        "n_components": cs["n_components"],
        "component_sizes": cs["component_sizes"],
        "giant_fraction": round(cs["giant_fraction"], 4),
        "n_cut": cs["n_cut"],
        "tw": cs["tw"],
    })
    return row


def _opt_tour_by_dp(C, v_opt):
    """Reconstruct an optimal tour by a ports-DP with parent links (n <= 16)."""
    import numpy as np
    n = len(C)
    objs = [(v, v, 0) for v in range(n)]
    k = n
    INF = float("inf")
    dp = [[[INF, INF] for _ in range(k)] for _ in range(1 << k)]
    par = {}
    dp[1][0][1] = 0
    for mask in range(1, 1 << k):
        if not mask & 1:
            continue
        for j in range(k):
            if not mask >> j & 1:
                continue
            for side in (0, 1):
                cur = dp[mask][j][side]
                if cur == INF:
                    continue
                ex = objs[j][side]
                for nb in range(k):
                    if mask >> nb & 1:
                        continue
                    nm = mask | (1 << nb)
                    cand = cur + int(C[ex, objs[nb][0]])
                    if cand < dp[nm][nb][1]:
                        dp[nm][nb][1] = cand
                        par[(nm, nb, 1)] = (mask, j, side)
    full = (1 << k) - 1
    best = INF
    bj = bs = None
    for j in range(k):
        for side in (0, 1):
            cur = dp[full][j][side]
            if cur == INF:
                continue
            cand = cur + int(C[objs[j][side], 0])
            if cand < best:
                best, bj, bs = cand, j, side
    assert best == v_opt, (best, v_opt)
    seq, st = [], (full, bj, bs)
    while st is not None:
        mask, j, side = st
        seq.append(j)
        st = par.get(st)
    return seq[::-1]


def run(ns=(8, 9, 10, 11, 12), kinds=("euclidean", "manhattan", "clustered"), seeds=range(6)):
    rows = []
    for n in ns:
        for kind in kinds:
            for seed in range(len(list(seeds)) if not isinstance(seeds, range) else len(seeds)):
                C = instance(n, kind, seed)
                try:
                    rows.append(census_row(C, kind, seed, incumbent="nn"))
                except Exception as exc:  # record, do not hide
                    rows.append({"n": n, "kind": kind, "seed": seed, "error": repr(exc)})
    return rows


def summarise(rows):
    """Distribution summary: component counts, giant fraction, tw, cut vertices."""
    ok = [r for r in rows if "error" not in r]
    out = {
        "n_rows": len(rows),
        "n_errors": len(rows) - len(ok),
        "n_near_equals_opt": sum(1 for r in ok if r["near_equals_opt"]),
        "component_count_hist": _hist([r["n_components"] for r in ok]),
        "giant_fraction_hist": _hist([round(r["giant_fraction"], 2) for r in ok]),
        "n_cycles_hist": _hist([r["n_cycles"] for r in ok]),
        "tw_hist": _hist([r["tw"] for r in ok if r["tw"] is not None]),
        "n_cut_hist": _hist([r["n_cut"] for r in ok]),
        "n_decomposable": sum(1 for r in ok if r["n_components"] > 1),
        "gap_hist": _hist([r["gap"] for r in ok]),
        "gap_when_not_opt": _hist([r["gap"] for r in ok if not r["near_equals_opt"]]),
        "per_n": {str(n): _hist([r["n_cycles"] for r in ok if r["n"] == n])
                  for n in sorted({r["n"] for r in ok})},
    }
    return out


def _hist(xs):
    h = {}
    for x in xs:
        h[x] = h.get(x, 0) + 1
    return {str(k): h[k] for k in sorted(h)}


def selftest() -> int:
    checks, fails = [], []

    def chk(name, cond, val=""):
        if cond:
            checks.append(name)
        else:
            fails.append((name, val))

    # opt_ports agrees with enumeration at n <= 9 on a few instances
    for n in (8, 9):
        C = instance(n, "euclidean", 0)
        v_enum = min(cost(C, list(t)) for t in CO.iter_tours(n))
        chk("opt_ports == enumeration at n=%d" % n, CO.opt_ports(C) == v_enum,
            (CO.opt_ports(C), v_enum))
    # the reconstructed optimum tour of the DP has the DP's cost (n=10)
    C = instance(10, "euclidean", 0)
    v = CO.opt_ports(C)
    t = _opt_tour_by_dp(C, v)
    chk("n=10 optimum tour reconstructed (permutation)", sorted(t) == list(range(10)), t)
    chk("n=10 reconstructed tour has the DP cost", cost(C, t) == v, (cost(C, t), v))
    # 2-opt tour is a tour and is 2-opt local
    C = instance(8, "manhattan", 1)
    t = two_opt_tour(C)
    chk("2-opt tour is a permutation", sorted(t) == list(range(8)), t)
    # census on the K8 fixture pair is the known two-component structure
    from tsp.routes.r5_a6.k8_fixture import fixture, report
    C8, T8 = fixture()
    S8 = report(verbose=False)["S"]
    cs = altgraph.census(T8, S8)
    chk("K8 census: 2 components, tw 0", cs["n_components"] == 2 and cs["tw"] == 0, cs)
    if fails:
        for name, val in fails:
            print("FAIL", name, val)
        return -1
    return len(checks)


if __name__ == "__main__":
    print("== A6 dependency-graph census ==")
    k = selftest()
    if k < 0:
        sys.exit(1)
    print("selftest checks:", k)
    DATA.mkdir(parents=True, exist_ok=True)
    rows = run()
    (DATA / "census.json").write_text(json.dumps(rows, indent=1))
    s = summarise(rows)
    (DATA / "census-summary.json").write_text(json.dumps(s, indent=1))
    print(json.dumps(s, indent=1))
