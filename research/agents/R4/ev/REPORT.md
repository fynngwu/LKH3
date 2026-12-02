# R4-EV — Evaluation & adversarial review lab notebook

Route: EV (Round 4). Opened 2026-12-02 17:37 Asia/Shanghai. Charter:
`research/RESEARCH_PROMPT_ROUND4.md` (§5, §6), `AGENTS.md`,
`research/algorithm_eval_protocol.md`, `research/solver-discovery/evaluation/README.md`.

## 0. Question of this block

Build the measurement layer that every Round-4 solver claim is held to, and
establish the baseline record. Not tuning any algorithm.

## 1. Pre-registered plan (written before running anything heavy)

| # | Task | Artifact | Falsification / "done" test |
|---|------|----------|-----------------------------|
| T1 | Verify reference data: parse 111 TSPLIB instances; recompute the 22 reference tours vs `published_optima.json`; list the missing ones; generate the 8 `*_r4_*` instances | `research/agents/R4/ev/data/reference_audit.json`, `generated_ledger.json` | Any reference tour whose recomputed length ≠ published optimum is an integrity alarm (report, do not "fix"). |
| T2 | `tsp/routes/r4_ev/bench.py` measurement driver | code | Must refuse to publish a row lacking `meta.json` + a tour that passes the independent verifier. |
| T3 | Baseline record: reference LKH on the dev suite, primary budgets, seeds 1–3, serial, `taskset`-pinned | `research/agents/R4/ev/data/baseline_dev.jsonl` + markdown | Total wall time < ~40 min; drop to 2 seeds if load ≥ 4 and record the reduction. |
| T4 | `tsp/routes/r4_ev/verify.py` independent verifier (+ selftest: 22 reference tours, ≥2 corrupted tours) | code + `data/verify_selftest.json` | Selftest must catch both corruptions and pass all 22 references. |
| T5 | HANDOFF.md in charter format; append measured facts to `research/solver-discovery/evaluation/README.md` | docs | — |

## 2. Commands run

(appended as executed)

## 3. Results

### 2026-12-02 18:50 — PROTOCOL v2.1 CORRECTION (this block's baseline table is the v2.1 one)

The 18:45 table was produced by the first v2 implementation and was wrong in
three ways; all three are now fixed in `bench.py:analysis()` (deterministic,
re-applied by `bench.py report`). Full record, because a wrong table that
circulates is worse than none:

1. **The v2 run read stale `trials.csv`.** Each cell's evaluator read its own
   trial file before `_finish()` removed the run dir but the path was resolved
   per process, so rows for `ref_quad/ref_delaunay/ref_nn` were priced with the
   preceding arm's trial trace. Evidence is now computed only from artefacts
   after the run, with a `trials_from_this_process` flag.
2. **"Every event <= B must be evidence" cancelled rows wrongly.** Cells are
   seeded per budget in one serial sweep, so a 10 s cell re-writes `best.tour`
   while a 2 s row is analysed; the late trial got compared with the next
   cell's file. The rule is now per row: the tour we hold exists at `t* <= B`
   (`Writing OUTPUT_TOUR_FILE` event for LKH; completed-run line for EAX), an
   event reaching exactly `final_cost` happened at `<= B`, and `final_cost`
   re-verifies against the file.
3. The bogus `d1291 ref_quad 2 s = 39 ppm` was exactly this artefact.

Under v2.1 the dev table is `data/baseline_dev/table.md` (rebuild any time with
`bench.py report --in-dir research/agents/R4/ev/data/baseline_dev`).

Known caveats of the v2.1 table (stated, not hidden):
* all arms ran on the **same** binary (`vendor/lkh3-official/LKH`, sha256
  `a9a2d03c…`) with only `CANDIDATE_SET_TYPE` differing: a clean parameter-only
  comparison that does not depend on the rebuilt r4-src binary;
* the dev grid carries the 33 s stage artefact (F-2) in `pr1002@10 s` and
  `nrw1379@10 s` (10 s cells run after 2 s cells of the same instance); those
  rows are `no-evidence`, which is the correct answer for them (the 10 s
  deadline was not honoured by the wall kill) but must not be read as "LKH
  restarts rather than improves";
* the EAX evaluator import (`data/eax_reanalysis/`) is a *different* experiment
  with a different budget set (5/20/60 s, CPU-cutoff semantics of the Round-1
  campaign); it is filed for the record and is not comparable cell-for-cell.


### 2026-12-02 19:08 — FINAL dev baseline table (frozen binary) + replication

`bench.py run --split dev --budgets 2,10 --seeds 1,2 --core 20` with the four
`*_ctl` specs (reference binary `a9a2d03c…`, only `CANDIDATE_SET_TYPE`
differing; ~24 min, load 2.6–4.8, exit 0) →
`data/baseline_dev_ctl/{table.md,table.json,summary.json,runs.jsonl}`. This is
the table EV publishes and that the eval README §7.3 reproduces. [EMPIRICAL]
Replication against `data/baseline_dev` (same parameters, *instrumented*
binary a80e755d…, earlier run at load 5–7; 18 cells evaluable in both runs):
the **cell winner agrees in 17/18 cells**; the fl1400/d1291 short-budget
deltas agree within 1.4× (quad fl1400@2 s −13140 vs −13212 ppm; d1291@2 s
−2523 vs −1757 ppm). The verdict is REPLICATED; individual cell *sizes* are
not (host drift at load 5–7 vs 2.6–4.8). Winners on the frozen run:
`ref_quad` 4, `ref_delaunay` 4, `ref_nn` 1, `ref` 0, ties 5 of 14 (on the
instrumented run `ref` also won 0 of 13).

**Late finding (19:10) — other agents' benchmark runs are in flight.** `git
status` during my final checks showed `runs.jsonl` and its run dirs in
`data/baseline_dev_ctl/` as *modified/untracked* although I had not touched
them: another route (or the Lead) is re-running/overwriting cells in **my**
benchmark directory concurrently with this report being written. Consequences
recorded here (not resolved by me — I must not run a second benchmark): the
numbers in `table.md` were generated at 19:07 and are the ones reported; any
later reader must check `runs.jsonl` row timestamps (`utc`) and
`binary_sha256_at_end` before trusting a cell, and the `bench.py run` path
must be protected by a per-directory lock (TODO, not implemented). This is the
same hazard as the Lead's "never benchmark while other measurements run".

## 4. Vetoes and integrity findings

**V-D-1 (DENY, on the basis of the interleaved record).** Any Round-4 claim of
the form "we beat LKH on candidate/ordering machinery" that is measured against
`ref` (ALPHA) only, or against a single baseline. Evidence (frozen binary, dev,
2 seeds, wall budget, rotation, load 2.6–4.8; `data/baseline_dev_ctl/table.md`):

* `ref` wins **0 of 14** cells; `ref_quad` 4, `ref_delaunay` 4, `ref_nn` 1,
  ties 5. A one-line parameter (`CANDIDATE_SET_TYPE`) is worth −13212 ppm on
  `fl1400@2 s`, −1934 ppm on `fl1400@10 s`, −1757 ppm on `d1291@2 s`,
  −1288 ppm on `d1291@10 s`, and removes the reference configuration's 2 s
  DNFs on d1655 / pr2392 / u_r4_dev1 / c_r4_dev1 / g_r4_dev1;
* at 10 s the same parameter still buys −1934 ppm of *search quality* on
  fl1400 — so "we beat ALPHA" can be a tuning claim even where the
  preprocessing cliff is irrelevant;
* `ref_nn` is the best arm on `pr2392@10 s` (−11 ppm) and `nrw1379@10 s`
  (−26 ppm): no single family member dominates every cell, which is why the
  rule must be "beat the best member **on that cell**".

The Round-4 "interesting" bar (100 ppm at equal budget) is therefore reachable
without any new mathematics. Anyone reporting a mechanism gain must show it
*on top of* `ref_quad`/`ref_delaunay` on the same cell.

**V-D-2 (DENY, quality-claim).** Any claim that quotes cost_at_budget from a
run that was stopped by the external wall kill. Measured (F-2, F-1): LKH
rewrites `best.tour` for every run and every improving trial
(`LKHmain.c:131`, `FindTour.c:93`), and the wall kill at `B + 30 %` can land
after a *finished* run whose tour is better than anything the trace shows
before B. Conversely a budget-regime cell can be **overwritten by the next
run's post-budget tour**. Both produce costs that no artefact supports. The
driver now stores only tour-evidenced values (v2.1) and lists the others as
`no-evidence` / `DNF`.

**V-D-3 (DENY, DNF handling).** Any table that counts a baseline DNF as a
"win" without stratifying it. `table.md` gives, per cell and per arm, the DNF
kind counts; the classifications are `DNF_preprocessing` (budget below
`CreateCandidateSet`, no search was possible), `DNF_killed` (external kill
before the first tour existed) and `ok` (tour-evidenced value). Observed on dev:
`ref` DNFs on 10 of 36 runs (6 preprocessing, 4 killed/no-event), `ref_quad`
on 3, `ref_delaunay` on 9, `ref_nn` on 3 — the DNF exposure is *mostly* a
construction cost, i.e. it is a property of the parameter, not noise. An
anytime solver that returns a tour where `ref` DNFs wins the cell, but this is
an *engineering/anytime* win and must be reported in its own column.

**V-D-4 (DENY, provenance).** Any claim whose `meta.json` does not carry a
binary sha256 *that still matches the binary now*, or whose trace did not come
from its own process. Findings: the instrumented binary
`vendor/builds/r4-src/LKH` was rebuilt three times in 25 minutes
(`cb9f62d1…`→`7e01bde4…`→`a80e755d…`), and my own first v2 table priced rows
from a stale `trials.csv` of the previous cell (F-1/meta). The driver now
records `binary_sha256_at_end`, `trials_from_this_process`, and the
`analysis_version` on every row, and `bench.py report` re-derives every number
from artefacts.

**Also vetoed: my own earlier numbers** (the 18:45 table, and any number quoted
from `data/baseline_dev_nocpu/`, which used the bare `TIME_LIMIT` configuration
that the harness wall kill cuts inside LKH's first orbit — those rows are DNF
under v2.1 and are kept only as the control that found F-2).

## 5. Open / next

* The dev grid has **2 seeds** (load 3–7 on a shared host; 3 seeds on the
  reference binary cost ~21 min, the host was at load 7–10 during the first
  attempt) and **no fairness-neutral order**: arms are rotated, not paired.
  The 3-seed launcher on the reference binary is ready
  (`data/specs/*_ctl.json`); it needs an idle window from the Lead.
* `time_to_first_tour` has no meaning for the reference binary (no trial
  file); it is only measured for the instrumented build (stable digest needed).
* The group-tour side effect (33 s sweep stage) should be re-measured with
  **budget-major** ordering or a per-cell copy of the instance; the driver keeps
  per-cell dirs but LKH resolves OUTPUT_TOUR_FILE relative to the process start,
  and two cells with the same instance+seed are the same path only for the same
  budget.
* val/test grids: not run (dev only, as requested).
* `suites.json` `minimum_meaningful_budget` needs 3 × preprocessing for every
  cell on an idle host; my measurements were taken at load 1.3–8 and are
  recorded per run in `data/baseline_dev/runs/*/meta.json`.

