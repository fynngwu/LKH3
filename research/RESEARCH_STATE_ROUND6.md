# RESEARCH_STATE_ROUND6 — Cross-domain algorithm mining and transfer (CDM)

Updated by the Lead at every block boundary. Read with `ROUND6_CHARTER.md`,
`domains/PRIOR_COVERAGE.md` and your route `BRIEF.md`.

## 0. State line

**Round 6 opened 2026-12-04.** Theme: *which mature algorithm from another field
has a mechanism we have never tried, and what is the cheapest experiment that
shows whether it transfers?*

Block 1 is a knowledge-and-map block: 12 domain surveys, ≥100 technique
profiles, 24+ transfer hypotheses, one instance-structure taxonomy, one transfer
matrix, and 2–3 cheap prototypes. It does not owe a solver and must not claim a
performance win.

Inherited, not to be re-litigated: Rounds 1–5 were 0-for-5 against LKH-3.0.6 at
equal budget; the candidate-admission, candidate-ordering, exact-window-LNS,
coarse-reordering, QEM-loss and progressive-split lines are closed with evidence
(`domains/PRIOR_COVERAGE.md` has the table). The programme's bottleneck is the
*organisation of computation*, not another local rule.

## 1. Environment (unchanged)

- Host: 24 cores, 15 GB RAM shared, **1–3 GB free**, load 1.5–8, swap active.
  Memory is the binding constraint. `OMP_NUM_THREADS=1` for every probe.
- Python: `.venv/bin/python` (numpy 2.5.5, scipy 1.18.1, networkx 3.7).
- Binaries: `vendor/lkh3-official/LKH` (reference), `vendor/builds/r4-src/LKH`
  (instrumented, `R4_TRIAL_FILE`).
- Dataset of record: `data/raw/tsplib/` (111 instances, `INDEX.json`,
  `published_optima.json`); harness suite in `tsp/harness.py`.
- Subagents: provider `cc-switch-open-code-go`, model `deepseek-v4.1-flash`,
  **≤ 8 in flight**, waves.

## 2. Block-1 wave plan

| wave | routes | product |
|---|---|---|
| 1 (8) | B1 B2 B3 B4 B5 B6 B7 B8 | 8 domain reports, ~90 K6 profiles, ~20 H6 |
| 2 (5) | B9 B10 B11 B12 S1 | 4 domain reports, ~50 K6, ~10 H6, instance taxonomy + features |
| 3 (2) | S2 (+AUD) | transfer matrix, top-30…50 screen, consolidated hypotheses, consistency audit |
| 4 (2–3) | S3… | prototypes on the top-ranked hypotheses, with controls |

## 3. Reserved namespaces

`K6-<route>-NNN` technique profile · `H6-<route>-NNN` transfer hypothesis ·
`D6-/L6-/T6-/C6-/X6-/E6-/ALG6-/F6-` existing record types · `DR6-S2` derivation
for the matrix · `AUD-V-6-NNN` audits.

## 4. What block 1 must decide

At the block boundary the Lead must be able to answer, with evidence:

1. Which **five** directions get CPU in block 2, and which closed line each one
   is *not*.
2. Which techniques were **screened out** and on what ground (cost, precondition
   failure, or prior negative) — so block 2 does not revisit them.
3. What the instance taxonomy actually separates: are the harness's
   uniform/clustered/grid/mixed families distinguishable by cheap features, and
   is there a structure class that the suite does not contain?
4. Whether the "specialist library + selector" plan has an ideal-selector upper
   bound worth chasing, computed from existing LKH/EAX data.

## 5. Log (Lead)

- 2026-12-04 12:20 — Round opened. Charter, templates, prior-coverage map, 12
  route briefs written; wave 1 dispatched.
