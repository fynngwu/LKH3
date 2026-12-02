"""Validate the Shapley estimators on simulated games with known values.

Games over m = 6 components.  Exact Shapley by enumeration of 64 coalitions.
Monte Carlo over REPS repetitions of each sampling design at a fixed number of
*function evaluations* (the currency that matters: one evaluation = one LKH
run on one cell).  Checks: bias, variance against the closed-form prediction,
and evaluation-normalised standard error.
"""
from __future__ import annotations

import itertools
import json
import math
from pathlib import Path

import numpy as np

from estimators import (coalition_sampler, exact_shapley, permutation_sampler,
                        stratified_sampler, se)

M = 6
N = list(range(M))
SUBSETS = [frozenset(s) for k in range(M + 1)
           for s in itertools.combinations(N, k)]


def make_game(kind: str, seed: int = 0):
    rng = np.random.default_rng(seed)
    w = rng.normal(0, 1, M)
    C = np.zeros((M, M))
    for i in range(M):
        for j in range(i + 1, M):
            C[i, j] = C[j, i] = rng.normal(0, 1)
    T = {}
    if kind == "additive":
        f = lambda S: float(sum(w[i] for i in S))
    elif kind == "pairwise_mixed":
        f = lambda S: float(sum(w[i] for i in S)
                            + sum(C[i, j] for i in S for j in S if i < j))
    elif kind == "pairwise_positive":
        Cp = np.abs(C)
        f = lambda S: float(sum(w[i] for i in S)
                            + sum(Cp[i, j] for i in S for j in S if i < j))
    elif kind == "triple":
        for _ in range(6):
            ij = tuple(rng.choice(M, 3, replace=False))
            T[tuple(sorted(ij))] = rng.normal(0, 2)
        f = lambda S: float(sum(w[i] for i in S)
                            + sum(C[i, j] for i in S for j in S if i < j)
                            + sum(t for tri, t in T.items() if all(i in S for i in tri)))
    else:
        raise ValueError(kind)
    table = {S: f(S) for S in SUBSETS}
    return table, f


def pred_var_pairwise(C, i, mode):
    if mode == "coalition_bernoulli":
        return 0.25 * sum(C[i, j] ** 2 for j in N if j != i)
    if mode == "permutation":
        s2 = sum(C[i, j] ** 2 for j in N if j != i)
        return (1.0 / 6.0) * s2 + (1.0 / 12.0) * sum(C[i, j] for j in N if j != i) ** 2
    raise ValueError(mode)


def var_exact_stratified(table, i):
    """Exact variance of one size-stratified draw (|S| uniform, S uniform of size)."""
    others = [j for j in N if j != i]
    m = M
    mu_k, var_k = [], []
    for k in range(m):
        vals = [table[frozenset(S) | {i}] - table[frozenset(S)]
                for S in itertools.combinations(others, k)]
        mu_k.append(np.mean(vals))
        var_k.append(np.var(vals, ddof=0) if len(vals) > 1 else 0.0)
    phi = np.mean(mu_k)
    # balanced stratified estimator: (1/m^2) sum_k Var_k  (see variance_check.py)
    return float(np.sum(var_k) / m ** 2), phi


def main() -> int:
    import random
    out = {}
    rngp = random.Random(12345)
    for kind in ("additive", "pairwise_mixed", "pairwise_positive", "triple"):
        table, f = make_game(kind, seed=3)
        oracle_calls = [0]

        def oracle(S, _t=table):
            oracle_calls[0] += 1
            return _t[S]

        phi = exact_shapley(table, M)
        # exact C for the pairwise games, for the variance formulas
        row = {"exact_phi": [round(x, 4) for x in phi], "components": {}}
        REPS, NDRAW, NPERM = 800, 24, 4
        est = {k: np.zeros((REPS, M)) for k in
               ("coalition", "stratified", "permutation")}
        calls = {"coalition": 2 * NDRAW, "stratified": 2 * NDRAW,
                 "permutation": 2 + NPERM * (M - 1)}
        for r in range(REPS):
            for i in N:
                xs = coalition_sampler(oracle, M, NDRAW, rngp, i)
                est["coalition"][r, i] = np.mean(xs)
                ys = stratified_sampler(oracle, M, NDRAW, rngp, i)
                est["stratified"][r, i] = np.mean(ys)
            perms, _ = permutation_sampler(oracle, M, NPERM, rngp)
            est["permutation"][r] = np.mean(np.array(perms), axis=0)
        for k in est:
            bias = est[k].mean(axis=0) - np.array(phi)
            sd = est[k].std(axis=0, ddof=1)
            row["components"][k] = {
                "eval_cost": calls[k],
                "max_abs_bias_over_se": float(np.max(np.abs(bias) /
                                                     (sd / math.sqrt(REPS) + 1e-12))),
                "mean_abs_bias": float(np.mean(np.abs(bias))),
                "mean_sd": float(np.mean(sd)),
                "se_at_cost": float(np.mean(sd) / math.sqrt(calls[k])),
            }
        out[kind] = row
        if kind in ("pairwise_mixed", "pairwise_positive"):
            rng = np.random.default_rng(3)
            C = np.zeros((M, M))
            # rebuild the same C as make_game
            _ = rng.normal(0, 1, M)
            for i in range(M):
                for j in range(i + 1, M):
                    C[i, j] = C[j, i] = rng.normal(0, 1)
            if kind == "pairwise_positive":
                C = np.abs(C)
            pv = {"coalition_bernoulli": np.mean(
                      [pred_var_pairwise(C, i, "coalition_bernoulli") for i in N]),
                  "permutation": np.mean([pred_var_pairwise(C, i, "permutation")
                                          for i in N])}
            emp = {"coalition": float(np.mean(est["coalition"].var(axis=0, ddof=1)
                                              * NDRAW)),
                   "permutation": float(np.mean(est["permutation"].var(axis=0, ddof=1)
                                                 * NPERM))}
            out[kind]["variance_check"] = {
                "predicted_one_draw": {k: round(float(v), 4) for k, v in pv.items()},
                "empirical_one_draw": {k: round(v, 4) for k, v in emp.items()},
            }
        # balanced stratified design variance for this (non-linear) game; the
        # exact-vs-MC comparison for the linear games lives in variance_check.py
        vs = [var_exact_stratified(table, i)[0] for i in N]
        out[kind]["strat_design_var_exact"] = round(float(np.mean(vs)), 5)
        out[kind]["sd_of_strat_estimator_at_cost"] = round(
            float(np.mean(est["stratified"].std(axis=0, ddof=1))), 4)
        print(kind, "ok", flush=True)
    p = Path(__file__).resolve().parent / "data" / "estimator_validation.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1)[:3000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
