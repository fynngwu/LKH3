# K6-B10-004 — SMAC-style model-based algorithm configuration (and why configuring LKH may be cheaper than learning)

- **Domain:** automated algorithm configuration (SMAC / irace / ParamILS / Bayesian optimisation)
- **Route:** B10
- **Owner:** b10-mlselect
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production
- **Modules:** BUDGET, SELECT
- **Scores:** gain=3 match=5 scope=4 overhead=3 difficulty=2 maturity=5 novelty=2 cheap=4 → priority=14
  (gain 3 + match 5 + maturity 5 + cheap 4 + novelty 2 = 19; − overhead 3 − difficulty 2 = 14)
- **Sources:**
  - `https://jmlr.org/papers/v23/21-0888.html` — SMAC3: "Bayesian Optimization … which can improve
    performance within a few evaluations"; pre-sets for "configuring algorithms to perform well
    across multiple problem instances"; "available under a permissive BSD-license".
  - `https://raw.githubusercontent.com/automl/SMAC3/main/README.md` — "Bayesian Optimization in
    combination with an aggressive racing mechanism to efficiently decide which of two
    configurations performs better"; since 2.4.0 the default surrogate is scikit-learn's
    `RandomForestRegressor`; multi-fidelity and multi-objective supported natively; ask-and-tell and
    run continuation.
  - `https://raw.githubusercontent.com/automl/SMAC3/main/LICENSE.txt` — BSD-3-Clause (plus RoBO
    BSD for the GP files).
  - `https://raw.githubusercontent.com/scikit-learn/scikit-learn/main/COPYING` — BSD-3-Clause.
  - `https://raw.githubusercontent.com/automl/auto-sklearn/master/LICENSE.txt` — BSD-3-Clause;
    `https://github.com/automl/auto-sklearn` page (project existence).
  - `https://raw.githubusercontent.com/hyperopt/hyperopt/master/hyperopt/tpe.py` — the gamma split
    (`n_below = min(ceil(gamma*sqrt(n)), gamma_cap)`, `_default_gamma = 0.25`) used by
    tree-structured Parzen estimation of the promising region.
  - `https://raw.githubusercontent.com/hyperopt/hyperopt/master/pyproject.toml` — hyperopt
    `license = "BSD-3-Clause"`.
  - `https://raw.githubusercontent.com/optuna/optuna/master/LICENSE` — MIT (Optuna); pruning
    (successive halving / median rung) in the README of optuna, fetched separately as `K6-B10-012`.
  - **In-repo evidence** for "configuring is cheap": `tsp/runs/r1sched/**/meta.json` (Round-1
    19-config grid) summarised by the B10 probe.

## 1. Origin problem and history

Algorithm configurators target *one* algorithm and *one* family of instances: find a parameter
setting that minimises mean cost over the family. SMAC (Hutter et al.) uses an RF surrogate with
uncertainty, an expected-improvement acquisition, and *aggressive racing* — stop a configuration on
an instance as soon as its partial cost exceeds the incumbent's. irace does sequential racing
without a model. ParamILS does iterated local search over configurations. The whole field exists
because "default parameters are rarely optimal on a given instance family" — the exact condition
this programme is in (`LKH`'s default beat our mechanisms five rounds running, but its *default is
not* tuned on our suite).

## 2. Core mechanism and data structure

1. **Configuration space** (ConfigSpace): discrete/mixed parameters with conditional structure
   (`INITIAL_PERIOD`, `MAX_CANDIDATES`, `CANDIDATE_SET_TYPE`, `KICKS`, `RUNS`, …).
2. **Surrogate**: random forest over (config, instance) → cost. Since 2.4.0 SMAC uses
   `RandomForestRegressor` from scikit-learn by default (fetched README). Uncertainty from the
   forest's variance.
3. **Acquisition**: expected improvement (GP-based in the older SMAC; RoBO GP files kept).
4. **Racing / intensification**: run the challenger on instances in an order chosen by the
   instance-set; abandon early when the lower confidence bound exceeds the incumbent's upper
   bound. That is what "aggressive racing" means concretely.
5. **Multi-fidelity**: budgets as fidelities (e.g. `1 s → 10 s → 60 s` budget ladder); the README
   states multi-fidelity is a first-class feature.

## 3. Why it wins

Two redundancies are removed: (i) configurations that are clearly worse are stopped after a few
instances instead of being run to completion (racing), and (ii) the surrogate *interpolates*
between configurations so the search does not re-sample a neighbourhood it has already mapped. The
potential function is the incumbent cost; the invariant is that the racing decision is a valid
early stop only under the *same-budget* comparability the eval protocol demands.

## 4. Complexity

- Surrogate fit: `O(n_trials × trees)` — ms-scale for ≤ 10³ evaluations.
- Each evaluation is a solver run: that is the whole cost. **The configurator's arithmetic is free;
  the evaluations are not.**
- A 19-config × 4-instance grid at 1 s (our `r1sched`) is ~76 runs ≈ 20 CPU-minutes wall *if*
  budgets were honoured (they were not: see §6).

## 5. Implementations

| tool | licence (read) | notes |
|---|---|---|
| SMAC3 | BSD-3-Clause | production, multi-fidelity, racing, ask-and-tell |
| hyperopt | BSD-3-Clause | TPE; minimal dependency (numpy/scipy/networkx/tqdm/cloudpickle) |
| Optuna | MIT | TPE + pruners; `define-by-run` spaces |
| auto-sklearn | BSD-3-Clause | portfolio + meta-learning wrapper around SMAC |
| irace | not verified | R package; no licence read this session — `[LIT-UNVERIFIED]` |

## 6. Preconditions and known limitations

1. **Budget fidelity**: the configurator assumes a configuration either runs to term or is stopped.
   Our own `r1sched` data violates this at the smallest budget: all four `u5k` 1 s cells
   (`p1_default`, `p1_ip0`, `p1_ip1000`, and the 19-config grid's other 1 s tags) hit the time limit
   before the first trial (`n_trials = 0`, `tle = 1`), and the cells that were *not* time-limited
   (`p1_ip100`, `p1_ip10`, `p1_ip30`) record `preproc_s = 15.9–16.0 s` against a 1 s budget. **No 1 s
   cell at u5k is a valid evaluation.** A configurator run on those cells would optimise an artefact.
   This is the concrete reason to *fix the budget semantics before configuring*, and the reason every
   experiment in this route uses 10 s or 60 s budgets.
2. **Instance-set heterogeneity**: racing requires that instance order be informative; with 10 dev
   instances of different families the incumbent is a *set* choice (SMAC's "configure across multiple
   instances" pre-set) — that is closer to SELECT than to cfg.
3. **Determinism**: LKH is deterministic given seed; racing is valid but seed noise must be
   estimated, or the configurator will overfit the noise.

## 7. TSP sub-problem match

`BUDGET` (allocation of runs across configurations) and, via its multi-instance mode, `SELECT`.

## 8. Transfer: whole algorithm or mechanism only

`whole` — a configurator is a self-contained loop around the binary and does not require touching
`SRC/`. This is the single most "ready to run" item in this route.

## 9. Target instance families

All. The natural config space is the one Round 1 already swept (19 tags in `r1sched`); the natural
family axis is the S1 taxonomy.

## 10. Integration with LKH or our stack

`tsp/libsel/configurator.py`: a thin adapter mapping a ConfigSpace dict to an LKH parameter file
(`SPECIAL`/`.par`), calling `vendor/lkh3-official/LKH`, parsing `Cost.min` from stdout, and returning
`cost_at_budget` under the harness streaming rule. i.e. an objective function, not a patch.

## 11. Expected gain and its source

`[HYP]` Best-fixed config found by racing differs from the default by 100–1 500 ppm on `u5k`-class at
60 s (the r1sched A2 spread is 1 019 ppm between the best and `p3_default`; the best is
`p3_alpha_ip100`/`p3_delau_ip100_mc8`, 0.0 ppm by definition of that cell). The source is *fewer
wasted trials at the start of a run* (ascent / initial-period missetting), i.e. tuning the budget
curve, not a new mechanism. `[HYP]` Configuring is cheaper than learning a selector **iff** the
per-instance spread (LOIO) is < 1 000 ppm — which is what the B1 slice shows (195.9 ppm). Then the best fixed
config is nearly the per-instance winner, and one configurator run buys most of the oracle gap.

## 12. Expected cost

A 200-evaluation SMAC run at 10 s budget on 5 dev instances ≈ 200 × 10 s × (racing saves ~50 %) ≈
17 CPU-minutes if racing works; at 60 s budget ≈ 1.7 CPU-hours. Memory: negligible.

## 13. Minimal falsifiable experiment

| item | value |
|---|---|
| instances | pr2392, pcb3038, fnl4461, u5k (dev, all with valid ≥ 10 s cells) |
| control | LKH-3.0.6 default AND the best tag already in `r1sched` (no new search) |
| budget | 10 s wall, 3 seeds; configurator budget 100 evaluations |
| success threshold | configured setting beats `p3_default` by ≥ 100 ppm on ≥ 3 of 4 instances at 10 s, and is not beaten by the r1sched incumbent |
| cost estimate | ≤ 1 CPU-hour |
| artifact | `tsp/routes/r6_b10/data/config_smac.json` |

## 14. Prior TSP attempts

Round 1's `r1sched` is a *manual grid* over 19 configs — the same object SMAC searches, with brute
force. No SMAC/irace/ParamILS run exists in the repository (searched "SMAC", "irace", "ParamILS",
"configurat"): found none outside this round. LKH itself ships a tuning helper for its parameters
(`[LIT-UNVERIFIED]`, LKH documentation).

## 15. Risks and kill criteria

1. Budget semantics invalid at the tested budget (as happened at `u5k` 1 s) → any "gain" is a time-limit
   artefact.
2. Seed noise ≥ configuration effect → configurator overfits; needs ≥3 seeds per configuration.
3. The configured setting does not transfer to `val` (the classic overfitting of one configurator
   run) → must confirm once on `val`, per `algorithm_eval_protocol.md` §A.4.

## Correction history

Correction 2026-12-04 (AUD-V-6-001). Status: **conclusion unchanged**; one sample-size claim tightened.

- *Quoted as first written (§6.1):* "at `u5k` 1 s every cell records `tle = 1`, `n_trials = 0`, and
  `preproc_s ≈ 15.89 s > budget`" — over-general. Only the time-limited cells record `n_trials = 0`;
  the cells that completed record `preproc_s = 15.9–16.0 s` with a non-null cost. The load-bearing
  claim ("no 1 s cell at u5k is a valid evaluation") stands on both facts and is now stated with them.
- *Quoted as first written (§11):* "per-instance spread (LOIO) is < 100 ppm" — superseded by the B1
  measurement, LOIO = **195.9 ppm**.
- *Note on §11.1's premise:* "configuring is cheaper than learning" now rests on a 195.9 ppm LOIO gap,
  and the corrected noise floor (371–4 350 ppm, `K6-B10-011`) makes that premise *stronger*, not weaker.
