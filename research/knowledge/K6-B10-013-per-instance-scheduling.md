# K6-B10-013 — Per-instance scheduling vs algorithm selection (the schedule is the instance, not the solver)

- **Domain:** algorithm selection (scheduling variant of the SATzilla / scheduling papers lineage)
- **Route:** B10
- **Owner:** b10-mlselect
- **Date:** 2026-12-04
- **Status:** profiled (screened against a known-invalid data source)
- **Maturity:** production
- **Modules:** SELECT, BUDGET
- **Scores:** gain=2 match=4 scope=4 overhead=2 difficulty=2 maturity=4 novelty=2 cheap=5 → priority=13
  (gain 2 + match 4 + maturity 4 + cheap 5 + novelty 2 = 17; − overhead 2 − difficulty 2 = 13)
- **Sources:**
  - **In-repo:** `tsp/runs/r1sched/<tag>/<inst>/<budget>/seed1/meta.json` — the Round-1 config grid
    (19 tags) with fields `params`, `preproc_s`, `ascent_s`, `n_trials`, `tle`, `cost_at_budget_wall`.
    Read this session; first cell: `p1_ip1000/u5k/1s` → `wall_s 16.0, preproc_s 15.89, ascent_s
    14.66, n_trials 0, tle 1, cost_at_budget_wall null`.
  - `research/algorithm_eval_protocol.md` §B (budget definition, "post-budget improvements never
    count").
  - `[LIT-UNVERIFIED]` Xu, Hoos, Leyton-Brown "Hydra"/"scheduling" papers on per-instance solver
    schedules (portfolio construction, cap different solvers on one instance). Not fetched.

## 1. Origin problem and history

A portfolio can be used two ways: **selection** (commit to one solver per instance) or **scheduling**
(split the time budget across several solvers on the same instance). Scheduling wins when solvers are
complementary at *different stages* — one explores, another exploits an incumbent. Both were studied
in the SAT/QBF portfolio systems.

## 2. Core mechanism and data structure

A schedule is a vector `(a_1, t_1), (a_2, t_2), …` with `Σ t_i = B`. `[MEASURED]` The r1sched grid is
the material for this: 19 schedules of wall time on 4–5 instances. Data used: `cost_at_budget<log>` per
cell.

## 3. Why it wins

Selection wastes the budget on architecture when another entry is only slightly worse but cheaper to
start; scheduling can capture the incumbent hand-off (EAX or LKH initial tour from a quick heuristic),
which selection cannot. This is the "cross-solver synergy" argument.

## 4. Complexity

Same as selection: `O(k)`. The data requirement is schedules, not single entries.

## 5. Implementations

None needed; the LKH driver already accepts an initial tour (`INITIAL_TOUR_FILE`) and a parameter file,
which is exactly a schedule element.

## 6. Preconditions and known limitations

1. **Valid per-element data.** The r1sched 1 s cells are not valid schedules: at `u5k` every cell hits
   the time limit before the first trial (`n_trials = 0`, `tle = 1`). A schedule built on them is a
   schedule of preprocessings.
2. Hand-off requires that the second entry can consume the incumbent — true for LKH, EAX builds its own
   tours (`[LIT-UNVERIFIED]`).
3. `algorithm_eval_protocol.md` requires matched-budget control; a schedule needs its own control
   (same total time, one entry).

## 7. TSP sub-problem match

`SELECT` / `BUDGET`.

## 8. Transfer: whole algorithm or mechanism only

`whole` but data-starved: the only defensible schedules today are the 60 s `p3_*` cells (n = 1
instance: u5k), so nothing can be estimated.

## 9. Target instance families

`n ≥ 1k` with preprocessing < 20 % of budget; at `u5k` the measured preprocessing is 15.89 s, so only
≥ 60 s budgets qualify.

## 10. Integration with LKH or our stack

`tsp/libsel/schedule.py`: run entry 1 for `t1`, take `besttour`, launch entry 2 with
`INITIAL_TOUR_FILE` for `B − t1`. This is the same wrapper as `K6-B10-003` minus the adaptation.

## 11. Expected gain and its source

`[HYP]` Up to the `r1sched`-measured config spread (1 019 ppm at `u5k` 60 s between `p3_delau_ip0` and
the best; 1 483 ppm for `p3_nn`) if the per-stage gains are additive; realistically a fraction of that.
Falsified if a 20/40 s split does not beat the better single entry by ≥ 200 ppm.

## 12. Expected cost

Two entries' startup overhead; at `u5k` that is ~2 × 15 s of preprocessing — eats half a 60 s budget.

## 13. Minimal falsifiable experiment

| item | value |
|---|---|
| instances | u5k (only instance with a valid 60 s grid), plus pr2392/pcb3038 at 60 s (new cells needed) |
| control | best single 60 s entry on the same instances |
| schedule | 20 s `p3_quadrant` → 40 s `p3_delau_ip100` with initial tour |
| threshold | beat the better single entry by ≥ 200 ppm on ≥ 2 of 3 |
| cost estimate | ~15 CPU-minutes (3 × 2 × 60 s, 2 seeds) |
| artifact | `tsp/routes/r6_b10/data/schedule_handoff.json` |

## 14. Prior TSP attempts

Round 1 built exactly this grid (`r1sched`) but as *single-config* runs, not schedules; and with
invalid small-budget cells. `E4-RK-001`/`E4-AUX-001` are about *within-solver* decisions, not schedules.

## 15. Risks and kill criteria

1. Preprocessing dominates every schedule → no time for two stages.
2. Incumbent hand-off does not improve the second stage (LKH restarts its ascent anyway).
3. Scheduling gains are additive only on paper; the per-cell spread is seed noise (`K6-B10-011`).
