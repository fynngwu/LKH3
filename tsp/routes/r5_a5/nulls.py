"""nulls — exact null models and p-values for the A5 prediction test.

Prediction test (BRIEF item 2)
------------------------------
*Claim to test*: the residual improvement still available after a full 2-opt
descent is concentrated in the *coarse* (between-cluster) component more often
than it would be in a comparable set of tours chosen without reference to
2-optimality.

*Statistic*: for a tour ``T`` with a macro sequence and an inside-edge set,
define a two-way split of ``T``'s "improvement budget at level k"::

    A_k = { maximal runs of T (as a flat tour) that coincide with runs of the
            cluster sequence of T }   -- the macro structure
    g_coarse(T) = best gain from reordering clusters only
    g_fine(T)  = best gain from reordering inside one cluster only
    g2(T)      = best gain from a 2-opt move

*Null model*: the set of **all tours with the incumbent's cost**
(``c(T') == c(T)``).  With n <= 10 this set is enumerated exactly, so the
distribution of the statistic under the null is *exact*, including ties; the
p-value is a tail count, not a Monte-Carlo estimate:

    p = P_null[ g_coarse(T') <= g_coarse(T) ]   (one-sided, "coarse is at
        least this good")

The same null is computed for ``g_fine`` and for trial ``|delta|``.  A second,
matched null controls for the macro class: tours with the same cluster-label
sequence (``macro_of``), again enumerated exactly.

Nothing is sampled; ``p`` is a rational number ``count / |null set|`` and the
exact binomial-free interpretation (a set tail probability) is reported.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from tsp.mathtools import enumerate as en                        # noqa: E402
from tsp.routes.r5_a5 import census as C                         # noqa: E402
from tsp.routes.r5_a5.run_census import (clustered_matrix,        # noqa: E402
                                         instance_specs)


def exact_pvalue(stat_incumbent, null_values, higher_is_better=True):
    """Exact one-sided tail count; returns (count, size, Fraction)."""
    vals = list(null_values)
    if higher_is_better:
        cnt = sum(1 for v in vals if v >= stat_incumbent)
    else:
        cnt = sum(1 for v in vals if v <= stat_incumbent)
    return cnt, len(vals), Fraction(cnt, len(vals))


def run_instance_test(name, n, clusters, seed, kind, max_incumbents=40):
    D = clustered_matrix(n, clusters, seed, kind)
    cl = C.cluster_of(n, clusters)
    tours = [list(T) for T in en.iter_tours(n)]
    costs = [C.tour_cost(D, T) for T in tours]
    opt = min(costs)
    by_cost = {}
    by_macro = {}
    for T, c in zip(tours, costs):
        by_cost.setdefault(c, []).append(T)
        by_macro.setdefault(C.macro_of(T, cl), []).append(T)

    # 2-opt optima as incumbents
    inc = [T for T in tours if C.best_2opt(D, T)[0] >= 0][:max_incumbents]
    rows = []
    for T in inc:
        c = C.tour_cost(D, T)
        gc = C.best_coarse(D, T, cl)[0]
        gf = C.best_fine(D, T, cl)[0]
        g2 = C.best_2opt(D, T)[0]
        # exact null: all tours with the same cost
        null_cost = by_cost[c]
        cnt, size, p = exact_pvalue(gc, (C.best_coarse(D, S, cl)[0] for S in null_cost),
                                    higher_is_better=True)
        # matched null: same cluster-label sequence
        null_macro = by_macro[C.macro_of(T, cl)]
        cnt2, size2, p2 = exact_pvalue(gc, (C.best_coarse(D, S, cl)[0] for S in null_macro),
                                       higher_is_better=True)
        rows.append({
            "tour": T, "cost": c, "delta": c - opt, "g2": g2, "gcoarse": gc,
            "gfine": gf, "null_cost_size": size, "null_cost_frac": str(p),
            "null_macro_size": size2, "null_macro_frac": str(p2),
        })
    return {"name": name, "n": n, "clusters": clusters, "seed": seed, "kind": kind,
            "opt": opt, "num_tours": len(tours), "rows": rows}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    quick = "--quick" in argv
    out = []
    for spec in instance_specs(quick):
        r = run_instance_test(*spec)
        out.append(r)
        print(f"{r['name']}: {len(r['rows'])} 2-opt optima", flush=True)
        for row in r["rows"]:
            print(f"   cost={row['cost']} delta={row['delta']} g2={row['g2']} "
                  f"gcoarse={row['gcoarse']} gfine={row['gfine']} "
                  f"| null(cost) n={row['null_cost_size']} p={row['null_cost_frac']} "
                  f"| null(macro) n={row['null_macro_size']} p={row['null_macro_frac']}",
                  flush=True)
    p = Path(__file__).resolve().parent / "data" / ("nulls_quick.json" if quick else "nulls_full.json")
    p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(out, indent=1, default=str))
    print("wrote", p)
    return out


if __name__ == "__main__":
    main()
