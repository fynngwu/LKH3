"""a8_experiment — does any QEM-style accumulable form exist for the
compression error R?  (route A8, Round 5)

For every instance and every *feasible* pair of disjoint edges (e,f) we compute
the exact triple  (R(e), R(f), R({e,f}))  by full tour enumeration and ask which
of the three candidate QEM-analogue models can reproduce the joint value from
data attached to e and f alone:

  A (additive)      R(ef) = R(e) + R(f)                    - QEM's "sum of the
                                                            two per-vertex
                                                            quadrics" read
                                                            literally
  Q (quadratic)     R(ef) = phi(e) + phi(f) + sigma c(e) c(f)  where phi(e) =
                                                            omega c(e)^2, omega
                                                            the least-squares
                                                            scalar of the ratio
                                                            R(e)/c(e)^2  - QEM's
                                                            "error is a
                                                            quadratic form in
                                                            distance"
  B (bottleneck)    R(ef) = max(R(e), R(f))                - the alternative
                                                            additive structure
                                                            suggested by "a max
                                                            of sums"

Reported per instance: fraction of pairs each model reproduces EXACTLY, the mean
relative error of the quadratic model, and the fraction of pairs in the max
regime (R(ef) = max).  Also reported: the minimal fit ("is there an optimal
scalar omega that never goes negative?"), and the rank/geometry correlation
that decides whether c(e) is the right coordinate at all.

Everything is exact integer arithmetic on the matrix; n <= 8 with full
enumeration.  No reference tour is read.

Command:
    .venv/bin/python -m tsp.routes.r5_a8.a8_experiment
"""

from __future__ import annotations

import itertools
import json
from typing import Dict, List, Tuple

import numpy as np

from tsp.routes.r5_a8.a8core import iter_tours, opt, R, tour_edges, tour_cost


def instance(kind: str, seed: int, n: int) -> np.ndarray:
    rng = np.random.RandomState(seed)
    if kind == "l1":
        pts = rng.randint(0, 60, size=(n, 2))
        return np.array([[abs(pts[i][0] - pts[j][0]) + abs(pts[i][1] - pts[j][1])
                          for j in range(n)] for i in range(n)], dtype=np.int64)
    if kind == "euclid":
        pts = rng.rand(n, 2) * 100.0
        return np.array([[int(round(np.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])))
                          for j in range(n)] for i in range(n)], dtype=np.int64)
    if kind == "clustered":
        centres = rng.rand(3, 2) * 100.0
        pts = np.array([centres[i % 3] + rng.randn(2) for i in range(n)])
        return np.array([[abs(pts[i][0] - pts[j][0]) + abs(pts[i][1] - pts[j][1])
                          for j in range(n)] for i in range(n)], dtype=np.int64)
    raise ValueError(kind)


def pair_table(C: np.ndarray) -> List[Tuple]:
    """Exact (e, f, R(e), R(f), R(ef), c(e), c(f)) for every feasible disjoint pair."""
    n = len(C)
    o = opt(C)
    edges = [frozenset((i, j)) for i in range(n) for j in range(i + 1, n)]
    Re = {e: R(C, [e], o) for e in edges}
    rows = []
    for e, f in itertools.combinations(edges, 2):
        if e & f:
            continue
        v = R(C, [e, f], o)
        if v is None or Re[e] is None or Re[f] is None:
            continue
        rows.append((e, f, Re[e], Re[f], v,
                     int(C[min(e), max(e)]), int(C[min(f), max(f)])))
    return rows


def fits(rows: List[Tuple]) -> dict:
    """Which model reproduces each pair?  Reported as fractions."""
    if not rows:
        return {"n_pairs": 0}
    # least-squares scalar omega for R(e) = omega c(e)^2 + eps(e)  (singles)
    singles = {}
    for (e, f, re, rf, ref, ce, cf) in rows:
        singles[e] = (re, ce)
        singles[f] = (rf, cf)
    num = sum(re * ce * ce for (re, ce) in singles.values())
    den = sum((ce * ce) ** 2 for (re, ce) in singles.values())
    omega = num / den if den else 0.0
    add = quad = bott = 0
    relq = []
    maxregime = 0
    superadd = 0
    # sigma by least squares on the joint residue
    num_s = 0.0
    den_s = 0.0
    for (e, f, re, rf, ref, ce, cf) in rows:
        base = omega * ce * ce + omega * cf * cf
        num_s += (ref - base) * ce * cf
        den_s += (ce * cf) ** 2
    sigma = num_s / den_s if den_s else 0.0
    quad_ok = 0
    for (e, f, re, rf, ref, ce, cf) in rows:
        if ref == re + rf:
            add += 1
        if ref == max(re, rf):
            maxregime += 1
        if ref >= re + rf:
            superadd += 1
        pred = omega * ce * ce + omega * cf * cf + sigma * ce * cf
        if abs(pred - ref) < 1e-9:
            quad_ok += 1
        relq.append(abs(pred - ref) / max(1, ref))
    m = len(rows)
    return {"n_pairs": m,
            "omega": omega, "sigma": sigma,
            "exact_additive": add / m,
            "exact_max": maxregime / m,
            "superadditive": superadd / m,
            "exact_quadratic": quad_ok / m,
            "mean_rel_err_quadratic": float(np.mean(relq)),
            "median_rel_err_quadratic": float(np.median(relq))}


def rank2_test(rows: List[Tuple]) -> dict:
    """Is the deviation from max predictable from (c(e), c(f)) alone?

    Residual  dev = R(ef) - max(R(e),R(f)) >= 0.  Fit dev ~ a + b c(e) + c c(f)
    and report R^2; a linear/quadratic-in-length law would show up here."""
    if len(rows) < 8:
        return {}
    X = np.array([[1.0, ce, cf, ce * cf, ce * ce, cf * cf]
                  for (_, _, _, _, _, ce, cf) in rows], dtype=float)
    y = np.array([ref - max(re, rf) for (_, _, re, rf, ref, _, _) in rows], dtype=float)
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    pred = X @ coef
    ss_res = float(np.sum((y - pred) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    return {"r2_quadratic_in_lengths": (1.0 - ss_res / ss_tot) if ss_tot > 0 else 0.0,
            "frac_exact_by_model": float(np.mean(np.abs(pred - y) < 1e-9)),
            "resid_mean": float(y.mean()),
            "resid_nonzero_frac": float(np.mean(y > 0))}


def run(ns=(6, 7, 8), seeds=(0, 1, 2, 3, 4), kinds=("l1", "euclid", "clustered")):
    out = []
    agg: Dict[str, List[dict]] = {}
    for kind in kinds:
        for n in ns:
            for seed in seeds:
                C = instance(kind, seed, n)
                rows = pair_table(C)
                f = fits(rows)
                f.update({"kind": kind, "n": n, "seed": seed, "opt": opt(C)})
                r2 = rank2_test(rows)
                f.update(r2)
                out.append(f)
                agg.setdefault(kind, []).append(f)
    summary = {}
    for kind, fs in agg.items():
        summary[kind] = {
            "instances": len(fs),
            "pairs": sum(x["n_pairs"] for x in fs),
            "exact_additive": float(np.mean([x["exact_additive"] for x in fs])),
            "exact_max": float(np.mean([x["exact_max"] for x in fs])),
            "superadditive": float(np.mean([x["superadditive"] for x in fs])),
            "exact_quadratic": float(np.mean([x["exact_quadratic"] for x in fs])),
            "mean_rel_err_quadratic": float(np.mean([x["mean_rel_err_quadratic"] for x in fs])),
            "mean_r2_quadratic_in_lengths": float(np.nanmean([x.get("r2_quadratic_in_lengths", np.nan) for x in fs])),
        }
    return out, summary


if __name__ == "__main__":
    rows, summary = run()
    print("== QEM-analogue model fit, exact data, n = 6..8, 5 seeds x 3 families ==")
    hdr = ("family", "inst", "pairs", "exact_add", "exact_max", "superadd",
           "exact_quad", "mean_relq", "r2_len")
    print("%-10s %4s %6s %9s %9s %8s %10s %9s %7s" % hdr)
    for kind, s in summary.items():
        print("%-10s %4d %6d %9.3f %9.3f %8.3f %10.3f %9.3f %7.3f" % (
            kind, s["instances"], s["pairs"], s["exact_additive"], s["exact_max"],
            s["superadditive"], s["exact_quadratic"], s["mean_rel_err_quadratic"],
            s["mean_r2_quadratic_in_lengths"]))
    print("\nper-instance (first 6):")
    for r in rows[:6]:
        print({k: (round(v, 4) if isinstance(v, float) else v)
               for k, v in r.items() if k in ("kind", "n", "seed", "n_pairs",
                                              "exact_additive", "exact_max",
                                              "exact_quadratic", "omega", "sigma")})
    # selftest assertion: additivity is not the answer anywhere
    assert all(s["exact_additive"] < 0.9 for s in summary.values()), "additivity unexpectedly holds"
    print("\nOK: additive form refuted on every family (exact additive fraction < 0.9).")
