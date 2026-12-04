# H6-B4-001 — An a-posteriori *ranking* of tour regions (Dörfler marking on trial outcomes) reallocates perturbation trials and reduces trials-to-target on clustered instances

- **Type:** transfer hypothesis
- **Route:** B4
- **Owner:** b4-multiscale2
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B4-001 (AMR a-posteriori estimator as budget allocator), K6-B4-012 (stochastic trust region as the runtime controller), K6-B4-002 (concentration is the only property needed)
- **Target module(s):** BUDGET (primary), MEMORY (the estimator is state carried between passes)
- **Regime:** TSPLIB generated dev instances: clustered (`c1k`, `c5k`) and mixed (`m5k`), n ≥ 1k, EUC_2D, equal wall budget per arm, 5 seeds
- **Priority:** gain 4 + match 4 + maturity 5 + cheap 5 + novelty 5 − overhead 1 − difficulty 2 = **20**

## Statement
Replacing LKH's uniform perturbation-site draw with a draw proportional to a Dörfler-marked set
of tour segments, where the segment score is the AMR-style min of a *potential* estimate
(segment disagreement with the best neighbouring segments) and a *gradient* estimate (change
of success rate between adjacent segments), reduces trials-to-target by ≥ 2 % on the
clustered dev instances at equal wall time, with ≤ 0.5 % loss nowhere and ≥ 0.5 % on at
least two of three instances.

## Mechanism
The AMR mechanism requires two properties and nothing else: the indicator **concentrates**
(the top-θ set carries a θ fraction of the improvable error — measurable: Dörfler
concentration of the segment score) and is **stable** (the marked set does not flip
between passes). Neither property requires the coarse level to contain an improving move,
which is why this hypothesis does not contradict `E5-A5-001`: the estimator allocates
work, it does not correct. The concentration is measured on the trial stream, so the
first falsification is cheap and happens before any LKH patch.

## Prediction (pre-registered)
Metric: trials to reach the control arm's mean final tour on the same instance and seed
(censoring rule fixed in advance: a trial that never reaches it counts as 1.5× the budget).
Direction: treatment < control. Magnitude: median 2–4 % fewer trials; floor 0.5 %.
Unit: per-instance paired over 5 seeds; sign test.

## Falsification condition
(a) The Dörfler concentration of the segment score on the trial log is below the
concentration of a uniform score by < 10 percentage points (estimator flat), or
(b) median trial reduction < 2 % and sign-test p > 0.05, or
(c) the plain UCB allocator on the same segment statistics is within 1 % of the treatment
(the AMR structure earned nothing beyond a bandit).

## Known blockers from Rounds 1–5
- `PRIOR_COVERAGE.md` §0.7 standing negative: *time-budget scheduling of LKH trials*.
  That closed line schedules **whole trials against a clock**; this one re-weights **where
  inside the instance** trials are spent. Mechanism difference: scheduler object (global
  clock → per-region allocation), not parameters.
- `E5-A5-001`: coarse moves are empty at 2-opt optima. Explicitly **not** relied on here;
  no coarse move is proposed.
- `X5-A5-003`: spectral/energy descriptors mis-rank repair cost. The scores proposed here
  are empirical trial outcomes, not spectral quantities.
- `E5-A7-002`: zero-gain-exit control — the treatment must keep it identical.

## Minimal experiment
| item | value |
|---|---|
| instances | `c1k`, `c5k`, `m5k` (dev split per `tsp/harness.py` SUITE_SPEC) |
| control | identical configuration, uniform perturbation-site draw, same seed stream |
| budget | equal wall seconds per arm per instance |
| seeds | 5 |
| success threshold | median trials-to-target ≥ 2 % lower; ≥ 0.5 % on ≥ 2 of 3 instances |
| cost estimate | ≤ 60 CPU-min, < 300 MB |
| artifact path | `tsp/routes/r6_b4/` |

## Expected payoff if true
A budget module that composes with every other route's technique (any technique that has
a "where" decision can consume the allocator). It would be the first Round-6 transfer that
touches LKH's trial economy without touching tour quality.

## Kill criteria
Flat estimator on two of three instances; no trial gain on `c*`; UCB within 1 %.

## Dependencies and links
Competes with K6-B4-012 (trust-region controller — both adapt where trials go; run as
one arm, not two). Needs the S1 taxonomy to confirm which TSPLIB instances are
"clustered". Populates S2 matrix rows BUDGET × AMR.
