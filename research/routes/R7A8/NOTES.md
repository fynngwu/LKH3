# R7A8 — NOTES (running log, append-only)

## 2026-12-07 ~10:25 — start

- Read BRIEF, CHARTER, TAXONOMY_ROUND6, TABLE_ROUND6, K6-B10-001, `tsp/features/extract.py`.
- `tourlib --selftest` → 0 failures at start.
- `tsp/runs/r7_a*/results/` contained **no CSVs** at start (A1 had JSON/MD,
  A4/A7 empty). Round-7 result CSVs therefore had to wait.
- Extractor timings measured: pr2392 0.54 s, u1k 0.16 s, c1k 0.17 s (one pass).

## ~10:30 — extractor drift investigation

- `pr2392, pcb3038, u1k` reproduce TABLE_ROUND6 inside 0.5 % (max 1.15 % on a
  2-significant-figure column). No drift that matters.
- Found the integer-bbox quantisation of `dns_nn_mean_raw` (eil101 0.013270 vs
  0.013479, pr1002 0.018965 vs 0.019012). Diagnostic only.
- Found that `align_axis_purity` (a) cannot separate a perfect lattice from an
  equal-NN isotropic set (both 72.00 / nn_cv 0.000), (b) drops to 44.7 for a
  45°-rotated lattice. Built `align_axis_dev_frac` to replace it inside the
  classifier; measured 45 TSPLIB instances (purity > 10 ⇔ dev > 0.5 on all but
  the degenerate ones).

## ~10:35 — REJECTED approach (recorded so nobody repeats it)

- Tried `align_axis_purity_max` (purity maximised over rotations 0..165°) as the
  rotation-invariant fix TAXONOMY §4.1 suggests. Measured: relabels ts225
  C2→C0, m5k C3→C0, keeps pcb3038 at 13.3. Rejected as classifier input;
  computed and reported for interpretation only.
- Tried a nested search over rotation angles for an "invariant purity"; got
  round-number separations (0.010 vs 0.167) that looked too clean to trust.
  Removed.

## ~10:40 — classifier final

- Rule: `align_axis_dev_frac > 0.5` ⇒ lattice (split C2/C8 by
  `align_mode_frac > 0.25`), falling back to `align_axis_purity > 10` when the
  dev statistic is unavailable. Agreement with TABLE_ROUND6: 29/31
  (m5k→C0, pr1002→C1, both documented).
- `n >= 300` guard on the purity *fallback* only (TAXONOMY §8.4); with the dev
  statistic the guard is unnecessary and `pr124/pr264/tsp225` (n < 300) recover
  their published labels.

## ~10:42 — statistics

- Clustered bootstrap on instance degenerates at n_inst ≤ 6 (percentiles can only
  drop singletons). Replaced as a *lower* bound by a Wilson bound on
  1-in-(n_sig+1) successes: 0.44 at 5 instances, 0.51 at 6, 0.62 at 10. A class
  with all-1.0 yields and 5 instances cannot reach `signal` — intended.
- SIGNAL_FRAC_LO frozen at 0.35 before any Round-7 data was read.
- `cell_stats` division-by-zero on all-zero cells fixed.

## ~10:45 — smoke test of the CLI (no solver)

- A9's `main.csv` appeared (37 rows, 3 instances: eil101, r7_uniform_100_s42,
  r7_uniform_500_s42). No `frag_source` column; the variant is in `arm`.
- `--table 'tsp/runs/r7_a*/results/*.csv'` → 10 cells, all
  `variant:amso_{inc,cons,disp,rand}` at 0.00 over 2 instances × 2 seeds →
  **no data**. Table saved as `tsp/runs/r7_a8/results/scope_smoke_r7.md`.
- Reported skipped columns: cost, wall_s, frozen_frac, log2_reduction, stages,
  note.

## ~10:50 — STOP ORDER from the Lead

- User capped subagent concurrency at 3; Lead: stop new experiments, write
  HANDOFF + final NOTES, leave `scope.py` for the Lead to run.
- Therefore: **no mechanism × class measurement, no E7-A8-001 record.** The
  record would have stated an applicability that was never measured.
- Final selftest after the last patches: 45 PASS / 1 labelled FAIL
  (`tsp/runs/r7_a8/selftest.log`). The labelled failure is a power property:
  `predict` needs ~+45 pts of held-out accuracy over the majority baseline; the
  4-class 0.9/0.5/0.1/0.3 planted table sits at ~+30 and correctly returns
  "no signal".


## 2026-12-07 — final state (after the Lead's stop order)

- No solver run was made by this route (0 CPU-min of solver time).
- `scope.py` selftest: 45 PASS, 1 labelled FAIL, 17 s
  (`tsp/runs/r7_a8/selftest.log`).
- Smoke table from A9's CSV only: `tsp/runs/r7_a8/results/scope_smoke_r7.md`
  (+ `scope_rows.csv`, `scope_features.csv`) — all cells `no data`.
- E7-A8-001 **not minted**: an applicability record would state a mechanism–class
  result that does not exist yet. The Lead runs the command in `HANDOFF.md`.
- Files written: `tsp/routes/r7_a8/{__init__.py,scope.py}`,
  `tsp/runs/r7_a8/{selftest.log,results/*}`,
  `research/routes/R7A8/{REPORT.md,HANDOFF.md,NOTES.md}`.
- Nothing outside those paths was modified (`tsp/features/`, `tsp/harness.py`,
  other routes untouched).
