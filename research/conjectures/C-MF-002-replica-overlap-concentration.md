# C-MF-002 — Replica overlap concentrates far above the random-tour null (backbone concentration)

> **Round 3 disposition (2026-12-02):** (a)/(b) are not established beyond sample descriptions; (c) is not a support-size interpretation. Use [L-MF-001](<../lemmas/L-MF-001-occupation-entropy-and-overlap.md>) and [E-MF-004](<../empirical-findings/E-MF-004-marginal-vs-joint-entropy.md>).

- **Type:** Conjecture
- **Route:** M-F
- **Owner:** math-inf
- **Date:** 2026-12-01
- **Status:** conjecture (prior null/concentration interpretation withdrawn)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] applies replica-overlap statistics to LKH tour ensembles; overlap/backbone phenomena in TSP heuristics are folklore-adjacent (classical, source to locate).
- **Review:** unreviewed
- **Dependencies:** D-MF-002, E-MF-001, E-MF-004 (correction of part (c))

> **CORRECTION 2026-12-01 (E-MF-004).** Part **(c)** of this conjecture — "N_eff ≪ K" —
> is **not supported as a statement about ensemble diversity**: N_eff = exp(H_marg/n) is a
> *marginal* proxy bounded by the number of distinct tours, and on exact ensembles it
> measures 0.25–0.74 × m (≤ m provably). A perfectly uniform K-member ensemble of distinct
> tours would still report N_eff ≈ K^{0.25…0.74}. Parts (a)/(b) (overlap concentration and
> unimodality vs the random-tour null) are **unaffected** (they use q, not H). The N_eff
> values of E-MF-001 must be read with the E-MF-004 bounds.

## Statement
For independent LKH-3 runs on the same Euclidean instance at the same wall budget, the final-tour ensemble A (K≥4) satisfies:
(a) mean replica overlap q̄ ≫ q_null=2/n (prediction: q̄ ≥ 100·q_null);
(b) P(q) is unimodal and concentrated (coefficient of variation CV(q) < 0.5);
(c) N_eff(A)=exp(H/n) ≪ K (ensemble collapses toward one effective tour).
Falsifiable prediction: on a new instance family (e.g. u5k at B=5, K=16), either (a)-(c) hold, or the ensemble is genuinely multi-state (broad/bimodal P(q), N_eff a sizeable fraction of K).

## Assumptions
Euclidean symmetric TSP; independent runs; equal budget; final best tours (not intermediate elites); K small enough that pairwise statistics are noisy (bootstrap over tours).

## Motivation
Quantifies the "backbone" — if ensembles collapse, diversity-based control is pointless at that budget; if not, diversity is a candidate state variable.

## Derivation
Not proved. Test statistics: q̄, sd, CV, N_eff vs null model of independent uniform random tours (expected q_null=2(n−1)/n²); concentration judged against binomial-type sampling noise of q under the null.

## Evidence
E-MF-001: pcb3038 (n=3038, K=4, B=30 s): q̄=0.9698, sd=0.0150, range [0.9539,0.9885], q_null=6.6e-4 (factor ≈1470), N_eff=1.034, CV=0.0154. u1k (K=8, B=20): all 8 final tours identical (q̄=1, N_eff=1). pr1002 (K=8): all identical optima (degenerate). Raw: tsp/routes/mf_info/data/tours/**, analysis: data/analysis_quick.json.

## Counterexamples
None found, but the u1k/pr1002 cells are degenerate (all tours identical) and therefore weak evidence; the conjecture must be tested where tours actually differ (u5k, K=16, short budget). This is the main open test.

## Status
Numerically supported on pcb3038; degenerate elsewhere. 2026-12-01.

## Dependencies
D-MF-002, E-MF-001.

## Implications
* At moderate budgets LKH ensembles collapse to a near-unique tour (N_eff≈1): flexibility/diversity measures have little room to act there; the interesting regime is short budgets / large n, where tours differ.
* The overlap distribution is a cheap similarity kernel for recombination/restart mechanisms.

## Open Questions
1. How does q̄ decay with budget (B=5 vs 30 vs 60) at u5k?
2. Do low-overlap (outlier) tours have systematically worse cost, i.e. is overlap-information aligned with quality?

## Review Notes
—

## Correction history

- **2026-12-02.** “expected q_null=2(n−1)/n²” and “binomial-type sampling noise” were mis-normalized/unsupported. Use complete-graph iid `2/(n−1)`; distinguish same-tour ties and off-diagonal run-index pairs. The ≥100× criterion is impossible at `n<201`. “A perfectly uniform K-member ensemble of distinct tours would still report N_eff ≈ K^{0.25…0.74}” conflated a ratio, an exponent and the wrong marginal. See [L-MF-001](<../lemmas/L-MF-001-occupation-entropy-and-overlap.md>), [E-MF-004](<../empirical-findings/E-MF-004-marginal-vs-joint-entropy.md>), [E-MF-008](<../empirical-findings/E-MF-008-heldout-score-and-gain-reaudit.md>); no unimodality, general concentration or support inference.
