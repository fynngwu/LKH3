# K6-B6-012 — Abacus row-based legalisation DP (a concrete cheap sub-procedure worth keeping)

- **Domain:** EDA / VLSI legalisation
- **Route:** B6
- **Owner:** b6-eda
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production (the default legaliser in DREAMPlace and many placers)
- **Modules:** LOCAL, RESTORE
- **Scores:** gain=1 match=2 scope=2 overhead=2 difficulty=3 maturity=4 novelty=1 cheap=3 → **priority=4**
  arithmetic `(gain+match+maturity+cheap+novelty) − (overhead+difficulty)` = `(1+2+4+3+1) − (2+3)` = 11 − 5 = **6**
- **Sources:**
  - https://yibolin.com/publications/papers/PLACE_DAC2019_Lin.pdf — fetched. Legalisation as an operator, Abacus row-based legalisation named explicitly, run on CPU while the rest is on GPU.
  - https://en.wikipedia.org/wiki/Placement_(electronic_design_automation) — fetched. Rows, sites, "a free site is a site that is not occupied"; detailed placement "shifts each instance to nearby legal location".
- **Not fetched:** Spindler et al. Abacus (ASPDAC 2008) — `[LIT-UNVERIFIED]`.

## 1. Origin problem and history

[DOMAIN] After global placement, cells overlap. In row-based standard-cell designs legalisation is *row-assign + in-row ordering*. Abacus solves the ordering by a left-to-right sweep with a stack of "clusters" and a DP over cluster costs, which is O(k log k) per row on k cells with exactly-optimal in-row ordering given the assignment [LIT-UNVERIFIED for the complexity claim; the paper was not fetched].

## 2. Core mechanism and data structure

- Each row is a line; cells have widths; sites are discrete.
- Sweep cells in x order; maintain a stack of contiguous clusters, each with a total width and a "target x" (the weighted median of its members). When a new cell's position violates the previous cluster's right edge, merge clusters; the merged cluster's target is recomputed.
- At the end, place clusters at their targets with alternating abutment; recompute cell positions and recompute displacement.

## 3. Why it wins

[DOMAIN] The stack invariant keeps every cluster internally feasible, so no backtracking is needed; the only global decision (which rows) is separate. Exact for in-row ordering under the displacement objective.

## 4. Complexity

[LIT-UNVERIFIED] O(k log k) or O(k) per row with integer widths. Irrelevant on this host.

## 5. Implementations

- DREAMPlace — BSD-3 (`LICENSE` fetched).
- OpenROAD `dpl` — BSD-3 root licence (fetched).
- No TSP use.

## 6. Preconditions and known limitations

Requires 1-D rows with capacity. A tour has no rows.

## 7. TSP sub-problem match

**LOCAL** only in the abstract: a sweep that maintains a monotone feasible prefix and merges greedily is the same shape as a Beasley-style tour *construction* (nearest-neighbour sweep). LKH already has `INIT` constructions.

## 8. Transfer: whole algorithm or mechanism only

**analogy-only**; no transfer recommended.

## 9. Target instance families

None.

## 10. Integration with LKH or our stack

None.

## 11. Expected gain and its source

[HYP] 0.

## 12. Expected cost

Low but pointless.

## 13. Minimal falsifiable experiment

None justified.

## 14. Prior TSP attempts

**Searched, found none.** The construction analogue is LKH's `INIT` default.

## 15. Risks and kill criteria

1. No row structure.
2. The displacement objective has no tour meaning.
3. The sweep-merge trick is already LKH's construction.

**Status: screened-out** (recorded so the block-2 reviewer knows it was considered).
