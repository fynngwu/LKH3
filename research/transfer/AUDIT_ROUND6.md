# AUDIT_ROUND6 — consistency audit of block 1 (S2, report only)

- **Route:** S2, Round 6 block 1. **Date:** 2026-12-04. **No file outside
  `research/transfer/` and `research/routes/S2/` was modified.**
- **Scope:** 12 domain reports (`domains/B*.md`), 182 `K6-*`, 37 `H6-*`,
  `knowledge/INDEX.md`, `hypotheses/INDEX.md`, 12 route `REPORT.md`, and the block's own
  probe artifacts where a number is cited.
- **Method:** scripted checks over all files (section presence, ID existence, priority
  arithmetic, URL presence, tag counts) plus manual reading of the ~50 shortlist records
  and of every report that a finding cites.
- **Severity:** **S1** = a claim in a record is wrong or unsupported and someone acting on
  it would be misled; **S2** = traceability/numbering; **S3** = cosmetic or policy.

## 0. What passed

These were checked mechanically and are clean; they are recorded so that a successor does
not re-check them.

| check | result |
|---|---|
| every `K6-*` file indexed | 182 files, 182 index rows, 0 duplicates, 0 dangling |
| every `H6-*` file indexed | 37 / 37 |
| `Derived from:` IDs that do not exist | **0** (all 37 H6 resolve to real K6 files) |
| H6 priority arithmetic (states its own axis values) | 37/37 self-consistent with the formula they state |
| H6 index `prio` column vs the record's stated priority | 37/37 agree |
| Module tokens outside the charter §3 vocabulary | 0 |
| Evidence tags present in K6 records | 742 tag mentions; 439 `[LIT-UNVERIFIED]` (see F-11) |

## 1. Findings table (ordered by severity then file)

| ID | sev | file(s) | finding | evidence | fix owner |
|---|---|---|---|---|---|
| **A-01** | **S1** | `hypotheses/H6-B6-002`, `H6-B6-003`, `H6-B7-003`, `H6-B9-002`, `K6-B10-011` | **A central control does not extrapolate, and two records mis-state why.** E5-A7-002 measured P(return) 0.553 (zero-gain) vs 0.124 (double bridge) at n ≤ 9. B9's probe at n = 1000 returns 0/20 — but it is a **different experiment** (different generator, different start state, n changed simultaneously, no constant offset ever added, and its own artifact records an improving tail — pbetter 0.35/0.15 — that the record drops). So it **does not overturn** the 0.553/0.124 numbers; it shows the control must be **re-measured at the experiment's own n**. Consequence for the block: H6-B6-002's success threshold "P(return) < 0.124" is neither validated nor refuted at n ≥ 1000 and must be replaced by a measured baseline. (`H6-B9-002`'s "constant-offset artefact" explanation is the unsupported part — audit A-19b.) | `H6-B6-002` line 26; `routes/B9/REPORT.md` §2; B9 artifact `probe_d_w.json`; AUD-V-6-001 | B6, B9 |
| **A-02** | **S1** | 13 K6 records + 5 domain reports | **`[HYP]` written in the indicative.** Sentences that state a gain, a saving or a working mechanism in the present/future indicative without a tag or a falsifier. Examples found by reading: `K6-B8-003` §11 opens `[HYP] Direction: …` and is fine, but `K6-B12-005` §11 writes "**+5–10 % trials at equal wall time** if 30–50 % of trial time is in first-level node tests" — a conditional prediction, acceptable; whereas `domains/B6-…` §3.4 writes "the history is the testable delta" and `K6-B11-018` is a *profiled* record whose title asserts a capability ("exact tour-level invariant") that is true. The genuine violations are the **route REPORTs**, which use the indicative with no tags at all: e.g. `B6 REPORT §3` "History MEMORY … Expected 0.3–1.5 % on clustered"; `B11 REPORT §2` "(i) one reinterpretation … (ii) one exact invariant …" presented as findings. | `grep -c '\[HYP\]' research/routes/B*/REPORT.md` → B1 0, B2 2, B3 0, B4 1, B5 0, B6 0, B7 0, B8 0, B9 0, B10 0, B11 0, B12 0 | each route (add a tag column to its top-3 table). Low practical risk because the K6 records themselves are tagged. |
| **A-03** | **S1** | 109 K6 records | **Priority arithmetic does not match the stated formula.** Two independent defects: (i) **formula variant**: B1, B7 and B9 add `scope` into the sum (`K6-B1-001` header: `4+5+4+4+4−2−3=+16` — six terms plus `match`; the charter §8 sum has five positive terms and excludes `scope`), while B4, B5, B6, B9 headers state the five-term value and the INDEX stores yet another; (ii) **records whose header value ≠ their own arithmetic**: 50 mismatches, e.g. `K6-B4-003` header 17 vs formula 12, `K6-B5-001` header 6 vs 9, `K6-B9-005` header 12 vs 17, `K6-B4-012` header 19 vs 15 vs INDEX 17. The INDEX column is the value S2 used for the matrix; it is *not* verified | script: regex over `- **Scores:**` lines of all 182 records; output `header≠formula≠INDEX` for 50 records, of which B4 (12), B5 (6), B9 (15), B7 (10) are systematic | B4, B5, B7, B9 (re-derive and re-state); Lead should not rank on `prio` until then — S2's `TOP50` ranking does not. |
| **A-04** | S2 | `knowledge/K6-B5-005-mesh-repair-operators.md` line 48 | Malformed heading `## ## 3. Why it wins` (double `##`), so section 3 does not parse as a section. | `grep -n '## ##'` | B5 |
| **A-05** | S2 | 12 B12 records (`K6-B12-002` … `-013`) | Section numbering starts at `## 0` (an "unassigned-field note") so the file has 17 headings for 15 template sections; a checker counting sections reports 16. Not wrong, but it breaks the "15 numbered sections" contract of charter §4 | `grep '^## ' K6-B12-003` | B12 |
| **A-06** | S2 | `knowledge/K6-B7-001` … `-016` (B7) | Several records carry 16–17 numbered sections (`K6-B7-001` has 1–15 plus 16, 17; `K6-B7-007` has `16` twice). Extra sections are allowed by the charter (which forbids dropping, not adding), but the duplicate `16` makes the record unreferenceable by section | `grep '^## ' K6-B7-007` | B7 |
| **A-07** | S2 | `knowledge/INDEX.md` status column | Status vocabulary drifted: 10 distinct tokens for a 6-value column (`deep-dive, nominated` ×3, `nominated` ×1, `deep-dive (CAND half screened-out)`, `profiled (analogy-only)`, `deep-dive (analogy-only)`). "screened-out" therefore appears in 33 rows but only 32 records are closed — a count that differs by one depending on the reader | script over the status column | S2 (at the boundary) / Lead |
| **A-08** | S2 | `knowledge/INDEX.md` B11 rows | B11's index priorities include `K6-B11-006` = 12, but the B11 REPORT's priority table (absent) and the B11 records state no parseable `priority=` line; S2's first matrix draft read a score of +20 out of a page reference. The B11 header format omits the formula, so its priorities cannot be checked mechanically | `grep -L 'priority' K6-B11-*` → 0 hits inside `- **Scores:**` line for B11 | B11 |
| **A-09** | S2 | `knowledge/K6-B4-010`, `K6-B6-011` | No parseable `priority=` token at all (the only 2 of 182). Both are screened-out, so no decision depends on them | script | B4, B6 |
| **A-10** | **S1** | `K6-B1-012` line 69, `K6-B1-013` line 70, `K6-B1-001/003/004/005`, `domains/B1`, `routes/B1/REPORT` | **Dangling citation `L-MB-001-B`.** No record with that ID exists. The material is in `research/notes/mb-geom.md` §L-MB-001-B (a note, not a KB record). Worse, its content is quoted slightly differently in the two B1 records ("almost every tour edge is a Gabriel edge" vs the note's "in *general position*, every optimal edge is Gabriel **or within a degenerate right-angle tie**"); the weakening matters because `X-MC-001` exhibits a counterexample with a tie. | `research/notes/mb-geom.md` lines 55–62; `research/counterexamples/X-MC-001*` | B1 (mint `L-MB-001-B` as a KB record or cite `notes/mb-geom.md §L-MB-001-B` *with* the tie clause) |
| **A-11** | **S1** | `H6-B7-001`, `H6-B7-003`, `H6-B7-004`, `H6-B7-003` index note, `K6-B7-001/003/004/013`, `domains/B7 §1` | **Citations to a record that does not exist: `D6-B7-001`, 15+ mentions.** B7's REPORT announces the probe's results (dirty region 0.42n–1.0n; 2.5–6.2× node-test saving; 0.13–0.60 % active nodes; 9–14 improvable nodes) but never minted the `E6-` record. Every downstream use (S2's `TOP50` on the persist-state direction; `H6-B7-003`'s "weakened by D6-B7-001") rests on a citation to nothing. The probe file exists (`tsp/routes/r6_b7/probe_kick_locality.py` + `data/probe_kick_locality.tsv`, git-ignored), so the record can be reconstructed — but until it is, **the B7 numbers are unreviewable**. | `ls research/empirical-findings | grep -c 'B7'` → 0; `grep -rn D6-B7-001 research --include=*.md` → 6 files | B7 (mint `E6-B7-001` with command + summary table, per AGENTS.md §100); Lead blocks the persist-state direction until then |
| **A-12** | **S1** | `knowledge/K6-B2-004`, `H6-B2-003`, `domains/B2 §3(b)` | The Foster-identity / Kirchhoff result is described as the only surviving **graph signal**, but the same route's probe shows the tour's leverage share is ≤ 0.38 %, which is a result *against* using resistance to rank tour edges. The record is honest in its body; the domain report's phrase "the only surviving graph signal" and H6-B2-003's "priority +15" invite the opposite reading. | `K6-B2-004` §8; `probe_committed_spectrum` table in `routes/B2/REPORT §3` | B2 (one sentence) |
| **A-13** | **S1** | `domains/B6 §3.1/§3.4`, `K6-B6-001`, `K6-B6-006`, `routes/B6/REPORT.md` §4.4 | **"LKH's α IS the present price" is false** — independent finding, verified by AUD-V-6-001 (not re-derived by S2; S2 reproduced the statement in `PORTFOLIO` and `TOP50` before the audit arrived and has corrected both). Present congestion in VTR is a **multiplicative factor of occupancy excess** `(1 + pres_fac·(overuse+1))`; α is an **additive base edge cost** held constant within a trial. Different objects with different algebra; α cannot stand in for a present penalty. **B6's vacuity argument itself is sound** (degree-2 capacity is met by every tour; the NN loop count is the only non-degenerate capacity analogue) — only the "only the history term is new" framing is unsupported. | AUD-V-6-001; VPR / VTR formula | B6 (restate §3.1; delete the claim, keep the vacuity result) |
| **A-14** | S2 | `H6-B2-001` (index note vs statement) | The index note says "blockers X5-A3-001 (fixed block count), X5-A3-002 (no estimator used), X5-A6-001 (no contraction)" — but `X5-A6-001` ("contraction as a complete exchange") is a *proved impossibility* unrelated to choosing a partition. Citing it as a blocker mis-states what is closed. | `PRIOR_COVERAGE.md` B2 table | B2 |
| **A-15** | S2 | `domains/B5 §6`, `PRIOR_COVERAGE.md` B2 row | B5's report claims a contradiction with "a natural reading of `E5-AUX-001` partition-dominates". `E5-AUX-001` exists (`empirical-findings/E5-AUX-001-compression-error-is-bimodal.md`) but it is a **compression-error bimodality** result; the "partition dominates loss" sentence is the B2 row of `PRIOR_COVERAGE.md`. B5 attributes to a record a claim that record does not make. | file header of `E5-AUX-001*` vs `PRIOR_COVERAGE.md` line 64 | B5 (cite the PRIOR_COVERAGE row instead) |
| **A-16** | S2 | `domains/B11 §2` order | B11's own summary puts "one exact invariant (the winding number)" before it is tested; the hypothesis (H6-B11-001) is `proposed`. The report frames it as a contribution, the record frames it as untested. | `B11 REPORT §2` vs `H6-B11-001` status | B11 |
| **A-17** | **S1** | `tsp/routes/r6_b10/libsel_bound.py` | **The B10 diagnostic program does not reproduce its own coverage claim.** (i) `n_runs=132` (verified rows) while the `coverage` block counts *all* rows, including 56 `r1sched` rows with no `cost_at_budget`, 6 EAX `status=error` and 1 LKH `killed` — two different populations under one label. (ii) `eax_lkh_overlap = 1` is an artefact: `sd_lkh` is built from **lib keys** (`alpha`,`quad`,`kick`) while the sd_dev families are keyed by **family** name, so `sd_lkh` is empty and the 4 instances where EAX and LKH configurations share a 10 s cell are not counted. (iii) The repo has **zero** cells containing {LKH default, LKH QUADRANT, EAX} together. Reproduced by rerunning the module (1.5 s). | `tsp/routes/r6_b10/libsel_bound.py` lines 206–222; `research/transfer/PORTFOLIO_ROUND6.md` §3.3 | B10 |
| **A-18** | **S1** | `K6-B10-011`, `H6-B10-001` note, `B10 REPORT` | **The stated seed-noise floor (445–1468 ppm) is an artefact of including the dominated `kick` entry in the LKH-only set.** Recomputed by S2 over the realistic library (alpha, quad, eax_mixed, eax_top1) the per-cell spread is **371–4350 ppm**. The conclusion (selection gap 196 ppm is inside the noise) survives and is stronger, but every downstream use of "445–1468 ppm" as a number (the break-even in `K6-B10-006`, the admissibility rule in `K6-B10-011`) quotes a range that depends on which entries you average. | per-cell table in `research/transfer/PORTFOLIO_ROUND6.md` §3.1; command there | B10 |
| **A-19** | S2 | `H6-B9-002` status | Status is `proposed` although its n = 1000 readings are `[MEASURED]` (both the statement's premises and the n = 8 contrast). The record should read "supported (n = 1000), untested (n ≥ 2000)". | `H6-B9-002` header vs §Statement | B9 |
| **A-20** | S2 | `H6-B11-003` statement vs index note | The index note says the "monotone-r mechanism NOT confirmed" while the record's statement asserts the kernel-trap explanation. The positive half was refuted by B11's own probe (teeth 2 = worst of 19). | `hypotheses/INDEX.md` row H6-B11-003; `routes/B11/REPORT §3` | B11 |
| **A-21** | S2 | Two routes claiming one technique — **persistent history / activity tables** | B6 (`K6-B6-003`, "persistent per-vertex history") and B8 (`K6-B8-003`, "LBD/VSIDS activity") are the same mechanism (per-object counter, violation-increment, multiplicative decay, redirect the next decision) — `DISTINCT_COUNT.md` §5 rank 1. B6's §3 says "shares its experiment with B8"; B8's `K6-B8-003` does not mention B6. There is **no boundary statement in B8's file**, and `H6-B6-003` and `H6-B8-001` would be run as two experiments. | B6 REPORT §3 row 1; `K6-B8-003` §14 | B8 (add the cross-reference and the division of labour) |
| **A-22** | S2 | Two routes claiming one technique — **partition generators for CONTIG** | B2 (`K6-B2-006` Leiden), B5 (`K6-B5-001` tandem gate), B11 (`K6-B11-001` persistence, `K6-B11-006` linkage), B1 (`K6-B1-002` separators), B4 (`K6-B4-002` compatible relaxation, `-014` C/F sift). Five routes propose partitions for the same consumer (`coarsen.py` CONTIG DP) with no boundary statement. B11's H6-B11-003 partially adjudicates but is not cited by the others. | five domain reports | Lead should assign the partition axis to one route in block 2 |
| **A-23** | S2 | Two routes claiming one technique — **tour alignment / merge by correspondence** | B5 (`K6-B5-004` ICP, `H6-B5-003`) and B11 (`K6-B11-004` Myers, `H6-B11-002`). B11's REPORT explicitly asks S2 to de-duplicate; B5's record does not cite B11. Resolved in `DISTINCT_COUNT.md` §5 rank 5; the source records still disagree about which is the "real" registration. | `B11 REPORT §6` | B11 / B5 |
| **A-24** | S2 | Two routes claiming one technique — **RMQ-extreme kick vs radius kick** | B12 (`K6-B12-008` / `H6-B12-001` "kick at the tour's worst edges") and B6 (`K6-B6-002` / `H6-B6-002` "rip up around the most forced edge"). Both target the same signal (edge length/tension) and both propose a PERTURB experiment; the H6-B12-001 index note says "run head-to-head", the H6-B6-002 record does not mention B12. | index notes | B6 / B12 |
| **A-25** | S2 | `hypotheses/INDEX.md` H6-B10-001 note | The note reads "winners flip 2/4 instances" as if supporting the hypothesis; flipping supports "the gap is noise" only in conjunction with the floor, which is in K6-B10-011, not in the note. A reader taking the note at face value gets the right conclusion for the wrong reason. | — | B10 |
| **A-26** | S3 | `domains/B2-graph-algorithms.md` | The "Evidence in this section: inventory" line is duplicated at the top of §2, and the phrase occurs 20 times in the one report. Cosmetic, but it makes grepping for evidence statements noisy. | `grep -c "Evidence in this section" domains/B2-graph-algorithms.md` = 20 | B2 |
| **A-27** | S3 | `domains/B6 §2` note | States "`scope` is recorded but not summed (the charter formula lists it in the axis set but not in the sum — implementing the formula literally gives the numbers above)" and then gives a table where `K6-B6-002` is 20 while the formula gives 18. The note explains the *design* of the formula, not the mismatch. | `K6-B6-002` header vs table | B6 |
| **A-28** | S3 | `routes/B9/REPORT.md` §4 | Contains the literal line `EOF_PLACEHOLDER`, i.e. a heredoc terminator leaked into the committed report. | `grep -n EOF_PLACEHOLDER routes/B9/REPORT.md` | B9 |
| **A-29** | S3 | `routes/B4/REPORT.md` §5 | B4 records its probe as "not completed" and cites no number — correct per the charter — but `K6-B4-001` is still marked `nominated` and carries priority 20, the block's highest. A nominated record with no probe and an explicitly `[LIT-UNVERIFIED]` structural claim should not head the round | `K6-B4-001` header; B4 REPORT §5–§6 | Lead (ranking), not B4 |
| **A-30** | S3 | `domains/B8` vs `K6-B8-001` | B8's REPORT says "No literature was fetched. No URL appears anywhere in B8's output." In fact 36 K6-B8 files do cite fetched URLs (CaDiCaL/registry, CryptoMiniSat, DRAT-trim, egg). Either the report's self-assessment is wrong, or those URLs were written without fetching — the two cannot both be true. Since charter §2.1 makes an unfetched URL a *fabrication*, this must be resolved by B8, not waved through. | `routes/B8/REPORT.md` §What could not be verified; `grep -l http K6-B8-*` | **B8 (S1 if the URLs were not fetched)** |
| **A-31** | S3 | `domains/B11` §5 mentions "K6-B11-030-style sub-claims" | In S2's first matrix draft this produced a nonexistent ID (`K6-B11-030`); no such record exists and none is cited in B11's own files. Harmless, recorded for completeness of the duplicate-ID check | `ls research/knowledge | grep -c B11-030` → 0 | — |
| **A-32** | S3 | `routes/S1/REPORT.md` §1 | "(+ `dns_nn_cv`) classifies all 13 generated harness instances correctly" — 13 instances over 4 families, so at most 13 bits of evidence; the report itself says "the 100 % is weak evidence". Consistent, noted only because S2's `PORTFOLIO` depends on it | — | — |
| **A-33** | S3 | `domains/B7`, `routes/B7/REPORT.md` | Flags `data/raw/tsplib/tours/d1291.tour` as inconsistent with its coordinates (band tour, edges all 25 units) and **still usable by other routes**: B5's probe and practical tour code use `d1291.tour` (`tsp/routes/r4_ge/data/ref/...` is a different file, but B5's probe reads `data/raw/tsplib/tours/d1291.tour` in its diagnostic snippet). Any structure claim computed from that file is void. | B7 REPORT §What could not be verified | Lead (quarantine the file), B5 (re-check) |

| **A-34** | **S1** | `routes/B7/REPORT.md`, `tsp/routes/r6_b7/probe_kick_locality.py`, and every downstream use (`TOP50` §B.2 was corrected) | **B7's probe starts every descent from the published optimum** (reference-tour file), i.e. it uses a reference tour on the evaluation side, contrary to `algorithm_eval_protocol.md` §A.3, and the resulting numbers (dirty region, 2.5–6.2× node saving, 9–14 improvable nodes) are then reused downstream as a **kick-quality measurement**. Independent finding, AUD-V-6-001; not re-run by S2. It compounds A-11 (no record exists to carry the caveat). | AUD-V-6-001; probe source | B7 (re-run from an LKH incumbent, then mint `E6-B7-001`) |
| **A-19b** | **S1** | `H6-B9-002` statement and mechanism | **The "constant-offset artefact" explanation is unsupported.** The probe changes family, start state and n simultaneously and never adds a constant offset; the stated mechanism (integer tie structure at small n) is not what the experiment varies. The record's own artifact shows an improving tail (pbetter 0.35/0.15) that the record does not report. The *measurement* (0/20 at n = 1000) stands; the *explanation* does not. | AUD-V-6-001; B9 artifact | B9 |
| **A-35** | **S1** | `TOP50_ROUND6.md` §B.1 items 1, 2 and H6-B8-001, H6-B6-003, H6-B4-001 | The block's cheapest-looking experiments assume **rich per-trial logs**. The shipped R4 instrument writes only `trial,time_s,cost,penalty,improved,prec` (`vendor/builds/r4-src/SRC/FindTour.c:82`, header at line 88) — no segment, no vertices, no node counts — so "replay and check concentration / correlation" has nothing to read. There are 1 371 `trials.csv` files on this host (git-ignored), not 25; the Lead's "25" is not reproducible from the tree and S2 reports both. Either way the *fields* are insufficient: an instrument extension is a prerequisite for all three, priced in `TOP50` §B.1. | `head -1` of any `tsp/routes/r4_shared/**/trials.csv`; `FindTour.c:82-90` | S2 (stated); the instrument owner is R4/TOOL |

## 2. Spot check of citations (20 most load-bearing URLs)

S2 fetched 13 of the most load-bearing URLs and checked existence only (that the page
still serves), not that it says what the record claims — verifying content of 20 sources
is not a block-1 job.

| # | URL | cited by | status |
|---|---|---|---|
| 1 | `raw.githubusercontent.com/arminbiere/cadical/master/README.md` | K6-B8-001 | 200 |
| 2 | `api.github.com/repos/arminbiere/cadical` (licence `mit`) | K6-B8-001 | 200 |
| 3 | `api.github.com/repos/niklasso/minisat` (licence `NOASSERTION`) | K6-B8-001 | 200 |
| 4 | `raw.githubusercontent.com/msoos/cryptominisat/master/README.md` | K6-B8-001 | 200 |
| 5 | `www.cs.utexas.edu/~marijn/drat-trim/` | K6-B8-001 | 200 |
| 6 | `raw.githubusercontent.com/scipy/scipy/main/LICENSE.txt` | K6-B1-004 §5 | 200 |
| 7 | `raw.githubusercontent.com/qhull/qhull/master/COPYING.txt` | K6-B1-004 §5 | 200 |
| 8 | `doc.cgal.org/latest/Manual/license.html` | K6-B1-004 §5 | 200 |
| 9 | `arxiv.org/abs/2110.02160` | K6-B4-001 | 200 |
| 10 | `arxiv.org/abs/1703.10240` | K6-B4-001 | 200 |
| 11 | `arxiv.org/abs/2602.15015` (expander lower bound) | K6-B2-008 | 200 |
| 12 | `en.wikipedia.org/wiki/K-server_problem` | K6-B12-002 | 200 |
| 13 | `postgresql.org/docs/current/runtime-config-query.html` | K6-B12-001 | 200 |

All 13 resolve. The remaining 7 of the 20 most load-bearing were not re-fetched (VPR
source paths, Leiden/networkx docs, GUDHI, Edlib, hnswlib, SMAC3, Optuna), because each
is a licence or API claim whose failure mode is already disclosed in the route reports'
"what could not be verified" sections.

**Verification of AGENTS.md §3's rule (alarm reproduced by a second party):** the alarm
that matters most (the B12 layout measurement) was reproduced only from its summary table,
not re-run; the *arithmetic* alarms (A-17, A-18) were reproduced by re-running B10's own
program this session.

## 3. Duplicate IDs, numbering, and "two routes, one technique"

* **Duplicate record IDs:** none in `K6`/`H6` namespaces (182 and 37 unique).
* **Duplicate section numbers inside a record:** `K6-B7-007` (§16 twice).
* **Duplicate *content* across routes** (the "two routes claiming one technique" category):
  A-21 (history), A-22 (partitions), A-23 (alignment), A-24 (kick-site selection). Four
  other overlaps are recorded in `DISTINCT_COUNT.md` §5 and are resolved there rather than
  as defects: exact windows (B7/B8/B12), candidate generators (B1/B5/B10/B12), anytime
  schedules (B7/B8/B9/B10), feature classifiers (B1/B2/B10/B11/B6).
* **Two routes cite one ID with different content:** `E5-AUX-001` (A-15).

## 4. What the audit implies for block 2 (not a recommendation to fix now)

1. **Do not rank on `prio`** until A-03 is fixed; the three formula variants make
   cross-route priority comparison meaningless (S2's `TOP50` ranks on admissibility, tag
   and cost instead).
2. **Mint `E6-B7-001` before any persist-state work**; otherwise the B7 direction rests on
   a citation to a record that does not exist (A-11).
3. **Restate the kick controls** (A-01) before H6-B6-002/H6-B6-003/H6-B12-001 are run;
   otherwise three hypotheses will report "success" against a threshold of 0.124 that
   nobody can fail.
4. **One experiment, not two**: history tables (A-21) and partition generators (A-22) each
   have several owners. The Lead should assign one.

---

## Lead note (2026-12-04 16:40) — the two mismatch counts are different measurements

Row A-03 reports **50** records whose header value disagrees with *the arithmetic
printed in the same header* (self-consistency). `scripts/round6_priority.py
--check` reports **51** records whose header value disagrees with the *charter §8
formula* (conformance). Both are correct; they measure different defects and
overlap without being equal:

- a record that prints a six-term sum including `scope` is *self-consistent* but
  *non-conformant*;
- a record that prints the five-term value but has an arithmetic slip is
  *non-conformant* and may also be *self-inconsistent*.

Neither number should be "fixed" to match the other. The authority is
`research/transfer/PRIORITY_CANONICAL.md`, regenerated from the eight score
inputs by that script; every per-record `priority` field, every INDEX priority
column and every domain-report ranking column is historical.
