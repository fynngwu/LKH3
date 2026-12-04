# K6-B9-009 — Sequential Monte Carlo / particle filters for anytime best-of-budget estimation

- **Domain:** probability / sequential Monte Carlo
- **Route:** B9
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** research-frontier
- **Modules:** BUDGET, RESTART
- **Scores:** gain=2 match=3 scope=3 overhead=3 difficulty=4 maturity=3 novelty=4 cheap=3 → priority=7
- **Sources:**
  - <https://arxiv.org/abs/1508.05647> §II.A and §IV.A — PA *is* the SMC instance this record generalises (weights, residual sampling, R/ρ_f, R/ρ_s, R/ρ_t); the free-energy estimator is the normaliser Q(β,β') `[LIT]`.
  - <https://arxiv.org/abs/2305.19994> — resampling schemes isolated from the rest (abstract).

## 1. Origin problem and history
Particle filters track a posterior over hidden state with reweighting; in optimisation the same machinery produces an *estimate of the distribution of outcomes* rather than a single path. PA is the specialised SMC for annealed targets `[LIT]` (above). The distinctive TSP-relevant product is an **anytime estimate of the best-of-budget distribution**: given R reweighted partial runs, what is the probability that a run of length T would beat the incumbent?

## 2. Core mechanism and data structure
Particles = (tour, trial count). Weight = likelihood of the observed record under a model of record arrivals (the programme's own hazard model, `D-MF-001`/`C-MF-003`, is the only calibrated one). Resample when the effective sample size falls below R/2. Output: the weighted empirical distribution of costs, and a quantile estimate at the budget. Data: R costs plus weights; O(R).

## 3. Why it wins
*[HYP]* The expected-value case is weak: SMC gives an estimate, not a tour, so its only route to a solver gain is via **budget allocation** — stop the run that has the lowest probability of winning and spend its remaining budget on the leader. That is a `BUDGET` mechanic, and it is decidable offline from existing trial logs before any new run.

## 4. Complexity
O(R) per reweighting; the particle cost is the trials. Memory O(R·n).

## 5. Implementations
No SMC-for-TSP implementation was found or verified; the PA literature is the reference. `tsp/routes/mf_info/src/` has the hazard model that this record's likelihood would have to use (cited; not modified).

## 6. Preconditions and known limitations
1. The hazard model must be validated out-of-sample for the family at hand; `C-MF-003` shows that age adds little over the trial index, so the likelihood is coarse.
2. The particles must be exchangeable within a run and not across restarts (`T-MF-001`'s scope).
3. Early stopping of the "loser" particles is only legitimate if the budget is genuinely per-run (LKH `RUNS` with `Time` is per run).

## 7. TSP sub-problem match
BUDGET, RESTART. Computes: per-run stopping probabilities.

## 8. Transfer: whole algorithm or mechanism only
**analogue-only** for the SMC; **mechanism** for the "ESS-driven reallocation" rule.

## 9. Target instance families
Multi-run anytime settings at n 1k–5k.

## 10. Integration with LKH or our stack
Wrapper over K runs; requires per-trial streams (the instrument exists: `E-MF-003`).

## 11. Expected gain and its source
*[HYP]* 0–0.2 % via stopping losers early.

## 12. Expected cost
O(R) bookkeeping; the saved budget is the gain, the estimation error is the cost.

## 13. Minimal falsifiable experiment
| item | value |
|---|---|
| instances | existing logs only |
| control | fixed equal budgets |
| treatment | offline replay: stop a run when its estimated win probability < 0.02, reallocate |
| budget | replayed |
| seeds | existing |
| success threshold | replayed mean best-of-budget improves ≥ 0.2 % under the same total trials |
| cost | ≤ 5 CPU-min (offline) |
| artifact | `tsp/routes/r6_b9/smc/` |

## 14. Prior TSP attempts
None found. The nearest in-programme object is the hazard/restart line (`mf-inf`), which measured prediction, not allocation. **Not the same line:** it allocates budgets, which the closed lines did not.

## 15. Risks and kill criteria
1. Replay shows no win-probability separation before the run ends → the rule cannot fire usefully; close.
2. The hazard model is miscalibrated for the family → the estimate is noise; close.
3. Multi-run settings are not part of the program's main comparison protocol → gains unmeasurable at the programme's budget semantics.
