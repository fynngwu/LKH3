# S2 notebook — Round 6 synthesis

## 2026-12-04 ~13:43 — start

Inputs read so far: AGENTS.md (via system), ROUND6_CHARTER.md, PRIOR_COVERAGE.md,
RESEARCH_STATE_ROUND6.md, S2/BRIEF.md, knowledge/INDEX.md (full), hypotheses/INDEX.md.

Counts from `ls`:
- K6 files: 182 (B1 14, B2 15, B3 15, B4 15, B5 12, B6 14, B7 16, B8 14, B9 16,
  B10 16, B11 21, B12 14). INDEX lists all 182 (checked by count).
- H6 files: 37 (B2 has 4, others 3). INDEX lists 37.
- `ls research/knowledge/ | wc -l` = 183 (182 + INDEX.md).

Domain reports: B1..B12 exist; sizes 160–319 lines.

Plan (write incrementally, one deliverable at a time):
1. Read 12 domain reports §2 (inventory) + §6 (top-3) + routes' REPORT.md.
2. Write MATRIX_ROUND6.md.
3. Write DISTINCT_COUNT.md (dedup rule: data structure + update rule + invariant).
4. Open individual K6 files only for shortlist.
5. TOP50, HYPOTHESES, AUDIT, PORTFOLIO, REPORT/HANDOFF.

Block-level results to verify in records: E6-B3-PROBE, K6-B6-001/003/006,
D6-B7-001, K6-B8-002, D6-B9-*, K6-B10-001/011/016, K6-B11-004/008,
K6-B12-002/004/005/006, S1 taxonomy.

## 2026-12-04 ~14:10 — close

All deliverables written. Corrections made during the block (kept on record because they
show how easily a synthesis file can be wrong):

1. Matrix A typed by hand → replaced by `s2_distinct.py` output (G7/G9 under-counted,
   INIT/CAND totals off).
2. DISTINCT_COUNT first draft had inconsistent cluster numbering (108 rows) → rewritten as
   21 grounded + 75 [HYP] = 96.
3. H6-B9-002 initially called "refuted"; it is *supported at n = 1000* and untested at
   its pre-registered n >= 2000. Corrected.
4. B10's "overlap = 1" is a key-mismatch artefact; true overlap larger; zero cells contain
   the three named entries. Corrected in PORTFOLIO §3.3 + AUDIT A-17.
5. B10's noise floor 445–1468 ppm includes the dominated `kick`; recomputed 371–4350 ppm.
6. `L-MB-001-B` has no record (note only) — audit A-10.

Final files: research/transfer/{MATRIX,DISTINCT_COUNT,TOP50,HYPOTHESES,AUDIT,PORTFOLIO}_ROUND6.md,
s2_distinct.py, research/routes/S2/{NOTES,REPORT,HANDOFF}.md.

## 2026-12-04 ~14:20 — Lead corrections applied

1. Ordering switched to `canon` (PRIORITY_CANONICAL.md) with three stated override rules
   (OV-1 evidence, OV-2 prerequisite, OV-3 gate). TOP50 header, §A.1, §A.4 rewritten.
2. AUD-V-6-001 findings incorporated (not re-derived): A-13 (alpha is NOT present price), A-34
   (B7 probe starts from published optimum), A-19b (B9 constant-offset unsupported),
   A-01 rewritten (B9 probe is a different experiment, not a refutation), A-35 (instrument).
3. Instrument reality: FindTour.c:82 writes 6 columns; 1371 trials.csv on host (Lead said 25
   - reported both). Instrument price 2-4 days added to the funded bar (now ~150 CPU-min +
   2-4 d, not 700-900 CPU-min).
4. Mistake made and fixed: a python replace(i,j) with len(new) instead of len(old) deleted the
   tier-1 table and A.4 table; both rewritten from scratch with canon columns. Checked
   structure afterwards (grep headings, 0 replacement chars).
