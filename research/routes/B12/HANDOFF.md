# B12 — handoff (end of block 1)

Owner: `b12-hpc`. Written 2026-12-04. Successor: any route that picks up BUDGET/GLOBAL,
perturbation targeting, or layout/preprocessing cost accounting.

## State

- 14 K6 records (K6-B12-001…014), 3 H6 records (H6-B12-001…003), domain report,
  INDEX rows appended, one probe with C source + CSV + summariser.
- No LKH run, no git commit. Write scope respected: `research/domains/B12-*`,
  `research/knowledge/K6-B12-*`, `research/hypotheses/H6-B12-*`, `research/routes/B12/`,
  `tsp/routes/r6_b12/`, plus the two INDEX files (append only).

## Next actions, in order

1. **Run H6-B12-001** (≤10 CPU-min, no LKH): generate 20 RMQ-cut kicks vs 20 random
   kicks on the u5k 60 s tour (seed 1) and the c5k tour if present; measure damage
   recovery with `tsp/solvers/blocklns --m 14 --passes 3`. Pre-registered: ≥5 % mean
   recovery vs 3.41 %/1.75 % control.
2. **Zero-reward gate for H6-B12-002**: from `tsp/runs/` per-trial traces, measure the
   fraction of trials with zero gain on g1k/c1k/u1k/pr2392 at 10 s. If > 90 %, H6-B12-002
   is retired without the 10-CPU-min arm comparison.
3. **H6-B12-003** offline on `tsp/runs/blocklns/cells/**/segments.csv` (AUC of
   cheap-planner disagreement for improvable windows).
4. **Portfolio ceiling (K6-B12-006 §13)**: parse the ~195 `meta.json` files, compute
   per-instance seed spread and the equal-total-CPU penalty `k·P/(kB)`. Also measure the
   peak RSS of one LKH process at n=1k/5k **once** (whoever is allowed to run LKH next)
   — that is the missing number in K6-B12-006.

## Open questions

- Is the layout result (8.4–15.3 % on the kernel) worth a patch? Only if first-level
  tests are ≥30 % of trial time *and* a budget rule converts trials to ppm — neither is
  established. Default: do not patch.
- Is `K6-B12-008`'s RMQ selector a rival or a component of H6-B6-002 (radius rule)? They
  should be run in one experiment, not two.
- Does the layer-swept DP (K6-B12-004 §13) actually hit 1.5× ms/window? Unmeasured; cheap
  once someone edits `tsp/solvers/blocklns/`.
- Unassigned fields still open and unexplored: GPU/SIMD evaluation of the 2-opt move
  matrix (needs a GPU, not on this host); **fixed-point / integer-exact cost handling** —
  VLSI-style error analysis of LKH's integer distances (rounding slack, overflow-safe
  gains; not verified against B6's report this session, so check `research/routes/B6/`
  before claiming novelty); **catalogue-style multi-join indices** (K6-B12-008) as a
  tour-position index.

## Files

- `research/domains/B12-hpc-db-scheduling.md`
- `research/knowledge/K6-B12-0{01..14}-*.md`, rows appended to `research/knowledge/INDEX.md`
- `research/hypotheses/H6-B12-00{1,2,3}-*.md`, rows appended to `research/hypotheses/INDEX.md`
- `research/routes/B12/{BRIEF.md, NOTES.md, REPORT.md, HANDOFF.md}`
- `tsp/routes/r6_b12/probe_layout.c`, `tsp/routes/r6_b12/results/{probe_layout_2026-12-04.csv, summarize.py}`,
  `tsp/routes/r6_b12/README.md`

## Corrections I made to my own records (so a successor does not repeat them)

- I guessed three arXiv ids for TSP papers, none of which was the intended paper. All were
  removed before writing; one of them (`1901.09092`) had been used in K6-B12-008 and was
  replaced by an explicit "attempted and rejected" note.
- I first wrote a "SFC renumbering" record; reading `K6-B1-003` showed it was B1's object
  and my own probe showed zero benefit, so it was replaced by K6-B12-013.
- The 8.4–15.3 % range replaced an initial "8–15 %" rounding.
