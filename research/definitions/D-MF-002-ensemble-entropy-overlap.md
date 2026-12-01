# D-MF-002 — Edge-occupation ensemble entropy, effective solution count, replica overlap

- **Type:** Definition
- **Route:** M-F
- **Owner:** math-inf
- **Date:** 2026-12-01
- **Status:** n/a (definition; estimators used in C-MF-002, E-MF-001)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] combinations of standard objects: edge-occupation entropy and Hamming/replica overlap are classical statistical-physics devices for solution ensembles (classical, source to locate); the normalisation N_eff=exp(H/n) for tours and the null model below are stated here explicitly.
- **Review:** unreviewed
- **Dependencies:** none

## Statement
Let A = {T_1,…,T_K} be tours on the same n-node instance; identify a tour with its undirected edge set, |T_k| = n.
- **occupation probability** p_e = (1/K) Σ_k 1[e ∈ T_k];  Σ_e p_e = n.
- **edge-occupation entropy** H(A) = −Σ_{e:p_e>0} p_e log p_e  (0 ≤ H ≤ n log K).
- **effective number of solutions** N_eff(A) = exp(H/n) (∈ [1, K]; =K if all tours edge-disjoint, =1 if all identical).
- **replica overlap** q(T_a,T_b) = |T_a ∩ T_b| / n ∈ [0,1]; overlap distribution P(q) over the C(K,2) unordered pairs.
- **random-tour null** E[|T_a∩T_b|] = C(n,2)(2/n)^2 = 2(n−1)/n, so q_null = 2(n−1)/n² ≈ 2/n for independent uniform random tours.
Estimators are plug-in; uncertainty by bootstrap over tours (resample K tours with replacement) or over instance seeds.

## Assumptions
Symmetric TSP; tours as edge sets (orientation/rotation ignored); ensemble members independently generated (different seeds); Euclidean instances in experiments.

## Motivation
Provides scalar "diversity"/"backbone" statistics for elite populations, and a natural predictive-potential candidate for search control: if the ensemble collapses (N_eff→1) while still improving, diversity has no predictive value; if diversity predicts future improvement, it can control restarts/recombination.

## Derivation
Plug-in estimator of discrete distribution over edge-occupation; N_eff normalises entropy by per-tour edge count n so that N_eff is comparable across n and K. Null expectation computed above (linearity of expectation). No theorem claimed.

## Evidence
E-MF-001: pcb3038 K=4 → q̄=0.970, N_eff=1.034; u1k K=8, pr1002 K=8 → all tours identical (N_eff=1). Raw: tsp/routes/mf_info/data/tours/**, analysis tsp/routes/mf_info/data/analysis_quick.json.

## Counterexamples
None applicable (definition).

## Status
Definition fixed 2026-12-01. **Correction 2026-12-01 (E-MF-004):** `H` is a
*marginal* proxy, not the joint entropy of the solution set. On exact ensembles
(uniform on m tours) the true joint entropy is `log m` and
`H ≥ log m` (subadditivity), so `N_eff = m^{H/(n log m)} ≤ m`: N_eff can never
exceed the number of distinct solutions and is measured at **0.25–0.74 × m**
(n ≤ 12, 21 exact rows, M-C artifacts). "N_eff = number of effectively distinct
solutions" must be read as a *lower* effective count normalised by the
edge-occupation marginal, and is vacuous (0/1) whenever the solution set is a
single tour. See E-MF-004 for the bounds and the measurements.

## Dependencies
None.

## Implications
* N_eff is a candidate state variable for stopping/restart/recombination decisions only if it predicts future improvements; E-MF-001's ensembles are too small/degenerate to decide this.
* P(q) shape distinguishes a "single pure state" (concentrated overlap) from a fragmented landscape; on the measured instances only concentration was observed.

## Open Questions
1. Does N_eff(A_t) of a running elite set predict improvements over (t, t+Δ] out-of-sample?
2. Is P(q) unimodal for ensembles of *sub-optimal* tours of genuinely different quality (e.g. u5k at short budgets)?

## Review Notes
—
