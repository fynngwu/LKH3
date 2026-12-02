# C-MF-003 — Does causal age add predictive information? (prior refutation withdrawn)

> **Round 3 disposition (2026-12-02):** Age information beyond the clock remains open. The old conjunction of two marginal wins fails on `w−t`, not on `w−plaw-P`; neither comparison is a nested information test. See [E-MF-008](<../empirical-findings/E-MF-008-heldout-score-and-gain-reaudit.md>).

- **Type:** Conjecture (successor to C-MF-001(c); C-MF-001(a),(b) are retracted by E-MF-002)
- **Route:** M-F
- **Owner:** route-mf
- **Date:** 2026-12-01
- **Status:** open (state-variable refutation withdrawn)
- **Strength:** numerical
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** E-MF-003 (test), E-MF-002 (trace instrument), D-MF-001 (hazard), D-MF-004 (state-variable formulation)

## Statement

Let a run of LKH-3 (the instrument of E-MF-003) be its trial sequence, `I_t` the
improvement indicator, and `w_t` the causal age before trial t (number of
consecutive non-improving trials since the last improvement; `w_t = 0` at an
improving trial). Write `LL(·)` for the mean held-out per-trial log-loss of a
Bernoulli hazard model. The conjecture was:

**(C-MF-003)**  `LL(w) < LL(t)` and `LL(w) < LL(p ∝ t^-α)` with
non-overlapping 95 % CIs — i.e. the age carries predictive information about
the next trial's improvement *beyond* the elapsed trial index, because the
search accumulates information (a non-memoryless, aging process).

**Scope of the refutation (read this before citing it).** Instrument LKH-3 with
`RUNS=1, TRACE_LEVEL=2, STOP_AT_OPTIMUM=NO, DELAUNAY, INITIAL_PERIOD=100,
MAX_CANDIDATES=5`, single pinned process. Instance families: (1) **uniform**
`u1k`, n = 1000, T = 1000, 8 runs; (2) **clustered** `c1k` (two clumps, suite
seed 13), n = 1000, T = 2000, 16 runs; (3) **TSPLIB non-uniform** `pr2392`
(printing industry), n = 2392, T = 2392, 16 runs. Held-out = odd seeds, train =
even seeds. T is exact (decoded trial count = `Trials.min`), i.e. **no budget
censoring**. It is a statement about *these* instance families, *this* solver
configuration and *these* trial budgets (T = 1000–2392). It is NOT a statement
about LKH with kicks/backbone/POPMUSIC/IPT enabled, about TSPLIB instances with
n ≫ 3000, or about budgets ≫ 2400 trials. Effect size: +0.0038 to +0.0158
nats/trial against a constant-hazard model whose total loss is 0.0118 (c1k),
0.0324 (pr2392) and 0.0341 (u1k) nats/trial, i.e. the age model **costs 32 %,
49 % and 40 % of the whole signal** relative to the plain power law; all three
CIs exclude 0 (paired run bootstrap, B = 4000).

**Refutation**: on every cell measured, `LL(w) > LL(p ∝ t^-α)`
(pr2392 +0.0158 [+0.0121,+0.0194]; c1k +0.0038 [+0.0022,+0.0057];
u1k +0.0136 [+0.0067,+0.0222] nats/trial), and `LL(w) − LL(t)` is ≈ 0
(−0.0005 … −0.0011 nats, ≤ 1/10 000 of the total loss).

## Assumptions

Euclidean instances; LKH-3 configuration of E-MF-003; trials 1..T with
`MAX_TRIALS` fixed and no censoring; seeds split train/hold-out before fitting.

## Motivation

C-MF-001(c) left "memorylessness in the waiting time" untested and the block-2
handoff ordered a causal wait-time estimator. This is the falsifiable form of
that question and the form a restart/aging control mechanism would need.

## Derivation

Not proved (numerical). The refutation is the comparison itself.

## Evidence

Identical to E-MF-003 (same code path, same splits): `data/hazard_causal2.json`.
Replacement statements that survived: (i) the hazard is a *smooth decreasing
function of the trial index only* — a power law `p = A t^-α` with α ≈ 1.46 on
pr2392 fits as well as the constant model (`Δ = −0.0006 [−0.0017,+0.0005]`)
while 10 free index bins overfit (`+0.0164`); (ii) an exponential decay in t is
*worse* than constant (`+0.0098`), so the decay is heavier-tailed than
exponential.

## Counterexamples

The c1k cell shows a 5e-5 nats residual age effect (`w − t`), far too small to
carry a state-variable claim; recorded for completeness.

## Status

Refuted 2026-12-01 on three cells / two instance families (uniform,
clustered, TSPLIB). Kept as a refuted record: any future "aging/restart"
argument must first beat the plain trial-index decay.

## Dependencies

E-MF-002, E-MF-003, D-MF-001, D-MF-004. Supersedes C-MF-001(c) (untested →
answered negatively within the measured scope).

## Implications

* Restart or perturbation policies keyed on "trials since last improvement"
  are not supported; the budget fraction is the sufficient statistic measured
  here.
* The correct next state variable to test is the **cost** state (relative gap
  to the best known tour), not the age — see D-MF-004 and E-MF-003 Open Q3.

## Open Questions

1. Does the result flip when the solver has no internal state carried across
   trials (EAX, or LKH with `KICKS`/backbone off)? — an instrument-level test.
2. Is the residual `w − t` effect (c1k) real or a smoothing artefact of the
   dyadic bins? Decisive test: continuous-time Cox model with t and w.

## Review Notes

—

## Correction history

- **2026-12-02.** “w_t = 0 at an improving trial” leaked the event; “Held-out = odd seeds, train = even seeds” was not the archived split. “on every cell measured, LL(w) > LL(p ∝ t^-α)” reversed the scores and “the budget fraction is the sufficient statistic” does not follow. [E-MF-008](<../empirical-findings/E-MF-008-heldout-score-and-gain-reaudit.md>) supplies the directions and split, and [D-MF-004](<../definitions/D-MF-004-state-variable-and-record-process.md>) separates conditional information from fitted-model and sufficiency claims.
