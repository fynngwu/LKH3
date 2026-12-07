# ALG7-A9-001 — The AMSO loop: compress, solve the fragment problem exactly, expand, polish

- **Type:** Algorithm
- **Route:** R7A9 (Prototype D)
- **Owner:** Lead (route A9's module was written by the Lead after the subagent cap)
- **Date:** 2026-12-07
- **Status:** tested (the loop runs and is verified; its yield is E7-A9-001)
- **Strength:** proved (the accounting), numerical (the yield)
- **Provenance:** [ORIGINAL combination]; components are D7-A1-001, ALG7-A5-001 and
  LKH-3.0.6 as the fine optimiser.
- **Review:** unreviewed
- **Dependencies:** D7-A1-001, ALG7-A5-001, E7-A1-001, E7-A3-001

## Statement

```
AMSO(instance, B, seed, mode, source, m)
  t0 <- clock
  if source == cons:        build K-1 member tours inside B, then the incumbent
  warm  <- initial tour from the fine solver within warm_share*B
  best  <- warm (verified)
  repeat until clock - t0 >= B (or rounds exhausted):
      F     <- fragment system of `best` by `source` (m fragments)
      (π,o) <- exact DP over F if m <= 16, else nearest-neighbour + 2-opt over
               the supernode matrix with exact per-order orientations
      cand  <- expand(F, π, o); verify
      best  <- min(best, cand)
      polish <- fine solver (LKH with INITIAL_TOUR_FILE) or 2-opt, within the
                remaining budget
  return best, results, and a timestamped stage trace
```
Every stage is timestamped; `cost_at_budget` is the best verified cost whose
stage *ended* at or before `B`. `mode ∈ {hybrid, standalone, dp_only}` selects
LKH / numpy local search / the identity arm as the fine solver.

## Assumptions

A budget is end-to-end wall clock and includes every LKH invocation, the DP, and
verification. The fine solver's overshoot (LKH checks `TIME_LIMIT` only between
trials) is charged to the same clock; the reported metric is what each arm had
produced *inside* the budget.

## Motivation

Prototype D must exist as a running solver, not a diagram, for the round's claim
"compression does not pay" to be a statement about a real system: the negative in
E7-A9-001 is produced by a loop whose components are individually correct.

## Derivation

The loop is modular in the sense of the charter §4: fragment source (A1/A3), exact
fragment solver (A5), fine solver (LKH or 2-opt), and the accounting layer. Two
invariants are asserted rather than assumed:

1. **monotonicity** — `best` only decreases (every replacement is verified);
2. **identity arm** — with `source = inc`, `mode = dp_only` and no polish, the
   loop must return exactly the input cost, because the incumbent's own
   arrangement is feasible (D7-A1-001 Corollary A). The selftest asserts
   `0 ppm` on eil101 at `m = 4, 8, 16`.

## Evidence

```
.venv/bin/python -m tsp.routes.r7_a9.amso --selftest      # 0 failures, 14 checks
OMP_NUM_THREADS=1 taskset -c 17 .venv/bin/python tsp/runs/r7_a9/run_main.py
.venv/bin/python -m tsp.routes.r7_a9.analyze
```
The selftest checks the identity arm, the `rand`/`disp` sources' validity, and
that the loop's coarse solver equals the independent reference DP on a real cell.
The measured table is E7-A9-001 (`tsp/runs/r7_a9/results/main_table.md`).

## Scope and known weakness

The loop cannot create information: if the fragment class contains nothing better
than the incumbent (E7-A5-001) and the fine solver is LKH, the loop reduces to
"LKH with a budget split", which is why its measured result is ties and one loss.
The `cons` arm is the only one that spends budget *before* the fine solver, and it
DNFs in 11/16 cells — a property of the mechanism (E7-A3-001), not a bug.
