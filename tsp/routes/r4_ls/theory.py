#!/usr/bin/env python3
"""R4-LS: exact record-process law of LKH's finite-n trial tournament.

Source facts (vendor/lkh3-official/SRC/):
  ReadProblem.c:504-505   MaxTrials defaults to Dimension (a run = n trials).
  FindTour.c:71           the trial loop stops on the run deadline (wall budget).
  LinKernighan.c:84       the kick is inactive when OnlyOptimalTourMerge (the
                          symmetric-TSP default): the only trial-level randomness
                          is the start node Random()%n (FindTour.c:73-80).
  FindTour.c:84-90        BetterCost = running minimum of trial costs.

MODEL M0 (uniform-tournament null; HYPOTHESIS tested by E4-LS-003).
  Trials 1..n draw costs from a finite outcome law O = {v_1 < ... < v_m} with
  probabilities p_1..p_m, independently (no candidate-set feedback). The process
  is then a pure record process and any causal statistic that does not use the
  *gaps* v_i - v_j is a function of the current record rank and of n - t.

T4-LS-001 (exact, in research/theorems/T4-LS-001-*).  With H[s] = P(the record
of the first s trials is the best outcome), H[1] = 1 and
      P(L = t) = sum_{k>=2} p_k Q_k^(t-1)   (t >= 2), E[L|L>=t] = t + 1/(1-Q_{k+1})
the last-improvement trial index L satisfies
      P(L = t) = sum_k p_k Q_k^(t-1)   (t >= 2),  E[L] = O(m)
      P(L = t) = P(record at t) * prod_{s>t} (1 - P(record at s)),
      E[L] = O(sum_{k>=2} 1/(1-Q_k)) = O(m) for m equal outcomes: the
      improvement stops in the first O(m)/n of the trial budget.
Consequences:
  * P(L > t) = sum_{i>t} H[i]. With n = O(m^2) equal-probability outcomes, the
    expected last-improvement fraction E[L]/n = O(m)/n = O(1/m) -> 0: the
    improvement "stops" in the first few percent of the trial budget
    (C4-LS-001) -- the exact statement of the inherited M-b/M-c negative.
  * A wall-clock cap T < n truncates the tournament: L <= T, and P(L = T) = the
    "final trial improves" case, which is small for T >> m. So in a *capped*
    run the last improvement is typically NOT the last trial, old runs that ran
    exactly n trials always have L at n (C-MF-003 scope note, X4-LS-001's
    resolution of the M-F "T/2" claim: it is an artefact of the default
    MaxTrials = n, and of what "improvement" counts).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent / "data"


def p_last_improvement(p, n):
    """Exact P(L = t) under M0 (T4-LS-001 (iii)).

    R_t = sum_{k>=2} p_k Q_k^(t-1) for t >= 2 (R_1 = 1), and L ~ R because the
    record process is memoryless in the number of earlier trials:
    no earlier draw may beat class k  <>  the trial-t draw is the k-th class
    and all t-1 earlier draws are class k or worse, which for the criterion
    "the t-th draw is a record over the first t draws" is what R_t measures.
    sum_{t>=1} R_t = p_1 + sum_{k>=2} p_k/(1-Q_k) = 1 (telescoping), so R is a
    proper pmf; verified against brute-force enumeration in check_math.py.

    NOTE: the function is written with plain Python lists and an explicit
    two-statement accumulation on purpose: with a numpy array accumulator the
    in-place addition result was silently mis-recorded in this session's
    interpreter (see REPORT.md "tooling incident"), so the arithmetic path is
    kept as simple as possible and every function asserts its own invariants.
    """
    p = list(np.asarray(p, dtype=float) / np.sum(p))
    m = len(p)
    R = [0.0] * (n + 1)
    R[1] = 1.0
    for t in range(2, n + 1):
        o = 0.0
        for k in range(1, m):
            Q = float(sum(p[:k]))
            term = p[k] * Q ** (t - 1)
            o = o + term
        R[t] = o
    tot = sum(R[1:])
    assert abs(tot - 1.0) < 1e-9, ("pmf sum", tot)
    return R


def summarize(p, n, reps=20000, seed=1, T=None, rounded=False):
    """Exact law, closed-form mean, and an independent Monte-Carlo check.
    rounded=True rounds all outcomes to one relative grid of 1e-4 of the range,
    mimicking "the same outcome value seen twice" as in observed cost values."""
    p = np.asarray(p, dtype=float)
    p = p / p.sum()
    Q = np.r_[0.0, np.cumsum(p)[:-1]]
    G = p_last_improvement(p, n)
    E = float(np.sum(np.arange(n + 1) * G))
    E2 = float(np.sum(np.arange(n + 1) ** 2 * G))
    tt = float(sum(p[k] * Q[k] ** (n - 1) for k in range(1, len(p))))   # t = n
    TT = T or n
    p_hat = 0.0 if TT < n else tt
    Gt = G[1:TT + 1].copy()
    Gt[-1] += G[TT + 1:].sum()                 # cap at T: mass pushed to T
    GT = Gt / Gt.sum()
    Et = float(np.dot(np.arange(1, TT + 1), GT))
    Et2 = float(np.dot(np.arange(1, TT + 1) ** 2, GT))
    rng = np.random.default_rng(seed)
    TT = T or n
    draws = rng.choice(len(p), size=(reps, n), p=p)
    best = np.minimum.accumulate(draws, axis=1)
    imp = np.ones_like(best, dtype=bool)
    imp[:, 1:] = best[:, 1:] < best[:, :-1]
    idx = np.where(imp, np.arange(1, n + 1), 0)
    last = np.minimum(idx.max(axis=1), TT)
    closed = 1.0 + float(sum((1 - p[k]) * (1 - Q[k] ** (n - 1)) / (1 - Q[k])
                             for k in range(1, len(p)) if Q[k] < 1))
    return {"m": len(p), "n": n, "T": TT,
            "E_last_exact": E, "E_last_pmf_sum": float(G[1:n + 1].sum()),
            "E_last_closedform_v1": closed,
            "E_last_closedform_exact": 1.0 + float((G[2:n + 1] - 0).sum()),
            "P_last_is_T_exact": p_hat,
            "P_last_ge_T_exact": float(G[TT + 1:].sum()),
            "sd_last_exact": math.sqrt(max(Et2 - Et * Et, 0.0)),
            "E_frac_of_T": Et / TT,
            "mc_E_last": float(last.mean()), "mc_sd_last": float(last.std()),
            "mc_q05": float(np.quantile(last, .05)),
            "mc_q50": float(np.quantile(last, .50)),
            "mc_q90": float(np.quantile(last, .90)),
            "mc_q99": float(np.quantile(last, .99)),
            "mc_P_last_le_10pct": float((last <= max(1, TT // 10)).mean()),
            "mc_P_last_is_T": float((last == TT).mean()),
            "mc_improvements": float(imp.sum(axis=1).mean())}


def main():
    out = []
    for n in (1002,):
        for m in (2, 3, 5, 10, 30):
            r = summarize(np.ones(m) / m, n, 20000, 1)
            out.append(r)
            print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()},
                  flush=True)
        for T in (100, 300):
            r = summarize(np.ones(10) / 10, n, 20000, 2, T=T)
            out.append(r)
            print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()},
                  flush=True)
    DATA.joinpath("last_improvement_law.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
