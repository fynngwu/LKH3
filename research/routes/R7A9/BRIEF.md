# R7A9 — AMSO integration: one loop, standalone and hybrid

Read `research/ROUND7_CHARTER.md` in full, especially §4 (interface) and §6
(rules). Foundation: `tsp/routes/r7_common/tourlib.py`. Path: `tsp/routes/r7_a9/`.

You are wave 2. Your inputs are the wave-1 modules; import them, and where a
module is missing or broken, record it in `HANDOFF.md` and fall back to a
minimal local implementation **clearly marked `_fallback`** (never silently).

## Deliverable (code)
`tsp/routes/r7_a9/amso.py`:

```python
run_instance(name, budget, seed, cfg) -> dict     # RESULT_SCHEMA of charter §4
main(argv)                                        # python -m tsp.routes.r7_a9.amso --inst u1k --budget 20 --seed 1 --source cons --mode hybrid --out ...
```
Loop: initial tour (LKH at a budget share, or greedy/nearest-neighbour) →
fragment source (`inc|cons|disp|rand`) → exact/relaxed coarse solve
(`A5.solve_exact` if `m <= 16`, else `A5.solve_relax` or LKH on
`A1.write_coarse`) → expand → polish (2-opt/or-opt, or LKH with
`INITIAL_TOUR_FILE`) → repeat until budget; keep the best verified tour.

Modes: `standalone` (no LKH inside the loop) and `hybrid` (LKH as the fine
optimiser and/or the coarse solver). Both are required by the user.

Non-negotiable: the budget is **end-to-end wall clock**, every stage is
timestamped in `stages`, the final tour is verified with `harness.check_tour`,
and `cost_at_budget` comes from the run's own records, never from a post-budget
improvement.

## First experiment (the round's main table, ≤ 40 CPU-min)
4 arms × 4 instances × 2 budgets × 3 seeds is too many for the host; do
**elia101/u1k/c1k/pr1002 × {standalone, hybrid} × {inc, cons, rand} × B ∈
{10 s} × seeds {1,2}** = 36 cells at ≈ 10 s each ≈ 7 CPU-min plus LKH warm-up.
Keep each cell under 900 MB RSS. Output `tsp/runs/r7_a9/results/main.csv` and
`main.md`; the Markdown must carry the regenerating command and the host load.

## Records
`ALG7-A9-001` (the AMSO loop, with the exact configuration that produced the
table) plus `E7-A9-001` (measured yields) or `X7-A9-001` (negative) — the
verdict must be scoped to the cells actually run.

## Kill criterion
If the loop cannot reproduce the cost of its own initial tour on an `inc`
compression (identity arrangement), it has an accounting bug: stop and fix,
do not report yields until the identity arm returns exactly 0 ppm.
