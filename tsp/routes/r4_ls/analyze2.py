#!/usr/bin/env python3
"""R4-LS: does any CAUSAL state descriptor beat the clock?

Design (pre-registered: research/agents/R4/ls/REPORT.md, section "E2")
  * rows: one per (run, trial t, t <= T_cap);  T_cap = the run's trial budget
    (its MAX_TRIALS value = min(time-available, n)).
  * label Y_t = 1 iff a later trial beats best_{1..t}, **computed against the
    run's own T_cap equilibrium** -- see note: because a run is cut at T_cap,
    the honest label for a state test is the M0-implied one, so we also report
    the empirical label. Both are reported.
  * control (M_TIME): logistic on [elapsed trial fraction t/T_cap].
  * state (M_STATE): the same + causal state variables  t*  (see below).
  * LOO-CV by instance; AUC + cluster bootstrap; paired bootstrap of the
    AUC difference over instances.
State variables (all computable inside the run at trial t, no reference value):
  d_best  = (cost_1 - best_t)/cost_1            relative progress achieved
  n_imp   = number of improvements so far
  since   = t - last-improvement trial
  r_dist  = 1 - (#distinct costs)/t              repeat rate (repeat detection)
  gapbar  = t / n_imp                            mean improvement interval
  eng     = engine-side BetterCost (the pre-merge running best, raw)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import auc, fit_lr, load_runs  # noqa: E402

DATA = Path(__file__).resolve().parent / "data"
STATE = ["d_best", "n_imp", "since", "r_dist", "gapbar"]
TIME = ["frac"]


def build():
    rows = []
    for r in load_runs():
        d = r["d"]
        c = d["cost"].values.astype(float)
        t = d["trial"].values.astype(float)
        tt = d["time"].values.astype(float)
        T = len(c)
        cap = r["cap"]
        best = np.minimum.accumulate(c)
        imp = np.ones(T, dtype=bool)
        imp[1:] = best[1:] < best[:-1]
        last = np.zeros(T, dtype=int)
        k = 0
        for i in range(T):
            if imp[i]:
                k = i
            last[i] = k
        dist = np.array([len(np.unique(c[:i + 1])) for i in range(T)], dtype=float)
        nimp = np.arange(T, dtype=float) * 0 + np.cumsum(imp)
        suffix = np.r_[np.minimum.accumulate(c[::-1])[::-1][1:], np.inf]
        Y = (suffix < best).astype(int)
        rows.append(pd.DataFrame({
            "inst": r["inst"], "budget": r["budget"], "seed": r["seed"],
            "run": f'{r["inst"]}|{r["budget"]}|{r["seed"]}',
            "t": t, "T": T, "cap": cap, "time": tt,
            "frac": t / cap, "frac_time": tt / max(tt[-1], 1e-9),
            "d_best": (c[0] - best) / c[0], "n_imp": nimp,
            "since": t - t[last], "r_dist": 1.0 - dist / t,
            "gapbar": t / nimp, "Y": Y,
            "best": best,
        }))
    return pd.concat(rows, ignore_index=True)


def loo(X, cols):
    pr = np.full(len(X), np.nan)
    for inst in X["inst"].unique():
        tr = (X["inst"] != inst).values
        te = ~tr
        pr[te] = fit_lr(X[tr], X.loc[tr, "Y"], X[te], cols)
    return pr


def boot_delta(X, pa, pb, reps=2000, seed=3):
    groups = X.groupby("run").indices
    keys = list(groups)
    rng = np.random.default_rng(seed)
    y = X["Y"].values
    d = []
    for _ in range(reps):
        ks = rng.choice(len(keys), len(keys), replace=True)
        idx = np.concatenate([groups[keys[k]] for k in ks])
        d.append(auc(y[idx], pb[idx]) - auc(y[idx], pa[idx]))
    d = np.array(d)
    return {"mean": float(np.nanmean(d)), "ci": [float(np.nanquantile(d, .025)),
                                                 float(np.nanquantile(d, .975))]}


def main():
    X = build()
    X.to_csv(DATA / "features_e2.csv", index=False)
    print(f"{X['run'].nunique()} runs, {len(X)} rows, base Y = {X['Y'].mean():.3f}")
    out = {}
    for nm, cols in (("TIME", TIME), ("STATE", TIME + STATE)):
        pr = loo(X, cols)
        X[nm] = pr
        out[nm] = auc(X["Y"], pr)
        print(nm, "AUC", round(out[nm], 4))
    out["delta"] = boot_delta(X, X["TIME"].values, X["STATE"].values)
    print("delta(STATE-TIME):", out["delta"])
    # per instance
    per = {}
    for inst, g in X.groupby("inst"):
        per[inst] = {"rows": len(g), "Y": float(g["Y"].mean()),
                     "AUC_TIME": auc(g["Y"], g["TIME"]),
                     "AUC_STATE": auc(g["Y"], g["STATE"])}
        print(inst, per[inst])
    out["per_instance"] = per
    # ---- the real question: which runs are in the "improvement already over"
    # tail regime, i.e. no improvement after t/T_cap > 0.1?
    tail = X.groupby("run").apply(lambda g: (g["Y"] == 0).mean(), include_groups=False)
    out["frac_rows_Y0"] = float(X["Y"].mean())
    out["runs_with_no_imp_after_10pct"] = int((tail > 0.9).sum())
    print("runs with >=90% Y=0 rows:", out["runs_with_no_imp_after_10pct"], "/", X["run"].nunique())
    (DATA / "analysis_e2.json").write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
