# H6-B4-003 — A trust-region adaptation of LKH's perturbation *strength* (radius from predicted-vs-achieved gain ratio) reduces trials-to-target on n ≥ 5k

- **Type:** transfer hypothesis
- **Route:** B4
- **Owner:** b4-multiscale2
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B4-012 (stochastic trust region), K6-B4-009 (forcing-term controller)
- **Target module(s):** PERTURB, BUDGET, RESTART
- **Regime:** dev instances at n ≥ 5k (`c5k`, `m5k`, `fnl4461` or a TSPLIB dev instance at similar size), equal wall budget, 5 seeds
- **Priority:** gain 4 + match 3 + maturity 3 + cheap 4 + novelty 5 − overhead 1 − difficulty 3 = **15**

## Statement
Replacing LKH's fixed perturbation-strength schedule with a trust-region controller — radius
= number of edges/segments a kick touches, accept/grow/shrink driven by the ratio of
achieved to predicted gain, predicted gain taken from LKH's lacing-α estimate — reduces
trials-to-target by ≥ 1 % on n ≥ 5k dev instances, **provided** the correlation between
predicted and achieved k-opt gain on the trial log exceeds 0.2.

## Mechanism
Trust-region methods stay cheap under noise because the ratio test needs only a
*probabilistically correct* comparison, not an accurate model (1609.07428: accuracy
adjusted dynamically, no variance restriction). LKH's trial outcomes are deterministic per
trial, so the "noise" is in the *prediction*, not the measurement: lacing-α predicts a
trial's gain; the trial reports the achieved gain. The controller's radius is the
perturbation's spatial extent — the variable that decides whether a kick lands inside or
outside the incumbent's basin. Robustness comes from the accept/shrink asymmetry.

## Prediction (pre-registered)
Step 0 (decisive, cheap): Spearman correlation between predicted and achieved gain of
k-opt trials on the `R4_TRIAL_FILE` stream ≥ 0.2. Step 1: median trials-to-target reduction
1–5 % on three instances; ≥ 1 % on at least two.

## Falsification condition
Correlation below 0.2 kills the mechanism (ratio test is noise); or median reduction < 1 %
with sign test p > 0.05; or the controller is within 1 % of a tuned constant radius.

## Known blockers from Rounds 1–5
- Standing negative "stall-triggered restarts" and "time-budget scheduling of LKH trials"
  (`PRIOR_COVERAGE.md` §0.7). This hypothesis changes the *perturbation strength*, not the
  restart trigger and not the time budget; that distinction is the hypothesis's burden of
  proof (step 1 must beat *both* the default and a constant-tuned radius).
- `E5-A7-002` zero-gain-exit control must be identical in both arms.

## Minimal experiment
| item | value |
|---|---|
| instances | `c5k`, `m5k`, one TSPLIB dev n≈4–6k |
| control | LKH default perturbation parameters, same seeds/budget |
| budget | equal wall seconds |
| seeds | 5 |
| success threshold | ≥ 1 % median trials-to-target, ≥ 2/3 instances |
| cost estimate | ≤ 60 CPU-min; step 0 ≤ 5 CPU-min on existing logs |
| artifact path | `tsp/routes/r6_b4/` |

## Expected payoff if true
An adaptive perturbation policy that is theoretically grounded (bounded expected wasted
trials) and orthogonal to tour-quality techniques; composable with H6-B4-001 (allocator
decides *where*, this decides *how far*).

## Kill criteria
Low predictor correlation; no gain over tuned constant; gain only at n where seeds are too
few.

## Dependencies and links
Competes with H6-B4-001 for the same trial economy; they should be run as separate arms
before combining. Needs the S1 taxonomy only for instance choice.
