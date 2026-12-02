# C-MC-001 — LKH multistart improvement process violates the i.i.d. record law

- **Type:** Conjecture
- **Route:** M-C
- **Owner:** struct-stats
- **Date:** 2026-12-01
- **Status:** refuted (the proposed inference); empirical exchangeability remains open
- **Strength:** speculative
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** D-MC-001; LKH-3.0.6 as instrument; record-process theory
  (classical, source to locate: for i.i.d. continuous samples the indicator
  "new minimum at trial k" has probability 1/k and the number of records in m
  trials has mean H_m = Σ_{k≤m} 1/k).

## Correction history

Round 3 (2026-12-02). The historical inference “Observation of `R(m) ≪ H_m` or
of record rates decaying faster than `1/k` refutes the i.i.d. hypothesis” is
false without an atomless null. A finite-support iid cost model can have
summably many strict records, as shown in [L-MF-002](../lemmas/L-MF-002-iid-strict-records-and-gains.md).
Also, when trial 1 counts as a record (`Y_0=+∞`), the event “no improvement in
trials 1..k−1” has probability zero for `k>1`; the quoted conditional hazard
is not the record probability. Fixed candidates and independently drawn seeds
are not a proof of iid trial outcomes within each run. The single historical
cell is not valid evidence of rejection or confirmation. The replacement
question is a prespecified exchangeability test with ties and replayable
stopping: [T-MF-001](../theorems/T-MF-001-tie-and-stopping-aware-record-order-test.md),
mathematical scope reviewed in [AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md).
The next held-out test has not been run. The original statements below are
preserved for history, not current conclusions.

## Statement (historical)

Consider the LKH-3 multistart trial sequence (RUNS=1, MAX_TRIALS = n default):
trial k starts from an independently randomised initial tour, descends by
Lin–Kernighan, and yields cost X_k; the anytime best is Y_k = min_{i≤k} X_i.
**Conjecture.** The record process of (X_k) is far from the i.i.d. law: after a
small transient k₀ (k₀ ≤ a few trials), the record/improvement rate

  h(k) = Pr[Y_k < Y_{k-1} | no improvement in trials 1..k-1]

decays strictly faster than the harmonic rate 1/k, and the expected number of
improvements R(m) satisfies R(m) = O(1) as m → ∞, whereas i.i.d. continuous
trial costs force E[R(m)] = H_m → ∞ like ln m. Equivalently: LKH trial outcomes
are not independent draws from a fixed attractor-cost distribution; the tail of
the improvement process is *sub-harmonic* (front-loaded).

## Assumptions

Default LKH-3.0.6 configuration as instrument, wall-clock safety cap not binding
before MAX_TRIALS; record defined by strict cost improvement; trials treated as
homogeneous within one run (candidate set is fixed after preprocessing, so
i.i.d.-ness is the natural null, not an obvious falsehood).

## Motivation

The harmonic record law is the zero-free-parameter benchmark for "memoryless
search". If refuted, anytime/scheduling and hazard-based policies cannot treat
trial outcomes as i.i.d. samples; if the shape can be estimated, it gives a
calibration curve for "probability of future improvement". It is also the
cleanest testable statement we can extract from LKH trial traces.

## Derivation

For i.i.d. continuous X_k: Pr[record at k] = 1/k by exchangeability of the
first k values; hence E[R(m)] = H_m and Pr[record at k] = 1/k. Observation of
R(m) ≪ H_m or of record rates decaying faster than 1/k refutes the i.i.d.
hypothesis. (The conjecture states the refutation direction; the alternative is
a finite-support / non-stationary record model, e.g. one dominant attractor
reached by almost all trials, which also predicts R(m) = O(1).)

## Evidence

Preliminary (single run, from collected data — not yet systematically parsed):
u1k (n=1000, default config, TIME_LIMIT=15 s, seed 1): 1000 trials, **2
improvements** (trials 1 and 2), harmonic expectation H_1000 = 7.49 (sd
√(H_1000 − H_1000^{(2)}) = 2.42); after trial 2 all 998 trials returned the same
cost 2 282 108. Raw trace: `/tmp/r3/traces/u1k/seed1/solver.log` (LKH
TRACE_LEVEL=2, full trial-cost sequence).
Collection status: 12 traces (6 dev instances × 2 seeds, budgets 10–60 s) exist
in `/tmp/r3/traces/` but are **not yet parsed** — the systematic test is the
first item of the M-C handoff. This record must not be promoted until that test
(with runs pooled across instances/seeds and CIs) is completed.

## Counterexamples

A single run is not a counterexample to the i.i.d. model in a statistically
decisive sense (one + the harmonic sd above); it is the motivating observation.
The conjecture itself would be refuted by a pooled analysis showing record rates
compatible with 1/k. Search for such counterexamples is explicitly the next
step; no claim of confirmation is made.

## Status

Refuted inference (2026-12-02); the genuine instrument-level exchangeability question remains open. See Correction history.

## Dependencies

D-MC-001 (ensemble/estimator frame); LKH instrument; record-process fact
(classical, source to locate).

## Implications

- If true: LKH improvement times are front-loaded and hazard-based scheduling
  should model a rapidly vanishing improvement rate, not 1/k decay; also explains
  why consensus is reached quickly at n≤1000 (one dominant attractor).
- If false (records follow 1/k): LKH trials behave like i.i.d. attractor
  samples, and simple record statistics can predict future improvements.
- Connects to E-MC-002: the consensus regime at n≤1000 is exactly the case where
  the trial distribution is concentrated on one attractor.

## Open Questions

1. Pooled record-rate estimate vs 1/k: which k range deviates, by how much?
2. Does the deviation vanish at larger n (u5k, pcb3038, fnl4461 traces)?
3. Parametric model: finite-support attractor distribution (records ∝ number of
   distinct attractor costs below the initial best) vs non-stationary search.

## Review Notes

(vacant — for V)
