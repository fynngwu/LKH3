# H6-B9-001 — Resampling a small LKH restart stack at a fixed trial budget reduces the variance of the best-of-population by ≥5 % without hurting the mean

- **Type:** transfer hypothesis
- **Route:** B9
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B9-001 (PA), K6-B9-014 (R_eff reporting), K6-B9-005 (null protocol)
- **Target module(s):** RESTART, BUDGET, GLOBAL, PERTURB
- **Regime:** EUC_2D dev instances u1k / c1k / g1k, 240-trial budget per seed, 20 seeds, no kicks, `MAX_TRIALS=S` segments
- **Priority:** gain=4 match=4 maturity=4 cheap=4 novelty=5 overhead=3 difficulty=4 → 4+4+4+4+5−3−4 = **14**

## Statement
With R = 8 replicas run for 3 LKH trials per annealing step over 10 steps (240 trials total per seed) and residual resampling on the incumbent lengths between steps (plus the pull-back at a new-unique-optimum event), the **variance over 20 paired seeds of the best-of-population cost** is at least 5 % lower than for 10 independent 240/10 = 24-trial LKH runs, while the **mean** best-of-population is not worse by more than 0.1 %; this must hold on at least 2 of the 3 dev instances.

## Mechanism
Independent restarts are an iid estimator: their variance is fixed by the budget. PA's resampling concentrates trials on the replicas that survive the ladder (weights ∝ e^{−Δβ c_j}), and its effective sample size R/ρ_f is the mechanism's quantity `[LIT]` 1508.05647 §IV.A: statistical error ~ R^{-1/2} with R the *effective* number of independent families. The TSP-specific half is the pull-back: at the moment LKH trials produce a new unique local optimum, the event carries structure the other replicas have not found, and copying it into lagging replicas is exactly the "differential reproduction" of PA at a structure-revealing time. Invariant claimed: the final population's family size ρ_f < 1 while its best is ≥ the iid best's mean. If ρ_f → 1 at the first step, the mechanism is vacuous.

## Prediction (pre-registered)
Metric: Var_s(best-of-population_s) and mean_s(best-of-population_s) over 20 paired seeds, per instance.
Direction: Var lower, mean not worse. Magnitude bracket: variance reduction 5–20 %; mean improvement 0.0–1.5 ppm (i.e. likely 0). Comparison unit: per-instance paired (same seeds), paired bootstrap for the difference.

## Falsification condition
Variance reduction < 5 % on all three instances, **or** mean worse by > 0.1 % on any instance, **or** R_eff = R/ρ_f ≤ 1.0 at the end of the schedule on ≥ 2/3 instances (collapse). Any of these kills the hypothesis in this form.

## Known blockers from Rounds 1–5
- **EAX** (`tsp/baselines/eax/`, measured): a population method already loses to LKH at equal quality and costs O(n²) memory. *Why this is not EAX:* EAX's operator is crossover — a new individual from two parents; the best individual is never *replaced by a weighted copy of another*, which is the only thing PA adds. EAX's measured failure mode (init charged to the clock; u5000 DNF at 5 s) is avoided by construction: a replica here is an LKH run, which needs no O(n²) matrix.
- **MT-EAX 2026** `[LIT]` (preprint, arXiv comment "Plan not to publish"): at a strict compute budget, population *scaling* is negative ("population starvation"); the positive result (generation scaling) "is fully eroded by generation 200". *Implication:* if the mechanism only redistributes the same search effort, it will be eroded too; the hypothesis is therefore about the **variance**, a quantity MT-EAX did not measure, and is falsified if no variance reduction at fixed mean exists.
- **C-MF-002**: at 30 s LKH's ensemble is one tour; a population has nothing to resample there. *Implication:* the budget is deliberately short (240 trials), where C-MF-002's regime is not yet degenerate.
- **E5-A7-002 / probe**: the operator comparison at n≤9 is degenerate. *Implication:* the pull-back must be measured at n≥1000; this hypothesis does not use the n≤9 ordering as evidence.

## Minimal experiment
| item | value |
|---|---|
| instances | u1k, c1k, g1k (dev only) |
| control | 10 independent LKH runs × 24 trials each = 240 trials, no resampling, no pull-back |
| budget | 240 trials per seed, `Time_LIMIT` inert, `MAX_TRIALS=24` per run, `STOP_AT_OPTIMUM=NO` |
| seeds | 20 paired |
| success threshold | see Falsification: Var reduction ≥ 5 % and mean not worse by > 0.1 % on ≥ 2/3 instances |
| cost estimate | ≤ 40 CPU-min; memory R·n ints + LKH state |
| artifact path | `tsp/routes/r6_b9/pa/` |

## Expected payoff if true
A restart-budget mechanic that LKH lacks entirely (it has no variance control), applicable to every multi-run anytime protocol, and the first population mechanism in this programme whose success criterion is not "beats LKH on one cell" but "organises the same trials better". If false, it closes the population line *on mechanism grounds* (variance), not on EAX's stalling grounds, which is a sharper negative than EAX reproduces.

## Kill criteria
1. R_eff ≤ 1 after two steps (collapse).
2. No variance reduction at any R ∈ {4, 8, 16} on any instance (the mechanism is family-size-limited, not schedule-limited).
3. The pull-back cannot be implemented without changing LKH trial semantics (then the prototype is iid restarts and is void).

## Dependencies and links
Competes with H6-B9-002 (both decide whether the restart stack is worth organising); composes with K6-B9-014 (R_eff reporting) and K6-B9-005 (null for the variance comparison); populates S2's matrix row RESTART×BUDGET.
