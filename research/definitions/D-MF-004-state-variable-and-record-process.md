# D-MF-004 — State variable, extensible limit model, and permutation-level defects (the objects needed for the "mechanism" question)

- **Type:** Definition
- **Route:** M-F
- **Owner:** route-mf
- **Date:** 2026-12-01
- **Status:** n/a (definition; leads to C-MF-003 (refuted), E-MF-003, E-MF-004)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] combination of standard survival-analysis and record-process objects; the permutation-level edge defect uses the well-known fact that two random tours on n vertices share 2(n−1)/n edges in expectation (classical, source to locate).
- **Review:** unreviewed
- **Dependencies:** D-MF-001, D-MF-002

## Statement

### (a) Causal clocks and the hazard convention

For a run with improvement indicators `I_1..I_T`:

* **age** `w_t = #{ j < t : I_{t−1} = … = I_j = 0 }` (consecutive non-improving
  trials immediately before t), with `w_t = 0` iff `I_t = 1` is the outcome at
  that trial;
* **discrete hazard** `h(w) = P(I_t = 1 | w_t = w)`; at risk at age w are all
  trials with `w_t = w`; right-censoring at T is *absence of trials*, never a
  failure.
* D-MF-001's 1-based gap `G_t = t − τ_last(t)` is **not** the hazard clock: it
  counts an event as happening at age 1 + its true age, so a constant true
  hazard appears as a *declining* `h(G)`. (Corrected by E-MF-003.)

### (b) State variable

A statistic `S_t` (σ(t)-measurable, i.e. computable from the trials *before* t)
is a **state variable** for the improvement process on a cell (a fixed instance
family, solver, parameter setting) if the hazard conditioned on the full history
`P(I_t = 1 | F_{t−1})` is a non-constant function of `S_t` that is **not
determined by the trial index**: formally, for models `p_t = f(t, S_t)`,
trial index alone must be improved by adding `S_t` in held-out prediction.
`t` (elapsed trials) is the reference statistic; `w` (age) and `ρ_t` (relative
cost gap, below) are candidates. "Age is not a state variable" (C-MF-003) is the
statement that `w` fails this test.

### (c) Extensible limit model

`P(no improvement in trials [a, b]) ≈ (a/b)^θ` (`θ > 0`). Equivalently the
improvement count in [1, t] is asymptotically a Poisson process with rate
`λ(t) ≈ θ / t` and expected waiting time `∝ t`. The index-hazard power law
`p = A t^-α` of E-MF-003 is the discrete-time version of the same object.
`[LITERATURE: Pareto record process — continuous-time version from PROB; cite
to locate]`.

### (d) Permutation-level defect (tour-vs-tour divergence)

For tours `a, b` as edge sets (|a| = |b| = n on n vertices),
* `Δ(a,b) = a Δ b` (symmetric difference); `|Δ| = 2(n − |a ∩ b|)`;
* **edge defect** `δ(a,b) = n − |a ∩ b|` (# edges of a not in b).

Fact (used in E-MF-004): for independent uniform random tours,
`E δ = n − 2(n−1)/n ≈ n − 2`, i.e. **two random tours are at distance ≥ n − 2**
while an optimal tour sits at distance **≈ 2** from the next best local optimum
of a typical instance (E-MF-004). The interesting structure is therefore in
`δ ∈ [2, n − 2)`, and `k`-opt distance (`2δ`) to the *best* tour is a fine
grained coordinate.

## Assumptions

Symmetric TSP; tours as undirected edge sets; equal n for all compared tours.

## Motivation

The four objects let the "why does the hazard decay / why do runs overlap"
question be asked as a *prediction* question (b) instead of as a narrative:
each candidate mechanism (record process, defect saturation, perturbation
information) predicts a different functional form or a different sufficient
statistic, and each is falsifiable on held-out runs.

## Derivation

Definitions only. (d) follows by linearity of expectation over the
`C(n,2)` candidate edges with `P(e ∈ uniform tour) = 2/n`.

## Evidence

(b) is applied in E-MF-003 (age: refuted); (d) in E-MF-004 / the elite-cluster
test; (c) is fitted in E-MF-003 (`α = 1.46` on pr2392).

## Counterexamples

None applicable.

## Status

Definition fixed 2026-12-01.

## Dependencies

D-MF-001 (supersedes its gap convention), D-MF-002.

## Implications

* A predictive test of a proposed state variable must be *nested*: `t` alone,
  `t + S`, and the difference on held-out runs.
* The extensible-limit form predicts `E[wait at time t] ∝ t`; the block-2
  "ArrivalTime render model" hypothesis made the sharper prediction
  `h ∝ t^{-(1+δ)}` with `δ ≥ ½`; the fit α = 1.46 is consistent with `δ ≈ 0.46`
  in the same ballpark but not decisive.

## Open Questions

1. Estimate the record-process exponent on a *permutation-level* generator
   (iid tour costs) and compare with the observed α — decisive for whether the
   decay is a property of Pareto records or of the local search.
2. Does `ρ_t` (relative gap to best-known) pass the state-variable test of (b)?

## Review Notes

—
