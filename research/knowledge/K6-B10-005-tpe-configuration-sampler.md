# K6-B10-005 — TPE (tree-structured Parzen estimator) as a cheap model-free-ish configuration sampler

- **Domain:** automated algorithm configuration / Bayesian optimisation
- **Route:** B10
- **Owner:** b10-mlselect
- **Date:** 2026-12-04
- **Status:** deep-dive (mechanism read from source)
- **Maturity:** production
- **Modules:** BUDGET, SELECT
- **Scores:** gain=2 match=4 scope=4 overhead=2 difficulty=1 maturity=5 novelty=1 cheap=5 → priority=14
  (gain 2 + match 4 + maturity 5 + cheap 5 + novelty 1 = 17; − overhead 2 − difficulty 1 = 14)
- **Sources:**
  - `https://raw.githubusercontent.com/hyperopt/hyperopt/master/hyperopt/tpe.py` — read in full
    (fetched this session). Key objects: `ap_split_trials` (gamma split, `n_below =
    min(ceil(gamma*sqrt(n)), gamma_cap)`), `adaptive_parzen_normal` (KDE bandwidth "magic formula":
    `minsigma = prior_sigma / min(100, 1+len)`, clipped to `[minsigma, prior_sigma]`),
    `linear_forgetting_weights` (`DEFAULT_LF = 25`), `build_posterior` (per-parameter density ratio
    `l(x)/g(x)`, then `broadcast_best` over `n_EI_candidates = 24` samples), `_default_gamma = 0.25`,
    `_default_n_startup_jobs = 20`.
  - `https://raw.githubusercontent.com/hyperopt/hyperopt/master/README.md` — Random Search and TPE
    are the implemented algorithms; TPE linked to a NeurIPS paper (not fetched).
  - `https://raw.githubusercontent.com/hyperopt/hyperopt/master/pyproject.toml` — `license =
    "BSD-3-Clause"`, dependencies numpy/scipy/networkx/tqdm/cloudpickle; extras `ATPE =
    ["lightgbm", "scikit-learn"]`.
  - `https://raw.githubusercontent.com/hyperopt/hyperopt/master/LICENSE.txt` — 3-clause BSD.

## 1. Origin problem and history

Bayesian optimisation was expensive (GP `O(n³)` per step, `n` = evaluations). TPE (Bergstra et al.)
replaced the surrogate-plus-acquisition with a ratio of two 1-D density estimates, which is linear in
`n` and handles conditional spaces naturally (tree structure). It became the default sampler of
hyperopt and Optuna; hyperopt's README lists it next to random search as one of the two implemented
methods.

## 2. Core mechanism and data structure

1. Keep all trials `(x, loss)`. Sort by loss; split into "good" (below gamma-quantile) and the
   rest, with the cap `n_below = min(ceil(gamma·√n), gamma_cap)` (source: `ap_split_trials`).
2. Fit one KDE for each group, *per parameter*, with bandwidth from the spacing of the sorted
   observations and clipped by the prior (`adaptive_parzen_normal`).
3. Recent trials get higher weight (`linear_forgetting_weights`, last 25 flat, earlier ramped).
4. Sample 24 candidate points from the good KDE; keep the sample with the best log-ratio
   `l(x)/g(x)` (`broadcast_best`) — one draw per dimension is enough because the densities factorise.
5. First 20 trials are random (`n_startup_jobs`), then TPE.

Data structure: sorted lists per parameter + two Parzen windows. No matrix, no inversion.

## 3. Why it wins

It makes cheap, tiny improvements in the *sampling distribution* rather than in a surrogate model:
the "expected improvement" is replaced by drawing from the region that is denser under good trials
than under bad ones. For small evaluation budgets (tens to a few hundred) it performs competitively
with much heavier methods, and has essentially zero tuning surface besides `gamma` and `LF`.

## 4. Complexity

`O(n log n)` per suggestion (sort), `O(24 × d)` for the candidates. At `n = 200`, `d = 6` this is
microseconds. Memory `O(n)`.

## 5. Implementations

hyperopt (BSD-3-Clause, read), Optuna (MIT, read) as `TPESampler` ([LIT-UNVERIFIED] class name),
Rustuna (README mentions TPE). Own re-implementation from `tpe.py` would be admissible under the
BSD licence with attribution.

## 6. Preconditions and known limitations

1. **Independent parameters**: TPE factorises the space; interacting parameters (e.g.
   `INITIAL_PERIOD` and `CANDIDATE_SET_TYPE` in LKH, known from `r1sched` to interact — `p1_nn`
   is much worse than `p3_nn`) are learned slowly.
2. **Gamma cap**: the cap `min(…, gamma_cap)` means with very few trials the "good" group stays
   tiny, and the estimator is noisy; at `n < 20` it is random search.
3. **Forgetting**: `LF = 25` assumes the loss landscape is static; with a *seeded* deterministic LKH an
   old evaluation is still valid, so forgetting throws away information.

## 7. TSP sub-problem match

`BUDGET`: allocate configuration evaluations. Nothing geometric.

## 8. Transfer: whole algorithm or mechanism only

`whole` as a dependency (it is a loop); `mechanism` (the forgetting weights and the √n cap) as an
ingredient for the mid-run switcher in `K6-B10-003`.

## 9. Target instance families

Any. It is the *cheapest* configurator when the config space is ≤ ~8 dimensions and conditional —
exactly the shape of LKH's `.par` menu.

## 10. Integration with LKH or our stack

Same adapter as `K6-B10-004`; hyperopt can be used as the sampler `tpe.suggest` unchanged. One
process, one core, no BLAS.

## 11. Expected gain and its source

`[HYP]` Finds a configuration with cost within 200 ppm of a grid-search optimum (over the same
19-config space) using ≤ 40 % of the grid's evaluations. Source: fewer *wasted evaluations*, not
better solving.

## 12. Expected cost

20 startup + N TPE evaluations; at 10 s each and N = 100, ≈ 20 CPU-minutes.

## 13. Minimal falsifiable experiment

| item | value |
|---|---|
| instances | u5k, pcb3038, fnl4461 (dev; the three with the largest r1sched spreads) |
| control | exhaustive evaluation of the same 19 `r1sched` tags (already on disk at 1 s/60 s) |
| budget | 10 s wall per evaluation, 3 seeds |
| threshold | TPE reaches within 200 ppm of the grid optimum with ≤ 50 % of the evaluations |
| cost estimate | ≤ 40 CPU-minutes |
| artifact | `tsp/routes/r6_b10/data/config_tpe.json` |

## 14. Prior TSP attempts

Searched `research/` for "hyperopt", "TPE", "Parzen": none. Prior TSP mega-tunings exist in the
literature as offline grids (`[LIT-UNVERIFIED]`); the repository has the Round-1 grid only.

## 15. Risks and kill criteria

1. Seed noise larger than the parameter effect → TPE chases noise; needs ≥3 seeds.
2. Parameter interaction (candidate-set type × initial period) defeats factorisation → use SMAC's RF
   (K6-B10-004) instead.
3. Budget-fidelity problem (`K6-B10-004` §6) — invalid cells at small budgets.
