# K6-B11-007 — Mapper / Reeb graph (cover + clustering + nerve) as a decomposition *device*

- **Domain:** computational topology (Mapper, Reeb graphs)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** research-frontier tooling (KeplerMapper: "Development status is Alpha" per its own README)
- **Modules:** DECOMP
- **Scores:** gain=1 match=2 scope=3 overhead=3 difficulty=3 maturity=1 novelty=2 cheap=3 → priority = 1+2+1+3+2 −3 −3 = **+3**
- **Sources:**
  - https://raw.githubusercontent.com/scikit-tda/kepler-mapper/master/README.md — "a Python implementation of the TDA **Mapper** algorithm for **visualization** of high-dimensional data"; usage `mapper.fit_transform(data, projection=[0,1])` then `mapper.map(projected_data, data, cover=km.Cover(n_cubes=10))`; "**Standard MIT disclaimer applies** … Development status is **Alpha**"; scikit-learn-compatible clusterers usable for the node clustering.
  - https://api.github.com/repos/scikit-tda/kepler-mapper/license — licence file content read: "The MIT License (MIT) Copyright (c) 2015 Triskelion - HJ van Veen"; GitHub SPDX **MIT**.
  - https://gudhi.inria.fr/ — GUDHI lists Mapper-type structures among its interfaces (the site's interface list), supporting that the origin field has production-grade tooling for Reeb/Mapper objects *outside* the TSP need.

## 1. Origin problem and history

*Evidence in this section: [LIT] and [DOMAIN].*
Mapper was invented for visualising high-dimensional data: pick a lens (a projection), cover its range, cluster the pre-image of each cover element, and take the nerve. It is a *shape-summarising* device — the output is a graph to look at. KeplerMapper is the scikit-tda implementation and its own README calls the development status Alpha and frames the output as visualization. [LIT]

## 2. Core mechanism and data structure

*Evidence in this section: [LIT].*
`lens: R^d → R`; cover of the lens range into overlapping intervals; cluster each `lens^{-1}(I)`; one node per cluster; an edge between clusters sharing a point. The pipeline in KeplerMapper is `fit_transform` (lens) → `map` (cover, clusterer, nerve) → `visualize`.

## 3. Why it wins

*Evidence in this section: [HYP].*
Mapper *can* produce a decomposition: a node is a group of cities, and the nerve's edges say which groups are adjacent along the lens. If the lens is, say, the x-coordinate or the "distance from the centroid", the Mapper graph is a coarse picture of how a sweep would traverse the instance, and its cycles are places where a sweep must turn back.

**Why over |E|?** It would have to be a *generator* of a traversal order, not a statistic. But the traversal order is already the object of the well-studied "space-filling-curve / sweep" initial constructions; Mapper's advantage would only be its handling of cycles (turn-backs), which a Hilbert curve with recursive ordering also handles. So the honest comparison is "Mapper order vs Hilbert/nearest-neighbour order at equal construction cost", and the prior expectation is that the difference is small.

## 4. Complexity

*Evidence in this section: [LIT-UNVERIFIED].*
Cover: `O(n·#intervals)`. Clustering per interval via k-means or DBSCAN: the dominant cost. Nerve: linear in memberships (a point can fall in 2 overlapping intervals, doubling memberships).

## 5. Implementations

*Evidence in this section: [LIT].*
KeplerMapper (Python, **MIT**, **Alpha** development status). Requires scikit-learn; plotting needs igraph/plotly/ipywidgets. GUDHI has Mapper/Reeb structures as part of its interfaces (site).

## 6. Preconditions and known limitations

*Evidence in this section: [HYP].*
- Needs coordinates (lens). EXPLICIT matrices excluded.
- The output graph is only as meaningful as the lens; the lens choice is a free hyperparameter with no TSP justification.
- Alpha-status tooling for a research measurement is acceptable; for a shipped solver stage it is not.
- The cover is *the* parameter: a coarse cover produces one node per region (≈ k-means at k = #intervals), a fine cover produces a noisy graph.

## 7. TSP sub-problem match

`DECOMP` only. Its use "as a solver" belongs to B2 per the route BRIEF boundary; its use as a decomposition device is ours, but it competes with K6-B11-001 (which is cheaper and has a criterion parameter) at a similar job.

## 8. Transfer: whole algorithm or mechanism only

`analogy-only` for anything beyond a first construction. The mechanism (cover + nerve) produces a graph skeleton of the data, which the tour does not need — the tour is already a 1-cycle visiting everything.

## 9. Target instance families

*Evidence in this section: [HYP].* Clustered and elongated; grid (where a lens = axis is exact); uniform (where the lens is meaningless).

## 10. Integration with LKH or our stack

Would be a preprocessing that emits an order for INIT. No interface to justify it today.

## 11. Expected gain and its source

*Evidence in this section: [HYP].* Predicted **< 0.2 %** over a Hilbert/sweep initial construction; falsified robustly (`screened-out`). The reason for the screen: the gain would have to come from better *initial tours*, and the programme's INIT line is dominated by nearest-neighbour + 2-opt and chained LK starts (K6-B3-005), which Mapper cannot beat on a static instance.

## 12. Expected cost

*Evidence in this section: [LIT-UNVERIFIED].* Seconds per instance at n ≤ 5 000, `O(n)` memory; plus a hyperparameter search over lens and cover.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP].* Not run and not proposed for block 2. If revived: Mapper order (lens = x, 20 overlapping thirds, k-means k = 5 per interval) → tour → 2-opt/Or-opt descent vs the same descent from a Hilbert-curve order, on `c1k`, `g1k`, `u1k`; success = > 0.3 % on ≥ 2/3.

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED].* Searched the records for "Mapper", "Reeb": none. The spatially-sorted initial construction is classical in TSP heuristics (fractal/Hilbert orders), which is the strongest argument that Mapper adds a lens hyperparameter without a mechanism.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria.*
1. The lens choice dominates the output ⇒ no principled selection.
2. Alpha-status tooling.
3. Its natural competitor (a sweep/Hilbert initial tour) is cheaper and already available ⇒ screened out on cost-effectiveness, not on principle.
