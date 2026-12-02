# F4-LS-001 — Elapsed trial fraction `t / T_cap`

- **Type:** Feature
- **Route:** LS
- **Date:** 2026-12-02
- **Status:** control feature (baseline for every state descriptor)

## Definition

`x = t / T_cap`, where `t` is the trial index inside a run and `T_cap` is the
trial budget the engine will actually execute in this run (`MAX_TRIALS`,
default `n`; see E4-LS-001). Computable from the trial counter alone; cost:
O(1), one division.

## Why it is the right control

At suite budgets the wall clock does **not** determine the trial count
(E4-LS-004): the run executes 0 or `T_cap` trials, so `t/T_cap` — not
`time/T` — is the clock of the process a control could intervene in.

## Predictive power (draft, see E4-LS-003)

LOO-CV AUC of `x` for "some future trial beats the current best":
0.812 pooled on 36 dev runs; per instance 0.99 (pr1002), 0.97 (d1291),
0.95 (nrw1379), 0.82 (pr2392), 0.74 (u1817), 0.62 (fl1400). The high values
come from improvement ending early in the tournament, not from `x` being a
strong signal of quality.

## Cost in the inner loop

negligible (one integer division per trial).
