# Lead response to R8AUD (2026-12-07)

The independent audit of commit `7be1550` is in `REPORT.md`.  This response
records each finding, the fix, and the evidence.  The audit's verdicts are not
rewritten; this file documents the follow-up state.

## Blocking issues

### F1 — unequal effective budget (LKH 85 %, EAX 100 %)

**Resolved by symmeterising the primary arms.**  A new arm
`eax-restart-85` is killed at the same 85 % wall budget as LKH; it is now the
primary EAX arm in the M2 report and index.  `eax-restart` at 100 % wall is
retained only as a sensitivity bound.

Calibration (20 instances × 5 seeds, 10 s):

| arm | comparison | better | equal | worse | mean gap change |
|---|---|---:|---:|---:|---:|
| `lkh3-multi` | 100 % vs 85 % | 3 | 95 | 2 | −0.00107 pp |
| `eax-restart` | 85 % vs 100 % | 0 | 69 | 31 | +0.03075 pp |

Artifacts: `../R8M2/budget_calibration.md`,
`../R8M2/budget_calibration_eax.md`; code
`tsp/routes/r8_m2/calibrate_budget.py`.

Primary numbers after the change: LKH-3 multi 10 s **0.912** (unchanged);
`eax-restart-85` 10 s **0.696** (was 0.746 at 100 %).  The five both-hard
instances are unchanged.  The 60 s subset was rerun for `eax-restart-85`
(125 cells); the common-failure set remains empty.

Residual limitation: LKH's internal clock is CPU time, so 85 % wall is not
exactly 85 % CPU on a loaded host.  The 85 % constant is now calibrated and
disclosed, not assumed.

### K1 — M2 §4 per-instance table copied from the withdrawn v1 campaign

**Fixed.**  The table was regenerated from
`classification_10s.json` (v2, `eax-restart-85`).  New values:

| instance | LKH gap / success | EAX gap / success |
|---|---|---|
| `eax_70_101` | 0.289 / 0/5 | 0.289 / 0/5 |
| `eax_91_105` | 0.000 / 3/5 | 0.155 / 0/5 |
| `eax_22_90` | 0.101 / 1/5 | 0.101 / 2/5 |
| `eax_55_91` | 0.058 / 0/5 | 0.000 / 3/5 |
| `eax_6_104` | 0.000 / 3/5 | 0.320 / 1/5 |

### F2 — `over_budget` cells counted in the optimal-rate denominator

**Fixed by reporting both denominators.**  `summary.md` now has `DNF/over`,
`valid`, `optimal (all)` and `optimal (valid)` columns.  The report says
`optimal` is over all attempted cells and points to the valid-denominator
number; at 10 s both coincide (DNF = 0).  At 1 s, `lkh3-multi` is 0.722 over all
cells and 0.778 over valid cells.

## Non-blocking findings

* **F3** — an `ok` cell can have process wall > budget because the runner allows
  0.5 s for shutdown/merge.  Acceptance is by the **tour file mtime**, not
  process exit; this is now stated explicitly in M2 §3.1.  `over_budget` is set
  only when the tour itself is late.
* **F5** — 0.1/1/10 s are separate fresh runs, not suffixes of one trajectory.
  M2 §5 already said so; the 0.1 s stage is dominated by process start-up.
* **K2** — 1 s counts corrected: 48 both-hard (43 `eax_*`, 5 `lkh_*`), not
  41/36; M2 §8 and INDEX §1.4/§4 now agree.  The 60 s table has 13 instances
  with an arm ≤ 0.8, and no both-hard.
* **K3** — "executed at least once in 113 of 3 000 cells" (cell-level rate),
  with 674 total crossover events reported separately.
* **M1 count wording** — "47 of 48 validation cells pass and one is
  intentionally skipped (0 failures)"; `validation.csv` has 47 `True` and one
  `skipped`.
* **Paper access** — the Springer URL returned a client challenge; M2 §1 now
  states that the hardness notion is taken from the dataset README/citation and
  the family labels are re-derived from measured anytime performance.

## Not fixed in this follow-up

* No syscall-level proof that a solver never opened `TOURS/` or `optima.json`.
  The runner passes `cwd=<cell dir>`, no path to either appears in stored logs,
  and the leakage audit found no `OPTIMUM`/`INITIAL_TOUR`/`CANDIDATE_FILE` key.
* The solver binaries are not committed; they are rebuilt by
  `vendor/solvers/build_all.sh` and their hashes are in
  `../R8M1/PROVENANCE.json`.
* The 60 s stage covers 25 instances, not all 200.
* Host load varied (≈12–30) across campaigns; wall times are noisy.  The v1/v2
  replication produced the identical 10 s both-hard set.
