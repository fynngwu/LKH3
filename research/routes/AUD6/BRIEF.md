# AUD6 — route brief (Round 6): independent audit of the knowledge block

**Read first:** `AGENTS.md` §3 (evidence standards), `research/ROUND6_CHARTER.md`
§2, `research/audits/README.md` (existing audit conventions),
`research/RESEARCH_STATE_ROUND6.md`.

**Write scope:** `research/audits/AUD-V-6-*.md`, `research/routes/AUD6/`. You may
**read** everything. You may not edit any record you audit — corrections are the
author's or the Lead's job, and your finding is the verdict.

You are independent of every authoring route. Your value is that you did not
write the material and therefore do not share its mistakes.

## Deliverables

1. `research/audits/AUD-V-6-001-round6-knowledge-block.md` — one ledger with one
   row per checked claim: `claim | record | verdict (PASS / FAIL / PARTIAL /
   NOT REPRODUCED) | evidence`. Aim for 25–40 rows.
2. `research/routes/AUD6/REPORT.md` + `HANDOFF.md`.

## What to check, in priority order

1. **Citation integrity (highest value).** Sample ≥12 K6 records across ≥6
   routes. For each, fetch the cited URL(s) and check that the source actually
   says what the record claims: the mechanism, the complexity, the licence, the
   benchmark number. Report every case where the URL 404s, does not mention the
   technique, or supports a weaker claim than written.
2. **Fabrication scan.** Search all K6/H6 records for: DOIs, arXiv IDs, version
   numbers, licence names, and numeric benchmark claims. For each, check it is
   backed by a fetched source. Any unbacked specific number is a FAIL.
3. **Tag discipline.** Find sentences that assert a transfer as established fact
   without `[HYP]`. Find `[DOMAIN]` claims that are really `[HYP]`. The most
   common failure is "X is known to work well for TSP" with no TSP source.
4. **Closed-line violations.** For each H6 record, check its `## Known blockers`
   section against `research/domains/PRIOR_COVERAGE.md`. Flag every hypothesis
   whose mechanism is the same as a closed record even though it cites it.
5. **Arithmetic.** Recompute `priority = gain+match+maturity+cheap+novelty−
   overhead−difficulty` for every K6 record; report mismatches.
6. **Schema.** Every K6 record has all 15 sections; every H6 has all required
   sections; every `Derived from` ID exists.
7. **Reference-tour hygiene.** No K6/H6 record may propose a mechanism whose
   input includes a reference tour or the optimal value. Check the
   `## 13 Minimal falsifiable experiment` sections for this.

## Method rules

- A verdict is per claim, not per file. "The file is good" is not a verdict.
- Reproduce at least 3 numbers yourself with an independent code path (e.g. a
  complexity claim you can time on a tiny instance, or a stated count you can
  recount). A number you did not reproduce is `NOT REPRODUCED`, not `PASS`.
- If a citation is dead but the claim is standard textbook material, the verdict
  is `PARTIAL` (claim plausible, source unverified), never `PASS`.
- Do not fetch more than ~40 URLs; spend the budget on the most load-bearing
  claims (the ones the top-5 funding decision would rest on).
- Budget: ~15 CPU-minutes, no LKH runs.
