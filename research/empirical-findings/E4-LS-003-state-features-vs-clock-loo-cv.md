# E4-LS-003 — No causal state descriptor beats the elapsed trial fraction for "will a future trial improve?" (LOO-CV, dev instances)

- **Type:** Empirical Finding
- **Route:** LS
- **Owner:** ls
- **Date:** 2026-12-02
- **Status:** DRAFT (2026-12-02 18:40) — produced during a tooling-integrity incident (REPORT.md § TOOLING INCIDENT); must be re-run by an independent agent before citation
- **Strength:** numerical
- **Provenance:** [ORIGINAL] features and test designed in `research/agents/R4/ls/REPORT.md` before the run
- **Review:** unreviewed
- **Dependencies:** E4-LS-001, E4-LS-004, T4-LS-001, D-MF-004, E-MF-008

## Statement

**Pre-registration** (REPORT.md, "Pre-registration — E1", written 17:40 before the
main run at 17:52): rows = (run, trial `t`); label
`Y_t = 1{some trial t' > t has cost < best_{1..t}}`; control = elapsed trial
fraction `t / T_cap`; state = causal variables `d_best` (relative progress achieved),
`n_imp`, `since` (trials since the last improvement), repeat rate
`1 - #distinct/t`, mean improvement gap; LOO-CV by instance; **FALSIFIER**: state
must beat the time-only model by ≥ 0.03 AUC or the test refutes "state beyond time".

**Result.** 36 LKH runs, 6 dev instances (pr1002, d1291, nrw1379, pr2392, u1817,
fl1400), 2 wall budgets (2 s, 10 s), seeds 1–4; 17,852 rows, base rate
`P(Y=1) = 0.176`.

| model | LOO-CV AUC |
|---|---|
| elapsed trial fraction only | **0.812** |
| + causal state (5 features) | **0.847** |
| paired bootstrap over runs, Δ (95 %) | **+0.025 [−0.088, +0.120]**, P(Δ ≤ 0) = 0.29 |

Per instance AUC(time) / AUC(state): pr1002 0.989/0.961, d1291 0.972/0.858,
nrw1379 0.950/0.906, pr2392 0.818/0.782, u1817 0.741/0.658, fl1400 0.625/0.901
(fl1400: 167 rows, `T ≤ 40`). The state model is **worse on 4 of 6 instances**;
the pooled +0.025 comes from the tiny fl1400 cell and does not clear the
pre-registered 0.03 bar; the CI spans 0. A model using state *without* the clock
scores the same as with it (0.847 vs 0.865 in a first variant), i.e. the state
features restate the same monotone "a record is still ahead" information.

**Explanation** (T4-LS-001): under M0 the future depends on the past only
through the record's outcome class and `t`; every one of the five state
variables is a function of `(t, record class)` except the repeat rate, which
vanishes when the outcome law is broad (5–40 distinct costs per ≈500 trials).
So the null predicts Δ = 0, and Δ = 0 is what is observed (more precisely:
efficiency 0.6–0.8 on some instances, 1.0 on fl1400; see E4-LS-005 for why a
healthy M0 fits well here while the LKH-kick regime does not).

**Instrument caveat that inflates AUC(TIME):** with a fixed trial budget the rows
`{Y_t = 1}` are exactly `t < L` (L = last-improvement trial), so AUC(TIME) ≈
`P(t_keep < t_stop)` and stays near 1 exactly as long as `L/T` is small: the
clock is informative *because improvement ends early*, not because it is
otherwise a strong signal. This makes "beat the elapsed fraction" a deliberately
hard bar; a control must therefore be shown to act through **repeat detection**
(which value recurs) or through **feedback** (candidate-set/cost structure),
never through age or stall counters.

## Evidence

Code `tsp/routes/r4_ls/analyze2.py` (features + LOO-CV + cluster bootstrap);
data `tsp/routes/r4_ls/data/features_e2.csv`, `analysis_e2.json`,
`per_run_outcomes.csv`; traces `tsp/routes/r4_ls/data/raw/main/` (git-ignored).
Load at run 4.6→6.3 (shared host); all runs serial, pinned `taskset -c 7`.

## Status

Numerically supported 2026-12-02; scope: dev instances as listed, LKH-3 default
parameters, walls 2–10 s, `T_cap` per cell (see E4-LS-004 for how `T_cap` is set).

## Implications

A landscape/stall state signal is NOT available as "quality of the basin" in
this regime; the surviving candidates are repeat detection and feedback, and a
pre-registered control built on either must beat a frozen
same-code control (see C4-LS-002 / O4-LS-001).
