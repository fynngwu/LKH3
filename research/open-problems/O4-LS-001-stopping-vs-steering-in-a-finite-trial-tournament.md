# O4-LS-001 — Stop or steer? Which control can beat the clock in a finite LKH trial tournament

- **Type:** Open problem (control-design question with a pre-registered test)
- **Route:** LS
- **Owner:** ls
- **Date:** 2026-12-02
- **Status:** open (pre-registered, not yet run)
- **Strength:** — (proposal)
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** E4-LS-001, E4-LS-002, E4-LS-003 (draft), E4-LS-004, T4-LS-001 (draft), D-MF-004, MF-00e (dead)

## Statement

Given E4-LS-001 (a run is ≤ n exchangeable trials with no kick) and the draft
E4-LS-003 (no causal state descriptor beat the elapsed trial fraction in
LOO-CV; Δ = +0.025 [−0.088, +0.120]), the remaining question for MF-06 is:

**O4-LS-001.** Is there a *control* — an action taken at a state threshold —
that changes quality at equal budget, given that (a) the only M0-consistent
non-clock signal is repeat detection (a trial's outcome value recurs because the
WALK start leads into an already-visited basin), and (b) the only *stopping*
signal is the last-improvement distribution of E4-LS-002?

Two candidate controls, each with a frozen same-code control:

* **C-STOP (stopping).** Instrument the run to record the trial index of the
  last improvement; a policy that stops trials after `k` consecutive
  non-improving trials and refunds the budget to a *different* use (another
  seed, a different initial-tour algorithm, or a 2-opt-polish) wins only if
  the refunded use is worth more than the abandoned tail. Prediction from
  E4-LS-002: the tail after the median last-improvement is 0.6–0.9 of the run,
  so C-STOP saves time but not quality unless the alternative is better *per
  unit time*.
* **C-REPEAT (steering).** Detect that a trial's cost value has been seen
  before (same basin re-entered through a different start); if so, skip the
  expensive merge/first exchange or inject the best tour as the start. This is
  the only channel that survives the exchangeability argument.

**Pre-registered test** (not run; needs the Lead's queue):
cells = dev instances with n ≥ 2000 (the only cells where a partial trial
budget exists, E4-LS-004), budgets 10 s and 30 s, seeds 1–5; arms = frozen
control (same build, switch off) vs C-REPEAT; the metric is `cost_at_budget`
from the timestamped trace; prediction: ≥ 100 ppm mean gap improvement
would be "interesting", ≥ 500 ppm "promising"; the falsifier is a win rate
below 50 % of instance-budget cells.

## Evidence

The design rests on E4-LS-001/002/004 (supported) and E4-LS-003/T4-LS-001
(draft); the pre-registration above must be re-derived after the draft records
are re-checked.

## Status

Open. Do **not** build the control before E4-LS-003 is re-run by an independent
agent on a clean host session (the block ended on a tooling-integrity incident,
see `research/agents/R4/ls/REPORT.md`).
