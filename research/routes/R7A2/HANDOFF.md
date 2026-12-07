# R7A2 HANDOFF — route A2 (Round 7), stopped early at the Lead's instruction

**State: INCOMPLETE. No benchmark was run. No record was written.**
The Lead capped subagent concurrency at 3 on 2026-12-07T10:34 and instructed
route A2 to stop starting experiments, write this handoff and finish.  Nothing
in `tsp/runs/r7_a2/` exists; there is no measured table.

## What is on disk

| file | state |
|---|---|
| `tsp/routes/r7_a2/multiscale.py` | ~1050 lines, importable, **selftest NOT passing** (1 failure, see below) |
| `research/routes/R7A2/NOTES.md` | running notebook, final entry appended |
| `research/routes/R7A2/HANDOFF.md` | this file |

Nothing else was written.  No `tsp/runs/r7_a2/`, no `REPORT.md`, no `R7A2-*`
record (deliberate: a record requires a measured verdict, and there is none).

## What works (and was observed working)

* `tourlib` foundation: `.venv/bin/python -m tsp.routes.r7_common.tourlib --selftest`
  → **0 failures** (ran at 10:25).
* `_contiguous_cut(tour, size, D)` — own 10-line cutter on `tourlib.Fragment`.
  Balanced chunk sizes from `_split_sizes`; unreversed consecutive windows; it
  is a partition of V for every size (verified by hand on 20/60/300-node tours,
  and by the selftest's size sweep).  An earlier "slide the window back one"
  direction heuristic was **removed**: it broke the partition (overlap/gap) and
  the constraint "never weaken a failing check" forbids shipping it.  `D` is
  accepted for interface symmetry but cannot move a boundary without breaking
  the partition.
* `hierarchy(inst, tour, levels, sizes)` — levels cut from the same tour, each
  a partition, identity arrangement cost == tour cost (passes).
* `contraction_stats(...)` — passes against a printed hand-computed 40-node
  example: ratio 10.0, frozen_frac 36/78, internal 36, boundary 8,
  edge_agreement 1.0, cross_edges 4, intra-2opt moves 0.
* `vcycle(inst, tour, cfg)` — runs end to end and returns harness-verified tours.
  Observed on `r7_clustered_150_s2` (selftest print line):
  `6235484 -> 550911` from a random start; `fine-only 816375`; `2-opt alone 466574`;
  `from-2-opt-optimum coarse+fine 444838, continues_tour=True`.
  This is already the expected finding shape (see "Hypothesis" below).
* `--bench` box (`run_bench`, `coarse_diag`, `write_markdown`) is written but
  **never executed**.

## What is unverified / failing

1. **Selftest: 1 failure.**
   `FAIL: 2-opt terminates at a 2-opt optimum (best residual gain 37987, 0 moves)`
   in check 5 of `selftest()`.  The descent itself is fine and idempotent
   (`moves=0` on restart, cost == harness length), and instrumented runs show a
   max residual gain of **0** right after the first descent, so the 37987 value
   is produced by the check's own enumeration loop and its bookkeeping was not
   pinned down before the stop order.  Command:
   `timeout 900 .venv/bin/python -m tsp.routes.r7_a2.multiscale --selftest`
   Exit code 1.  **Do not report numbers from this module until this is 0.**
2. **2-opt fixes made late.** Two real bugs were found and fixed while
   finalising (an index/node off-by-one in the old `two_opt_descent` that made it
   non-improving, and `_two_opt_run` now guards out-of-range node ids); the
   surviving `two_opt_fast` is the single implementation used by all arms.  None
   of this is validated end-to-end by a passing selftest yet.
3. The benchmark protocol from the brief (eil101/u1k/c1k/g1k × seeds 1,2,3 ×
   budgets 2 s / 10 s, matched-budget 2-opt, per-stage split, coarse-correction
   diagnostic) is **not run**.  Budget used: well under 5 CPU-min, all single core.

## Hypothesis for whoever picks this up (the part worth keeping)

Charter §3.1 + E5-A8-003 make the frozen-fragment class unable to improve an
incumbent.  The only places a V-cycle can act are therefore:

* **init**: multilevel *construction* (coarsen the node set → greedy insertion
  on the coarse metric → nearest-partner expansion).  This is the classical
  chained-LK first stage and is the only genuinely non-frozen step.
* **widen**: 2-opt *inside* each fragment's released path, then re-cut.
* **coarse**: solving the contracted problem over block *representatives* on the
  exact sub-metric (identity restriction), not over frozen path systems.

On a random start, the multilevel init should beat a cold 2-opt by a clear
margin (the selftest's 550911 vs 816375 line is of that shape, one instance, and
is **not** a result).  From a 2-opt optimum, `coarse` provably returns the
incumbent (`continues_tour=True`), so the measured expectation is **Δ = 0** from
the coarse-correction diagnostic, with the mechanism being the frozen class.
If that is what the measurement shows, the record is a negative
(`X7-A2-001`), not `E7-A2-001`.

## Commands

```
# foundation
.venv/bin/python -m tsp.routes.r7_common.tourlib --selftest
# selftest (currently 1 failure)
OMP_NUM_THREADS=1 taskset -c 3 .venv/bin/python -m tsp.routes.r7_a2.multiscale --selftest
# benchmark box (never run; writes tsp/runs/r7_a2/results/box1.{json,md})
OMP_NUM_THREADS=1 taskset -c 3 .venv/bin/python -m tsp.routes.r7_a2.multiscale --bench \
  --instances eil101,u1k,c1k,g1k --seeds 1,2,3 --budgets 2,10 --procs 2 \
  --out tsp/runs/r7_a2/results/box1
```

## Ownership / hygiene

Wrote only under `tsp/routes/r7_a2/` and `research/routes/R7A2/`.  Imported no
A1/A3/A5 module.  `tsp/routes/r7_a2/__pycache__/` exists (regenerable; it is
ignored by git).
