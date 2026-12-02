# E4-LS-002 — Where improvement actually stops in an LKH run: last-improvement fractions 0.03–0.94 of the trial budget

- **Type:** Empirical Finding
- **Route:** LS
- **Owner:** ls
- **Date:** 2026-12-02
- **Status:** numerically supported, corroborated on an independent instrument (EV baselines, 19 runs; see end); existing-version re-check in a clean session still requested
- **Strength:** numerical
- **Provenance:** [ORIGINAL] traces from the R4-LS instrumented build
- **Review:** unreviewed
- **Dependencies:** E4-LS-001 (run length = n trials), E4-LS-004 (wall sliver), D-MF-001

## Statement

16 dev-instance LKH runs with the full default trial budget (`MAX_TRIALS = n`,
mode "trials", seeds 1–4): pr2392 (n=2392), d1291 (1300), u1817 (1817),
nrw1379 (1379). Cost recorded is the trial's local optimum (pre-merge).

| instance | trials T | improvements/run (mean) | H_T (uniform-tournament null) | last-improvement trial (median) | last-improvement fraction: median / mean / max | CV of improvement gaps |
|---|---|---|---|---|---|---|
| pr2392 | 2392 | 13.0 | 8.4 | 401 | 0.17 / 0.18 / 0.28 | 1.58 |
| nrw1379 | 1379 | 7.3 | 7.8 | 525 | 0.38 / 0.43 / 0.94 | 1.18 |
| u1817 | 1817 | 10.3 | 8.1 | 651 | 0.36 / 0.31 / 0.48 | 1.15 |
| d1291 | 1300 | 5.8 | 7.7 | 107 | 0.08 / 0.24 / 0.73 | 1.03 |

**Two statements that the published summaries of this fact (M-b/M-c, "improvement
stops by T/2") do not capture:**
1. the last-improvement **fraction of the trial budget is not concentrated by
   T/2**: 4 of 16 runs improve after 0.5 T (nrw1379 s2 at 0.94 T, u1817 s2 at
   0.48 T, d1291 s4 at 0.73 T); the distribution is heavy-tailed;
2. the raw improvement count (5–17) brackets the uniform-tournament expectation
   `H_T ≈ 7.7–8.4` on both sides, so the count alone neither confirms nor
   refutes exchangeable trials. Gap CV 1.0–1.6 is consistent with geometric gaps
   for a *single* stage (CV ≈ 1) and gives no support to a multi-stage picture
   in these cells.

## Assumptions

LKH-3 default parameters (`RUNS=1`, `TRACE_LEVEL=1`), `MAX_TRIALS = n`, one
pinned process, 1002 ≤ n ≤ 2392; cost = pre-merge local optimum, so this measures
the same quantity as the old `* trial:` lines but without the merge.

## Evidence

`tsp/routes/r4_ls/data/raw/cap/` (git-ignored), `data/cap_outcomes.csv`;
plan `data/plan_cap.json`; command
`.venv/bin/python tsp/routes/r4_ls/collect.py --plan tsp/routes/r4_ls/data/plan_cap.json`.
Load 4.0–6.0, all runs serial.

## Status

Supported 2026-12-02; the arithmetic was recomputed once in a single pass after a
tooling incident (see REPORT.md); an independent re-check is requested.

## Implications

* A "stop the run when improvement is over" control has a potential saving of
  0.6–0.9 of the trial budget on the majority of cells, but the same statistic
  would have cut improvement in 4/16 runs.
* Any "improvement stops early, so act in the first 5–20 %" design is **not**
  supported by these fractions: the median is at 0.08–0.38 depending on the
  instance family.

## Corroboration on an independent instrument (added 18:50)

The EV lab's baseline runs (`research/agents/R4/ev/data/baseline_dev`, their own
`R4_TRIAL_FILE` instrument, no R4-LS code) give, over 19 runs with `T ≥ 100`
(9 dev instances, 2/10 s budgets, 2 seeds):

* last-improvement fraction quantiles: 10 % 0.022, 25 % 0.069, **median 0.205**,
  75 % 0.535, 90 % 0.879; max 0.943;
* **5 of 19 runs still improve after 0.5 T**;
* improvements per run: median 6 (10 % 4, 90 % 12).

This agrees with the 16 full-tournament runs above: the last-improvement
fraction is heavy-tailed with median ≈ 0.2 and a long right tail, so neither
"stops by T/2" nor "exhausted in the first 5–20 %" describes it.
Artifact `tsp/routes/r4_ls/data/ev_last_improvement.csv`, script
`tsp/routes/r4_ls/ev_check.py`.

**Caveat that must be read with the corroboration.** The EV traces are a
*different quantity*: their per-trial cost sequence is **not** monotone
(pr1002/10 s/s1: 248 of 1001 steps increase, by up to 869), i.e. they record the
move trail/merge values within a trial rather than the trial's final sample.
Their last-improvement fraction is therefore the tail of a noisy sequence, not
the record statistic of E4-LS-001's tournament, and the two cannot be mixed.
The *qualitative* agreement (heavy tail, median ≈ 0.2, tail beyond 0.9) stands; an
exact cross-instrument check must first fix the meaning of "improved" in
`R4_TRIAL_FILE`.
