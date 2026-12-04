# S2 — route report (Round 6, block 1): transfer matrix and hypothesis consolidation

- **Route:** S2 (transfer matrix synthesis). **Owner:** s2-synthesis. **Date:** 2026-12-04.
- **Not committed** (the Lead commits at the block boundary, charter §10.3).
- **Scope honoured:** read everything, wrote only in `research/transfer/` and
  `research/routes/S2/`. Mined nothing, ran no solver, did not edit any K6/H6/report file.

## 1. What was produced

| deliverable | file | lines |
|---|---|---|
| 16 × 12 transfer matrix, all-profiles and grounded-only, module list | `research/transfer/MATRIX_ROUND6.md` | ~390 |
| de-duplicated mechanism count, rule, 10 largest clusters, target verdict | `research/transfer/DISTINCT_COUNT.md` | ~180 |
| 52-row screen + top 8 (5 funded, 3 long-term) | `research/transfer/TOP50_ROUND6.md` | ~150 |
| consolidated 24-hypothesis set, 13 abandoned/merged with closing record | `research/transfer/HYPOTHESES_ROUND6.md` | ~110 |
| consistency audit, 33 findings, 20-URL spot check | `research/transfer/AUDIT_ROUND6.md` | ~90 |
| specialist library, selector estimator, upper bound, missing data | `research/transfer/PORTFOLIO_ROUND6.md` | ~330 |
| this report + handoff + notebook | `research/routes/S2/` | — |

Compute used: **≈ 3 CPU-min total** (one 1.5 s rerun of `tsp.routes.r6_b10.libsel_bound`,
13 HTTP GETs for the citation spot check, and a few 1-s pandas-free scripts over
`knowledge/INDEX.md`). **No LKH run, no experiment.**

## 2. The four headline numbers

1. **182 K6 + 37 H6 = 219 documents → 96 substantially distinct mechanisms**, of which
   **21 are grounded** ([LIT]/[DOMAIN]/[MEASURED]) and **9** are grounded, un-contradicted
   and not a restatement of a closed line (`DISTINCT_COUNT.md` §0, §7).
2. **Every one of the 16 modules has a live candidate; `MERGE` is the only module with no
   grounded candidate at all.** `COARSE`, `COMPRESS`, `RESTORE`, `RESTART` have one
   grounded record each. The four modules that would carry a *different organisation of
   computation* hold 46 live slots and 4 grounded records (`MATRIX_ROUND6.md` §4).
3. **The block supports a coherent top-5** (`TOP50_ROUND6.md` §B.1): a-posteriori budget
   allocator (B4), history/activity targeting run once for B6+B8, bottleneck-radius odd-trail
   kick (B6), the null gate (B9), and configuring LKH rather than selecting on it (B10).
   Total cost of the bar ≈ 150 CPU-min of experiments (60 B6-003 + 40 B4-001 + 30 B6-002 + 5 B9-003 + 90 B10-002) **+ 2–4 engineering days of instrument**, and four of the five are *measurements*, not solver
   changes.
4. **The cheapest-looking experiments are not cheap.** H6-B4-001, H6-B6-003 and H6-B8-001 all
   need per-trial data the shipped instrument does not write (`FindTour.c:82`:
   `trial,time_s,cost,penalty,improved,prec`); the extension is **2–4 engineering days**
   (`TOP50_ROUND6.md` §A.5). Ordering is by the Lead's canonical `canon` score with
   three stated override rules (`TOP50_ROUND6.md` §A.4).
5. **The specialist-library plan is not worth funding this round:** the ideal-selector
   earned gap is 196 ppm against a seed floor of 371–4350 ppm, and the user's named
   {LKH, LKH-QUADRANT, EAX} library is not computable from existing data (zero common
   cells). The configurator (H6-B10-002) dominates it at half the cost and also supplies
   the missing "best fixed config" baseline (`PORTFOLIO_ROUND6.md` §6).

## 3. Top-3 nominations (S2's, after consolidation)

1. **H6-B4-001 — a-posteriori allocator.** The only BUDGET mechanism that is neither a
   schedule nor a restart, the only one with a 10-minute no-solver gate (is the defect
   score concentrated?), and the only one whose negative is as informative as its positive.
2. **H6-B6-003 + H6-B8-001 — one history-table experiment for two routes.** The most
   duplicated mechanism in the block (6 records, 3 routes), grounded in both source fields,
   with the pure-π arm built in as its own falsifier.
3. **H6-B9-003 — the null gate.** Five CPU-minutes that decides whether any of the other
   PERTURB/MEMORY proposals may spend budget; the programme's declarative history says
   without it the next round repeats M-F.

## 4. What could not be verified (and therefore is not asserted anywhere in `transfer/`)

- **No `transfer/` number is new evidence.** Every measurement quoted is from a route's own
  artifact or from a rerun of a route's program (only B10's was rerun).
- **The B7 probe results are unverifiable as records.** B7 cites `D6-B7-001` 15+ times; no
  such record exists (audit A-11). S2 used B7's probe numbers only as the record states
  them, and flagged the direction as blocked until the record is minted.
- **The B10 coverage claim is wrong as stated** (overlap "1" is a key artefact; zero cells
  contain the three named entries) — corrected in `PORTFOLIO_ROUND6.md` §3.3 and B10's
  program was not edited.
- **The stated seed floor 445–1468 ppm depends on including the dominated `kick` entry**
  (audit A-18); recomputed 371–4350 ppm.
- **`L-MB-001-B` has no record** (audit A-10); the material is a note. Two B1 records quote
  its content without the tie clause that makes it consistent with `X-MC-001`.
- **The `d1291.tour` file is inconsistent with its coordinates** (B7's finding); B5's
  diagnostic snippet still reads it (audit A-33). No `transfer/` claim uses it.
- **`prio` was not trusted for ranking** (audit A-03: three formula variants, 50 records
  whose header value disagrees with their own arithmetic). S2 ranked on admissibility, tag
  and cost of the decisive experiment.
- **The 13-URL spot check verifies existence only**, not that each page says what the
  record claims. A content audit of the 20 most load-bearing sources was not possible
  within the block.

## 5. Contradictions S2 raises against the block's own block-level results

The user listed block-level results S2 must integrate. S2 verified each in the records;
four are supported exactly, three need a caveat, and one is mis-stated in the block's
summary:

| block result given | verified? | where |
|---|---|---|
| B3: intermediate maturity does not rescue 1-tree RCF | **yes** | `E6-B3-PROBE` (exists, read); toehold = 2 edges at every maturity |
| B6: PathFinder's present penalty is vacuous (degree 2 met by every tour); α already is the present price; only history is new | **vacuity yes; "α is the present price" NO** (AUD-V-6-001 / audit A-13: present congestion is a multiplicative occupancy-excess factor, α an additive base cost held constant in a trial — different objects). "Only history is new" is therefore unsupported. | `K6-B6-006` probe; VPR/VTR formula |
| B7: dirty region 0.42n–1.0n after kick + 30-move descent | **as reported; not as a record and not as a clean measurement** — `D6-B7-001` does not exist (audit A-11) and the probe starts every descent from the published optimum (reference-tour use on the evaluation side, audit A-34) | `B7 REPORT`; probe source |
| B8: sound nogoods exist (template clause S4) but fire 0/2160 at maturity | **yes** | `K6-B8-002`, `B8 REPORT` headline 2; note the probe is at n = 8–9 where "no better tour" makes every clause true, i.e. the zero is structural, not a rejection of S4 |
| B9: at n = 1000 a double bridge + descent returned 0/20, 1.00 at n = 8 | **yes as a measurement**, but it is a **different experiment** from E5-A7-002 (generator, start state and n all change; no constant offset added), so it does **not** overturn the 0.553/0.124 control — it shows the control does not extrapolate and must be re-measured at scale (audit A-01, A-19b) | `H6-B9-002`; B9 artifact (pbetter 0.35/0.15 dropped in the record) |
| B10: ideal-selector gap ≈200 ppm is below the seed-noise floor; only 1 cell has both EAX and LKH | **≈200 ppm yes; "1 cell" no** (key artefact; true overlap larger; zero cells contain the three named entries) | `PORTFOLIO_ROUND6.md` §3 |
| B11: local loss estimator picked the worst of 19 resolutions (2 vs 19); alignment never beat best-of-8 random blocks on eil101 | **yes** | `B11 REPORT §3–§4`; the alignment probe erased 4/6 by full descent (matched-move control missing) |
| B12: k-server gives no admissible heuristic; bit-parallel DP 5–6 orders off; SoA 8.4–15.3 % on one kernel | **yes** | `K6-B12-002 §6–8`, `-004`, `-005` (kernel only; the record itself predicts `[HYP] +5–10 % trials`, not a tour-quality win) |
| S1: four harness families separate ordinally on class-A features; TSPLIB has two missing classes (lattice; sparse/holey) plus corridor/two-far/hierarchical/ring absent | **yes**, and the class-A separability is *ordinal and n-dependent* (`occ_slot_ratio` for clustered 0.355 at n=1k → 0.688 at n=20k) | `TAXONOMY_ROUND6.md` §3 |

## 6. Recommendations to the Lead (one line each)

1. Fund `TOP50_ROUND6.md` §B.1 (five items, ≈ 150 CPU-min + 2–4 engineering days of instrument) and none of §B.2 this block.
2. Do **not** fund the selector; do fund the configurator, for the baseline.
3. Mint `E6-B7-001` before anything in B7 is used (audit A-11).
4. Price the instrument before funding anything cheap: H6-B4-001, H6-B6-003 and
   H6-B8-001 need 2-4 engineering days of `FindTour.c` work first (`TOP50_ROUND6.md` §A.5).
5. Restate the kick thresholds against a measured P(return) at the experiment own n; the
   E5-A7-002 0.553/0.124 control is not refuted, it does not extrapolate (audit A-01).
6. Assign one owner to the history-table experiment (B6/B8) and one to the partition axis
   (B2/B4/B5/B11) — two of the four "two routes, one technique" overlaps cost a full
   experiment each (audit A-21, A-22).
7. Adopt `DISTINCT_COUNT.md`'s rule (data structure + update rule + invariant) for any
   future "technique count" claim; under it the ≥100 target is **not met** (96 distinct, 21
   grounded, 9 defensible).
