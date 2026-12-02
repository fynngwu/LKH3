# D-MF-004 — Predictive state, record clocks, and edge defect

- **Type:** Definition
- **Route:** M-F
- **Owner:** route-mf; Round 3 correction by MF
- **Date:** 2026-12-01; corrected 2026-12-02
- **Status:** definition (corrected)
- **Strength:** speculative (solver-state hypotheses not established)
- **Provenance:** [REDISCOVERED] Standard predictive information, record clocks and fixed-cardinality edge distance.
- **Review:** unreviewed
- **Dependencies:** D-MF-001, D-MF-002, L-MF-001, L-MF-002, E-MF-008, T-MF-001.

## Statement

1. **Clocks.** Trial index `t`, strict record indicator `I_t`, incumbent `B_{t−1}`, and predictable age `w_t` from D-MF-001 are separate variables. An age-zero event is not automatic, and strict records can occur after many non-events. A positive gap label `w+1` is permissible.
2. **Predictive information vs sufficient state.** Define a sampling law of runs and fixed eligible trial indices, with outcome `Y=I_t`, baseline `Z=t` or `(t,B_{t−1})`, and proposed feature `S` determined by information available before the trial. `S` carries predictive record information beyond `Z` if the Bayes-optimal expected Bernoulli negative log-loss strictly decreases on observing `S`. The decrease is `H(Y|Z)−H(Y|Z,S)=I(Y;S|Z)`. Sufficiency for the full history is a stronger and different claim: `P(Y=1|full past)=P(Y=1|Z,S)` almost surely under that sampling law. Fitted model comparisons test the frozen model classes, not either population equality. Define risk population and horizon before comparing.
3. **Record clocks.** Index hazard, wait from the current incumbent, rank/ordinal of a record and chronological gap are not interchangeable. L-MF-002 is the finite/IID and atomless baseline; T-MF-001 addresses an order diagnostic under ties/stopping. A power-law probability fit on a finite window is not a model for all future increments or gain scales.
4. **Defect.** For tours `A,B` represented by n-element undirected edge sets, `δ(A,B)=|A△B|/2=n−|A∩B|`. Independent uniform tours on the complete simple graph have `Eδ=n−2n/(n−1)` (an expectation only). It counts missing edges in one tour, not a minimum number of k-opt moves or a barrier. Tour cost distance and defect need not order tours alike.

## Assumptions

For 1–3, the observation law and t-index eligibility are part of the estimand, including whether t=1 or a fixed warm-up is excluded. No trial independence is presumed outside the IID null. For 4, equal n and undirected edge-set representation; no geometric assumption.

## Motivation

A predictive state is useful only if it improves a properly controlled held-out forecast, and prediction still does not establish a control effect. Do not use future records or reference optima as features in evaluated search.

## Derivation

For each conditioning value, the optimal log score uses its true conditional Bernoulli probability: any other forecast incurs conditional entropy plus its KL regret, nonnegative by Gibbs' inequality. Subtraction gives the stated conditional mutual information. See L-MF-001 for defect expectations and L-MF-002 for the distinct clock laws.

## Evidence

E-MF-008 repairs the old age/gain comparisons; no nested age or cost-state test has yet been validated. E-MF-006 retained defect evidence is geometric and cell-scoped.

## Counterexamples

Even iid trials have a history-conditional incumbent hazard (L-MF-002), and mixing incumbents can make age informative without a changing trial-cost law. Equal-length tours can have positive defect; no lower bound `n−2` on every pair follows from the uniform expectation.

## Status

Corrected definition 2026-12-02; predictive equality and sufficiency are open for LKH.

## Dependencies

D-MF-001 (causal clocks), D-MF-002 and L-MF-001 (defect/null), L-MF-002 and T-MF-001 (record laws), E-MF-008 (empirical limits).

## Implications

Compare genuinely nested `t → (t,w)`, then `(t,B_{t−1}) → (t,B_{t−1},w)`, with matched regularization, whole-run holdouts, and distinct instances. Prefer an already observed relative incumbent change (e.g. versus the first trial) to ex post gap to best known. Do not identify either improved forecasts or no detectable improvement with a restart effect.

## Open Questions

Freeze the feature/normalization, prediction target and a NLL contrast on development and validation; future independent split in T-MF-001/E-MF-008. Identify at which horizons informative stopping prevents cost-only replay.

## Correction history

- 2026-12-02: “`w_t = 0` iff `I_t = 1`” leaked the outcome; “a constant true hazard appears as a *declining* `h(G)`” under a shift was false. Corrected in [E-MF-008](<../empirical-findings/E-MF-008-heldout-score-and-gain-reaudit.md>). From “Equivalently … a Poisson process with rate `λ(t) ≈ θ / t` and expected waiting time `∝ t`” neither equivalence nor unrestricted finite expectation follows; [L-MF-002](<../lemmas/L-MF-002-iid-strict-records-and-gains.md>) replaces the claim. “two random tours are at distance ≥ n − 2” was an expectation promoted to a pointwise bound with the wrong constant; “`k`-opt distance (`2δ`)” was a symmetric-difference size, not a move-count identity. Use [L-MF-001](<../lemmas/L-MF-001-occupation-entropy-and-overlap.md>) for the corrected null and E-MF-008 for the measured defect scope.

## Review Notes

Pending V; no proof claim about LKH state sufficiency.
