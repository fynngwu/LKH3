#!/usr/bin/env python3
"""R4-LS: predictive evaluation of causal state descriptors vs the clock.

Labels (per run, per trial index t, using only trials <= t as *features*):
  Y_t  = 1 iff some trial t' > t has cost strictly below best_{1..t}
         ("will any future trial beat the current best?")

Models (all causal: a feature at row t uses trials 1..t only):
  M_TIME  : logistic on [t/T]                (control)
  M_STATE : logistic on [t/T] + state features
LOO-CV by INSTANCE; AUC + DeLong CI + paired bootstrap of the AUC difference.

Also: the exact "remaining improvement" in trial space is reported as a
regression check (R_t = number of future improving trials).
"""
from __future__ import annotations

import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent / "data"


def load_runs(tag="main"):
    runs = []
    for f in sorted(glob.glob(str(DATA / "raw" / tag / "*" / "*" / "*" / "trace.tsv"))):
        p = Path(f)
        d = pd.read_csv(f, sep="\t")
        d = d[d["run"].astype(str) != "run"]
        if len(d) < 3:
            continue
        d["trial"] = d["trial"].astype(int)
        d["cost"] = d["trial_cost"].astype(np.int64)
        d["time"] = d["time"].astype(float)
        cap = int(d["trial"].max())
        for line in (p.parent / "run.par").read_text().splitlines():
            if line.startswith("MAX_TRIALS"):
                cap = max(cap, int(line.split("=")[1].strip()))
        runs.append({"inst": p.parent.parent.parent.name,
                     "budget": p.parent.parent.name, "seed": p.parent.name,
                     "d": d.sort_values("trial").reset_index(drop=True),
                     "cap": cap})
    return runs


def features(r):
    d = r["d"]
    c = d["cost"].values.astype(float)
    t = d["trial"].values.astype(float)
    tt = d["time"].values.astype(float)
    T = len(c)
    cap = r["cap"]
    best = np.minimum.accumulate(c)
    suffix = np.r_[np.minimum.accumulate(c[::-1])[::-1][1:], np.inf]
    Y = (suffix < best).astype(int)
    imp = np.ones(T, dtype=bool)
    imp[1:] = best[1:] < best[:-1]
    X = pd.DataFrame({"inst": r["inst"], "budget": r["budget"], "seed": r["seed"],
                      "T": T, "cap": cap, "t": t, "Y": Y})
    # --- clock (control)
    X["frac_trial"] = t / cap
    X["frac_time"] = tt / max(tt[-1], 1e-9)
    # --- state, causal
    last_imp_idx = np.zeros(T, dtype=int)
    k = 0
    for i in range(T):
        if imp[i]:
            k = i
        last_imp_idx[i] = k
    X["since_imp"] = t - t[last_imp_idx]                 # 0 at improving trial
    X["n_imp"] = np.array([imp[:i + 1].sum() for i in range(T)])
    X["best_gap_so_far"] = (c[0] - best) / max(c[0], 1.0)  # relative improvement achieved
    dist = np.array([len(np.unique(c[:i + 1])) for i in range(T)])
    X["n_distinct"] = dist
    X["repeat_rate"] = 1.0 - dist / t
    # improvement interval statistics (censored current interval)
    gaps = []
    prev = 0
    for i in range(T):
        if imp[i] and i > 0:
            gaps.append(i - prev)
            prev = i
    X["mean_gap"] = np.where(X["n_imp"] > 1,
                             (t[last_imp_idx]) / np.maximum(X["n_imp"], 1), 0.0)
    X["engine_prev_better"] = d["prev_better"].values.astype(float)
    X["ins_best"] = (d["prev_better"].values.astype(float) - best)  # always 0 pre-merge
    X["n_left"] = cap - t
    # --- regression target
    future_imps = np.array([imp[i + 1:].sum() for i in range(T)])
    X["R"] = future_imps
    return X


def auc(y, s):
    y = np.asarray(y); s = np.asarray(s, dtype=float)
    pos = s[y == 1]; neg = s[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return np.nan
    r = pd.Series(np.r_[pos, neg]).rank().values
    return (r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def fit_lr(Xtr, ytr, Xte, cols, l2=1.0):
    mu = Xtr[cols].mean()
    sd = Xtr[cols].std().replace(0, 1.0)
    A = np.c_[np.ones(len(Xtr)), ((Xtr[cols] - mu) / sd).values]
    b = np.c_[np.ones(len(Xte)), ((Xte[cols] - mu) / sd).values]
    w = np.zeros(A.shape[1])
    ytr = np.asarray(ytr, dtype=float)
    for _ in range(60):                       # Newton / IRLS
        z = A @ w
        p = 1 / (1 + np.exp(-z))
        g = A.T @ (p - ytr) + l2 * np.r_[0, w[1:]]
        H = (A * (p * (1 - p))[:, None]).T @ A + l2 * np.eye(A.shape[1])
        step = np.linalg.solve(H + 1e-9 * np.eye(A.shape[1]), g)
        w -= step
        if np.abs(step).max() < 1e-8:
            break
    return b @ w


STATE = ["since_imp", "n_imp", "best_gap_so_far", "repeat_rate", "mean_gap", "n_left"]
TIME = ["frac_trial"]


def loo_eval(X, cols, seed=0, reps=2000):
    preds = np.full(len(X), np.nan)
    for inst in X["inst"].unique():
        tr = X["inst"] != inst
        te = ~tr
        preds[te.values] = fit_lr(X[tr], X.loc[tr, "Y"], X[te], cols)
    return preds


def main():
    runs = load_runs()
    X = pd.concat([features(r) for r in runs], ignore_index=True)
    X.to_csv(DATA / "features_main.csv", index=False)
    print(f"{len(runs)} runs, {len(X)} rows, base rate Y={X['Y'].mean():.4f}")
    res = {}
    reps = 2000
    for name, cols in (("TIME", TIME), ("STATE+TIME", TIME + STATE), ("STATE_ONLY", STATE)):
        preds = loo_eval(X, cols)
        a = auc(X["Y"], preds)
        # cluster bootstrap over runs
        groups = X.groupby(["inst", "budget", "seed"]).indices
        keys = list(groups)
        rng = np.random.default_rng(1)
        bs = []
        for _ in range(reps):
            ks = rng.choice(len(keys), len(keys), replace=True)
            idx = np.concatenate([groups[keys[k]] for k in ks])
            bs.append(auc(X["Y"].values[idx], preds[idx]))
        bs = np.array(bs)
        res[name] = {"auc": float(a), "ci": [float(np.nanquantile(bs, .025)),
                                             float(np.nanquantile(bs, .975))]}
        X[name + "_pred"] = preds
        print(name, res[name])
    # paired difference
    d = []
    pa, pb = X["TIME_pred"].values, X["STATE+TIME_pred"].values
    groups = X.groupby(["inst", "budget", "seed"]).indices
    keys = list(groups)
    rng = np.random.default_rng(2)
    for _ in range(2000):
        ks = rng.choice(len(keys), len(keys), replace=True)
        idx = np.concatenate([groups[keys[k]] for k in ks])
        d.append(auc(X["Y"].values[idx], pb[idx]) - auc(X["Y"].values[idx], pa[idx]))
    d = np.array(d)
    res["delta_state_minus_time"] = {"mean": float(np.nanmean(d)),
                                     "ci": [float(np.nanquantile(d, .025)),
                                            float(np.nanquantile(d, .975))],
                                     "P(d<=0)": float(np.nanmean(d <= 0))}
    print("delta:", res["delta_state_minus_time"])
    (DATA / "analysis_main.json").write_text(json.dumps(res, indent=1, default=float))
    # per instance AUC of the time model
    for inst, g in X.groupby("inst"):
        print(inst, "rows", len(g), "Y", round(g["Y"].mean(), 3),
              "AUC_TIME", round(auc(g["Y"], g["TIME_pred"]), 3),
              "AUC_ST", round(auc(g["Y"], g["STATE+TIME_pred"]), 3))


if __name__ == "__main__":
    main()
