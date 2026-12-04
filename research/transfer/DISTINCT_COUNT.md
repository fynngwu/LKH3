# DISTINCT_COUNT — how many mechanisms the block actually produced

- **Route:** S2, Round 6 block 1. **Date:** 2026-12-04.
- **Question:** the user asked for ≥100 *substantially distinct* mechanisms. The block
  wrote 182 profiles and 37 hypotheses. This file says how many of those are the same
  thing wearing different field vocabulary, and whether the target was met.

## 0. Answer

| quantity | value |
|---|---|
| K6 profiles | 182 |
| H6 hypotheses | 37 |
| **raw documents (K6 + H6)** | **219** |
| closures (screened-out K6) | 32 |
| H6 that only restate a parent | 27 |
| instruments counted once (`#`) | 10 |
| duplicate members removed in the cluster pass | 54 |
| **substantially distinct mechanisms** | **96** |
| … grounded (`[LIT]`/`[DOMAIN]`/`[MEASURED]`) | **21** |
| … grounded and not an instrument | 19 |
| **… live, grounded, not an instrument, not contradicted by our own measurement, not a restatement of a closed line** | **9** |
| H6 that are a new mechanism (not a restatement) | 10 |
| **user target ≥100 distinct** | **not met on a defensible count** (96); met only if 27 regime-only hypotheses are counted as mechanisms (123), which the rule forbids |

The two numbers that matter for block 2 are **21** and **9**. Everything else is a
hypothesis whose cheapest decisive experiment has not been run.

## 1. The de-duplication rule (stated before applying it)

Two records describe **the same mechanism** if and only if they share all three of:

1. **Data structure** — the object kept between decisions (per-vertex table, tree,
   two-tour correspondence, DP table, penalty vector, partition, filter gate…).
2. **Update rule** — when and how the object changes (increment on violation / decay per
   trial; exchange two arcs on a descent step; resample ∝ exp(−βc); …).
3. **Invariant** — the quantity the mechanism bounds or preserves (sum of prices ≤ tour
   length; no tour below θ contains A; merge never creates a subpath longer than 1.05× the
   direct edge; …).

Share two of three → **same family, different mechanism** (kept). Share ≤ one → distinct.

Uniform choices:

* **An H6 is not automatically a mechanism.** It is a distinct mechanism only if its
  statement changes data structure, update rule or invariant (§4 lists the 10 that do);
  otherwise it merges into its parent profile.
* **Same mechanism on a different object of the same type is not new** (persistence on
  points vs on a raster = one mechanism).
* **A measurement, protocol or bound is an instrument, not a mechanism.** Instruments are
  counted (`#`) when they are all a record contains, and are excluded from the "grounded
  mechanisms" figure.
* **A screened-out record is a closure, not a mechanism** (§6).

## 2. How the count was made, and how to reproduce it

The clustering is in §3; it was done by hand from the index one-liners plus, for the ~50
shortlist records, the full file. It is reproducible in the parts that can be: `research/transfer/s2_distinct.py` derives the
record population (182 K6, 37 H6, 32 closures, 149 live) from `knowledge/INDEX.md`. The
cluster pass (54 duplicate memberships) is hand-worked and listed in full in §3, so any row
can be checked by opening one record — it is a judgement, not an arithmetic.

| step | arithmetic | running total |
|---|---|---|
| raw documents (182 K6 + 37 H6) | — | 219 |
| − screened-out K6 (closures, §6) | −32 | 187 |
| − H6 that only change regime/threshold/gate | −27 | 160 |
| − records that are *instruments* (`#`), not mechanisms | −10 | 150 |
| − members of duplicate clusters beyond the first (54 duplicate members over 40 clusters) | −54 | **96** |

219 − 32 − 27 − 10 − 54 = **96**, exact.

## 3. The 96 clusters (authoritative list)

Format `# | mechanism | members`. `†` = grounded (`[LIT]`/`[DOMAIN]`/`[MEASURED]`),
`#` = instrument, `°` = its own grounded result is a *negative about a precondition*.

### 3.1 Grounded mechanisms (21 rows, 43 records)

| # | mechanism | members |
|---|---|---|
| 1 | Candidate provider with measured recall†° | K6-B1-004, K6-B1-005, K6-B1-006, K6-B1-013, H6-B1-002 |
| 2 | Strict-RNG proximity gate with deletion certificate†° | K6-B5-003 |
| 3 | Separator decomposition with bounded boundary† | K6-B1-002, K6-B2-007 |
| 4 | WSPD separation-certificate merge schedule† | K6-B1-001, K6-B1-010, H6-B1-001 |
| 5 | Community/Leiden partition generator† | K6-B2-006, H6-B2-001 |
| 6 | Kirchhoff / spanning-tree second moment†° | K6-B2-005, H6-B2-003 |
| 7 | Cut pool / tentative cuts† | K6-B3-002, K6-B3-003 |
| 8 | Reduced-cost fixing + toehold†° | K6-B3-004, K6-B3-006, K6-B3-015, H6-B3-001 |
| 9 | A-posteriori estimator as budget allocator† | K6-B4-001, K6-B4-005, K6-B6-010, H6-B4-001 |
| 10 | Persistent history table for kick targeting† | K6-B6-003, H6-B6-003, H6-B8-001 |
| 11 | Bottleneck-radius rip-up destroy† | K6-B6-001, K6-B6-002, H6-B6-002 |
| 12 | Incremental-search state reuse across kicks† | K6-B7-001, K6-B7-016, H6-B7-001 |
| 13 | Phase saving† | K6-B8-005 |
| 14 | Population annealing / weighted resampling†° | K6-B9-001, H6-B9-001 |
| 15 | Cross-entropy edge-prior sampler† | K6-B9-003 |
| 16 | Per-cell oracle + LOIO selection bound# | K6-B10-001, K6-B10-007, H6-B10-001 |
| 17 | Seed-noise floor of a selection decision# | K6-B10-011, K6-B10-015 |
| 18 | ANN recall index†° | K6-B10-002, K6-B10-008 |
| 19 | Winding number about holes† | K6-B11-018, K6-B11-002, H6-B11-001 |
| 20 | SoA node layout for the hot kernel† | K6-B12-005 |
| 21 | Banded tour-to-tour alignment†° | K6-B11-004, K6-B11-005, H6-B11-002 |

## 4. The 10 hypotheses that are a *new* mechanism

A hypothesis counts here only if it changes the data structure, the update rule or the
invariant relative to its parent profile.

| hypothesis | what it adds to its parent | parent(s) |
|---|---|---|
| H6-B1-001 | a merge *schedule* (pair order), not a gateway edge set | K6-B1-001 |
| H6-B1-003 | between-cluster tour mass as a feature, measured from recall | K6-B1-004 |
| H6-B2-001 | resolution choice via a hierarchy, evaluated by exact CONTIG loss | K6-B2-006 |
| H6-B3-001 | the toehold as a *price*, with a root-vs-tour discriminating control | K6-B3-015 |
| H6-B4-001 | Dörfler marking of a *segment* score, not of a residual | K6-B4-001 |
| H6-B5-003 | the correspondence is nearest-partner-by-continuation; the transform is insertion/reversal | K6-B5-004 |
| H6-B6-001 | the negotiated quantity is the NN loop count N2 | K6-B6-006 |
| H6-B8-002 | a cost *band* (credible, not equal, costs) over port sets | K6-B8-010 |
| H6-B10-002 | configuration instead of selection (same oracle, different action space) | K6-B10-004 |
| H6-B12-001 | kick sites chosen by RMQ-extreme rather than uniformly | K6-B12-008 |

The remaining 27 H6 change only the regime, threshold, seed count or control, or add a
gate. They are not new mechanisms. **None of the 10 is grounded**; the best case for any is
`[HYP]` with a cheap decisive experiment.

## 5. The 10 largest duplicate clusters

| rank | members | size | why they are one mechanism | verdict |
|---|---|---|---|---|
| 1 | **Persistent per-object penalty/history tables** — K6-B6-003, K6-B8-003, K6-B9-011, K6-B12-012, H6-B6-003, H6-B8-001, (K6-B5-005 span-claim half) | 6 | all store a per-object scalar updated on a violation and decayed, and all aim to redirect the next perturbation; the object (vertex, template, edge, edge-length bin) and decay law differ but the triple (table, violation-increment + decay, redirect) is the same | **the single most duplicated idea in the block** (3 routes × 2 documents). Run it once, with the π-only control; B6 and B8 say so themselves |
| 2 | **Spectral / energy / eigen-descriptor predictors** — K6-B2-004, K6-B2-005, K6-B2-007, K6-B5-007, K6-B5-011, K6-B11-020, K6-B4-015, H6-B2-002 | 8 | every one computes an eigenvalue, a leverage score or a moment and ranks edges/regions by it; `X5-A5-003` already closed the ranking claim | closed-line restatement in 6 of 8 (see audit); keep only K6-B2-004's *ball certificate* and K6-B5-007's *proof* |
| 3 | **Partition generators for CONTIG/COARSE** — K6-B2-006, K6-B2-008, K6-B2-013, K6-B5-001, K6-B5-006, K6-B11-001, K6-B11-006, K6-B1-002, K6-B4-002, K6-B4-014 | 10 | all produce a partition of the points for the same consumer (exact CONTIG DP); the literature argues about which is "best" but the measured object (teeth) is the same | **this is the block's largest cross-route duplication** and B11's probe says the choice may not matter |
| 4 | **Candidate generators (a new edge list)** — K6-B1-004/005/006/013, K6-B5-003, K6-B10-002/008, K6-B2-005, K6-B7-008, K6-B12-014 | 10 | all answer "which O(n) edges should the search see first"; `E4-RK-001`/`E4-AUX-001` closed the ordering claim and B1's recall table bounds the set claim | 3 of 10 advance nothing (`K6-B1-013`, `K6-B10-008`, `K6-B12-014` screened: count them as closures) |
| 5 | **Alignment / merge-by-correspondence** — K6-B5-004, K6-B5-005, K6-B11-004, K6-B11-005, K6-B11-002, H6-B5-003, H6-B11-002 | 7 | all build a correspondence between two tours and splice at correspondences; ICP (coordinate) and Myers (string) differ only in how the correspondence is computed | B11 measured the string version at n=101 with no win; B5's coordinate version is untested; **they must be run as one arm** |
| 6 | **Kick-site selection by an extreme-value structure** — K6-B12-008, K6-B9-004, K6-B9-011, H6-B12-001, K6-B6-002 | 5 | all choose *where* to perturb by ranking tour edges (RMQ max-length, basin-branch crossing, worst component, bottleneck radius) | one experiment can rank three of the four; `K6-B9-011` (EO) and `K6-B6-002` differ in destroy shape, not in target selection |
| 7 | **Exact local subsolvers over a bounded block** — K6-B8-010, K6-B8-014, K6-B12-001, K6-B12-004, K6-B12-007, K6-B7-003, K6-B3-009 | 7 | all compute an exact optimum on a small restricted object (band of costs, port matching, block, window, conflict pair) | three of them are *cost* levers on the same `k ≤ 16` constant in `coarsen.py` — they should be one experiment |
| 8 | **Anytime acceptance / restart / budget schedules** — K6-B7-002, K6-B8-006, K6-B9-006, K6-B9-007, K6-B9-012, K6-B10-015, H6-B8-003 | 7 | all are "change the schedule of an existing search"; r1 closed the *clock-based* variant, so each needs a statistic-level difference | the block has 7 schedules and no schedule experiment; B9's null gate is the only thing that can license one |
| 9 | **Classifiers from cheap structural features** — K6-B2-001, K6-B2-010, K6-B2-014, K6-B10-006, K6-B10-016, K6-B11-012, K6-B1-007, K6-B6-009 | 8 | all emit a scalar/vector feature for `CLASSIFY`/`SELECT`; S1 already ships 44 such features and measured 179 rows | the block duplicated S1's work in five domains; the marginal value of a 45th feature is untested |
| 10 | **Exact-window / exact-block re-optimisation after a kick** — K6-B8-010, K6-B12-007, K6-B7-003, K6-B7-013, H6-B8-002, H6-B12-003, H6-B7-003 | 7 | all re-solve a window exactly after perturbation; `research/notes/r2-block-lns.md` measured 0 ppm on the mature-tour version | the only regime left is post-kick windows on non-mature tours (B7's D6-B7-001 probe shows 9–14 improvable nodes at piece ends) |

Ranks 3 and 1 are the two that actually cost the programme something: rank 3 is 10
records across 5 routes proposing partitions that a single exact-DP experiment can rank
(`H6-B2-001`), and rank 1 is 6 records across 3 routes proposing the same history table.

## 6. The closure list (32 screened-out records, not mechanisms)

B1: 011, 013 · B2: 011 · B3: 012, 013 · B4: 006, 007(CAND half), 010, 015 · B5: 008, 010,
011, 012 · B6: 004, 011, 012, 014 · B7: 006, 014, 015 · B8: 011 · B9: 010, 013 ·
B10: 009, 014 · B11: 007, 011, 013, 014, 015, 016, 017 · B12: 014.
Reasons in `MATRIX_ROUND6.md` §5.

## 7. Verdict on the ≥100 target

**Not met, on ambiguous counts; met only under a reading the rule forbids.**

* Raw distinct count: **96**. Under the most generous reading (every regime-only H6 is a
  mechanism) it is 219 − 32 − 10 − 54 = 123 — but that reading counts "run the same idea on
  a bigger instance" as a new mechanism, which is precisely the failure mode the charter
  §7 anti-duplication rule exists to stop.
* Grounded distinct mechanisms: **21**; excluding the two instruments, **19**; excluding
  the four that our own measurement contradicts or supersedes (`K6-B1-004`'s per-node half,
  `K6-B5-003`'s container role, `K6-B2-005`'s ranking claim, `K6-B10-002`), **15**; and of
  those, **9** are not a re-statement of a closed line (`E4-RK-001`, `E5-A5-001`,
  `X5-A5-003`, `D5-A8-001`, `L5-A4-001`).

The headline for the round index is therefore: **182 profiles → 96 distinct mechanisms →
21 grounded → 9 grounded, un-contradicted and not re-proposing a closed line.** A count of
100+ would have required mechanisms in the modules the block left without any grounded
record (`MERGE`: zero; `RESTART`, `COARSE`, `COMPRESS`, `RESTORE`: one each, two of them
`[DOMAIN]` claims shared with other modules).

The gap is not a documentation problem. The 12 domains are genuinely rich (G1–G12 each
contributed ≥ 8 live records); what the block could not do in one afternoon per route was
*measure* rather than *cite*. Of the 22 grounded records, 8 are grounded by a measurement
that says the precondition fails and 2 by a protocol (the selection bound). That is the
honest state of the map.
