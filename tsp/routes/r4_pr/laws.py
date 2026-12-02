"""R4-PR: laws of the exact optimal-tour ensemble.

E1  P(e in opt | rank) across point processes; log-log slope of the
    decay; the rank-0 fraction; controls (Delaunay, d/nn1).
E2  overlap law of near-optimal tours at eps>0:
    Sigma p_e^2 vs n  (L-MC-002 says E|T∩U| = Sigma p_e^2 always);
    is the near-optimal edge set closer to a "recombination" model
    E O = n - (n - Sigma p^2) * rho  with rho an effective mixing ratio < 1
    (the (A) prediction is rho = 1)?
E3  Does pair co-occurrence p_ef factor as p_e p_f?  (T-MC-001 says singles
    do not determine pairs, but this measures the *sign and size* of the
    departure on our instances.)
"""
from __future__ import annotations

import glob
import json
import math
import os
import sys
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen  # noqa: E402
import inst  # noqa: E402

DATA = os.path.join(HERE, "data", "ensembles")


def load():
    out = []
    for f in sorted(glob.glob(os.path.join(DATA, "*.json"))):
        out.append(json.load(open(f)))
    return out


def e1(rows, sizes=(8, 10, 12)):
    tab = defaultdict(lambda: defaultdict(lambda: [0, 0]))  # kind -> rank -> [hits, n]
    delau = defaultdict(lambda: [0, 0])
    for r in rows:
        if r["n"] not in sizes:
            continue
        k = r["kind"]
        for e in r["edges"]:
            rk = min(e["rank"], 30)
            tab[k][rk][0] += 1 if e["f"] > 0 else 0
            tab[k][rk][1] += 1
            delau[k][0] += 1 if (e["delaunay"] and e["f"] > 0) else 0
            delau[k][1] += 1 if e["delaunay"] else 0
    print("E1  P(edge in opt | rank)   [n in", sizes, "]")
    print("kind      " + "".join(f" r={i:<5d}" for i in range(8)))
    for k in ["uniform", "cluster", "grid", "gmm", "circle"]:
        row = []
        for rk in range(8):
            h, t = tab[k][rk]
            row.append(f"{h/t:.3f} " if t else "  --  ")
        print(f"{k:10s}" + "".join(f"{x:>8s}" for x in row))
    for k, (h, t) in delau.items():
        print(f"  {k:9s} Delaunay edges carrying an optimal tour edge: {h}/{t}"
              f" = {h/t:.3f}")


def e2(rows):
    print("\nE2  near-optimal ensembles: overlap law")
    print("kind     n  eps  m        sum p^2   n      sigma   rho = (n-sum p^2)/(n-sigma)/...")
    for r in rows:
        if r["m"] != 1:
            continue
        n = r["n"]
        P = np.array(r["coords"], float)
        D = inst.int_matrix(P.astype(np.int64))
        opt = r["opt"]
        # eps such that the band has ~ 32/128/512 tours: use multiples of the
        # smallest edge gap via a doubling search
        for eps in [0]:
            b = inst.enumerate_band(D, eps)
            print(f"{r['kind']:9s} {n:3d} {eps:3d} {b.m:5d}")
            break
        # larger bands
        eps = 1
        while True:
            b = inst.enumerate_band(D, eps)
            if b.m >= 256 or eps > 400:
                break
            eps += 1
        m = b.m
        sp2 = sum((f / m) ** 2 for f in b.emul.values())
        print(f"{r['kind']:9s} {n:3d} eps<={eps:4d} m={m:6d}  sum p^2 = {sp2:.3f}  "
              f"(n - sum p^2) = {n - sp2:.3f}   mean NON-shared edges per pair "
              f"= {2*(n - sp2):.3f}")
        break


def main():
    rows = load()
    print(f"{len(rows)} instances, m distribution:",
          {m: sum(1 for r in rows if r["m"] == m) for m in {r["m"] for r in rows}})
    e1(rows)
    e2(rows)


if __name__ == "__main__":
    main()
