# HANDOFF — DATA route / TSPLIB case library (task-7)

**State:** partial checkpoint 2026-12-01 17:24 CST. Instances complete and validated (111/111);
optimal values complete (111/111, sourced); reference tours **19/111**
(18 verified optimal by length equality, 1 published non-optimal,
0 generated non-proven). 92 tours missing; nothing half-written.

**Task state:** task-7 claimed and being marked complete as "partial checkpoint,
gaps documented" (the task board cannot be resumed by a dead owner).

**Next steps (in order):**
1. Resume tour generation (resume-safe, skips final instances):
   `.venv/bin/python tsp/analysis/tsplib/lkh_generate.py --max-total 2400`
   Expected wall time ~20–35 min single core 23; pass A is cheap (most small
   instances hit the published optimum in one trial), B/C only for misses.
2. Rebuild the index: `.venv/bin/python tsp/analysis/tsplib/build_index.py`
3. Re-run README/REPORT count blocks (numbers above are generated from
   `INDEX.json`; regenerate manually or from the same code in `research/routes/DATA/REPORT.md`).
4. Optional: finish `research/notes/tsplib-case-library.md` (sources, proven vs
   good, per-class table, recommended dev/val/test subsets, math-research usage).
5. Optional, only if cheap: probe Waterloo per-instance pages for other
   published TSPLIB tours (only `pla85900` and `d18512/d18512.tour` responded
   200; all other `/<name>/index.html` and `/<name>/<name>.tour` patterns are
   403). Wayback was flaky ("Temporarily Offline") — no `.opt.tour` snapshots
   under the Heidelberg tsp directory were ever found.

**Verification state:** every tour file present is verified (own parser + Lead's
harness agree, header length matches). Trust `INDEX.json.verified` only.

**Paths:** `data/raw/tsplib/` (INDEX.json, README.md, published_optima.json,
generation_ledger.json, instances/, tours/, sources/);
`tsp/analysis/tsplib/` (tsplib_lib.py, build_index.py, lkh_generate.py);
`research/routes/DATA/REPORT.md`.

## Round 3 — library not modified (2026-12-02)

DATA was outside the ten active research routes. Lead recounted the existing
library: 111 `.tsp` files, 22 `.tour` files, and 19 index rows marked verified
out of 111. The extra files are not covered by the indexed verification count;
no new claims of verification or optimality were made in this round. Next:
rebuild and separately verify the three-file difference before changing the
index. Keep reference tours in the offline analysis/evaluation path per the
[protocol](../../algorithm_eval_protocol.md), never as test solver input.

**Do not touch:** `data/raw/instances/**` (existing programme tree),
`tsp/harness.py` (Lead-owned), `vendor/`.

**Cross-check status:** 10 legacy programme instances were re-generated on
pass A; those that completed verify against the known optima listed in the task
(eil101 629, pr1002 259045, pr2392 378032, att532 27686, vm1084 239297,
pcb3038 137694, fnl4461 182566, rl5915 565530, pla7397 23260728, brd14051
469385) — for the subset completed before the checkpoint
(att532 verified 27686, pr2392 378032; others pending in the missing list).
