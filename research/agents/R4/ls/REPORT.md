# R4-LS lab report — search landscape, dynamics, state features

Route LS. Opened 2026-12-02 17:4x Asia/Shanghai. Charter: `research/RESEARCH_PROMPT_ROUND4.md`.
Method family: MF-06 (landscape/long-run control).

## Question

Is there a **computable state descriptor** of an LKH / near-optimal local search, at
1–30 s on n = 300…5000, that predicts something a solver can act on
— will the next trial improve, has the run found its final best, is the current
best a good basin, how far is best from the achievable plateau — **beyond simple
time-based predictors**? And does acting on it improve real performance under a
*frozen* control?

## Inherited negatives (not to be repeated)

* stall-detection + restart at 60 s, n≈1k: no gain (M-F, MF-00e).
* trial-budget scheduling: no gain (R1, MF-00a).
* improvement stops by T/2 in every measured run (M-b/M-c refuted, M-a record
  process survived).

## Plan

1. Instrument LKH (copy-patch build under `vendor/builds/r4-src-ls`, defaults
   off) to emit per-trial records: trial index, wall time, cost after trial,
   kick type/strength if visible. Real dev instances, primary budgets from
   `suites.json` (2 s, 10 s — then 5 s / 30 s), several seeds.
2. State features: elapsed fraction (control), time, trial index, improvement
   rate windows, log-log slope of best-vs-time, plateau distance (LKH long-run
   estimate, offline), distinct-outcome count, kick-loss distribution, Δbest
   autocorrelation, repeat detection. Classifier "will any future trial beat the
   current best?" with leave-one-instance-out CV, AUC vs **elapsed-time-only
   baseline**. Then regression of remaining improvement.
3. Control only if step 2 beats time baseline; pre-register with the Lead, give
   a manifest.
4. Distribution of the last-improvement time fraction (takes on the M-F claim).

## Pre-registered experiments

(none yet — see below when planning; every experiment gets one prediction, a
direction, a regime, and a ≥100 ppm relevance bar for solver claims)

## Log

* 17:40 reading charter, method registry, evaluation README/suites.
