# H6-B8-003 — Two-time-scale quality EMA restart trigger beats LKH's fixed stagnation rule on large-n dev instances

- **Type:** transfer hypothesis
- **Route:** B8
- **Owner:** b8-sat2
- **Date:** 2026-12-04
- **Status:** proposed (with a pre-registered **offline gate** that must pass first)
- **Derived from:** K6-B8-006 (restart schedules), K6-B8-003 (EMA statistics)
- **Target module(s):** RESTART, MEMORY, BUDGET
- **Regime:** dev instances with many trials at the budget: pr2392, pcb3038, fnl4461; 30–120 s budget; seeds 1–3
- **Priority:** gain2+match3+maturity4+cheap4+novelty2 = 15; overhead 2 + difficulty 2 = 4; 15 − 4 = **11**

## Statement
A restart trigger that compares a fast EMA (α_f = 0.4) of per-trial quality `q_t` to a
slow EMA (α_s = 0.02) and restarts (increases kick magnitude by one double-bridge and
resets the trial counter) when `fast > 1.25 · slow` after ≥ 10 trials improves mean tour
quality at a fixed 60 s budget by ≥ 0.03 % over LKH-3.0.6's default stagnation rule on
≥ 2 of 3 dev instances, **and passes an offline gate** before any run.

## Mechanism
Glucose's restart rule asks: "has the recent rate of *useful* progress fallen relative to
the longer-run rate?" LKH's stagnation rule asks only "has the best tour not improved
for N trials?", a one-time-scale counter. The two-time-scale comparison adapts to the
instance's own improvement cadence: on a hard instance where improvements are rare
everywhere, a fixed N fires spuriously; on an easy one where improvements are dense, it
fires late. The statistic `q_t` is LKH's own (no new machinery), so the mechanism is a
*trigger*, not a new operator.

## Prediction (pre-registered)
- Offline gate (no LKH run; ≤ 10 min): reading existing per-trial logs
  (`vendor/builds/r4-src/LKH` with `R4_TRIAL_FILE`, seeds 1–3, 60 s, on pr2392, pcb3038,
  fnl4461), a two-feature logistic model of "next trial improves" using
  `(fast/slow EMA ratio, trials since last improvement)` must reach AUC ≥ 0.60 on
  held-out trials of ≥ 2 of the 3 instances. **The hypothesis is not run** if the gate
  fails (then status → `refuted-before-run`, and K6-B8-006's screening stands).
- Online: mean cost at 60 s, paired per instance/seed, improvement ≥ 0.03 % on ≥ 2 of 3.

## Falsification condition
Offline AUC < 0.60 on ≥ 2 of 3 (gate fails), **or** online mean improvement < 0.03 % on
≥ 2 of 3, or any instance worse by > 0.05 %.

## Known blockers from Rounds 1–5
- `research/notes/r1-anytime-scheduling.md`: stall-triggered restart and time-budget
  scheduling are **standing negatives**. This hypothesis is *near* the same line. The
  mechanism-level difference we claim: r1's trigger was the fixed stagnation counter
  (i.e. the same statistic LKH already uses), while this uses a two-time-scale
  comparison of per-trial quality that has never been evaluated. The offline gate exists
  because that difference may be immaterial; if the gate fails, this hypothesis is
  `abandoned` with the r1 negative as the reason, and that is an acceptable outcome.
- `F4-LS-002`: repeat detection as a restart trigger was at seed noise.
- `E4-AT-001`: short-budget attribution is interaction-dominated — hence the ≥ 10-trial
  minimum window and the large-n instances.

## Minimal experiment
| item | value |
|---|---|
| instances | pr2392, pcb3038, fnl4461 |
| control | default LKH stagnation rule, identical seeds and budget |
| budget | 60 s per run; 3 instances × 3 seeds × 2 arms = 18 runs = 18 CPU-min |
| seeds | 1, 2, 3 |
| success threshold | ≥ 0.03 % mean improvement on ≥ 2 of 3, no instance worse by > 0.05 % |
| cost estimate | offline gate ~10 min CPU; online ~20 CPU-min plus wrapper (~1 h) |
| artifact path | `tsp/routes/r6_b8/restart/` |

## Expected payoff if true
A cheap, instance-adaptive trigger. If false, it firmly closes the *statistic* half of
the restart question, which is currently only partially closed (the r1 negative used a
crude trigger) — a negative here is worth as much as a positive for S2's screening.

## Kill criteria
1. Offline AUC < 0.60 (the statistic carries no predictive information) — do not run.
2. Online improvement only on the largest instance and within seed noise — abandon.
3. The trigger fires almost always or almost never (> 80 % / < 5 % of trials) — it is
   not a trigger but a constant.

## Dependencies and links
Uses K6-B8-003's EMA machinery; independent of H6-B8-001/002 (different resource: wall
budget). S2 rows: `RESTART × SAT`, `MEMORY × SAT`.
