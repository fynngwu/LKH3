"""Attribution analysis for the exhaustive 2^6 game.

Reads rows.json produced by run_exhaustive.py and computes

  * the exact Shapley decomposition of v(N) - v(empty) over the 6 components,
  * exact pairwise Shapley interaction indices (Grabisch),
  * a variance decomposition of the 64 coalition values (additive main-effects
    model vs. the full table), which is what "where does the between-
    configuration variance live" actually asks,
  * bootstrap CIs over instances (the sampling unit) and Holm-corrected
    significance for the 6 component effects,
  * a replay of the three sampling designs on the *measured* table, so the cost
    of an honest attribution can be read off the real game rather than a
    simulation.
"""
from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from components import COMPONENT_ORDER, config_from_bits  # noqa: E402
from estimators import (coalition_sampler, exact_interaction, exact_shapley,
                        permutation_sampler, stratified_sampler)  # noqa: E402
from bench import DATA  # noqa: E402

IDX = {nm: i for i, nm in enumerate(COMPONENT_ORDER)}


def to_int(table):
    return {frozenset(IDX[nm] for nm in S): v for S, v in table.items()}


OPT = {"pr1002": 259045, "d1291": 50801, "nrw1379": 56638, "fl1400": 20127,
       "d1655": 62128, "pr2392": 378032}
M = len(COMPONENT_ORDER)


def load_game(budget: float, seed: int, insts=None, dnf_mode="final"):
    d = DATA / f"exhaustive_b{budget:g}_s{seed}"
    rows = json.loads((d / "rows.json").read_text())
    cells = {}
    for r in rows:
        cells.setdefault((r["instance"], r["tag"]), []).append(r)
    tags = sorted({r["tag"] for r in rows})
    insts = insts or sorted({r["instance"] for r in rows})
    gap = {}
    dnf = []
    for t in tags:
        for i in insts:
            rs = cells[(i, t)]
            assert len(rs) == 1, (i, t, len(rs))
            r = rs[0]
            c = r["cost_at_budget"] if r["cost_at_budget"] else r["final_cost"]
            if r["cost_at_budget"] is None:
                dnf.append((i, t))
            if c is None:
                gap[(i, t)] = float("nan")
            else:
                gap[(i, t)] = 1e6 * (c / OPT[i] - 1.0)
    # scoring conventions for cells with no tour inside the budget ("late"):
    #   late  : score at the tour the run eventually produced (optimistic)
    #   worst : score at the worst gap measured on that instance (bound)
    late = set(dnf)
    for i in insts:
        w = max(gap[(i, t)] for t in tags if not np.isnan(gap[(i, t)]))
        for t in tags:
            if np.isnan(gap[(i, t)]) or (dnf_mode == "worst" and (i, t) in late):
                gap[(i, t)] = w
    table = {}
    for t in tags:
        vals = [gap[(i, t)] for i in insts]
        table[frozenset(nm for b, nm in zip(t, COMPONENT_ORDER) if b == "1")] = \
            -float(np.nanmean(vals))
    return table, gap, insts, tags, dnf


def per_instance_tables(gap, insts, tags):
    out = {}
    for i in insts:
        out[i] = {frozenset(nm for b, nm in zip(t, COMPONENT_ORDER) if b == "1"):
                  -gap[(i, t)] for t in tags}
    return out


def variance_decomposition(table, m):
    """R^2 of (i) the additive main-effects model and (ii) the full table.

    Additive model on 0/1 coordinates: v(S) ~ a + sum_i b_i x_i.  With all 2^m
    coalitions the fit is exact for the 'main effects only' part; the residual is
    the pure-interaction component of the game."""
    keys = list(table)
    X = np.array([[1.0] + [1.0 if nm in S else 0.0 for nm in COMPONENT_ORDER]
                  for S in keys])
    y = np.array([table[S] for S in keys])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    pred = X @ beta
    ss_tot = float(((y - y.mean()) ** 2).sum())
    ss_res = float(((y - pred) ** 2).sum())
    # per-pair residual after the additive fit, for the "which pairs" question
    resid = y - pred
    pair_share = {}
    for i, j in itertools.combinations(range(m), 2):
        xij = np.array([1.0 if (COMPONENT_ORDER[i] in S and COMPONENT_ORDER[j] in S)
                        else 0.0 for S in keys])
        if xij.std() == 0:
            continue
        b = float(np.cov(xij, resid)[0, 1] / np.var(xij))
        pair_share[f"{COMPONENT_ORDER[i]}x{COMPONENT_ORDER[j]}"] = b
    return {"main_effect_coef": {nm: float(b) for nm, b in
                                 zip(COMPONENT_ORDER, beta[1:])},
            "r2_main_effects": 1.0 - ss_res / ss_tot,
            "interaction_variance_share": ss_res / ss_tot,
            "pair_interaction_variance_component": pair_share,
            "sd_between_configs_ppm": float(y.std(ddof=1)),
            "n_configs": len(keys)}


def linear_fit(table, m):
    """Least-squares fit of the coalition-linear model v(S)=a+sum b_i+sum c_ij."""
    keys = list(table)
    cols, names = [("1", lambda S: 1.0)], [("1",)]
    cols = [("1", lambda S: 1.0)]
    names = ["const"]
    for i, nm in enumerate(COMPONENT_ORDER):
        cols.append((nm, lambda S, nm=nm: 1.0 if nm in S else 0.0))
        names.append(nm)
    for i, a in enumerate(COMPONENT_ORDER):
        for b in COMPONENT_ORDER[i + 1:]:
            cols.append((f"{a}*{b}", lambda S, a=a, b=b:
                         1.0 if (a in S and b in S) else 0.0))
            names.append(f"{a}*{b}")
    X = np.array([[f(S) for _, f in cols] for S in keys])
    y = np.array([table[S] for S in keys])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    pred = X @ beta
    ss = float(((y - pred) ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    c = {}
    for (nm, _), b in zip(cols, beta):
        if "*" in nm:
            i, j = nm.split("*")
            c[(i, j)] = c[(j, i)] = float(b)
    return {"coef": {nm: round(float(b), 1) for (nm, _), b in zip(cols, beta)},
            "c": c, "r2": 1 - ss / ss_tot,
            "resid_sd_ppm": float(np.sqrt(ss / (len(keys) - len(names)))),
            "n_params": len(names)}


def predicted_se(m, c, Q_evals, design):
    """Cor. 3 of T4-AT-001: SE of a component's Shapley estimate at Q evaluations."""
    out = {}
    for nm in COMPONENT_ORDER:
        cv = np.array([c.get((nm, o), 0.0) for o in COMPONENT_ORDER if o != nm])
        N = m - 1
        S2 = float((cv ** 2).sum()); Sc = float(cv.sum())
        cbar = Sc / N
        S2dev = float(((cv - cbar) ** 2).sum())
        if design == "strat":
            var = S2dev / (6 * m); per = 2.0
        elif design == "coal":
            var = S2 / 4; per = 2.0
        else:
            var = S2 / 6 + Sc ** 2 / 12; per = (m - 1) / m
        n = Q_evals / per
        out[nm] = round(float(np.sqrt(var / n)), 1)
    return out


def replay_estimators(table, reps=200, rng_seed=0):
    """How well would each sampling design have done on the measured game?"""
    import random
    rngp = random.Random(rng_seed)
    m = M
    exact = exact_shapley(table, m)
    designs = {}
    for name, n_draws in (("coalition", 8), ("coalition", 24), ("coalition", 48),
                          ("stratified", 8), ("stratified", 24),
                          ("stratified", 48), ("permutation", 4),
                          ("permutation", 8), ("permutation", 16)):
        errs = []
        costs = []
        for _ in range(reps):
            est = []
            if name in ("coalition", "stratified"):
                for i in range(m):
                    if name == "coalition":
                        xs = coalition_sampler(lambda S: table[S], m, n_draws, rngp, i)
                    else:
                        xs = stratified_sampler(lambda S: table[S], m, n_draws, rngp, i)
                    est.append(np.mean(xs))
                cost = 2 * n_draws * m
            else:
                perms, cost = permutation_sampler(lambda S: table[S], m, n_draws, rngp)
                est = np.mean(np.array(perms), axis=0).tolist()
            errs.append(np.array(est) - np.array(exact))
            costs.append(cost)
        E = np.array(errs)
        designs[f"{name}_d{n_draws}"] = {
            "game_evals_all_components": int(np.median(costs)),
            "rmse_per_component_ppm": [round(float(x), 1) for x in
                                       np.sqrt((E ** 2).mean(axis=0))],
            "max_abs_err_ppm": round(float(np.abs(E).max()), 1),
        }
    return exact, designs


def main() -> int:
    budget = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    table, gap, insts, tags, dnf = load_game(budget, seed)
    m = M
    print("cells:", len(insts), "configs:", len(tags), "DNF:", dnf)
    ti = to_int(table)
    phi = exact_shapley(ti, m)
    v0, vN = table[frozenset()], table[frozenset(COMPONENT_ORDER)]
    inter = {f"{a}x{b}": exact_interaction(ti, m, i, j)
             for i, a in enumerate(COMPONENT_ORDER)
             for j, b in enumerate(COMPONENT_ORDER) if i < j}
    # bootstrap over instances
    pit = per_instance_tables(gap, insts, tags)
    rng = np.random.default_rng(1)
    B = 600
    bphi, bint = [], []
    for _ in range(B):
        samp = rng.integers(0, len(insts), len(insts))
        tb = {}
        for S in table:
            vals = [pit[insts[k]][S] for k in samp]
            tb[S] = float(np.mean(vals))
        tbi = to_int(tb)
        bphi.append(exact_shapley(tbi, m))
        bint.append([exact_interaction(tbi, m, i, j)
                     for i, a in enumerate(COMPONENT_ORDER)
                     for j, b in enumerate(COMPONENT_ORDER) if i < j])
    Bphi = np.array(bphi)
    Bint = np.array(bint)
    ci = {nm: [round(float(np.percentile(Bphi[:, k], 2.5)), 1),
               round(float(np.percentile(Bphi[:, k], 97.5)), 1)]
          for k, nm in enumerate(COMPONENT_ORDER)}
    ci_pair = {k: [round(float(np.percentile(Bint[:, t], 2.5)), 1),
                   round(float(np.percentile(Bint[:, t], 97.5)), 1)]
               for t, k in enumerate(inter)}
    # Holm over the 6 component effects: two-sided bootstrap p-value
    pvals = {}
    for k, nm in enumerate(COMPONENT_ORDER):
        b = Bphi[:, k]
        p = 2 * min((b <= 0).mean(), (b >= 0).mean())
        pvals[nm] = max(float(p), 1.0 / B)
    order = sorted(pvals, key=lambda x: pvals[x])
    holm, rej = {}, True
    for r, nm in enumerate(order):
        thr = 0.05 / (len(order) - r)
        rej = rej and pvals[nm] <= thr
        holm[nm] = {"p": round(pvals[nm], 4), "holm_threshold": round(thr, 4),
                    "significant": bool(rej)}
    vd = variance_decomposition(table, m)
    # DNF census by component: the cliff is structural, so count it directly
    dnf_by_comp = {}
    for k, nm in enumerate(COMPONENT_ORDER):
        dnf_by_comp[nm] = {"on": sum(1 for (i, t) in dnf if t[k] == "1"),
                           "off": sum(1 for (i, t) in dnf if t[k] == "0")}
    try:
        table_w, _, _, _, _ = load_game(budget, seed, insts=None, dnf_mode="worst")
        phi_w = exact_shapley(to_int(table_w), m)
    except Exception as e:  # pragma: no cover
        phi_w = None
        print("worst-mode failed", e)
    lf = linear_fit(table, m)
    se10 = {d: predicted_se(m, lf["c"], 42, d) for d in ("strat", "coal", "perm")}
    exact, designs = replay_estimators(ti)
    out = {
        "budget_s": budget, "seed": seed, "instances": insts,
        "n_configs": len(tags), "dnf": dnf,
        "v_empty_ppm_gap": round(-v0, 1), "v_full_ppm_gap": round(-vN, 1),
        "shapley_ppm": {nm: round(phi[k], 1) for k, nm in enumerate(COMPONENT_ORDER)},
        "shapley_ci95": ci,
        "interactions": {k: round(v, 1) for k, v in inter.items()},
        "interaction_ci95": ci_pair,
        "holm": holm,
        "shapley_ppm_dnf_as_worst": (None if phi_w is None else
                                     {nm: round(phi_w[k], 1)
                                      for k, nm in enumerate(COMPONENT_ORDER)}),
        "dnf_census": dnf_by_comp,
        "variance_decomposition": vd,
        "linear_fit": {"r2": round(lf["r2"], 3),
                       "resid_sd_ppm": round(lf["resid_sd_ppm"], 1),
                       "coef": lf["coef"]},
        "predicted_se_at_42_evals": se10,
        "estimator_replay": designs,
        "gap_table_ppm": {",".join(sorted(S)) or "-": round(g, 1)
                          for S, g in sorted(table.items(), key=lambda kv: -kv[1])},
    }
    p = DATA / f"attribution_b{budget:g}_s{seed}.json"
    p.write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in
                      ("shapley_ppm", "shapley_ci95", "v_empty_ppm_gap",
                       "v_full_ppm_gap")}, indent=1))
    print("DNF census:", json.dumps(dnf_by_comp))
    print(json.dumps(vd, indent=1))
    print("shapley (DNF scored worst):", None if phi_w is None else
          {nm: round(phi_w[k], 1) for k, nm in enumerate(COMPONENT_ORDER)})
    print("interactions:", json.dumps({k: round(v, 1) for k, v in inter.items()}))
    print("holm:", json.dumps(holm))
    print("replay:", json.dumps(designs, indent=1)[:2500])
    print("predicted SE at Q=42:", json.dumps(se10, indent=1))
    print("wrote", p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
