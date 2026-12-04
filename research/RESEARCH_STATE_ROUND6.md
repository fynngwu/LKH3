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

## 6. Block-1 close (2026-12-04 14:20)

Delivered: 12 domain reports, **182 technique profiles**, **37 hypotheses**, 14
instance-structure records + a 44-feature extractor + a 179-row measured table,
6 synthesis documents, and one 38-row independent audit (18 PASS / 10 PARTIAL /
8 FAIL / 2 NOT REPRODUCED). Phase report:
`reports/round6-phase-report.md`. Index: `INDEX-ROUND6.md`.

**The block's three findings, in order of consequence:**

1. **Cross-domain mining closes lines far better than it grounds them.** 219
   documents de-duplicate to **96 substantially distinct mechanisms**, of which
   **21 are grounded** and **9 are grounded, un-contradicted and not a
   restatement of a closed line**. The user's ≥100 target is not met on a
   defensible count.
2. **The organisation modules are ungrounded.** `MERGE` 0, `RESTORE` 1, `INIT` 1,
   `COMPRESS` 1, `COARSE` 1 grounded records, against 46 live candidate slots.
   The grounded mass is in `CAND`/`BUDGET`/`CLASSIFY`/`DECOMP`/`MEMORY`/`PERTURB`
   — the same "another local rule" centre the round was opened to escape.
3. **Twelve lines were closed with evidence** (see `INDEX-ROUND6.md` §6 and the
   phase report §5), including three that the programme had listed as open:
   intermediate-maturity reduced-cost fixing (B3), PathFinder present congestion
   on TSP (B6), and "trial cost ∝ changed region" (B7).

**Five funded directions** (≈150 CPU-min + 2–4 engineering days of instrument):
H6-B4-001 (a-posteriori budget allocation), H6-B6-003+H6-B8-001 (history memory,
one experiment, π-only control), H6-B6-002 (odd-trail bottleneck rip-up),
H6-B9-003 (null gate), H6-B10-002 (configure LKH). Plus one deliberately
organisational experiment the scores do not select: H6-B5-003 (tour alignment),
because `MERGE` has zero grounded records.

**Instrument debt before block 2 spends CPU:** the shipped trial instrument writes
only `trial,time_s,cost,penalty,improved,prec` (`FindTour.c:88`); three of the
five funded experiments need per-trial spatial content, so a ~50-line C patch
comes first. `local.three_opt` (alarm H) and `local.or_opt` (alarm I) remain
defective; `dual.one_tree` needs a clean-checkout re-run before `E6-B3-PROBE` is
final.

**Corrections made during the block:** B6's "α is the present price" (false, with
correction history), B9's "constant-offset artefact" inference (unsupported), B7's
`d1291` alarm (refuted by the Lead), and the block-wide priority arithmetic (fixed
centrally by `scripts/round6_priority.py`).
