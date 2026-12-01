#!/usr/bin/env python3
"""M-F step 4 (EXT1-06 iv): is the elite set an *information* cluster?
Information distance (edge-symmetric-difference) between tours vs their cost
distance, on exhaustive small-n landscapes and on the LKH cells.

PART A — exhausted small-n landscapes (n <= 9, exact): for the tied optima of
the tie-rich / grid / clustered families we have every optimal tour, so we can
ask the question the LKH elites cannot answer: *within* the optimal set (cost
distance 0) how far apart are the tours information-theoretically, and how does
that compare with the typical distance between a random pair of tours that
differ in *cost*?

PART B — LKH cells: the delivered final tours are, in every cell, the same tour
(the runs converge to one output), so the elite set is information-singular
(N_eff = 1) — reported with the measured numbers, not assumed.

Numbers reported (per ensemble):
  d_inf(a,b) = |a Δ b| / 2 = n − |a ∩ b|          (edge defect, D-MF-004(d))
  d_cost(a,b) = |c_a − c_b| / c_min
  * within-optimal  <d_inf> (cost distance is 0 by definition)
  * random-tour null: n − 2(n−1)/n (expected defect of two random tours)
  * rank correlation (Spearman) between d_inf and d_cost over all pairs of a
    solution set that contains several local optima (n <= 9 exhaustive).

Usage: taskset -c 12 .venv/bin/python tsp/routes/mf_info/src/info_distance.py
"""
from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
DATA = ROOT / "tsp" / "routes" / "mf_info" / "data"
sys.path.insert(0, str(ROOT / "tsp" / "mathtools"))
sys.path.insert(0, str(ROOT / "tsp" / "routes" / "md_dyn"))
sys.path.insert(0, str(ROOT / "tsp" / "analysis" / "struct"))
import exact          # noqa: E402
import descent        # noqa: E402
import mc_ensemble    # noqa: E402  (M-C family generators)


def edges(tour):
    t = list(tour)
    return {frozenset((a, b)) for a, b in zip(t, t[1:] + t[:1])}


def d_inf(a, b) -> int:
    return len(a) - len(a & b)


def spearman(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    rx = np.argsort(np.argsort(x)).astype(float)
    ry = np.argsort(np.argsort(y)).astype(float)
    rx -= rx.mean(); ry -= ry.mean()
    den = math.sqrt((rx ** 2).sum() * (ry ** 2).sum())
    return float((rx * ry).sum() / den) if den > 0 else float("nan")


def part_a() -> dict:
    out = {}
    for family, n, seed in [("tie_rich", 9, 1), ("grid", 9, 1), ("tie_rich", 11, 1),
                            ("clustered", 9, 2), ("clustered", 10, 1)]:
        P = mc_ensemble.family_coords(family, n, seed)
        D = np.rint(np.sqrt(((P[:, None, :] - P[None, :, :]) ** 2).sum(-1))).astype(np.int64)
        try:
            tours = exact.enumerate_optimal_tours(D, cap=5000)
        except Exception as exc:            # pragma: no cover
            out[f"{family}_n{n}_s{seed}"] = {"error": str(exc)}
            continue
        E = [edges(t) for t in tours]
        m = len(E)
        ds = [d_inf(E[i], E[j]) for i, j in itertools.combinations(range(m), 2)]
        rec = {"family": family, "n": n, "seed": seed, "m": m,
               "mean_d_inf_within_opt": float(np.mean(ds)) if ds else 0.0,
               "max_d_inf_within_opt": int(np.max(ds)) if ds else 0,
               "random_tour_null": n - 2 * (n - 1) / n,
               "frac_of_null": float(np.mean(ds) / (n - 2 * (n - 1) / n)) if ds else 0.0}
        # multi-optimum landscape: all 2-opt local optima -> distance vs cost rank
        if n <= 9:
            Df = descent.dist_matrix(np.asarray(P, float))
            states, codes = descent.enumerate_states(n)
            moves = descent.build_moves(n)
            Nidx = descent.neighbour_arrays(states, codes, n, moves)
            cost = descent.tour_costs(states, Df)
            flat = states.reshape(-1, n)[Nidx.reshape(-1)].reshape(len(states), len(moves), n)
            Ncost = descent.edge_costs(flat.reshape(-1, n), Df).reshape(len(states), len(moves))
            target = descent.descent_map(cost, Ncost, Nidx, "best")
            atts = np.nonzero(target == np.arange(len(states)))[0]
            if len(atts) >= 3:
                head = np.argsort(cost[atts])[:10]
                sub = [atts[i] for i in head]
                Est = [edges(states[i]) for i in sub]
                cst = [float(cost[i]) for i in sub]
                cmin = min(cst)
                xi, yi = [], []
                for i, j in itertools.combinations(range(len(sub)), 2):
                    xi.append(d_inf(Est[i], Est[j]))
                    dy = abs(cst[i] - cst[j]) / cmin if cmin > 0 else 0.0
                    yi.append(dy)
                if np.std(xi) > 0 and np.std(yi) > 0:
                    rec["landscape"] = {"n_attractors": int(len(atts)),
                                        "top_k": len(sub),
                                        "spearman_dinf_dcost": spearman(xi, yi)}
        out[f"{family}_n{n}_s{seed}"] = rec
        print(f"A {family} n={n} s={seed}: m={m} <d_inf> within OPT = "
              f"{rec['mean_d_inf_within_opt']:.2f} (null {rec['random_tour_null']:.2f}, "
              f"{100*rec['frac_of_null']:.1f}% of null)"
              + (f"  spearman(d_inf,d_cost) = {rec['landscape']['spearman_dinf_dcost']:+.2f}"
                 if "landscape" in rec and
                 not math.isnan(rec['landscape']['spearman_dinf_dcost']) else ""))
    return out


INF_SPEC = [(f, 9, s) for f in ("uniform", "clustered", "convex", "circle", "grid", "tie_rich")
            for s in (1, 2, 3)] + [(f, 8, s) for f in ("uniform", "clustered") for s in (1, 2, 3)]
# scan seeds 1..12 for the two generic families: the 2-opt landscape has >= 3
# attractors only on a minority of instances, so 3 seeds leave too few rows.
INF_SPEC += [(f, n, s) for f in ("uniform", "clustered") for n in (8, 9) for s in range(4, 13)]
INF_SPEC = [(f, n, s) for (f, n, s) in INF_SPEC]


def landscape_table() -> list[dict]:
    """For each small instance: all 2-opt local optima (exhaustive, n <= 9);
    Spearman correlation between information distance d_inf and relative cost
    distance over all pairs of its best local optima."""
    rows = []
    for family, n, seed in INF_SPEC:
        P = mc_ensemble.family_coords(family, n, seed)
        Df = descent.dist_matrix(np.asarray(P, float))
        states, codes = descent.enumerate_states(n)
        moves = descent.build_moves(n)
        Nidx = descent.neighbour_arrays(states, codes, n, moves)
        cost = descent.tour_costs(states, Df)
        flat = states.reshape(-1, n)[Nidx.reshape(-1)].reshape(len(states), len(moves), n)
        Ncost = descent.edge_costs(flat.reshape(-1, n), Df).reshape(len(states), len(moves))
        tgt = descent.descent_map(cost, Ncost, Nidx, "best")
        atts = np.nonzero(tgt == np.arange(len(states)))[0]
        if len(atts) < 3:
            continue
        sub = atts[np.argsort(cost[atts])[:12]]
        E = [edges(states[i]) for i in sub]
        cst = [float(cost[i]) for i in sub]
        cmin = min(cst)
        xi = [d_inf(E[i], E[j]) for i, j in itertools.combinations(range(len(sub)), 2)]
        yi = [abs(cst[i] - cst[j]) / cmin if cmin > 0 else 0.0
              for i, j in itertools.combinations(range(len(sub)), 2)]
        ux = np.unique(xi)
        rows.append({"family": family, "n": n, "seed": seed, "attractors": int(len(atts)),
                     "top_k": len(sub), "distinct_d_inf": int(len(ux)),
                     "spearman": spearman(xi, yi) if (np.std(xi) > 0 and np.std(yi) > 0)
                     else float("nan"),
                     "mean_d_inf": float(np.mean(xi)), "mean_dcost": float(np.mean(yi))})
    return rows


def part_b() -> dict:
    """LKH elites: pairwise defect among the delivered tours of each cell."""
    out = {}
    for inst in ("u1k", "c1k", "pr2392"):
        files = sorted((DATA / "tours" / inst).glob("*.tsp"))
        E = []
        for f in files:
            txt = f.read_text().splitlines()
            k = next(i for i, l in enumerate(txt) if l.strip() == "TOUR_SECTION")
            seq = []
            for l in txt[k + 1:]:
                v = int(l)
                if v == -1:
                    break
                seq.append(v)
            E.append(edges(seq))
        if len(E) < 2:
            continue
        n = len(next(iter(E)))
        ds = [d_inf(E[i], E[j]) for i, j in itertools.combinations(range(len(E)), 2)]
        out[inst] = {"k": len(E), "n": n, "mean_d_inf": float(np.mean(ds)),
                     "max_d_inf": int(np.max(ds)),
                     "random_tour_null": n - 2 * (n - 1) / n,
                     "frac_of_null": float(np.mean(ds) / (n - 2 * (n - 1) / n))}
        print(f"B {inst}: k={len(E)} tours, mean d_inf = {np.mean(ds):.2f} "
              f"(null {n - 2*(n-1)/n:.1f}, {100*out[inst]['frac_of_null']:.1f}% of null)")
    return out


def main() -> int:
    rows = landscape_table()
    res = {"part_a_exact": part_a(), "landscape": rows, "part_b_lkh_elites": part_b()}
    print("\n  landscape: family n seed  attractors  distinct d_inf  spearman(d_inf, d_cost)")
    for r in rows:
        print(f"  {r['family']:10s} {r['n']} {r['seed']}  {r['attractors']:3d}  "
              f"{r['distinct_d_inf']:3d}  {r['spearman']:+.3f}")
    (DATA / "info_distance.json").write_text(json.dumps(res, indent=1))
    print(f"wrote {DATA/'info_distance.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
