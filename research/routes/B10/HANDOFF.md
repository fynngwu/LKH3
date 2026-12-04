# B10 — handoff (Round 6 → block 2)

## State

Route complete for block 1. Deliverables on disk: domain report, 16 K6 records, 3 H6 hypotheses,
probe + artifact, INDEX rows appended. **Nothing committed** (Lead commits).

## The one thing a successor must not re-derive

The oracle-gap estimate and its seed floor, in `tsp/routes/r6_b10/data/libsel_bound.json`
(re-generate with `OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b10.libsel_bound`; ~1 s, no
solver run). **Numbers as corrected 2026-12-04 (AUD-V-6-001); superseded values in brackets.**

- B1 (4 instances × 2 seeds × 5 entries, 10 s): single-best gap **195.9 ppm** = LOIO **195.9 ppm**.
- A1 (2 instances, 1 seed): 79.8 ppm single-best / 520.5 ppm LOIO.
- Non-dominated per-cell spread: **371–4 350 ppm** on B1, 160–4 608 ppm over all multi-entry cells.
  [was "LKH-only 445–1 468 ppm" — withdrawn: mixed normalisers, dominated `kick` included]
- Per-entry between-seed range: **0.00–1.14 %** over 20 entry-cells; leading-pair floor **987 ppm**
  (4-instance average) to **2 649 ppm** (d1291, seed 2).
- **Gap/floor ≈ 0.07–0.20.**
- Subsets: **195 `meta.json` → 132 verified with cost → 56 cells (21 with ≥ 2 entries)**; slices use 131
  rows. [was "132 verified cells"]
- Library coverage: **0 cells** contain all of {LKH default, LKH QUADRANT, EAX}. **No such library
  exists in the data.** EAX∩LKH = **3 cells on 2 instances**, all single-seed. [was
  "eax_lkh_overlap = 1" — a string-join artefact: EAX `u5000`/`u1000` vs LKH `u5k`/`u1k`, plus all EAX
  parameter variants collapsed into one entry]
- Trial logs: **1 371 `trials.csv`** on the host [not 25], but `FindTour.c:86-96` writes only
  `trial,time_s,cost,penalty,improved,prec`. Any policy conditioned on trial *content* needs an
  instrument extension first (K6-B10-003, K6-B10-015).

## Next actions (ordered)

1. **Fix the library before anything else.** Buy EAX × LKH on the *same* cells, and use one instance
   naming (TSPLIB name, `u5k` not `u5000`) across trees so the join is exact. Concretely: dev
   instances pr2392, pcb3038, fnl4461, u5k at budgets {10 s, 60 s}, seeds {1,2,3}, entries
   {LKH-default, LKH-QUADRANT, LKH-DELAUNAY, EAX} = 4 × 2 × 3 × 4 = 96 runs ≈ 1.5 CPU-h (10 s) or
   ≈ 3 CPU-h (60 s). Only then is the user's {LKH, QUADRANT/DELAUNAY, EAX} bound computable — today
   **0 cells** contain all three. Do **not** run `u5k` at 1 s: four of the existing 1 s cells hit the
   limit before their first trial (`n_trials = 0`, `tle = 1`) and the completed ones spend
   `preproc_s = 15.9–16.0 s` of a 1 s budget.
2. **If the oracle gap after step 1 is < 1 000 ppm** (prediction of H6-B10-001; the current 195.9 ppm
   against a 371–4 350 ppm floor makes this the expected outcome): stop SELECT, record
   the negative, and put the CPU into H6-B10-002 (configurator) instead.
3. **If the gap is ≥ 1 000 ppm**: run H6-B10-003's designed batch first (≤ 60 % of a grid), then fit
   only the ladder in `K6-B10-010` (constant → stump → depth-2), with conformal abstention
   (`K6-B10-007`) calibrated per S1 family.
4. Configure LKH (H6-B10-002) regardless: adapters exist (SMAC3, hyperopt; both permissive), config
   space = the 19 `r1sched` tags ± kick parameters, budget ladder 10 s → 60 s (K6-B10-012).

## Open questions

- Is EAX's `cost_at_budget` (CPU-clock, startup excluded) comparable to LKH's wall-clock at 60 s on
  n ≈ 2.4k? Protocol says label, not mix; nobody has measured the gap.
- Does S1's class-A feature set actually run in < 0.1 s at n = 10k and < 0.5 s at n = 50k with
  `workers=1`? Needed for the break-even check on the frozen test instances (descriptive only).
- Would HNSW's neighbour-diversity heuristic beat `k`-NN candidate sets at n = 50k? This is a CAND
  question (`K6-B10-002` §8), not a SELECT one; route it to S2/S3 if the trap matrix scores CAND
  contributions.
- Can the `r1sched` 1 s cells be re-run correctly (budget ≥ preprocessing)? If yes, the whole grid
  becomes usable at 4× the instance count.

## Files

- `research/domains/B10-ml-algorithm-selection.md`
- `research/knowledge/K6-B10-001-ideal-selector-upper-bound.md` … `-016-active-learning-solver-dataset.md`
- `research/hypotheses/H6-B10-001-selector-gap-below-seed-noise.md`,
  `H6-B10-002-configuring-beats-selecting.md`, `H6-B10-003-active-cell-design.md`
- `research/routes/B10/{NOTES.md, BRIEF.md, REPORT.md, HANDOFF.md}`
- `tsp/routes/r6_b10/libsel_bound.py` (reads `tsp/runs/**/meta.json`; writes
  `tsp/routes/r6_b10/data/libsel_bound.json`, git-ignored)
- INDEX rows: `research/knowledge/INDEX.md` (16), `research/hypotheses/INDEX.md` (3) — append-only.

## Correction history

2026-12-04, after AUD-V-6-001 / S2 synthesis. Sentences changed, quoted as first written:

- *"Headline: single-best gap 195.9 ppm, LOIO 195.9 ppm on B1 …; A1 … 79.8 ppm single-best / 520.5 ppm
  LOIO; winners flip with seed on 2 of 4 B1 instances."* — **retained**, now joined by the corrected
  noise floor (371–4 350 ppm non-dominated spread; 987–2 649 ppm leading-pair floor) that these numbers
  are compared against.
- *"the LKH-only spread (alpha/quad/kick) is 445–1 468 ppm"* (and the same range in REPORT/domain
  report) — **withdrawn**; mixed normalisers and the dominated `kick` entry.
- *"Only then is the user's {LKH, QUADRANT/DELAUNAY, EAX} bound computable"* — retained, but the
  preceding sentence now says plainly that **no cell contains all three entries today**.
- *"the host has 25 `trials.csv`"* (earlier Lead note relayed to this route) — **wrong: 1 371 files**;
  the six-column field set of `FindTour.c` is the blocker, not the count.
- New: instance naming must be unified across the EAX and LKH trees before any cross-library join.
