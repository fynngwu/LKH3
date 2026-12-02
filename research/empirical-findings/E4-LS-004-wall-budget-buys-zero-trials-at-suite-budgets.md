# E4-LS-004 — At the suite's primary wall budgets LKH's trial loop starts after the budget is gone (0 trials), except in a ~0.1 s sliver

- **Type:** Empirical Finding (instrument fact)
- **Route:** LS
- **Owner:** ls
- **Date:** 2026-12-02
- **Status:** numerically supported (source + logs of 66 cells)
- **Strength:** numerical + source
- **Provenance:** [ORIGINAL] measured; mechanism read from the vendored source
- **Review:** unreviewed
- **Dependencies:** E4-LS-001, D-MF-001

## Statement

With LKH-3's default parameters and `TIME_LIMIT = T`, the number of trials a run
executes is, in practice, **either 0 or the full `MaxTrials`**:

* the run deadline is `StartTime + 0.2·(T − 0.2) + T` with
  `StartTime = LastTime + 0.2·(T − Total/1000)` set at the **end of
  preprocessing** (`vendor/lkh3-official/SRC/ReadProblem.c:755`);
* the trial loop breaks when `GetTime() − StartTime ≥ TimeLimit`
  (`FindTour.c:71`);
* so trials start only when the elapsed preprocessing time is inside the
  **sliver** `(0.8·(T − 0.2), 0.8·(T − 0.2) + trial_time)`; outside it the run
  either executes none (preprocessing longer) or all `n` (deadline in the far
  future, because the check uses a deadline that extends by `T` *beyond* the
  preprocessing time).

Measured (dev instances, default parameters, `RUNS=1`, one pinned process,
`Trials.min` from the solver log):

| instance | n | T = 0.5 s | T = 2 s | T = 10 s | T = ∞ |
|---|---|---|---|---|---|
| pr1002 | 1002 | **0** | 1002 (0.7 s of search) | 1002 | 1002 in 0.94 s |
| pr2392 | 2392 | — | **0** (preproc ≈ 2.0 s) | 603–649 | 2392 in 23.8 s |
| u1817 | 1817 | **0** | 0–3 | ≈800 (capped) | 1817 in 31.2 s |
| d1291 | 1291 | — | 28–53 (capped 1300) | ≈800 of 1300 | — |
| fl1400 | 1400 | **0** | 7–40 (capped) | 40 | 1400 in 123.8 s |

(2 s / 10 s cells used `MAX_TRIALS` censoring for the main study; without the cap
the counts are 0 or n.) pr2392 at 2 s spends the whole budget in preprocessing.

## Consequences

1. Any wall-clock state experiment at n ≤ 1500 with 1–30 s budgets measures
   **preprocessing**, not the search. The suite's own note ("preprocessing is
   95–97 % of a short run") is exact here: at the primary budgets the search
   share is 0 or 100 %.
2. For n ≥ ~2.4k, real searches at 2–30 s exist; those are the only cells where a
   landscape descriptor can be evaluated in time units.
3. A control that must act "during the run" has to key on `GetTime()` relative to
   the run start and must not rely on receiving a partial trial budget.

## Evidence

`tsp/routes/r4_ls/data/raw/{feas,main,cap}/*/…/meta.json` + `solver.log`;
`tsp/routes/r4_ls/collect.py`; plan files `plan_feas.json`, `plan_main.json`.

## Status

Supported 2026-12-02.

## Implications

EV should either (a) raise the budgets of the n ≤ 1500 cells, or (b) report the
cell as "preprocessing only". A "time to equal quality" objective is
unmeasurable for those cells under the current configuration.
