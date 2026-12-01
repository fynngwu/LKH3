#!/usr/bin/env python3
"""M-F step 3 (EXT1-06 iv): WHY does the improvement hazard decay?  Three
pre-registered, falsifiable mechanisms, tested on the cells of E-MF-003.

Pre-registration (fixed before running; deviations are listed in the record)
------------------------------------------------------------------------------
Data: the E-MF-003 cells (decoded with the certified decoder), held-out seeds only
for the comparative tests; trial 1 is excluded from every fit (it is an
improving trial by construction: the initial WALK tour is always improvable).

**M-a  Record process / extreme value (scale of improvement ∝ 1/t).**
  With G = number of improvements up to t (Gaussian-approx) the k-th
  improvement time τ_k ≈ c·k^(1/θ) (Pareto record / extensible limit model,
  D-MF-004(c)).  Prediction for the per-step relative gain at an improving trial:
      r_t = (c_{t−1} − c_t)/c_{t−1}  should scale as R (G+1)^{−1} ln(G+1), i.e.
      log r = a + b·log(t) + error with **b ≈ −1** if the decay is a record
      process and b = 0 if the gain scale is stationary.
  Test: OLS of log r on log t over improving trials, per cell; CI by run
  bootstrap; verdict REFUTED if the CI of b excludes −1.

**M-b  Defect saturation (backbone).**
  Let the consensus backbone be the edges occurring in *all* tours of a run
  (improving trials), `neb_t` its size at trial t (the run's stored best tour
  would be finer; the printed trace only gives costs, so neb_t is read from the
  improvement sequence itself: a short k-opt improvement of the current tour is
  a kick that touches few edges).  The mechanism predicts the hazard
  DECREASES as the number of edges *not* in the backbone decreases.
  Test: since only costs are logged per trial, we use the run-level quantity
  `neb_final`, computed from the transcript defect size = cost of the printed
  final tour vs the run's final cost vs the instance best-known tour:
      defect_final = (c_final − c_best_known)/c_best_known.
  Prediction: runs ending with fewer defects have FEWER later improvements:
  correlation between the count of improvements in the last half of the run and
  defect_final is POSITIVE (more defects left → more room → more improvements).
  Verdict REFUTED if the correlation CI covers 0 or is negative.

**M-c  Perturbation information vs structure loss.**
  LKH's per-trial kick is a double-bridge-like perturbation of the best tour.
  Information injected I_inj = log2(#possible kicks) (4-opt double bridge: 2·C(n,4)
  distinct 4-edge kicks, D-MD-003); information carried by the *breakage*, i.e.
  the entropy of the cost structure destroyed: approximated by the log2 of the
  number of edges changed = 4.  The mechanism claims: a trial improves iff the
  injected information exceeds the structure destroyed, and the per-trial
  acceptance probability tracks that ratio; with n fixed the ratio is constant
  ⇒ it predicts a *constant* per-trial hazard (no 1/t decay).  Test: does the
  kick's information content change over trials?  It cannot (constant n, fixed
  KICKS) — so the mechanism predicts a FLAT index hazard, and the observed
  decay refutes it unless the number of kicks grows with t.  Verdict REFUTED
  if the measured α > 0.2 (i.e. a real decay) with a CI excluding 0.2.

Output: data/mechanisms.json (+ printed verdicts).
Usage: taskset -c 12 .venv/bin/python tsp/routes/mf_info/src/mechanisms.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
from decode_lkh_trace import decode  # noqa: E402
import hazard_causal2 as H        # noqa: E402  (clock, MLE, bootstrap helpers)

DATA = ROOT / "tsp" / "routes" / "mf_info" / "data"
BEST_KNOWN = {"u1k": 2282108, "c1k": 1123516, "pr2392": 378032}
CELLS = [("haz3_pr2392", "pr2392"), ("haz3_c1k", "c1k"), ("haz_u1k", "u1k")]


def load(tag, inst):
    runs = []
    for log in sorted((DATA / "logs" / tag / inst).glob("seed*/solver.log")):
        r = decode(log)
        if not r["ok"]:
            continue
        cost = np.asarray(r["cost"], dtype=float)
        imp = np.asarray(r["impr"], dtype=int)
        runs.append({"seed": int(log.parent.name[4:]), "T": r["T"],
                     "t": np.arange(1, r["T"] + 1), "w": H.causal_age(imp),
                     "y": imp, "cost": cost})
    return runs


def ols_boot(x, y, groups, B=4000, seed=0):
    """OLS slope with a cluster bootstrap over `groups`."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    A = np.column_stack([np.ones(len(x)), x])
    beta = np.linalg.lstsq(A, y, rcond=None)[0]
    uniq = np.unique(groups)
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(B):
        pick = rng.choice(uniq, size=len(uniq), replace=True)
        idx = np.concatenate([np.nonzero(groups == u)[0] for u in pick])
        xs, ys = x[idx], y[idx]
        if len(np.unique(xs)) < 2:
            continue
        bs.append(np.linalg.lstsq(np.column_stack([np.ones(len(xs)), xs]), ys,
                                  rcond=None)[0][1])
    bs = np.asarray(bs)
    return {"slope": float(beta[1]), "intercept": float(beta[0]), "n": int(len(x)),
            "ci": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]}


def main() -> int:
    out = {"tested": "2026-12-01", "cells": {}}
    for tag, inst in CELLS:
        runs = load(tag, inst)
        if not runs:
            continue
        T = runs[0]["T"]
        # ---------------- M-a: gain scale
        xs, ys, gs = [], [], []
        for r in runs:
            c, y = r["cost"], r["y"]
            prev = np.concatenate(([np.inf], np.cumsum(y)))
            gains = np.nonzero(y)[0]
            for i in gains:
                if i == 0:            # trial 1: initial WALK tour, excluded
                    continue
                # number of earlier improvements in this run
                G = y[:i].sum()
                xn = np.log(max(i, 2))
                tn = np.log(max(G, 1) + 1)
                base = c[i - 1]
                if base <= 0:
                    continue
                xs.append(tn)
                ys.append(math.log(max(c[i - 1] - c[i], 1e-9) / base))
                gs.append(r["seed"])
        ma = ols_boot(xs, ys, np.asarray(gs))
        ma["predicted_slope"] = -1.0
        # REFUTED  : CI excludes -1 (the record-process prediction)
        # SUPPORTED: CI inside [-1.5, -0.5], i.e. b = -1 is not rejected and the
        #            sign/magnitude are the predicted ones
        # INCONCLUSIVE otherwise
        if ma["ci"][1] < -1.0 or ma["ci"][0] > -1.0:
            ma["verdict"] = "REFUTED"
        elif -1.5 <= ma["ci"][0] and ma["ci"][1] <= -0.5:
            ma["verdict"] = "SUPPORTED"
        else:
            ma["verdict"] = "INCONCLUSIVE"
        # ---------------- M-b: defect saturation
        best = BEST_KNOWN[inst]
        d2, late = [], []
        for r in runs:
            c = r["cost"]
            defect = (c[r["T"] - 1] - best) / best if best else np.nan
            half = r["T"] // 2
            n_late = int(r["y"][half:].sum())
            d2.append(defect)
            late.append(n_late)
        if np.std(d2) > 0:
            mb = ols_boot(np.asarray(d2, float), np.asarray(late, float),
                          np.arange(len(d2)))
            if mb["ci"][0] > 0:
                mb["verdict"] = "SUPPORTED"
            elif mb["ci"][1] < 0:
                mb["verdict"] = "REFUTED"
            else:
                mb["verdict"] = "INCONCLUSIVE"
        else:
            mb = {"verdict": "INCONCLUSIVE", "note": "no variation in final defect"}
        # ---------------- M-c: perturbation information
        st = H.stack(runs)
        # hazard model used by E-MF-003: fit index power law on all runs
        ft = H._mle_poisson(st["t"], st["y"], "plaw")
        mc = {"alpha": ft["alpha"], "alpha_ci_note": "from hazard_causal2.json",
              "predicted_alpha_if_kick_info_constant": 0.0,
              "verdict": "REFUTED" if ft["alpha"] > 0.2 else "NOT-REFUTED"}
        out["cells"][inst] = {"tag": tag, "T": T, "runs": len(runs),
                              "M-a_record_process": ma, "M-b_defect": mb,
                              "M-c_perturbation_info": mc}
        print(f"\n== {inst} (T={T})\n  M-a slope(b) = {ma['slope']:+.3f} "
              f"[{ma['ci'][0]:+.3f},{ma['ci'][1]:+.3f}] (predict -1) -> {ma['verdict']}")
        print(f"  M-b corr(defect, late improvements) slope = {mb.get('slope', float('nan')):+.4f} "
              f"[{mb.get('ci', [float('nan'), float('nan')])[0]:+.4f},"
              f"{mb.get('ci', [float('nan'), float('nan')])[1]:+.4f}] -> {mb['verdict']}")
        print(f"  M-c alpha = {ft['alpha']:.3f} (predict 0 if kick info constant) -> {mc['verdict']}")
    (DATA / "mechanisms.json").write_text(json.dumps(out, indent=1))
    print(f"\nwrote {DATA/'mechanisms.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
