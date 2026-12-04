# H6-B7-001 — Persisting the end-of-trial don't-look state into the next trial reduces node examinations per trial by ≥ 20 % without losing cost-at-budget

- **Type:** transfer hypothesis
- **Route:** B7
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B7-001, K6-B7-002
- **Target module(s):** RESTORE, MEMORY, LOCAL, PERTURB
- **Regime:** symmetric TSP, n = 1k–5k, `TIME_LIMIT` 10 s and 60 s, LKH-3.0.6 defaults otherwise
- **Priority:** gain=5 match=3 maturity=4 cheap=3 novelty=5 overhead=3 difficulty=4 → **13**

## Statement

Persisting the final don't-look state of trial t−1 into trial t (instead of re-deriving it from
`InBestTour`) reduces node examinations per trial by ≥ 20 % at equal trial count, and does not lose
more than 100 ppm of cost-at-budget on ≥ 5 of 6 dev instances at 3 seeds.

## Mechanism

`[MEASURED]` LKH already masks nodes (source: `LinKernighan.c` activation guard + `LKH.h:29`), but the
mask is computed from the *incumbent*; `[MEASURED]` D6-B7-001 shows it leaves 0.13–0.60 % of nodes
active after a kick on the reference tour of `fnl4461`/`pr1002`, i.e. it cannot distinguish "finished"
from "never tested". The persisted flag *can*: a node whose neighbourhood the previous trial's descent
already closed is done unless the kick changed one of its edges. The produced invariant is the same as
LPA*'s "`U` holds exactly the inconsistent set", with `U` = the active list.

## Prediction (pre-registered)

- Metric: node examinations inside `LinKernighan()` per trial (instrumented counter), paired by
  (instance, seed, budget).
- Direction and bracket: 20–60 % fewer examinations; cost-at-budget difference in [−100, +20] ppm.
- Unit: 6 instances × 2 budgets × 3 seeds × 2 arms = 72 paired cells, wall-honest timing (R1 F5).

## Falsification condition

Examination reduction < 20 % on ≥ 3 of 6 instances, **or** any instance loses > 100 ppm at 10 s,
**or** (the structural falsifier) the reduction appears only because fewer trials ran.

## Known blockers from Rounds 1–5

- `research/notes/r1-anytime-scheduling.md` P3: 2–3× more trials at B=60 did not change cost
  (5,077,851 vs 5,077,931) — *more/cheaper trials do not by themselves buy quality* in the tail.
  This hypothesis is therefore **weaker than it looks**: it must show a *regime* (large n, short
  budget) where trials are scarce, otherwise it repeats R1's negative.
- `E5-A7-002`: zero-gain exits are worse than kicks. The persisted state risks exactly the failure
  mode of a cost-preserving exit (skipping work that would have raised cost and escaped). Counterargument:
  persistence skips *examination*, not the kick, so the escape mechanism is untouched.
- `E4-LS-001`: the kick is inactive for symmetric TSP in the default config, so the mask's condition
  `Trial > 1 && both edges in best tour` is the only active guard; this hypothesis starts from that
  corrected premise, not from the brief's "reactivates all nodes" phrasing.

## Minimal experiment

| item | value |
|---|---|
| instances | `fnl4461`, `pcb3038`, `pr2392`, `d1291`, `fl1400`, `c1k` (dev only) |
| control | same binary, `R6_PERSIST=0` (re-derive mask each trial) |
| budget | `TIME_LIMIT` 10 s and 60 s |
| seeds | 3 |
| success threshold | median reduction ≥ 20 % with ≤ +20 ppm cost on 5/6 instances; no cell > 100 ppm worse |
| cost estimate | 72 runs × 10–60 s ⇒ 25–45 CPU-min; one process, `OMP_NUM_THREADS=1` |
| artifact path | `tsp/routes/r6_b7/` |

## Expected payoff if true

A per-trial cost reduction that converts into a meaningful quality win only in the
`B < T_break_even` regime (large n, short budgets) — the same regime R1 identified as the only one the
anytime change can win, and where the DNF cliff (`B < T_first_trial`) currently decides.

## Kill criteria

1. The examination reduction is < 10 % (the mask is already doing the work).
2. The persisted flags are wrong often enough that the recovery cold pass exceeds the saving.
3. Cost-at-budget moves by < 50 ppm on all 6 instances — the R1 P3 scenario; stop regardless of the
   per-trial gain.

## Dependencies and links

Competes with H6-B7-002 (same instrument); composes with K6-B7-004 (analytic shot at the boundaries
of the surviving pieces). Needs F6-S1's clustering feature to stratify `c1k`/`fl1400`. Populates the
`{LOCAL, RESTORE} × incremental-reuse` row of the S2 matrix.
