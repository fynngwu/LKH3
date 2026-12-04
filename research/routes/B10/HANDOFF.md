# B10 — handoff (Round 6 → block 2)

## State

Route complete for block 1. Deliverables on disk: domain report, 16 K6 records, 3 H6 hypotheses,
probe + artifact, INDEX rows appended. **Nothing committed** (Lead commits).

## The one thing a successor must not re-derive

The oracle-gap estimate and its seed floor, in `tsp/routes/r6_b10/data/libsel_bound.json`
(re-generate with `OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b10.libsel_bound`).
Headline: single-best gap 195.9 ppm, LOIO 195.9 ppm on B1 (4 instances × 2 seeds × 5 entries,
10 s); A1 (2 instances, 1 seed) 79.8 ppm single-best / 520.5 ppm LOIO; winners flip with seed on
2 of 4 B1 instances. Re-running it costs ~1 s and touches no solver.

## Next actions (ordered)

1. **Fix the library before anything else.** Buy EAX × LKH on the same cells. Concretely: dev
   instances pr2392, pcb3038, fnl4461, u5k at budgets {10 s, 60 s}, seeds {1,2,3}, entries
   {LKH-default, LKH-QUADRANT, LKH-DELAUNAY, EAX} = 4 × 2 × 3 × 4 = 96 runs. Only then is the
   user's {LKH, QUADRANT/DELAUNAY, EAX} bound computable. Cost ≈ 1.5 CPU-h at 10 s, ≈ 3 CPU-h at 60 s.
   Do **not** use `u5k` at 1 s: those cells have `n_trials = 0`, `tle = 1`, `preproc_s ≈ 15.89 s`.
2. **If the oracle gap after step 1 is < 1 000 ppm** (prediction of H6-B10-001): stop SELECT, record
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
