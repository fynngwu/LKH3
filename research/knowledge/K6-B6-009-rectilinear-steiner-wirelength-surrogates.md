# K6-B6-009 — Rectilinear Steiner trees and FLUTE-style lookup: cheap wire-length surrogates

- **Domain:** EDA / VLSI wire-length estimation
- **Route:** B6
- **Owner:** b6-eda
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production (FLUTE is the standard academic estimate)
- **Modules:** CLASSIFY, CAND, BUDGET
- **Scores:** gain=2 match=2 scope=3 overhead=1 difficulty=3 maturity=5 novelty=1 cheap=4 → **priority=10**
  arithmetic `(gain+match+maturity+cheap+novelty) − (overhead+difficulty)` = `(2+2+5+4+1) − (1+3)` = 14 − 4 = **10**
- **Sources:**
  - https://en.wikipedia.org/wiki/Rectilinear_minimum_spanning_tree — fetched. RMST = MST under L1 distance; the octant-nearest-neighbour property gives an O(n log n) sparse construction; physical design is the named application and RMST is "a reasonable approximation … wire length estimate".
  - https://en.wikipedia.org/wiki/Routing_(electronic_design_automation) — fetched. "The simplest routing problem, called the Steiner tree problem, … is known to be NP-complete, both in the case where all angles are allowed or if routing is restricted to only horizontal and vertical wires" (rectilinear case).
  - https://en.wikipedia.org/wiki/Placement_(electronic_design_automation) — fetched. HPWL = "half of the perimeter of the minimum bounding box that encloses those nets"; most placers optimise a differentiable approximation because HPWL is not differentiable.
- **Not fetched:** Chu & Wong FLUTE (TCAD 2008), Hanan 1966, Hwang 1976 (ratio bounds) — `[LIT-UNVERIFIED]`. **No optimality ratio or table size is quoted.**

## 1. Origin problem and history

[DOMAIN] Estimate the length of the wires needed to connect a net before routing it. Two classic cheap models: the half-perimeter of the bounding box (HPWL, used as the placement objective) and RMST (minimum spanning tree in L1). Both are *lower-bounded-by* and *upper-bounded-by* the exact rectilinear Steiner tree, which is hard. [DOMAIN] FLUTE precomputes exact optimum solutions for nets with a small number of pins and looks them up by a normalised pattern, making the estimate near-exact for small nets at lookup cost. This last sentence is `[LIT-UNVERIFIED]` (paper not fetched).

## 2. Core mechanism and data structure

- HPWL: 2·(Δx + Δy) of the pin bounding box — O(k) per net, O(1) with running min/max.
- RMST: octant-NN sparse graph (O(n log n) edges) + Prim; or the Delaunay triangulation of L1 (the only edges that can be in the RMST are L1 Delaunay).
- FLUTE-style: canonicalise each net by its span, bucket by #pins, look up a precomputed tree, translate branches.

## 3. Why it wins

[DOMAIN] The surrogate decomposes per net, is differentiable (after smoothing) or exactly computable in O(1)–O(k), and tracks the true wire length closely enough that *rankings* of placements by surrogate match rankings by routed length most of the time. [LIT-UNVERIFIED] textbook statement that HPWL and RMST bracket the optimal Steiner length within a constant.

## 4. Complexity

O(n log n) for RMST [RMST wiki, fetched]; O(k) for HPWL; O(k) lookup for FLUTE-style.

## 5. Implementations

- FLUTE is distributed with VLSI CAD codes (VPR uses wire-length estimates in its placement flow, [VPR basic flow], fetched). Licence of FLUTE specifically was **not read** — do not vendor without checking.
- OpenROAD (BSD-3) computes HPWL in placement and global routing (README fetched: "Global Routing … create routing guides").
- No TSP use.

## 6. Preconditions and known limitations

Requires a *fixed set of points to connect cheaply* (the pins of a net). A tour must connect all n points in a cycle, so the surrogate's role is *estimation of a sub-objective*, not of the tour. On a Euclidean TSP the natural surrogate is the MST or a disagreement measure between two tours.

## 7. TSP sub-problem match

**CLASSIFY / BUDGET**: a surrogate *instance statistic* (MST/HPWL ratio, Lobstein/Held-Karp lower bound tightness) to decide budget allocation. Cheap surrogates also serve DECOMP (which partition to trust). This overlaps B10's "cheap-feature ladder / break-even cost" (OPEN in prior coverage) — treat this profile as a *component*, not a separate line.

## 8. Transfer: whole algorithm or mechanism only

**analogy-only** for the RMST/FLUTE machinery; **mechanism** for "a surrogate that ranks partitions better than the true cost does" (report Q5).

## 9. Target instance families

Surrogate statistics are family-sensitive: clustered instances have HPWL/MST ratios far from uniform ones. Harness split: c* (clustered), g* (grid), pr* (structured).

## 10. Integration with LKH or our stack

Preprocessing: compute MST (scipy `minimum_spanning_tree` on 5-NN or Delaunay) and HPWL-like statistics per partition; feed the BUDGET/SELECT layers. This is B10/S1 territory for the ladder itself.

## 11. Expected gain and its source

[HYP] No direct length gain. The gain is *budget*: if a surrogate can predict which of two partitions will yield a better locked tour, the FIX/CONTIG stage (`tsp/mathtools/coarsen.py`) can pick without solving. Prior record says partition *selection* dominates (`E5-AUX-001`) and local estimators are blind (`X5-A3-002`) — so the surrogate must be *global*, which RMST-style decomposition may not be.

## 12. Expected cost

O(n log n) once; negligible.

## 13. Minimal falsifiable experiment

- **Instances:** pr1002, pr2392, pcb3038. Build 20 random geometric partitions each; for each, solve the locked tour exactly with `coarsen.py` FIX; correlate the true loss with candidate surrogates (partition's internal RMST length ratio, boundary edge length sum, HPWL ratio, cut size).
- **Threshold:** any surrogate with Spearman ρ > 0.6 to the true FIX loss on ≥ 2 of 3 instances is a candidate selector; ρ is compared against the *best existing* estimator (edge count) from `X5-A5-003`.
- **Cost:** ~1 CPU-hour, Python only.
- **Artifact:** `tsp/routes/r6_b6/decomp_surrogate.json`.

## 14. Prior TSP attempts

- `X5-A5-003`: 3-NN Laplacian energy predicts repair cost *worse* than edge count — the nearest surrogate negative.
- `X5-A3-002`: local estimators blind. `E5-AUX-001`: partition dominates loss.
- RMST/HPWL surrogates specifically on TSP partitions: **searched the terms, found none this session**.

## 15. Risks and kill criteria

1. The surrogate is a *local* estimator in disguise (FIX loss depends on locked boundary structure, which no geometric surrogate sees).
2. The surrogate ranks well only within seed families (uniform), and the dev split is mixed.
3. Exact FIX solving for 20 partitions × 3 instances may exceed 1 CPU-hour at n = 3038; reduce to 10 partitions.
