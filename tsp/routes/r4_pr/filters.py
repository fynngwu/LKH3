"""R4-PR: economics of filtering by P(edge in opt).

For every instance, every non-backbone edge e (p_e = 0) with both witnesses
"degrees" still free: give the tour at cost = 'not chosen'.  The exact number of
optimal tours is m; a filter F that forbids a set S of edges keeps m_F tours and
therefore the fraction 1/m of the mass per surviving tour.  Two quantities:

  rejection   |F| / m_bad         (what the filter saves on the candidate list)
  survival    m_F / m             (what the filter loses of the optimum)

where m_bad is the number of optimal tours the filter must remove to be exact
(the practical analogue: a single reference optimum).

A filter is *free* if m_F = m.  We compare the filters
  R_k   : forbid every edge with rank > k
  PIT   : forbid every covered (non-Delaunay) edge
  BOTH  : forbid rank > k AND covered.
"""
from __future__ import annotations

import glob
import json
import os
import sys
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def load():
    rows = []
    for f in sorted(glob.glob(os.path.join(HERE, "data", "ensembles", "*.json"))):
        rows.append(json.load(open(f)))
    return rows


def main(limit_n=14):
    rows = load()
    tot = defaultdict(lambda: [0, 0, 0])   # filter -> [optimal edges forbidden, all edges, instances violating]
    per_kind = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for r in rows:
        if r["n"] > limit_n:
            continue
        k = r["kind"]
        for e in r["edges"]:
            f = e["f"] > 0
            if e["rank"] > 3:
                tot["R3"][0] += f
                tot["R3"][1] += 1
            if e["pit"]:
                tot["PIT"][0] += f
                tot["PIT"][1] += 1
            if e["rank"] > 3 and e["pit"]:
                tot["BOTH"][0] += f
                tot["BOTH"][1] += 1
            per_kind[k]["R3"][0] += f * (e["rank"] > 3)
            per_kind[k]["R3"][1] += (e["rank"] > 3)
            per_kind[k]["PIT"][0] += f * e["pit"]
            per_kind[k]["PIT"][1] += e["pit"]
    print("filter   optimal-tour edges forbidden / edges forbidden   rate")
    for f, rec in tot.items():
        h, t = rec[0], rec[1]
        print(f"{f:6s}  {h:5d} / {t:6d}   {h/t:.4f}")
    print("\nper family, R3 (rank>3) and PIT (covered):")
    for k, d in per_kind.items():
        s = []
        for f in ("R3", "PIT"):
            h, t = d[f]
            s.append(f"{f} {h}/{t}={h/max(t,1):.3f}")
        print(f"  {k:8s} " + "   ".join(s))


if __name__ == "__main__":
    main()
