# K6-B10-016 — Active learning / sequential experimental design for the expensive selector dataset

- **Domain:** active learning, design of experiments
- **Route:** B10
- **Owner:** b10-mlselect
- **Date:** 2026-12-04
- **Status:** profiled (nominated as the *purchase order* for the library dataset)
- **Maturity:** textbook / research-frontier (for solver portfolios)
- **Modules:** CLASSIFY, BUDGET
- **Scores:** gain=2 match=4 scope=5 overhead=1 difficulty=2 maturity=4 novelty=3 cheap=5 → priority=15
  (gain 2 + match 4 + maturity 4 + cheap 5 + novelty 3 = 18; − overhead 1 − difficulty 2 = 15)
- **Sources:**
  - `https://raw.githubusercontent.com/scikit-learn/scikit-learn/main/COPYING` — BSD-3-Clause
    (uncertainty sampling = committee variance / logistic margin; all in scikit-learn).
  - `research/algorithm_eval_protocol.md` §A.4 (dev → val → frozen test) and §B (per-(instance,
    budget, seed) cells) — fixes what a "labelled point" is: one cell, not one solver run.
  - **In-repo measurement of the imbalance:** `tsp/routes/r6_b10/data/libsel_bound.json` shows the
    library coverage is ragged — `p1_default` has valid cells on 3 instances, `p2_delau_ip0` on 5,
    the true EAX/LKH cell overlap is **3 single-seed cells on 2 instances** after correcting a
    library-key artefact (the withdrawn `eax_lkh_overlap = 1`; see `K6-B10-001` §11.1). Active learning
    must *fill cells*, not add instances.
  - `[LIT-UNVERIFIED]` classical uncertainty sampling / query-by-committee (Settles' survey);
    sequential design of experiments (Chernoff). Not fetched, no numbers.

## 1. Origin problem and history

Labelling is expensive; choose *which* label to buy next so that the model improves fastest.
Uncertainty sampling (pick the instance whose prediction is least confident) and, for comparisons,
*difficulty sampling* (pick the pair of entries whose cost is predicted closest). For algorithm
selection the labels are solver runs, so "active learning" = "design the next batch of runs".

## 2. Core mechanism and data structure

1. Fit the small model (`K6-B10-010`) on existing cells.
2. Score every **candidate cell** `(instance, budget, entry)` by predicted surprise:
   (a) `|ĉ_a − ĉ_b| / σ̂` for the two leading entries (they are predicted to tie),
   (b) model variance on `ĉ_a`,
   (c) value term: `spread_ppm` of the cell's entries — buy the cell where a wrong choice costs most.
3. Buy the top-`m` cells per round (a batch), run them, refit.
4. Stop when the LOIO-implied gain of buying another batch < the seed-noise floor (`K6-B10-011`).

Data structure: the same pivot table as `K6-B10-001`, with a `missing` mask.

## 3. Why it wins

It attacks the *actual* bottleneck of the selector dataset — ragged coverage with most cells having
one or zero library entries — by spending runs where the choice is close but consequential. Random
configurator design spends runs where the two entries differ by 10× (no information: anyone can
predict that).

## 4. Complexity

Scoring `O(#candidate cells × k)`; the run cost is the point.

## 5. Implementations

No library needed; scikit-learn's uncertainty APIs at most. The design is 50 lines over the pivot
table.

## 6. Preconditions and known limitations

1. **Cells must be valid**: a cell at `u5k`/1 s is invalid (no trial executed, `K6-B10-004` §6.1) and
   must never be bought.
2. Batches must include seeds: buying one seed of a close pair buys noise (`K6-B10-011`).
3. The value term uses `spread_ppm`, which is itself estimated from the library — with `k = 2` it is
   the pair difference; fine.
4. Active learning cannot fix a **zero** oracle gap: if all entries tie everywhere, the correct answer
   is "one solver", and the selector stops (`K6-B10-001` §3).

## 7. TSP sub-problem match

`CLASSIFY` (which cells to label) and `BUDGET` (how to spend the run allowance).

## 8. Transfer: whole algorithm or mechanism only

`whole` — a small, self-contained loop around the existing harness.

## 9. Target instance families

Prioritise by S1 family (uniform / clustered / grid / mixed) with the largest measured entry spread,
and `n` where the library has ≥ 2 comparable entries (n ≤ ~10k while EAX is in the library).

## 10. Integration with LKH or our stack

`tsp/libsel/design.py`: reads `tsp/runs/**/meta.json`, writes `next_batch.json` = list of
`(instance, budget, seed, entry, params)`. A driver executes it through `tsp/harness.py` so the
artifact schema is unchanged.

## 11. Expected gain and its source

`[HYP]` Reaching the same LOIO-gap estimate with k·√(cells) fewer runs than a full grid: for the
current ragged library (5 entries × 3 instances × 2 budgets × 2 seeds = 60 cells) the designed batch
should be ≤ half. Source: fewer runs per unit of estimate precision, not better tours.

## 12. Expected cost

First batch proposal costs seconds (no runs). The runs themselves are the cost the Lead budgets.

## 13. Minimal falsifiable experiment

| item | value |
|---|---|
| instances | dev only: d1291, fl1400, nrw1379, pr2392 (existing 10 s × 2-seed cells) + pr2392/pcb3038/fnl4461 at 10 s |
| control | the full 2 × 2 × 5 grid (8 existing cells + missing ones) filled exhaustively |
| measure | #runs to reach a LOIO-gap estimate within ±50 ppm of the exhaustive value |
| threshold | designed batch reaches it in ≤ 60 % of the runs |
| cost estimate | ≤ 30 CPU-minutes (analysis) + the run allowance |
| artifact | `tsp/routes/r6_b10/data/design_batch.json` |

## 14. Prior TSP attempts

Searched `research/` for "active learning", "experimental design": none in the solver-selection sense.
The programme's own history of uniform grids (r1sched) and ad-hoc dev sweeps (`sd_dev_*`) is the
un-designed baseline this record improves on.

## 15. Risks and kill criteria

1. Selecting cells on `spread_ppm` buys cells where all entries differ by huge factors, and the model
   then learns nothing — the value term must be bounded above.
2. Batches without seeds buy noise.
3. Fitting the design on the frozen test set — forbidden; candidates are dev/val only.

## Correction history

Correction 2026-12-04 (AUD-V-6-001, point 2).

- *Quoted as first written (§5 / in-repo measurement bullet):* "`eax` never shares a cell with an LKH
  grid run except one (`eax_lkh_overlap = 1`)" — that value is **withdrawn**; it came from a byte-exact
  instance-name join and from collapsing every EAX parameter variant into one entry. The corrected
  overlap (3 cells, 2 instances, single-seed) is *smaller in coverage* than it looks and makes the
  "fill cells" argument stronger, not weaker.
