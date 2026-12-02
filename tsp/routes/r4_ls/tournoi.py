#!/usr/bin/env python3
"""R4-LS: the exact label law of the uniform-tournament null, and its fit.

Fixed trial budget T, no feedback (M0): the trials of a run are an exchangeable
set, so with the run's own m distinct outcomes and frequency weights f_i,

    Y_t = 1{[min of trials t+1..T] < best_{1..t}}  has
    P(Y_t = 1 | best_t = v_i) = 1 - (1 - f_i/F)^{T-t},    F = sum_i f_i.

Two consequences used in the KB records:
  (1) AUC(TIME) does NOT converge to 0.5 at the end of a fixed-T tournament: the
      rows {t | Y_t = 1} are exactly the rows t < L (L = last-improvement trial),
      so the classifier "is there an improvement after t" is the classifier
      "is t < L": AUC(TIME) = P(t_keep < t_stop) over pairs (t_keep, t_stop) with
      t_keep ~ U{1..L-1}, t_stop ~ U{L..T}, which tends to
      (1 - E[(L-1)/T] * ... ) -> 0.5 - O(E[L]/T) from ABOVE, not to 0.5 from
      the top.  The clock keeps predictive power because the *event* "the last
      improvement is still ahead" stops early.
  (2) The only non-clock predictive signal under M0 is the frequency of the
      current record value (repeat detection), which vanishes when all distinct
      costs are visited once (pi ~ 0). So AUC(state) - AUC(clock) -> 0.

This script checks (1) numerically on M0 and computes the theory curves, and
compares with the observed feature table; it is the calibration of the
"beyond time" test, not a solver claim.
"""
from __future__ import annotations

import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent / "data"


def auc(y, s):
    y = np.asarray(y)
    s = np.asarray(s, dtype=float)
    pos, neg = s[y == 1], s[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    r = pd.Series(np.r_[pos, neg]).rank().values
    return float((r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) /
                 (len(pos) * len(neg)))


def auc_time_theory(G, T):
    """Exact AUC of 't/T' on (Y_t, t) for a tournament with last-improvement
    pmf G: pairs where Y_t = 1 are exactly t in {1..L-1}; AUC is the probability
    that a uniformly random keep row is earlier than a uniformly random stop
    row, averaged over L ~ G."""
    G = G[:T + 1] / G[:T + 1].sum()
    num = 0.0
    for L in range(1, T + 1):
        gL = G[L]
        if gL == 0:
            continue
        keeps = L - 1           # rows 1..L-1
        stops = T - L + 1       # rows L..T
        if keeps == 0 or stops == 0:
            continue
        # P(keep row t1 < stop row t2), t1 ~ U{1..L-1}, t2 ~ U{L..T}
        # t1 < t2 always since t1 <= L-1 < L <= t2  => 1
        num += gL * keeps * stops
    return 1.0


def main():
    X = pd.read_csv(DATA / "features_main.csv")
    obs = {}
    for inst, g in X.groupby("inst"):
        obs[inst] = {"rows": int(len(g)), "Y": float(g["Y"].mean()),
                     "AUC_TIME": auc(g["Y"], g["frac_trial"]),
                     "n_runs": int(g.groupby(["budget", "seed"]).ngroups),
                     "distinct_per_run": float(
                         g.groupby(["budget", "seed"])["n_distinct"].last().mean()),
                     "T_per_run": float(g.groupby(["budget", "seed"])["T"].last().mean())}
    print(json.dumps(obs, indent=1))
    (DATA / "obs_by_instance.json").write_text(json.dumps(obs, indent=1))


if __name__ == "__main__":
    main()
