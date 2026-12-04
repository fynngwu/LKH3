# K6-B6-011 — Relocating legalisation as a min-cost-flow "spread-then-snap" repair

- **Domain:** EDA / VLSI detailed placement
- **Route:** B6
- **Owner:** b6-eda
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production (Abacus/BonnPlace style legalisation is in every placer; the min-cost-flow variant of detailed placement is standard)
- **Modules:** RESTORE, LOCAL, SUBSOLVE
- **Scores:** gain=1 match=2 scope=2 overhead=4 difficulty=5 maturity=4 novelty=1 cheap=1 → **priority=−2**
  arithmetic `(gain+match+maturity+cheap+novelty) − (overhead+difficulty)` = `(1+2+4+1+1) − (4+5)` = 9 − 9 = **0**
- **Sources:**
  - https://yibolin.com/publications/papers/PLACE_DAC2019_Lin.pdf — fetched. "legalization as an operator … first performs Abacus row-based legalization … copies the cell locations from GPU to CPU and executes legalization purely on CPU"; "detailed placement to refine the placement solutions relying on NTUplace3".
  - https://en.wikipedia.org/wiki/Placement_(electronic_design_automation) — fetched. "Global placement introduces dramatic changes … with minor overlaps allowed. Detailed placement shifts each instance to nearby legal location with very moderate layout change."
  - https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD/master/README.md — fetched. "Detailed Placement — Legalize placement - align to grid, adhere to design rules".
- **Not fetched:** the min-cost-flow placement literature (Brenner–Vygen), Abacus paper, NTUplace3 paper — `[LIT-UNVERIFIED]`.

## 1. Origin problem and history

[DOMAIN] Analytic placers leave overlaps. Legalisation must remove them with minimal displacement; detailed placement then improves wire length by local moves (swap, shift, reorder in a row). Both are *repair* stages whose objective is "stay close to the optimised positions" ([placement wiki], fetched). The min-cost-flow view (assign cells to sites) is the exact formulation for the row/site variant.

## 2. Core mechanism and data structure

- Legalise: independent-set or row-based dynamic programming (Abacus), minimising total displacement subject to site/row capacity; or a min-cost flow over (cell → site) arcs with capacity 1.
- Detailed: segment-based local reordering within a row and cell swaps, each accepted on HPWL change.

## 3. Why it wins

[DOMAIN] The global optimisation is allowed to be sloppy; repair is *local by construction*, so it is cheap, and the invariant "no overlaps, all sites legal" is restored exactly. The cost model of repair (displacement) is different from the cost model of the optimiser (wire length), which prevents the repair from undoing the optimisation.

## 4. Complexity

Row-wise DP: O(#cells log #cells) per row for Abacus [LIT-UNVERIFIED]; min-cost flow: polynomial but with a heavy constant (network simplex / SSP with potentials).

## 5. Implementations

- DREAMPlace — BSD-3 (`LICENSE` fetched), includes Abacus legalisation and ABCDPlace detailed placement (README fetched).
- OpenROAD `dpl` — BSD-3 root licence.
- No TSP use.

## 6. Preconditions and known limitations

Requires an *infeasible-but-close* configuration with a *capacity structure* (sites, rows). A tour has neither: the relaxed object (a sequence of vertices) is always feasible as a permutation, so there is nothing to legalise. The nearest thing ("a set of vertices with wrong degrees") has no site structure.

## 7. TSP sub-problem match

**RESTORE** only in the abstract sense "local repair that does not undo the global decision". Round 2's block LNS was structurally that and returned 0 ppm (`r2-block-lns.md`), so this slot is taken by a closed line.

## 8. Transfer: whole algorithm or mechanism only

**analogy-only**, and a weak one.

## 9. Target instance families

None.

## 10. Integration with LKH or our stack

None.

## 11. Expected gain and its source

[HYP] 0. Recorded so block 2 does not revisit it: the transfer would be "displacement-preserving repair", which is exactly what a cost-non-increasing LNS already is.

## 12. Expected cost

High (flow implementation), gain zero.

## 13. Minimal falsifiable experiment

None justified.

## 14. Prior TSP attempts

- `r2-block-lns.md` (0 ppm) is the closest.
- `E5-A5-001` coarse reordering empty.
- Min-cost-flow repair of tours: **searched, found none**.

## 15. Risks and kill criteria

1. No infeasibility to repair.
2. Round-2's 0 ppm already tests displacement-preserving repair.
3. The only transferable idea (separate repair cost from optimisation cost) is already how LKH's `Improvement` + `BestTour` separation works.

**Status: screened-out** for block 2 (recorded, not nominated).
