# C-MF-001 — The LKH improvement hazard is non-stationary but carries held-out predictive value

> **Round 3 disposition (2026-12-02):** Prior support for (a)/(b) withdrawn and (c) remains open. The material below is historical, not evidence. [E-MF-007](<../empirical-findings/E-MF-007-lkh-trace-contract-reaudit.md>) and [E-MF-008](<../empirical-findings/E-MF-008-heldout-score-and-gain-reaudit.md>)

- **Type:** Conjecture
- **Route:** M-F
- **Owner:** math-inf
- **Date:** 2026-12-01
- **Status:** conjecture (original evidence withdrawn)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] specific statement; general heavy-tailed/non-stationary run-time phenomena are known in stochastic local search (classical, source to locate).
- **Review:** unreviewed
- **Dependencies:** D-MF-001, E-MF-001

## Statement
Fix an instrument (LKH-3, fixed parameters/config) on a Euclidean TSP instance. For the per-trial improvement process:
(a) the hazard is **not stationary**: h_t(b) decreases with trial index b by at least one order of magnitude over the first ~500 trials;
(b) a trial-index-dependent hazard predicts held-out seeds better than a memoryless constant-hazard model, with mean per-trial log-loss reduction ≥25%;
(c) **conditional on trial index**, the causal waiting-time gap since the last improvement adds little predictive power (hazard is "gap-memoryless given t").
Falsifiable prediction for another instrument/config: (a)+(b) hold on ≥2 instance families; (c) fails if the gap-variable model improves held-out log-loss by >10% over the trial-index model.

## Assumptions
Independent runs (separate seeds/processes); trials as discrete time; instance families Euclidean (uniform, TSPLIB); improvement defined w.r.t. best-so-far trial cost.

## Motivation
Non-stationarity is exploitable (time-dependent effort allocation); gap-memorylessness decides whether "age" is a genuine state variable for search control.

## Derivation
Not proved. Model family: h(t,g)=σ(α_t + β_g) logistic in binned trial index t and causal gap g; compare held-out log-loss of nested models (logistic regression / binned hazards). (a)-(b) are the non-stationarity claim; (c) the conditional independence claim.

## Evidence
E-MF-001: u1k (8 seeds, B=20, 8000 trials): binned trial hazard 0.90, 0.50, 0.17, 0.088, 0.17, 0.054, 0.019, 0.0019, 0.0010, 0.0005 (trial bins 2×-log); pcb3038 (6 seeds, B=30): 0.90, 0.90, 0.83, 0.50, 0.26, 0.10, 0.050, 0.025, 0.0088, 0.010, 0.0029. Held-out (train seeds 1–4, validate 5–8, u1k): per-trial log-loss 0.0342 (constant hazard) vs 0.0167 (trial-index bins) = −51%. (c) is currently **untested**: first-pass gap estimator was a-causal (bug in tsp/routes/mf_info/src/hazard_quick.py); no conclusion.

## Counterexamples
Search for failing instances/configs not completed. No counterexample yet to (a),(b); (c) neither supported nor refuted.

## Status
Numerically supported (a),(b) on 2 dev instances, split-verified; (c) untested. 2026-12-01.

## Dependencies
D-MF-001, E-MF-001.

## Implications
* Time-varying effort policies (restart/perturbation schedules) have a real signal to exploit: hazard declines with time, so early/burst reinforcement or restart thresholds are theoretically motivated; no mechanism derived yet.
* A stationary-hazard assumption would mis-calibrate restart policies by >2× in log-loss terms.

## Open Questions
1. Is the decline driven by trial index or by achieved cost relative to a target (both correlate)? Design: compare h(t) at matched cost-gap levels.
2. Does the decline persist for other local-search instruments (EAX has no per-trial timestamps → needs instrumentation)?

## Review Notes
—

## Correction history

- **2026-12-02.** “Numerically supported (a),(b) on 2 dev instances, split-verified” and “mis-calibrate restart policies by >2×” are withdrawn. The old at-risk and score provenance is not adequate, even though the retained old `gen_traces` literals match these logs. [E-MF-007](<../empirical-findings/E-MF-007-lkh-trace-contract-reaudit.md>) replaces the instrument account and [E-MF-008](<../empirical-findings/E-MF-008-heldout-score-and-gain-reaudit.md>) audit the legacy forecast directions; they do not settle conditional independence in (c).
