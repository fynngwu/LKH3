# AUD6 — report (Round 6, independent audit of the knowledge block)

- **Route:** AUD6 (independent of B1–B12, S1, S2)
- **Date:** 2026-12-04
- **Deliverable:** `research/audits/AUD-V-6-001-round6-knowledge-block.md` — 38 ledger rows, one
  verdict per claim.
- **Budget:** ≈ 8 URL fetches, ~13 CPU-min, no LKH runs. Nothing audited was edited.

## 1. What was produced

| file | content |
|---|---|
| `research/audits/AUD-V-6-001-round6-knowledge-block.md` | 38-row ledger + the three analyses (priority arithmetic, PathFinder present price vs α, B9 probe vs E5-A7-002) + fix order |
| `research/routes/AUD6/NOTES.md` | working notes, the raw recomputation outcomes |
| `research/routes/AUD6/REPORT.md` | this file |
| `research/routes/AUD6/HANDOFF.md` | state, open questions, next actions |

Verdicts: **PASS 18 · PARTIAL 10 · FAIL 8 · NOT REPRODUCED 2.**

## 2. What passed

- **Citation integrity** of the highest-value records: the VTR PathFinder cost code says
  what B6 says it says (the multiplicative base×acc×pres contract and the over-use history
  increment), the PA abstract says "similar in efficiency though with different strengths
  and weaknesses" exactly as K6-B9-001 quotes, hnswlib = Apache-2.0 and faiss = MIT verified
  by live fetch. **No invented DOI, arXiv ID, licence or borrowed benchmark number** anywhere
  in K6/H6 (5 DOIs, all Crossref/GitHub metadata and all tagged as metadata-only).
- **Tag discipline** inside K6: no untagged indicative transfer.
- **Schema**: 182 K6 with all 15 sections (38 have a 16th addendum, 3 a 17th), 37 H6 with the
  template, every `Derived from:` ID resolves.
- **Reference-tour hygiene of proposed mechanisms**: none reads a reference tour as input.
- **Numbers AUD6 reproduced independently**: B1 recall table (Θ5 vs Delaunay cost-weighted
  recall, gateway recall 9–33 %, admission median k), the S1 taxonomy separator ranges
  (five families), the B9 n=8 collapse (all descents reach one cost, P(w≤0) = 1.000), and the
  B12-004 window-DP transition order of magnitude.

## 3. What failed (in severity order)

1. **Priority arithmetic (rows 27–28).** 175 of 179 stated priorities are not the charter
   formula applied to their own scores; B1, B2 and the B7 deep-dives print the correct sum
   and then report the `gain` column as the priority; three B3 records state no priority at
   all. Domain tables and INDEX carry a *third* number. Three surfaces, three different top-5.
2. **B6's "α is the present price" (rows 19, 37).** α is the additive base cost of an edge;
   PathFinder's present price is a multiplicative factor of occupancy excess. Correct
   statement in §2.2 of the ledger. B6's *conclusion* (degree capacity is vacuous on a tour)
   is sound and survives — with a sharper argument than B6 gives (the price is a uniform
   constant `1 + pres_fac` on every vertex, hence move-inert).
3. **H6-B9-002's "constant-offset artefact" (rows 24–25, 38).** Not supported: the probe
   changes instance family, start state and n all at once, never applies a constant offset,
   and never runs the zero-gain arm at scale. B9's domain report additionally drops the
   `pbetter` column (0.35 / 0.15) that its own artifact records.
4. **Reference-tour on the evaluation side (rows 33–34).** B7's probe starts every descent
   from the published optimum; the record is honest about the bound but the number is reused
   downstream as a kick-quality measurement. H6-B7-003's threshold is "raises the reference
   tour in 16/16 runs", i.e. a comparison against the optimum.
5. **B10-002 cites a 404** (`faiss/main/faiss/README.md`) and cites it for the licence, which
   is in `LICENSE` (row 6).
6. **B3 and B11 domain reports carry no evidence tags** in their reasoned prose (row 18);
   H6 records carry none at all, which needs one ruling from the Lead.

## 4. The two questions the Lead could not settle

- **(a) PathFinder penalty / α.** The vacuity argument is **sound**; "α is the present price"
  is **false** — different object (base vs excess price, additive vs multiplicative).
- **(b) B9 vs E5-A7-002.** **Different experiment, not a contradiction, and not evidence for
  the transfer.** Pinned classification: SMALL-N + **ORACLE-CEILING** + DIFFERENT-EXPERIMENT
  for the n=8 cells; SMALL-N + DIFFERENT-EXPERIMENT for the n=1000 cells. The probe's own
  pre-registered "ordering survives" rule also fires at n=1000 by equality
  (P0+Pbetter = 0.35 ≤ 0.35, 0.15 ≤ 0.35), which H6-B9-002 does not record.

## 5. What this report does not decide

It does not rank the hypotheses and does not recommend a top-5. It says what the ranking may
be derived from: after one formula is chosen and all four priority surfaces regenerated, the
ordering is decidable; before that, it is not.
