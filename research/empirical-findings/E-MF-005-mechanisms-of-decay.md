# E-MF-005 — Why the improvement hazard decays: three pre-registered mechanisms, results, and the one that survived (EXT1-06 iv)

> **Round 3 disposition (2026-12-02):** Old mechanism verdicts below are not current evidence. Use [E-MF-008](<../empirical-findings/E-MF-008-heldout-score-and-gain-reaudit.md>) for observed timing/correct gain predictor and [L-MF-002](<../lemmas/L-MF-002-iid-strict-records-and-gains.md>) for the iid and extreme-value laws.

- **Type:** Empirical Finding
- **Route:** M-F
- **Owner:** route-mf
- **Date:** 2026-12-01
- **Status:** numerically-supported (recorded finite-window timing only; mechanism conclusions withdrawn)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] designs; record-process/extensible-limit background classical ([PROB]/Pareto records, source to locate)
- **Review:** unreviewed
- **Dependencies:** E-MF-003 (cells, hazard law), D-MF-004 (definitions (a)–(d)), D-MD-003 (double-bridge kick set)

## Pre-registration (written before the test; deviations listed below)

Three mechanisms for "why does the per-trial improvement hazard fall like
`p ∝ t^-α` with α ≈ 1.5" were declared falsifiable:

* **M-a Record process / extreme value.** If improvements are records of an
  extensible limit model `P(no improvement in [a,b]) ≈ (a/b)^θ`, then the wait
  to the k-th improvement grows as `τ_k ∝ k^{1/θ}` and the relative gain per
  improvement `r_t = (c_{t−1} − c_t)/c_{t−1}` obeys `log r = a − b log t` with
  **b = 1** (gain scale ∝ 1/t). Prediction: the OLS slope of `log r` on
  `log t` is **−1**; REFUTED if the run-bootstrap CI excludes −1.
* **M-b Defect saturation (backbone).** Improvements get rarer because the tour
  approaches a state where no k-opt move helps, i.e. because the number of
  edges *not* in the backbone saturates. Prediction: runs that end with a
  **larger** relative defect (further from best known) should have more
  improvements late in the run ⇒ positive slope of (late improvements) on
  (final relative defect); REFUTED if the CI covers 0 or is negative.
* **M-c Perturbation information vs structure loss.** A trial's kick injects
  `I_inj = log2(2·C(n,4))` bits (double-bridge family, D-MD-003) and costs a
  fixed 4-edge structure loss, so the injected/cost ratio is constant in t.
  Prediction: the hazard is **flat in t** (α = 0); REFUTED if the measured
  α's CI excludes 0.2.

Data: the E-MF-003 cells (decoded, T exact); trial 1 excluded everywhere.

## Results

| mechanism | pr2392 (T = 2392, 16 runs) | c1k (T = 2000, 16 runs) | u1k (T = 1000, 8 runs) | verdict |
|---|---|---|---|---|
| M-a slope of log r on log t (predict −1) | **−0.91 [−1.24, −0.61]** | −0.16 [−1.51, +2.44] | −1.04 [−2.24, +0.01] | **supported** on pr2392, inconclusive elsewhere |
| M-b slope of (late improvements) on (final defect) | test not available: **zero improvements after T/2 in 16/16 runs** | 16/16 | 7/8 | **premise refuted** (see below) |
| M-c α (predict 0) | 1.46 (E-MF-003, CI excludes 0.2) | 1.55 | 1.51 | **refuted** |

**M-a — the record/extreme-value scaling survives.** On the non-uniform TSPLIB
cell the improvement gain shrinks exactly like 1/t (slope −0.91, CI containing
−1, 185 improving trials, HC-style run bootstrap over 16 runs). This is the
controlled quantitative version of the block-1/2 "ArrivalTime render" intuition:
the cost scale of an improvement is 1/t, so the *relative* gain is 1/t while the
absolute gain is ≈ constant×1/t².

**M-b — defect saturation is refuted as *the* mechanism, by a strong
observation.** In every one of the 40 runs of the three cells the last
improvement happens at 3–10 % of the budget (mean 0.07/0.03/0.10 of T, max
0.17/0.12/0.56): after the first few dozen trials **no run improves again at all**,
independently of how much defect is left (final relative defect 0–0.13 % and no
correlation with anything, because there is no late-event variation). The hazard
observed over the whole budget is therefore not a smooth `t^-α` "saturation"
but the superposition of (i) a short transient in which all improvements happen
and (ii) a **silent tail** in which the probability of *any* further improvement
is below 1/T. The `t^-1.5` law of E-MF-003 is a fit to the mixture, not a law of
the tail. (The pre-registered M-b statistic became unusable for this reason; the
replacement statistic is the *last-event quantile*, which is what the table
reports. This deviation is recorded here as required.)

**M-c — perturbation information is refuted in its stated form.** With n fixed
and `KICKS = 1`, the injected information `log2(2 C(n,4))` is constant over
trials, so the mechanism predicts a flat hazard; the measured α ≈ 1.5 with a CI
excluding 0.2 rejects it. Note *why* it fails: the mechanism ignores that the
*tours* being kicked change — early kicks land on tours with large residual
defect (many improvable k-opt moves), later ones on tours whose k-opt
neighbourhood is exhausted. That is exactly M-b's premise; M-b's *premise* is
right but its *quantitative* prediction (smooth defect-driven decay) is wrong
because the exhaustion is a **threshold**, not a slope.

## The mechanism that survived (weakened form)

Improvements are **records of a 1/t-extensible process concentrated in a short
transient**:
* gain scale ∝ 1/t (M-a, pr2392: b = −0.91 [−1.24, −0.61]);
* improvement *times* follow `τ_k ≈ τ_1 · k^{g}` with **g ≈ 0.18 [0.13, 0.23]**
  (gap_k vs k, 185 events), not the record-process prediction g = 1/α ≈ 0.68 —
  so the count process is *slower than* Pareto at long times;
* after the transient the per-run hazard is indistinguishable from 0 at the
  resolution T ≈ 1000–2400 trials.

A second, independent check of the same picture: the fraction of runs whose last
improvement is in the first quarter of the budget is **16/16 (pr2392), 16/16
(c1k), 7/8 (u1k)**.

## Assumptions

Instrument and families as in E-MF-003. "Best known" for relative defect:
u1k 2 282 108, c1k 1 123 516, pr2392 378 032 (the value every run reaches).
Only per-trial costs are logged (no tour dumps per trial), so defect is measured
at the run end only; a per-trial backbone statistic would need `OUTPUT_TOUR`
per trial, which LKH does not offer.

## Evidence

Code `tsp/routes/mf_info/src/mechanisms.py` (pre-registered tests),
`data/mechanisms.json`; premise check `gap_k ~ k^0.18 [0.13,0.23]` printed in
the notebook §F6. Cells and logs as in E-MF-003.

## Counterexamples

M-b: u1k is the only cell in which any run improves in the second half
(max last-event fraction 0.56); this does not change the conclusion (its CI for
the defect slope is [−75, +3111]).

## Status

numerically-supported 2026-12-01, scope = E-MF-003's scope (3 cells, T = 1000–2392,
one LKH configuration). Not a proof and not a universal law.

## Dependencies

E-MF-003, D-MF-004, D-MD-003.

## Implications

* Do not model the LKH improvement hazard as a smooth saturating decay for
  effort scheduling: **the improvable window is the first ~10 % of the budget**;
  a restart/perturbation policy must act there, and no gain is available later
  at this instrument configuration.
* The "1/t extreme-value" explanation is supported for the *gain scale* but not
  for the *event rate*; the rate needs a threshold/exhaustion account.
* A decisive follow-up: instrument LKH with `MAX_TRIALS` ≫ 10× the transient and
  a per-trial tour dump (or a `TRACE_LEVEL` patch printing the tour hash) to
  measure the defect trajectory that M-b needs.

## Open Questions

1. Does the last-event quantile scale with n (n = 1000 vs 2392: 0.10 vs 0.07 of T)
   or with the transient length?
2. With `KICKS > 1` or `BACKBONE_TRIALS > 0`, is the silent tail still silent?
3. Is `g ≈ 0.18` the record-process exponent of the *k-opt landscape* (M-A/M-D
   object) rather than of an iid cost process? — a cross-route question.

## Review Notes

—

## Correction history

- **2026-12-02.** “gain shrinks exactly like 1/t” used `log(record count)`, not `log t`, and previous trial cost rather than incumbent; “absolute gain is ≈ constant×1/t²” conflated conditional/unconditional and absolute/relative quantities. “τ_k ∝ k^{1/θ}” is not the iid record law. [E-MF-008](<../empirical-findings/E-MF-008-heldout-score-and-gain-reaudit.md>) gives causal slopes (descriptive, no new CI) and [L-MF-002](<../lemmas/L-MF-002-iid-strict-records-and-gains.md>) gives the distributional hypotheses. “defect saturation is refuted as the mechanism”, “probability … is below 1/T” and “no gain is available later” are unsupported; no backbone measured, and one u1k record is at 561/1000. “injected information log2(2 C(n,4)) is constant” assumes a uniform kick not in the tested `KICK_TYPE=0` configuration and an unsupported entropy-to-hazard link; its code did not compute the advertised exponent CI. Both mechanism tests are inconclusive.
