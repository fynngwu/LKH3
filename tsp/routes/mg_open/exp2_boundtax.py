#!/usr/bin/env python3
"""M-G experiment 2 — the one-cover M0 algebra (L-MG-001) and the segment-LP
relation to OPT.

Usage
  python exp2_boundtax.py --check gauge     # L-MG-001, exhaustive over tours
  python exp2_boundtax.py --check lp        # true LP vs OPT (integer metric)

Instances: uniform random points in the unit square, integer metric
  C_ij = round(100 * |p_i - p_j|)   (a genuine integer metric),
  rng = np.random.default_rng(20261202 + n), 100 instances per n.

Outputs JSON into tsp/routes/mg_open/data/.  Pin the CPU:
  taskset -c 14 .venv/bin/python tsp/routes/mg_open/exp2_boundtax.py --check gauge
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mgm0 as G  # noqa: E402

DATA = HERE / "data"


def instance(n, k):
    rng = np.random.default_rng(20261202 + n + 1000 * k)
    P = rng.uniform(0.0, 1.0, (n, 2))
    C = np.round(100.0 * G.euclidean(P)).astype(float)
    # make the matrix strictly a metric with distinct distances is not needed;
    # integer rounding may create ties, which we report, not hide.
    return P, C


def check_gauge(nmax=8, n_inst=100):
    out = []
    for n in range(4, nmax + 1):
        eidx = G.edge_index(n)
        Ts = list(G.tours(n))
        xs = np.array([G.tour_incidence(t, eidx) for t in Ts])
        S = xs.shape[1]
        rows = []
        for k in range(n_inst):
            P, C = instance(n, k)
            costs = np.array([G.cost(t, C) for t in Ts])
            cover = Ts[0]
            h = np.full(S, -n / S)
            for e in G.tour_edges(cover):
                h[eidx[e]] = 1.0 - n / S
            tau = xs @ h
            kov = xs @ (h + n / S)          # = |T & cover|
            row = dict(inst=k, n_inst=n,
                       distinct_k=int(len(np.unique(np.round(kov, 9)))),
                       distinct_tau=int(len(np.unique(np.round(tau, 9)))),
                       n_tours=len(Ts),
                       max_abs_identity=0.0)
            for alpha, beta in ((0.0, 1.0), (0.7, 1.0), (0.0, -2.5)):
                H = alpha * np.ones(S) + beta * h
                M0 = (xs @ H) ** 2 - (xs * xs).sum(1)
                pred = (alpha * n + beta * tau) ** 2 - n
                row["max_abs_identity"] = max(row["max_abs_identity"],
                                              float(np.abs(M0 - pred).max()))
                if (alpha, beta) == (0.7, 1.0):
                    row["distinct_M0_a07"] = int(len(np.unique(np.round(M0, 9))))
                    # cost-awareness: k of optimal vs of the worst tour
                    opt = costs <= costs.min() + 1e-9
                    worst = costs >= costs.max() - 1e-9
                    row["k_opt_values"] = sorted(set(np.round(kov[opt], 9).tolist()))
                    row["k_worst_values"] = sorted(set(np.round(kov[worst], 9).tolist()))
                    row["opt_and_worst_share_k"] = bool(
                        set(np.round(kov[opt], 9)) & set(np.round(kov[worst], 9)))
                    # does M0 rank the optimal tour best?
                    row["m0_best_is_optimal"] = bool(opt[np.argmin(M0)])
            rows.append(row)
        agg = dict(
            n=n, n_inst=n_inst,
            distinct_k_mean=float(np.mean([r["distinct_k"] for r in rows])),
            distinct_tau_mean=float(np.mean([r["distinct_tau"] for r in rows])),
            distinct_M0_mean=float(np.mean([r["distinct_M0_a07"] for r in rows])),
            max_abs_identity=float(max(r["max_abs_identity"] for r in rows)),
            frac_opt_worst_share_k=float(np.mean([r["opt_and_worst_share_k"]
                                                  for r in rows])),
            frac_M0_best_is_optimal=float(np.mean([r["m0_best_is_optimal"]
                                                   for r in rows])),
            n_tours=len(Ts),
        )
        out.append(agg)
        print(json.dumps(agg))
    return out


def check_lp(nmax=12, n_inst=50):
    """Is the segment LP value ever strictly above OPT (n >= 6)?  And how often
    is it integral (i.e. equal to a 2-factor) -- the quantity that decides
    whether 'LP = OPT' can hold."""
    from scipy.optimize import linprog
    _LP_SOLS = []
    out = []
    for n in range(4, nmax + 1):
        recs = []
        for k in range(n_inst):
            P, C = instance(n, k)
            hk, nopt = G.held_karp(C)
            E = list(G.__dict__.get("_E") or [])
            from itertools import combinations
            E = list(combinations(range(n), 2))
            A = np.zeros((n, len(E)))
            for t, (i, j) in enumerate(E):
                A[i, t] = 1.0
                A[j, t] = 1.0
            c = np.array([C[i, j] for (i, j) in E])
            sols = []
            for meth in ("highs-ds", "highs-ipm", "highs"):
                res = linprog(c, A_eq=A, b_eq=np.full(n, 2.0),
                              bounds=(0, None), method=meth,
                              options={"presolve": False})
                if not res.success:
                    raise RuntimeError(res.message)
                sols.append((float(res.fun), res.x))
            lp = float(sols[0][0])
            vals = {round(v, 6) for v, _ in sols}
            if len(vals) != 1:
                raise RuntimeError("LP value depends on the method: %r" % (vals,))
            _LP_SOLS.append(sols)
            # deg-2 vertex solution at most 2n-1 edges; a *tour* has exactly n
            nz = [int(np.sum(sx > 1e-9)) for _, sx in sols]
            frac_edges = min(int(np.sum(np.abs(sx - np.round(sx)) > 1e-6))
                             for _, sx in sols)
            recs.append(dict(hk=hk, n_opt=nopt, lp=lp, nz=nz,
                             integral=frac_edges == 0,
                             strict_above=lp > hk + 1e-6))
        above = [r for r in recs if r["strict_above"]]
        agg = dict(n=n, n_inst=n_inst,
                   frac_integral=float(np.mean([r["integral"] for r in recs])),
                   nz_hist=str({z: sum(1 for r in recs if z in r["nz"])
                                for z in sorted({z for r in recs for z in r["nz"]})}),
                   frac_lp_equals_hk=float(np.mean([abs(r["lp"] - r["hk"]) < 1e-6
                                                    for r in recs])),
                   frac_strict_above=float(np.mean([r["strict_above"] for r in recs])),
                   mean_gap_rel=float(np.mean([(r["hk"] - r["lp"]) / r["hk"]
                                               for r in recs])),
                   max_gap_rel=float(np.max([(r["hk"] - r["lp"]) / r["hk"]
                                             for r in recs])))
        out.append(agg)
        print(json.dumps(agg))
    return out


def check_conj(nmax=10, n_inst=100):
    """C-MG-002: 'the LP optimum is integral i.e. a tour' iff OPT is realised by
    the LP.  Refuted: LP integral in 100% of instances while LP < OPT for n>=5."""
    from itertools import combinations
    out = []
    for n in range(4, nmax + 1):
        recs = []
        for k in range(n_inst):
            P, C = instance(n, k)
            hk, nopt = G.held_karp(C)
            L, _f, x = G.segment_lp(n, C)
            nz = int(np.sum(x > 1e-9))
            recs.append(dict(hk=hk, nopt=nopt, lp=L, nz=nz,
                             integral=abs(x - np.round(x)).max() < 1e-6,
                             lp_is_tour=(nz == n and abs(L - hk) < 1e-6)))
        agg = dict(n=n, n_inst=n_inst,
                   frac_integral=float(np.mean([r["integral"] for r in recs])),
                   frac_lp_eq_opt=float(np.mean([r["lp_is_tour"] for r in recs])),
                   max_nz=int(max(r["nz"] for r in recs)),
                   n_pos_regime=str(sorted(set(r["nz"] for r in recs))),
                   mean_gap_rel=float(np.mean([(r["hk"] - r["lp"]) / r["hk"] for r in recs])))
        out.append(agg)
        print(json.dumps(agg))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", choices=["gauge", "lp", "conj"], required=True)
    ap.add_argument("--nmax", type=int, default=None)
    ap.add_argument("--ninst", type=int, default=None)
    a = ap.parse_args()
    DATA.mkdir(parents=True, exist_ok=True)
    if a.check == "gauge":
        res = check_gauge(a.nmax or 8, a.ninst or 100)
        (DATA / "gauge.json").write_text(json.dumps(res, indent=1))
    elif a.check == "lp":
        res = check_lp(a.nmax or 12, a.ninst or 50)
        (DATA / "lp.json").write_text(json.dumps(res, indent=1))
    else:
        res = check_conj(a.nmax or 10, a.ninst or 100)
        (DATA / "conj.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
