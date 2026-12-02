# D-MF-001 — Trial-indexed improvement process and its discrete hazard

- **Type:** Definition
- **Route:** M-F
- **Owner:** math-inf; Round 3 correction by MF
- **Date:** 2026-12-01; corrected 2026-12-02
- **Status:** definition (corrected)
- **Strength:** speculative (no solver-law claim)
- **Provenance:** [REDISCOVERED] Standard discrete survival and strict records, applied to the trial instrument.
- **Review:** unreviewed
- **Dependencies:** E-MF-007 (complete trace gate), D-MF-004 (prediction), L-MF-002 (iid null), T-MF-001 (stopping).

## Statement

Fix an instance and protocol. `X_t` is the t-th full trial's returned scalar cost; `B₀=+∞`, `B_t=min_{s≤t}X_s`, and `I_t=1[X_t<B_{t−1}]` is a *strict* record. `I_1=1` for a finite first cost, by definition. Define the last record **strictly before** `t` as `τ<t`. The consecutive no-event age `w_t` uses only the history through `t−1`: `w_1=0`, `w_{t+1}=0` if `I_t=1` and `w_t+1` if `I_t=0`. The positive gap `G_t=t−τ=w_t+1` after any record is an alternative label; neither feature is updated using `I_t` until the next trial.

Distinguish marginal record rate `P(I_t=1)` (latent fixed trial horizon), the history-conditional hazard `P(I_t=1|F_{t−1})`, and observed risk-set hazard `P(I_t=1|T≥t, Z_t)` for a specified predictable feature `Z_t` and observed prefix length `T`. Pooling across trial-index or age bins reports events divided by observed at-risk visits in that bin. Each completed non-event contributes a zero; after the last observed trial there are no risk visits or labels.

## Assumptions

A well-defined scalar trial cost and ordered observations. For inferences about a fixed trial schedule, use a common verified fixed horizon or justify observation independent of the current outcome *conditional on the relevant history/covariates*, with sufficient at-risk support and standardization to the target covariate law for marginal claims. Outcome-dependent entry, wall durations or caps, and fewer than T logged completions require separate treatment. If all risk sets are observed consistently, proportions estimate the corresponding mixture of observed risk sets; assume independent run units for run-resampling uncertainty, not independent within-run trials.

## Motivation

Separate risk sets, trial index, within-run state, and stop selection. A gap pattern by itself does not establish causal restart benefit.

## Derivation

The age recurrence defines a predictable statistic. A one-unit reindex preserves a hazard's values; bins and censoring can change *estimates*. Treating a realized complete-case stop as an independent horizon without checking the selection rule can change the target. L-MF-002 derives iid clock laws and T-MF-001 gives exact conditions for a conditional order diagnostic. Geometric waiting applies on the relevant conditional law with a constant survival hazard, not to an arbitrary pooled collection of gaps.

## Evidence

Use E-MF-007's checks for counts, ordered ordinals, record flags and stopping; E-MF-008 independently reads 40 verified complete archived runs. The block-1 trace/hazard evidence in E-MF-001 is withdrawn; raw provenance of that historical derived table is incomplete.

## Counterexamples

L-MF-002 gives aging by incumbent mixing even with iid costs, and T-MF-001 gives a bounded iid example where stopping corrupts an unconditional permutation test.

## Status

Corrected definition, 2026-12-02; no inferred law of LKH or restart policy.

## Dependencies

D-MF-004 for predictive comparisons; E-MF-007 for parser scope; L-MF-002 and T-MF-001 for null models.

## Implications

Use causal features and predefine which hazard is scored. A cutoff before trial t cannot be logged as a trial-level non-event. A wall-clock or threshold monitor is not a random fixed trial budget.

## Open Questions

Measure held-out state information conditional on both trial index and already-observed incumbent cost; first verify the fixed-horizon observation gate.

## Correction history

- 2026-12-02: Old `“G_t = t − τ_last(t)”` did not specify strict pre-trial timing and was subsequently used after updating on `I_t`; use the predictable feature above and [E-MF-008](<../empirical-findings/E-MF-008-heldout-score-and-gain-reaudit.md>). “consistency … follows from the standard product-limit argument” omitted the censoring/target assumptions; see [T-MF-001](<../theorems/T-MF-001-tie-and-stopping-aware-record-order-test.md>). “under a geometric (memoryless) waiting time no restart policy can beat the trivial one” overgeneralized beyond a fixed stochastic law/objective; no control claim retained.

## Review Notes

Pending V.
