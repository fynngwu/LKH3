# X4-LS-001 — "One more second of search" buys either n trials or none: a wall-budget counterexample to steering at the suite's budgets

- **Type:** Counterexample (mechanism)
- **Route:** LS
- **Owner:** ls
- **Date:** 2026-12-02
- **Status:** verified (source + logs)
- **Strength:** mechanism
- **Provenance:** [ORIGINAL] source reading + measured cells
- **Review:** unreviewed
- **Dependencies:** E4-LS-001, E4-LS-004, D4-LS-001

## Statement

**Claim attacked:** "a landscape/stall detector can act during an LKH run at the
suite's budgets (1–30 s, n = 300–5000) by spending the remaining wall time
differently."

**Counterexample.** pr2392, default parameters, `TIME_LIMIT = 2`:
`Trials.min = 0` — the process spends the whole 2 s budget in preprocessing
(alpha-nearness ascent + candidate-set construction) and never executes a trial.
With `TIME_LIMIT = 10` the same instance executes 603–649 trials, all after ≈2.0 s. With `TIME_LIMIT = 0.5`
or 2 s on pr1002, u1817, fl1400 the same: **0 trials**. With `TIME_LIMIT = ∞`
they execute `n` trials (pr2392 2392 in 23.8 s). So across budgets the number of
trials is **discontinuous**: there is no budget at which a stall detector at
10–20 % of the run would have anything to detect, because the run is either
over before its first trial or does not stop until `MaxTrials = n`.

The mechanism is the deadline arithmetic of `ReadProblem.c:755` +
`FindTour.c:71`: the trial deadline is measured from the end of preprocessing
and lies `0.8(T − 0.2)` beyond it, so the only budget interval that produces a
partial trial count is a sliver of width ≈ one trial duration.

## Evidence

`data/raw/feas/{pr1002,pr2392,u1817,fl1400}/b{0.5,1000}_wall/s1/solver.log`
(`Trials.min` lines) and `data/raw/main/` (`pr2392/b2_wall`: `Trials.min = 0`
for 4 seeds). Source lines as cited. Load 4.6–7.7, single pinned process.

## Scope

Dev instances, default LKH-3 configuration, wall budgets 0.5–30 s. At n ≥ 5000
the trial budget (n trials) is rarely reached within 30 s, so partial trial
budgets do exist there (R1/MF measured those cells).

## Status

Verified 2026-12-02.
