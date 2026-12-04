# S2 — HANDOFF (Round 6, block 1 → block 2)

- **Route:** S2 (transfer matrix synthesis). **Agent:** s2-synthesis. **Date:** 2026-12-04.
- **State:** block complete; all seven deliverables written; nothing committed (Lead commits).
- **Files (all under `research/transfer/` unless stated):**
  `MATRIX_ROUND6.md`, `DISTINCT_COUNT.md`, `TOP50_ROUND6.md`, `HYPOTHESES_ROUND6.md`,
  `AUDIT_ROUND6.md`, `PORTFOLIO_ROUND6.md`, `s2_distinct.py`,
  `research/routes/S2/{NOTES.md, REPORT.md, HANDOFF.md}`.

## 1. The numbers a successor must not re-derive

| quantity | value | source |
|---|---|---|
| distinct mechanisms | 96 (21 grounded, 9 defensible) | `DISTINCT_COUNT.md` |
| module-slots, live records | 278 over 149 | `MATRIX_ROUND6.md` §2 |
| grounded records / cells / slots | 22 / 37 / 43 | `MATRIX_ROUND6.md` §3 |
| only module with zero grounded records | `MERGE` | §4 |
| selection gap / noise floor | 196 ppm / 371–4350 ppm | `PORTFOLIO_ROUND6.md` §3.1 |
| cells containing {LKH default, LKH-QUADRANT, EAX} | **0** | `PORTFOLIO_ROUND6.md` §4 |
| audit findings | 36 (12 S1, 16 S2, 8 S3), incl. 4 AUD-V-6-001 findings | `AUDIT_ROUND6.md` §1 |

## 2. Next actions, in order

1. **Fix before block 2 spends CPU** (all reported, none fixed by S2):
   * A-11 — mint `E6-B7-001` (B7's probe) or the B7 direction is unstoppable and unusable.
   * A-01 — restate the kick thresholds (H6-B6-002/003, H6-B12-001) against a measured
     P(return) at n ≥ 1000; 0.124 is stale.
   * A-30 — B8 must resolve whether its 36 URLs were fetched; if not, they are fabrications
     under charter §2.1.
   * A-17/A-18 — B10's overlap count and noise floor are wrong as stated; corrected in
     `PORTFOLIO_ROUND6.md`.
2. **Assign owners** to the four "two routes, one technique" overlaps (A-21 history,
   A-22 partitions, A-23 alignment, A-24 kick-site). Under `DISTINCT_COUNT.md`'s rule each
   is one mechanism, not two.
3. **Fund** `TOP50_ROUND6.md` §B.1 (≈ 150 CPU-min + 2–4 engineering days of instrument
   for the per-trial fields at `FindTour.c:82`), ordered by `canon` with the stated overrides:
   H6-B4-001 → H6-B6-003 → H6-B6-002 → H6-B9-003 → H6-B10-002 (+ H6-B8-002 as sixth).
4. **Do not fund** the selector; do fund the configurator for its baseline value.
5. **Keep in the queue** (§B.2, each ≥ 1 CPU-h plus implementation): H6-B7-001 (needs the
   patch), H6-B5-003 (needs pairs), H6-B10-001+H6-B11-003 (the dispersal negatives).

## 3. Open questions S2 could not answer

1. **Is the B7 probe real?** Its numbers (dirty region 0.42n–1.0n, 0.13–0.60 % active nodes,
   9–14 improvable nodes) have no record, no committed script output (git-ignored data
   dir), and are cited 15+ times.
2. **B6's "only the history term is new" framing is dead** (AUD-V-6-001: α is not a present
   price). The vacuity result survives; B6 must restate. No experiment needed.
3. **Do the four harness families predict solver behaviour?** S1's taxonomy is descriptive;
   nothing in the block measured a solver per class (S1 §6 protocol exists; block 2).
4. **Is `prio` salvageable?** 50 records disagree with their own stated arithmetic and three
   formula variants are in use (A-03). Until B4/B5/B7/B9 re-derive, cross-route priority
   comparison is meaningless — S2 ranked on admissibility, tag and cost instead.
5. **Was `H6-B2-002` correctly abandoned?** It is the only instance-level hardness predictor
   in the block; S2 closed it because its own record admits the `X5-A5-003` risk, but a
   predictor that passes the null gate (`H6-B9-003`) would reopen it legitimately.

## 4. How to extend without breaking the map

* Re-run `research/transfer/s2_distinct.py` after any index edit; the matrices are its
  output, not hand text. If you change the grounded list (§3.2), change it in the script.
* New mechanisms must pass `DISTINCT_COUNT.md` §1 (data structure + update rule +
  invariant) before they may raise the count.
* A new hypothesis enters `HYPOTHESES_ROUND6.md` only with a falsification condition that
  names a control and a cost; a hypothesis that merely changes a regime belongs in the same
  row as its parent.
* Anything that would raise `MERGE`/`COARSE`/`COMPRESS`/`RESTART` above one grounded record
  is worth more to the programme than a further `CAND`/`DECOMP` idea, because those are the
  modules charter §0 was opened to reach.
