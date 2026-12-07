# R7A2 — Multigrid / V-cycle migration: hierarchy, contraction, coarse correction

Read `research/ROUND7_CHARTER.md` (§1, §2, §3, §6, §8). Foundation:
`tsp/routes/r7_common/tourlib.py`. Path: `tsp/routes/r7_a2/`.

## Inherited (do not re-litigate)
`E5-A8-003` (multilevel coarsening is exact containment in the fixed objective),
`E5-A5-001` (coarse reordering 0/17 on 2-opt optima), `C5-A5-001` (residual is
fine-scale). Your job is **not** to re-run those. It is to answer the one
question they leave open: *does a V-cycle organisation — coarsen, solve, expand,
smooth, re-coarsen — buy anything at equal budget when it is the whole solver,
not a move class on a converged tour?*

## Deliverable (code)
`tsp/routes/r7_a2/multiscale.py` with `--selftest`:

```python
hierarchy(inst, tour, levels=3, sizes=(2,4,8)) -> list[list[Fragment]]  # level 0 finest
vcycle(inst, tour, cfg) -> dict    # one V-cycle: coarsen, solve coarse (greedy+2opt
                                   # over fragments), expand, 2-opt smooth; cfg has budget_share
contraction_stats(inst, frags, tour) -> dict  # contraction ratio, boundary nodes, edge agreement
```
Own your own `_contiguous_cut(tour, size)` (10 lines on `Fragment`); **do not
import A1's module** — wave-1 routes must not block on each other.
Selftest: hierarchy partitions V at every level; expansion of the identity
arrangement reproduces the tour cost; `contraction_stats` agrees with a
hand-computed 40-node example printed in the selftest output.

## First experiment (≤ 30 CPU-min, single core)
Standalone V-cycle vs. matched-budget plain 2-opt descent from the same random
start, on eil101 / u1k / c1k / g1k, 3 seeds, budgets 2 s and 10 s. Report
cost, wins/losses, and the per-stage time split. Then one **coarse-correction
diagnostic**: after the fine solver converges, how much does one V-cycle move
the cost (this is allowed to be 0; report it as such, with the mechanism named).
Tables → `tsp/runs/r7_a2/results/`.

## Records
`research/empirical-findings/R7A2-001-vcycle-equal-budget.md` (E7-A2-001) or
`research/counterexamples/R7A2-001-…` (X7-…) if the V-cycle loses.

## Kill criterion
If V-cycle cannot beat matched-budget 2-opt from a random start on any of the
four dev instances at 10 s, that is the result: write it up as a negative with
the cost decomposition, and stop (`HANDOFF.md`).
