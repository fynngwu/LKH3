# H6-B12-003 — Cheap-planner disagreement (a DB-style variance gate) predicts which post-kick windows are worth an exact DP solve with AUC ≥ 0.6

- **Type:** transfer hypothesis
- **Route:** B12
- **Owner:** b12-hpc
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B12-001 (join-ordering tiers / gated exactness), K6-B12-007 (step-wise optimal search + variance estimation), K6-B12-004 (bit-parallel window DP as cost lever)
- **Target module(s):** BUDGET, SUBSOLVE, SELECT
- **Regime:** post-kick tours (u5k, c5k), window size m = 12–16, uniform and weak cuts
- **Priority:** `gain2+match4+maturity3+cheap4+novelty4 − overhead2 − difficulty2 =` **13**

## Statement

On the kick-control segments of `research/notes/r2-block-lns.md` (2 kicked u5k tours),
a gate built from two cheap, differently-tuned local searches of the same window
(2-opt-only vs 3-opt-only, or two different start cities) predicts "window is improvable by
exact DP" with **AUC ≥ 0.6**, so that exact DP can be skipped on enough windows to cut
exact-window CPU by ≥ 50 % while losing ≤ 40 ppm of the gain the full solve would find.

## Mechanism

The database lesson (K6-B12-001, K6-B12-007) is that exact search is only worth its
planning cost when cheap plans *disagree*; the disagreement is a free estimate of the
landscape's structure. In a tour window, "cheap planners" are two different local
searches restricted to the window; when they return the same cost, the window's internal
ordering space is flat for that neighbourhood scale and the exact DP (cost
`w(w−1)2^{w−2}`) will almost surely find nothing (which is the r2 finding, 0/9 571 on
mature tours). When they disagree, an exact solve has something to arbitrate. The bound
that makes it safe: the gate is a *filter*, never a replacement; the control is
solve-everything, so the gate can only save CPU, and its quality loss is the windows it
filters out that would have improved.

## Prediction (pre-registered)

Metrics: (a) AUC of the gate score for "improvable" on kicked tours (where positives
exist, 0.28–0.47 % of windows in r2's control); (b) `ms/window` saved × skip fraction;
(c) ppm lost relative to solve-everything. Direction: (a) ≥ 0.6; (b) ≥ 50 % CPU saved;
(c) ≤ 40 ppm loss on the kicked tours. Unit: per-window within one pass, post-kick.
Written before the experiment; do not edit.

## Falsification condition

AUC < 0.6 (no signal) **or** the gate saves < 30 % of exact-window CPU at ≤ 40 ppm
quality loss; either outcome retires the gate to "always solve mature windows / never
solve mature windows", which is the pre-existing binary policy.

## Known blockers from Rounds 1–5

- `E5-A5-001` / `r2-block-lns.md`: on **mature** tours there are no positives at all —
  the gate is undefined there and the honest prediction is that it fires on ~0 % of
  mature windows. The hypothesis is therefore restricted to kicked pipelines.
- `research/notes/r1-anytime-scheduling.md` P3: cheaper sub-solves did not buy quality.
  This gate is a *cost* mechanism; its value is only realised if the saved CPU buys
  trials, which is untested. State this as the second-order risk.
- `mathtools/local.py` integrity alarms H and I (`domains/PRIOR_COVERAGE.md`):
  `three_opt` misses 10–18 % of the radius-3 neighbourhood and `or_opt` can return the
  input tour — the cheap planners used by the gate **inherit** these defects; the gate
  must filter `result == T` and may not claim completeness.
- `K6-B12-001 §11`: quality gain is bounded by 0 ppm on mature tours; this hypothesis
  must not be written as a quality claim.

## Minimal experiment

| item | value |
|---|---|
| instances | u5k 60 s tour (seed 1) + kicked variants, kick seed 7 (existing artifacts) |
| control | solve-everything (`blocklns m=14`, current behaviour) |
| budget | 0 LKH seconds; ≤ 10 CPU-min of `blocklns` + cheap planners |
| seeds | 2 kicks × 2 cut rules |
| success threshold | AUC ≥ 0.6 on improvable windows; ≥ 50 % CPU saved at ≤ 40 ppm loss |
| cost estimate | ≤ 10 CPU-min, memory < 100 MB |
| artifact path | `tsp/routes/r6_b12/` |

## Expected payoff if true

Turns the `k ≤ 16` exact-DP horizon (`coarsen.py:668`) from a fixed constant into a
measured rule, and — combined with K6-B12-004's layer-swept DP (4× less memory, w = 20 in
≤ 2 MB) — makes exact window optimisation affordable *where it matters* (post-kick). It
does not create a quality gain by itself; it makes the cost of exactness match the
evidence that exactness rarely pays.

## Kill criteria

1. No positives or too few positives to estimate AUC (restrict to kicked tours; if even
   there the count is < 30, stop).
2. Gate AUC ∈ [0.5, 0.6) on two independent kick sets.
3. The cheap planners' known defects (alarms H, I) dominate the disagreement signal.

## Dependencies and links

- Depends on `tsp/solvers/blocklns/` artifacts and `tsp/mathtools/local.py` (with alarms H/I).
- Complements K6-B12-004 (cost) and K6-B12-010 (cross-version catalogue).
- Competes with H6-B2-001 (partition choice for coarse solving) on the same DECOMP/BUDGET
  rows of the S2 matrix.
