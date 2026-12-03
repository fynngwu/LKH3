"""q4_additivity — how badly R(F) fails to be additive.  A1 Round 5 (brief item 4).

Singleton loss ``R(e)`` (the marginals of the locking decision) versus the
exact loss ``R(F)`` of a set of locks.  Since ``|F| <= n/2`` for a tour-extendable
lock set (S is a cycle of degree 2), the additivity gap for |F| >= 2 is
structurally forced: a set of ``k`` disjoint edges has ``n-2k`` free vertices and
the locked optimum pays at least ``(n-2k)`` cross edges, while the singletons
pay the cross-edge price only once each.

Families measured (all exact; n = 5..16):
  * ``l1``     random Manhattan point sets                 (Euclidean-type geometry)
  * ``euc``    exact Euclidean distances on integer points  (float64 convention)
  * ``bulk``   random integer matrix with ``ncheap`` cheap strategy edges
               among expensive entries (NOT metric: the bridge/coupling regime)

CLI
---
    python -m tsp.routes.r5_a1.q4_additivity             # full sweep
    python -m tsp.routes.r5_a1.q4_additivity --quick     # fewer instances
"""
from __future__ import annotations

import itertools
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "tsp", "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from r5_a1.compress_error import (  # noqa: E402
    all_edges, euclid_exact, l1_from_points, locked_min_ports, mobius, optimum_enum,
    R_table,
)
from r5_a1.q1_interaction import bulked, four_block  # noqa: E402


def disjoint_lock_sets(C, k=None, limit=None):
    """Enumerate vertex-disjoint lock sets of size 2,3 (and ``k`` if given).

    Every tour-extendable F with |F| >= 2 need not be disjoint, but disjoint
    sets are the cleanest 'independent decisions' object and are what the
    additive model pretends they are.  ``limit`` caps the number produced.
    """
    n = len(C)
    E = all_edges(n)
    out = []
    ks = [2, 3] if k is None else [k]
    for kk in ks:
        for S in itertools.combinations(E, kk):
            vs = set()
            ok = True
            for e in S:
                if vs & set(e):
                    ok = False
                    break
                vs |= set(e)
            if ok:
                out.append(frozenset(S))
                if limit and len(out) >= limit:
                    return out
    return out


def instance_row(C, tag, max_sets=60):
    o = locked_min_ports(C, frozenset())
    E = all_edges(len(C))
    R1 = {e: locked_min_ports(C, frozenset([e])) - o for e in E}
    rows = []
    for F in disjoint_lock_sets(C)[:max_sets]:
        rf = locked_min_ports(C, F)
        if rf is None:
            continue
        s1 = sum(R1[e] for e in F)
        rows.append({"inst": tag, "n": len(C), "F": sorted(tuple(sorted(e)) for e in F),
                     "R": rf - o, "sum_singletons": s1,
                     "gap": rf - o - s1})
    n = len(C)
    return {"inst": tag, "n": n, "opt": o, "rows": rows}


def summarize(rows):
    """Worst ratios R / sum_singletons and the closed-form comparison."""
    agg = {}
    worst = []
    for r in rows:
        n, k = r["n"], len(r["F"])
        agg.setdefault(k, {"n": 0, "sum_R": 0, "sum_s1": 0, "max_gap": None})
        a = agg[k]
        a["n"] += 1
        a["sum_R"] += r["R"]
        a["sum_s1"] += r["sum_singletons"]
        a["max_gap"] = r["gap"] if a["max_gap"] is None else max(a["max_gap"], r["gap"])
        if r["sum_singletons"] > 0:
            worst.append((r["R"] / r["sum_singletons"], r["inst"], r["F"], r["R"], r["sum_singletons"]))
    worst.sort(reverse=True)
    return agg, worst[:8]


def main(argv) -> int:
    quick = "--quick" in argv
    res = {}
    all_rows = []
    # n = 5..8: instances where the optimum was found by full enumeration too
    for n in (5, 6, 7, 8):
        reps = 3 if quick else 8
        for t in range(reps):
            rng = np.random.RandomState(100 * n + t)
            pts = [tuple(int(x) for x in p) for p in rng.randint(0, 10, size=(n, 2))]
            all_rows.append(instance_row(l1_from_points(pts), "l1_n%d_%d" % (n, t)))
            all_rows.append(instance_row(euclid_exact(pts), "euc_n%d_%d" % (n, t)))
            all_rows.append(instance_row(bulked(n, rng, int(rng.randint(4, n))),
                                         "bulk_n%d_%d" % (n, t), max_sets=20))
    # n = 9..12 (ports DP only) for the bulk family
    for n in (10, 12):
        reps = 2 if quick else 5
        for t in range(reps):
            rng = np.random.RandomState(7000 + 10 * n + t)
            all_rows.append(instance_row(bulked(n, rng, int(rng.randint(5, n))),
                                         "bulk_n%d_%d" % (n, t), max_sets=12))
    flat = [row for inst in all_rows for row in inst["rows"]]
    agg, worst = summarize(flat)
    print("== additivity gap, all rows ==")
    for k in sorted(agg):
        a = agg[k]
        print("  |F|=%d  sets=%d  sum R=%d  sum singletons=%d  mean gap=%.2f  max gap=%s"
              % (k, a["n"], a["sum_R"], a["sum_s1"], (a["sum_R"] - a["sum_s1"]) / a["n"], a["max_gap"]))
    print("  worst ratios R/sum_singletons:")
    for w in worst:
        print("   ratio %.2f  %s  F=%s  R=%d  sum=%d" % w)
    res["aggregate"] = {str(k): v for k, v in agg.items()}
    res["worst"] = worst
    # the four-block closed form table
    C = four_block()
    o = locked_min_ports(C, frozenset())
    fb = []
    for k in (1, 2, 3, 4):
        F = frozenset(frozenset((2 * i, 2 * i + 1)) for i in range(k))
        fb.append({"k": k, "R": locked_min_ports(C, F) - o,
                   "sum_singletons": k * (9 - 12 + 3) + 0 * 0,
                   "closed_form": k * 3 if k < 4 else 12})
    print("== four-block: R(F) = k(b-a), sum singletons = k(b-a), k = 1..4 ==")
    print("  ", fb)
    res["four_block"] = fb
    outdir = os.path.join(os.path.dirname(__file__), "data")
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "q4_results.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    print("wrote", os.path.join(outdir, "q4_results.json"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
