# K6-B10-015 — Survival analysis of runs (trials-to-target prediction and stopping rules)

- **Domain:** survival analysis / performance prediction
- **Route:** B10
- **Owner:** b10-mlselect
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** BUDGET, RESTART
- **Scores:** gain=2 match=4 scope=5 overhead=1 difficulty=2 maturity=4 novelty=2 cheap=4 → priority=13
  (gain 2 + match 4 + maturity 4 + cheap 4 + novelty 2 = 16; − overhead 1 − difficulty 2 = 13) → **13**
- **Sources:**
  - `https://raw.githubusercontent.com/facebook/prophet/main/LICENSE` — MIT (Prophet is not a
    survival model; fetched to check the licence of a forecasting stack that *could* host a baseline
    of the trial-gain time series — it is not the right tool and is not used).
  - **In-repo:** `tsp/runs/r1sched/**/meta.json` fields `n_trials`, `first_trial_wall_s`,
    `min_trial_wall_s`, `ascent_s`, `tle` (read this session) — the per-run record already contains
    the survival quantities: time to first improvement, time to best trial, whether the run hit the
    limit before any trial.
  - `research/notes/lead-round4-candidates.md` (referenced by `PRIOR_COVERAGE`): per-trial cost 8–13 ms
    at n ≈ 2.4k (`[MEASURED]`, Round-4 handoff; quoted from the prior-coverage map, not re-measured).
  - `[LIT-UNVERIFIED]` Kaplan–Meier / Cox proportional hazards as the classical estimators; the
    "trials to target" / runtime distributions (RTD) view of randomised search. Not fetched, no
    numbers.

## 1. Origin problem and history

Randomised search produces a *runtime distribution*: the time to reach a target cost is a random
variable with heavy tails, and many runs never reach it. Survival analysis is the correct estimator
because censoring (budget exhausted) is the common case, not an exception. It is standard in
algorithm-configuration papers to report empirical RTDs.

## 2. Core mechanism and data structure

1. Define a target threshold `τ` (e.g. the best cost seen at the full budget across entries).
2. For each run record `T_i` = time of first trial with cost ≤ `τ`, or censored at `B`.
3. Estimate `S(t) = P(T > t)`, e.g. Kaplan–Meier: `S(t) = Π_{t_i ≤ t}(1 − d_i/n_i)`.
4. Prediction: quantile of the survival curve at the budget; **stopping rule**: stop a run when
   `S(remaining time to target | not yet) < ε` and restart with another entry, or when
   `S(remaining) < chance of a fresh start`.
5. Data structure: sorted event times with counts — `O(n log n)`.

## 3. Why it wins

It turns "how long until this run pays off" into a calibrated estimate, which is exactly the quantity
a mid-run switcher (`K6-B10-003`) or a configurator (`K6-B10-004`) needs. The invariant: censored
runs contribute at their censoring time, so runs that never improve do not corrupt the estimate.

## 4. Complexity

`O(runs log runs)`; no memory issue.

## 5. Implementations

`lifelines` (`[LIT-UNVERIFIED]`, MIT) or 30 lines of numpy for KM. Our own `harness.py` streaming
logs are the source of events.

## 6. Preconditions and known limitations

1. **Events must exist**: if the target is never reached within the budget (common at large `n`), all
   runs are censored and the curve is flat — no information.
2. Targets are defined relative to observed costs, which is reference-tour-free and legal
   (`algorithm_eval_protocol.md` §A.3 forbids optima as *inputs*, not as post-hoc interpretation; a
   portfolio-relative target is legal and must be labelled).
3. LKH's trial stream is strongly non-stationary (ascent → local search), so a single KM curve blends
   regimes; stratify by phase.

## 7. TSP sub-problem match

`BUDGET` (is there enough time left to reach a better cost), `RESTART` (switch decision).

## 8. Transfer: whole algorithm or mechanism only

`mechanism`: censoring-aware estimation of "time to next improvement", used as a stopping signal.

## 9. Target instance families

All; most informative at `n ≥ 5k` where improvements are rare and censoring dominates.

## 10. Integration with LKH or our stack

Read `vendor/builds/r4-src/LKH` `R4_TRIAL_FILE` CSV → event list per (instance, entry, seed) →
`tsp/libsel/survival.py` → stopping rule inside the wrapper.

## 11. Expected gain and its source

`[HYP]` A stopping rule based on the survival curve saves ≥ 5 % of wall time on runs that are already
optimal (fl1400-class cells where all entries converge by 10 s: `cost_at_budget` 20 127 at 10/20/60 s
in `sd_dev_quad`) and cost nothing when improvements are still arriving. Source: *less wasted budget*.

## 12. Expected cost

Negligible per run; the data is already logged.

**Instrument constraint (blocker).** `[MEASURED]` `vendor/builds/r4-src/SRC/FindTour.c:86-96` writes one
row per completed trial with header `trial,time_s,cost,penalty,improved,prec` — and nothing else. The
host holds **1 371 `trials.csv`** files, not the 25 stated in an earlier brief to this route. The
field set is still the blocker: `improved` is a 0/1 flag against the *current* best, so a Kaplan–Meier
curve over "time to a target cost" can be built from `time_s`+`cost` alone, but anything needing the
trial's candidate set, kick, or move mix (the stratified-by-phase estimator in §6.3) needs an
**instrument extension before** any analysis — there is no existing data that can answer it.

## 13. Minimal falsifiable experiment

| item | value |
|---|---|
| instances | fl1400 (saturated at 10 s → stopping is safe), pr2392, d1291 (not saturated) |
| data | `sd_dev_*/**/meta.json` + R4 trial CSVs if present |
| control | no stopping (run to budget) |
| measure | (i) fraction of improving runs stopped early wrongly, (ii) wall time saved on saturated runs |
| threshold | wrongly-stop ≤ 2 % of improving runs and save ≥ 5 % wall on saturated runs |
| cost estimate | ≤ 10 CPU-minutes (log analysis only) |
| artifact | `tsp/routes/r6_b10/data/survival_stop.json` |

## 14. Prior TSP attempts

`F4-LS-001` (elapsed-trial fraction), `F4-LS-003` (last-improvement fraction) are the same idea as
*features* at the trial level; they are prior-route records and measured at seed-noise level as
predictors. This record differs in using the censored-distribution estimator rather than a per-trial
feature.

## 15. Risks and kill criteria

1. All-censored data → no curve.
2. Non-stationarity within a run makes a single curve meaningless → stratify or drop.
3. Wrong early stops cost more than they save (a single early stop on a run that would have improved is
   the kind of loss `E5-A7-002` warns about for zero-gain exits).
