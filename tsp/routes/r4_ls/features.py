#!/usr/bin/env python3
"""R4-LS: turn per-trial traces into a labelled feature table.

Row = (run, trial index t) with t <= T (T = trials executed by the run).
  label Y_t = 1 if any trial t' > t has cost < best_{1..t}   (t == T -> 0)

Feature groups (see research/features/F4-LS-*):
  TIME  elapsed fraction t/T, and (for the time model) nothing else
  HIST  causal statistics of costs 1..t
  TXT   engine-side state at trial start: prev_better (BetterCost), the
        "restart counter" = number of trials a new trial would redo
        (n - t), and the number of improving trials seen

No reference optimum is read here; "plateau" is the run's own final minimum
(offline label construction only, never a solver input).
"""
from __future__ import annotations

import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
DATA = Path(__file__).resolve().parent / "data"


def load_trace(path) -> pd.DataFrame:
    df = pd.read_csv(path, sep="\t")
    df = df[df.astype(str)["run"] != "run"]
    for c in ("run", "trial", "trial_cost", "prev_better", "imp"):
        df[c] = df[c].astype(np.int64)
    df["time"] = df["time"].astype(float)
    return df.reset_index(drop=True)


def run_features(tc: np.ndarray, tt: np.ndarray, imp: np.ndarray,
                 prev_better: np.ndarray, name: str, T_max: int) -> pd.DataFrame:
    T = len(tc)
    t = np.arange(1, T + 1)
    best = np.minimum.accumulate(tc)
    # ---- outcome ids from the generator position: new draw <=> rand != rand_prev
    # rand state changes every trial (two Random() calls per trial), so the
    # "repeat" detector uses the cost value instead.
    rows = {"name": name, "trial": t, "T": T, "T_max": T_max,
            "time": tt, "trial_cost": tc, "best": best,
            "frac_trial": t / T_max, "frac_time": tt / max(tt[-1], 1e-9)}
    imp_idx = np.flatnonzero(imp)
    imp_idx = np.unique(np.r_[0, imp_idx])  # trial 1 always "sets" the best
    # causal (use only trials <= t): last improvement index <= t
    last_imp = np.searchsorted(imp_idx, t, side="right") - 1
    last_imp_trial = imp_idx[last_imp]
    rows["since_imp_trial"] = t - last_imp_trial          # 0 at an improving trial
    rows["n_imp"] = last_imp + 1
    rows["since_imp_time"] = tt - tt[last_imp_trial - 1]
    # gaps between successive improvements (causal: current gap is censored)
    rows["last_gap"] = np.where(last_imp >= 1,
                                imp_idx[np.maximum(last_imp, 1) - 1 + 0] * 0
                                + np.r_[0, np.diff(np.r_[imp_idx, t[-1] + 1])][
                                    np.maximum(last_imp, 0)], 0)
    lg = np.zeros(T)
    for k in range(T):
        li = last_imp[k]
        if li >= 1:
            lg[k] = t[k] - imp_idx[li - 1] - 0
            lg[k] = imp_idx[li] - imp_idx[li - 1] if False else t[k] - imp_idx[li - 1]
        else:
            lg[k] = 0
    rows["last_gap"] = lg
    rows["mean_gap"] = np.where(t > last_imp_trial, (t - last_imp_trial) / 1.0, 0.0)
    rows["engine_prev_better"] = prev_better
    # engine-side absolute bound on the next improvement
    rows["n_left"] = T_max - t
    rows["w_remain"] = 1.0 - t / T_max
    # best-rank statistic: best so far / trial-1 cost (relative position)
    rows["best_rel"] = best / tc[0]
    # candidate-start round: LKH's start node is Random()%n, so a new pair of
    # trials is a fresh draw; t mod n is meaningless, t mod 1 is not.
    # distinct costs seen and repeat rate
    distinct = np.array([len(np.unique(tc[:k])) for k in t])
    rows["n_distinct"] = distinct
    rows["repeat_rate"] = 1.0 - distinct / t
    df = pd.DataFrame(rows)
    # label: any future trial strictly better than current best
    rev = tc[::-1]
    suffix_min_after = np.r_[np.minimum.accumulate(rev)[::-1][1:], np.inf]
    df["Y"] = (suffix_min_after < best).astype(int)
    return df


def build(name_map):
    frames = []
    for f in sorted(glob.glob(str(DATA / "raw" / "main" / "*" / "*" / "*" / "trace.tsv"))):
        p = Path(f)
        seed = p.parent.name
        budget = p.parent.parent.name
        inst = p.parent.parent.parent.name
        df = load_trace(f)
        if len(df) == 0:
            continue
        # T_max: the planned cap for the cell (read from the run.par)
        par = (p.parent / "run.par").read_text()
        Tmax = int(df["trial"].max())
        for k in par.splitlines():
            if k.startswith("MAX_TRIALS"):
                Tmax = max(Tmax, int(k.split("=")[1]))
        nm = f"{inst}|{budget}|{seed}"
        frames.append(run_features(df["trial_cost"].values, df["time"].values,
                                   df["imp"].values, df["prev_better"].values,
                                   nm, Tmax))
    out = pd.concat(frames, ignore_index=True)
    out["instance"] = out["name"].str.split("|").str[0]
    out["budget"] = out["name"].str.split("|").str[1]
    out["seed"] = out["name"].str.split("|").str[2]
    out.to_parquet(DATA / "features.parquet") if False else None
    out.to_csv(DATA / "features.csv", index=False)
    return out


if __name__ == "__main__":
    df = build({})
    print(df.shape, df["Y"].mean())
    print(df.groupby("instance")["Y"].agg(["mean", "size"]))
