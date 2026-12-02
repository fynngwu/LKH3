# E-MF-001 — Measured improvement hazard (non-stationary) and replica overlap (concentrated) in LKH-3 traces

> **Round 3 disposition (2026-12-02):** Do not cite hazard, at-risk, or score items 1–2/4 below as evidence. Overlap statements use a legacy null. See [E-MF-007](<../empirical-findings/E-MF-007-lkh-trace-contract-reaudit.md>), [E-MF-008](<../empirical-findings/E-MF-008-heldout-score-and-gain-reaudit.md>), [L-MF-001](<../lemmas/L-MF-001-occupation-entropy-and-overlap.md>).

- **Type:** Empirical Finding
- **Route:** M-F
- **Owner:** math-inf
- **Date:** 2026-12-01
- **Status:** numerically-supported (historical item 3 sample descriptions only; 1–2 and timing inference withdrawn)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] measurements in this programme; instruments and hazard/overlap concepts classical (source to locate).
- **Review:** unreviewed
- **Dependencies:** D-MF-001, D-MF-002, C-MF-001, C-MF-002

## Statement
On Euclidean dev instances with LKH-3 as instrument (DELAUNAY candidate set, INITIAL_PERIOD=100, MAX_CANDIDATES=5, RUNS=1, TRACE_LEVEL=2, one process per core, taskset -c13/14):
1. **Trial-index hazard of improvement is strongly non-stationary and decreasing**: u1k (8 seeds, B=20 s, 8000 trials, 41 improvements): h in trial bins (2×-log widths from t=1) = 0.90, 0.50, 0.17, 0.088, 0.17, 0.054, 0.019, 0.0019, 0.0010, 0.0005 (events/at-risk 4/4, 2/4, 1/6, 1/15, 5/29, 3/52, 2/93, 0/137, 0/274, 1/1943). pcb3038 (6 seeds, B=30 s, 3478 trials, 84 improvements): 0.90, 0.90, 0.83, 0.50, 0.26, 0.10, 0.050, 0.025, 0.0088, 0.010, 0.0029. Total decline ≈3 orders of magnitude; no evidence of stationarity.
2. **Held-out predictive value (u1k, train seeds 1–4, validate seeds 5–8, 4000 validation trials / 18 improvements)**: mean per-trial predictive log-loss of the improvement indicator: constant-hazard model 0.0342 nats; trial-index-binned hazard 0.0167 nats (−51%). The non-stationary model generalises across seeds.
3. **Tour ensembles collapse**: pcb3038 K=4 final tours: mean replica overlap q̄=0.9698 (sd 0.0150, range 0.9539–0.9885) vs random-tour null q_null=6.6e-4 (≈1470×); effective number of solutions N_eff=exp(H/n)=1.034. u1k K=8 and pr1002 K=8: all final tours identical (N_eff=1; pr1002 all at known optimum 259045).
4. **Negative/invalid:** first-pass gap-hazard (memorylessness) test used an a-causal gap variable: every improvement is assigned gap 0 by construction, so its apparent held-out log-loss (−4.4) is an artifact; **no claim** about memorylessness in waiting time. pr1002 trace cells stopped at exactly n=1002 trials with optimal cost (wall 1.8 s vs B=20 s) for all seeds — anomaly undiagnosed, data excluded from claims. u5k trace cells were aborted at session handoff (no data).

## Assumptions
LKH-3 search instrument as configured; trials as discrete time (wall-clock rejected because processes share the machine); independent seeds; final-tour ensembles of size K=4–8; Euclidean dev instances only (u1k, pcb3038, pr1002). Confidence: bootstrap over runs not yet added for the hazard curves; the held-out split is the main control (no seed leakage). Effect sizes are large (51% log-loss; 1470× q_null) so not sensitive to load.

## Motivation
Establishes that (i) hazard information is real and time-varying (so time-dependent effort/restart schedules are justified in principle) and (ii) diversity at moderate budgets is essentially zero, constraining diversity-based mechanisms to short-budget/large-n regimes.

## Derivation
Estimators from D-MF-001/D-MF-002; held-out log-loss comparison is the falsification test of C-MF-001 (b).

## Evidence
Code: `tsp/routes/mf_info/src/gen_traces.py` (data generation; plan `plan_traces.json`), `tsp/routes/mf_info/src/hazard_quick.py` (analysis).
Data: `tsp/routes/mf_info/data/logs/haz_u1k/u1k/seed*/solver.log` (8), `data/logs/haz_pcb3038/pcb3038/seed{1..6}/solver.log`, `data/tours/<inst>/haz_*_seed*.tsp`, summary `data/analysis_quick.json`.
Commands: `.venv/bin/python tsp/routes/mf_info/src/gen_traces.py tsp/routes/mf_info/plan_traces.json`; `.venv/bin/python tsp/routes/mf_info/src/hazard_quick.py`.
Instrument parameters and per-run metadata are in each `run.par` / log header; run durations 20–30 s, 2 concurrent processes pinned to cores 13/14.

## Counterexamples
- Degenerate ensembles (u1k/pr1002: all tours identical) do not refute C-MF-002 but show the phenomenon is regime-dependent; the decisive test (u5k short-budget ensemble) is missing.
- A-causal gap estimator (bug, not a counterexample) invalidated the first memorylessness test.

## Status
Numerically supported 2026-12-01; scope dev instances, LKH-3 instrument, one config, K≤8, no bootstrap CI on hazard yet. Numerical support is not proof.

## Dependencies
D-MF-001, D-MF-002; supports C-MF-001, C-MF-002.

## Implications
* Improvement hazard is predictable out-of-sample from trial index alone: a time-varying allocation/restart schedule has measurable signal (contrast with R1's negative anytime-scheduling result, which showed *quality* insensitivity at u5k B=60 — different quantity: hazard, not cost).
* Ensemble diversity at moderate budgets is near-zero (N_eff≈1) → diversity-based control must target short budgets/large n.
* An unexplained early-stop anomaly (pr1002 at exactly n trials) is an instrument caveat.

## Open Questions
1. Fix causal waiting-time estimator; is hazard memoryless given trial index? (decisive, ~30 min).
2. Does ensemble diversity at u5k B=5 (K=16) predict improvements over the following trials out-of-sample?
3. Does the hazard decline follow a parametric law (e.g. h(t) ∝ t^{-α}) across instances/families? (tail exponent tie-in)

## Review Notes
—

## Correction history

- **2026-12-02.** “Total decline ≈3 orders of magnitude” and “0.0342 nats; trial-index-binned hazard 0.0167 nats (−51%)” are withdrawn; derived denominator/provenance is unresolved. “apparent held-out log-loss (−4.4)” used same-trial leakage and is not NLL. “anomaly undiagnosed” is not evidence of an anomalous early stop at the configured/default trial cap. [E-MF-007](<../empirical-findings/E-MF-007-lkh-trace-contract-reaudit.md>) and [E-MF-008](<../empirical-findings/E-MF-008-heldout-score-and-gain-reaudit.md>) replace the instrument and score interpretation without reinstating the old tables; “effective number of solutions” needs the proxy/empirical-law caveats and corrected overlap null in [L-MF-001](<../lemmas/L-MF-001-occupation-entropy-and-overlap.md>).
