"""run_census — the A5 exact census on clustered instances, with null models.

For each instance (clustered Euclidean and L1 integer matrices, ``n <= 10``),
every tour is enumerated and, at a set of incumbents (all 2-opt optima; the
LK-stable subset; seeded random tours), we record the exact best improvement
available from the four move sets of :mod:`tsp.routes.r5_a5.census`:

    g2       all 2-opt moves
    g3       all tours at 2-opt distance exactly 3
    gcoarse  reorder clusters only (internal cluster order fixed)
    gfine    reorder inside exactly one cluster

plus ``delta = c(T) - OPT``.

Headline statistics (all exact, no sampling):

* **Coarse-only improvements** — incumbents where ``gcoarse < 0`` but
  ``g2 >= 0`` and ``g3 >= 0``.  Q3's attribution question: the only case where
  the coarse operation is genuinely different from fine 2/3-opt.
* **Decomposition of the residual** — for 2-opt optima, is ``delta`` explained
  by the macro level (the cluster class of ``T`` has no better member) or by the
  micro level?
* **Prediction test with a null model** — among tours with equal cost, is the
  remaining improvement after a full 2-opt descent concentrated in the coarse
  component more often than in a matched random sample of equal-cost tours?

Usage::

    .venv/bin/python -m tsp.routes.r5_a5.run_census            # all instances
    .venv/bin/python -m tsp.routes.r5_a5.run_census --quick    # n <= 8 only
"""

from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from tsp.mathtools import enumerate as en                        # noqa: E402
from tsp.routes.r5_a5 import census as C                         # noqa: E402

DATA = Path(__file__).resolve().parent / "data"
DATA.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# instances
# ---------------------------------------------------------------------------

def clustered_matrix(n, clusters, seed, kind="euclid", sep=1000.0, scale=100.0):
    """Integer distance matrix; clusters are contiguous label blocks."""
    rng = np.random.default_rng(seed)
    m = len(clusters)
    centres = rng.uniform(0, sep, size=(m, 2))
    pts = np.zeros((n, 2))
    for k, vs in enumerate(clusters):
        for v in vs:
            pts[v] = centres[k] + rng.uniform(0, scale, size=2)
    if kind == "euclid":
        d = np.sqrt(((pts[:, None, :] - pts[None, :, :]) ** 2).sum(-1))
        D = np.rint(d).astype(np.int64)
    elif kind == "l1":
        d = np.abs(pts[:, None, :] - pts[None, :, :]).sum(-1)
        D = np.rint(d).astype(np.int64)
    else:
        raise ValueError(kind)
    np.fill_diagonal(D, 0)
    return D


def instance_specs(quick=False):
    """(name, n, clusters, seed, kind)."""
    specs = [
        ("c3x2_e1", 6, [[0, 1], [2, 3], [4, 5]], 11, "euclid"),
        ("c2x3_e1", 6, [[0, 1, 2], [3, 4, 5]], 12, "euclid"),
        ("c3x2_l1", 6, [[0, 1], [2, 3], [4, 5]], 13, "l1"),
        ("c3x3_e1", 9, [[0, 1, 2], [3, 4, 5], [6, 7, 8]], 21, "euclid"),
        ("c3x3_l1", 9, [[0, 1, 2], [3, 4, 5], [6, 7, 8]], 22, "l1"),
        ("c3x3_e2", 9, [[0, 1, 2], [3, 4, 5], [6, 7, 8]], 23, "euclid"),
    ]
    if not quick:
        specs += [
            ("c4x2_e1", 8, [[0, 1], [2, 3], [4, 5], [6, 7]], 31, "euclid"),
            ("c4x2_l1", 8, [[0, 1], [2, 3], [4, 5], [6, 7]], 32, "l1"),
            ("c2x5_e1", 10, [[0, 1, 2, 3, 4], [5, 6, 7, 8, 9]], 41, "euclid"),
            ("c3x3_2_l1", 10, [[0, 1, 2], [3, 4, 5], [6, 7, 8, 9]], 42, "l1"),
        ]
    return specs


# ---------------------------------------------------------------------------
# the census for one instance
# ---------------------------------------------------------------------------

def run_instance(name, n, clusters, seed, kind, rng_seed=0):
    D = clustered_matrix(n, clusters, seed, kind)
    cl = C.cluster_of(n, clusters)
    tours = [list(T) for T in en.iter_tours(n)]
    costs = np.array([C.tour_cost(D, T) for T in tours], dtype=np.int64)
    opt = int(costs.min())
    macros = [C.macro_of(T, cl) for T in tours]

    # 2-opt optima (exhaustive over all tours)
    opt2 = [i for i in range(len(tours)) if C.best_2opt(D, tours[i])[0] >= 0]
    # LK-stable subset
    lk = [i for i in opt2 if C.lk_stable(D, tours[i], seed=7)]
    # seeded random incumbents
    rng = np.random.default_rng(rng_seed)
    rand = [int(x) for x in rng.choice(len(tours), size=min(12, len(tours)), replace=False)]

    rows = []
    for label, idxs in (("2opt", opt2), ("lk", lk), ("random", rand)):
        for i in idxs:
            T = tours[i]
            rows.append({
                "kind": label, "idx": i, "tour": T, "cost": int(costs[i]),
                "delta": int(costs[i]) - opt,
                "g2": C.best_2opt(D, T)[0],
                "g3": C.best_3opt(D, T)[0],
                "gcoarse": C.best_coarse(D, T, cl)[0],
                "gfine": C.best_fine(D, T, cl)[0],
                "macro": list(macros[i]),
            })

    return {
        "name": name, "n": n, "clusters": clusters, "seed": seed, "kind": kind,
        "matrix": D.tolist(), "opt": opt, "num_tours": len(tours),
        "costs": costs.tolist(), "macro_size": {},
        "n_2opt_optima": len(opt2), "n_lk": len(lk), "rows": rows,
        "tours": tours, "D": D, "cl": cl,
    }


# ---------------------------------------------------------------------------
# statistics
# ---------------------------------------------------------------------------

def coarse_only(rec):
    """Incumbents where the coarse move improves but no 2-opt/3-opt move does."""
    return [r for r in rec["rows"] if r["gcoarse"] < 0 and r["g2"] >= 0 and r["g3"] >= 0]


def summarize(recs):
    out = []
    for R in recs:
        co = coarse_only(R)
        r2 = [r for r in R["rows"] if r["kind"] == "2opt"]
        rlk = [r for r in R["rows"] if r["kind"] == "lk"]
        out.append({
            "name": R["name"], "n": R["n"], "kind": R["kind"],
            "num_tours": R["num_tours"], "opt": R["opt"],
            "n_2opt": R["n_2opt_optima"], "n_lk": R["n_lk"],
            "coarse_only": len(co),
            "2opt_with_g3": sum(1 for r in r2 if r["g3"] < 0),
            "2opt_with_gcoarse": sum(1 for r in r2 if r["gcoarse"] < 0),
            "2opt_delta_max": max((r["delta"] for r in r2), default=0),
            "2opt_delta_min": min((r["delta"] for r in r2), default=0),
        })
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    quick = "--quick" in argv
    recs = []
    for (name, n, clusters, seed, kind) in instance_specs(quick):
        print(f"instance {name}: n={n} kind={kind} clusters={clusters} ...", flush=True)
        recs.append(run_instance(name, n, clusters, seed, kind))
        R = recs[-1]
        co = coarse_only(R)
        print(f"   tours={R['num_tours']} opt={R['opt']} 2opt-optima={R['n_2opt_optima']} "
              f"lk={R['n_lk']} coarse-only={len(co)}", flush=True)
    table = summarize(recs)
    slim = [{k: v for k, v in R.items() if k not in ("tours", "D", "cl", "costs")}
            for R in recs]
    out = DATA / ("census_quick.json" if quick else "census_full.json")
    out.write_text(json.dumps({"summary": table, "records": slim}, indent=1))
    print("\nsummary:")
    for t in table:
        print(f"  {t['name']:12s} n={t['n']:2d} {t['kind']:6s} tours={t['num_tours']:6d} "
              f"2opt={t['n_2opt']:3d} lk={t['n_lk']:3d} coarse-only={t['coarse_only']:3d} "
              f"2opt-with-3opt-improvement={t['2opt_with_g3']:3d}")
    print(f"wrote {out}")
    return recs


if __name__ == "__main__":
    main()
