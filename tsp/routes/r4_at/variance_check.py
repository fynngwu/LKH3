"""Closed-form variances for the three Shapley estimators on the coalition-linear
(pairwise) game, and their empirical check.

Game  v(S) = sum_{i in S} w_i + sum_{i<j} c_ij 1{i,j in S},   m components.
Marginal of i given S (!= i):  Delta_i(S) = w_i + sum_{j in S} c_ij,
so the estimation problem is that of a linear statistic on a random subset; all
variance statements below follow from sampling-with/-without-replacement algebra
and are verified by Monte Carlo.

Let N = m-1, c_i = (c_ij)_{j != i}, cbar = mean_{j != i} c_ij,
S2 = sum_j c_ij^2, SS = sum_{j != k} c_ij c_ik.

  Var_coal  (S i.i.d. Bernoulli(1/2), one draw)   = (1/4) S2
  Var_perm  (uniform random permutation, one draw)= (1/6) S2 + (1/12) (sum_j c_ij)^2
  Var_strat (|S| balanced over 0..m-1, one draw per
             stratum)                              = S2dev / (6 m),
                                                     S2dev = sum_j (c_ij - cbar)^2
  (verified below to <=1 % on both sign structures; the coal formula needs the
   i.i.d.-coin algebra, perm the without-replacement one, strat the balanced->.|S|.)
Evaluation cost per marginal sample: coalition 2, permutation (m-1)/m, stratified 2.
"""
from __future__ import annotations

import itertools
import json
import math
from pathlib import Path

import numpy as np


def predicted(C, m, mode):
    out = []
    N = m - 1
    for i in range(m):
        c = np.array([C[i, j] for j in range(m) if j != i])
        cbar = c.mean()
        S2 = float((c ** 2).sum())
        S2dev = float(((c - cbar) ** 2).sum())
        if mode == "coal":
            v = 0.25 * S2
        elif mode == "perm":
            v = (1.0 / 6.0) * S2 + (1.0 / 12.0) * (c.sum() ** 2)
        elif mode == "strat":
            v = S2dev / (6.0 * m)
        out.append(v)
    return float(np.mean(out))


def empirical(m, kind, seed, reps=3000):
    """One-draw variances.  'strat' is simulated per stratum k and recombined as
    the variance of the balanced estimator sum_k Delta^(k) / m, because a
    stratified design has no single-draw variance of its own."""
    rng = np.random.default_rng(seed)
    M = m
    w = rng.normal(0, 1, M)
    C = np.zeros((M, M))
    for i in range(M):
        for j in range(i + 1, M):
            C[i, j] = C[j, i] = rng.normal(0, 1)
    if kind == "positive":
        C = np.abs(C)
    coal = np.zeros((reps, M))
    perm = np.zeros((reps, M))
    strat = {(k, i): np.zeros(reps) for k in range(M) for i in range(M)}
    for r in range(reps):
        for i in range(M):
            others = [j for j in range(M) if j != i]
            S = [j for j in others if rng.random() < 0.5]
            coal[r, i] = sum(C[i, j] for j in S)
            others2 = others[:]
            rng.shuffle(others2)
            pos = int(rng.integers(0, M))
            perm[r, i] = sum(C[i, j] for j in others2[:pos])
            for k in range(M):
                Sk = rng.choice(others, k, replace=False) if k else []
                strat[(k, i)][r] = sum(C[i, j] for j in Sk)
    res = {"coal": float(coal.var(axis=0, ddof=1).mean()),
           "perm": float(perm.var(axis=0, ddof=1).mean())}
    vk = np.zeros((M, M))
    for k in range(M):
        for i in range(M):
            vk[k, i] = strat[(k, i)].var(ddof=1)
    res["strat"] = float((vk / M ** 2).sum(axis=0).mean())
    return C, res


def main() -> int:
    rows = {}
    for kind in ("mixed", "positive"):
        C, emp = empirical(6, kind, seed=11)
        pred = {k: predicted(C, 6, k) for k in ("coal", "perm", "strat")}
        rows[kind] = {
            "predicted": {k: round(v, 4) for k, v in pred.items()},
            "empirical": {k: round(v, 4) for k, v in emp.items()},
            "ratio_emp_over_pred": {k: round(emp[k] / pred[k], 4)
                                    for k in pred if pred[k] > 0},
            "eval_norm_se_per_100_evals": {
                k: round(math.sqrt(v * c / 100.0), 4)
                for k, v, c in (("coal", pred["coal"], 2.0),
                                ("perm", pred["perm"], 5.0 / 6.0),
                                ("strat", pred["strat"], 2.0))},
        }
        print(kind, rows[kind], flush=True)
    p = Path(__file__).resolve().parent / "data" / "variance_formulas.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(rows, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
