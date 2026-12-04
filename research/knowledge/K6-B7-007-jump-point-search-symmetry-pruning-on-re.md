# K6-B7-007 — Jump Point Search / symmetry pruning on regular grids

- **Domain:** robotics / game pathfinding (uniform-cost grids)
- **Route:** B7
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production
- **Modules:** CAND, LOCAL
- **Scores:** gain=2 match=1 scope=1 overhead=1 difficulty=3 maturity=4 novelty=3 cheap=4 → priority=9
- **Sources:** http://users.cecs.anu.edu.au/~dharabor/data/papers/harabor-grastien-aaai11.pdf (Harabor & Grastien, *Online Graph Pruning for Pathfinding on Grid Maps*, AAAI 2011; fetched). Supported verbatim: "Regular in nature, this domain typically features a high degree of path symmetry"; "Symmetry in this case manifests itself as paths (or path segments) which share the same start and end point, have the same length and are otherwise identical save for the order in which moves occur"; "a theoretical result which shows that searching with jump points preserves optimality"; Definition 1 (forced neighbour) and Lemma 1/Theorem 1 (every turning point of a diagonal-first optimal path is a jump point ⇒ search with jump points is optimal). Also http://users.cecs.anu.edu.au/~dharabor/data/papers/harabor-grastien-icaps14.pdf (Improving JPS; "The efficiency of JPS depends on being able to quickly scan many nodes from the underlying grid map in order to identify jump points") and https://harablog.wordpress.com/2011/09/07/jump-point-search/ ("A* + JPS only achieves these kinds of speedups because each benchmark problem set contains a large number of symmetric path segments"; "When there is very little symmetry to exploit however we expect that our gains will be more modest").

## 1. Origin problem and history
Uniform-cost 4/8-connected grids have massive path redundancy: many shortest paths differ only in move order. JPS prunes the neighbour set online so that only 'jump points' are ever expanded; it needs no preprocessing and no memory, and preserves optimality.

## 2. Core mechanism and data structure
Prune neighbours by proving the parent can reach them optimally without the current node ('natural neighbours'); keep 'forced neighbours' (those whose alternative routes are blocked). Recursively 'jump' in a direction until a forced neighbour, a goal, or an obstacle; a diagonal jump first recurses on the two straight directions. The jump point set contains every turning point of an optimal path (Lemma 1), so pruning never loses optimality.

## 3. Why it wins
The redundancy removed is *exact*: consecutive cells along a straight run add nothing to the decision content. Each explicit expansion is replaced by a cheap scan (`[LIT]` 2014 paper: the scan itself is the cost).

## 4. Complexity
Online scanning `O(L)` per jump of length `L`; no per-node memory. `[LIT]` 2014 paper: the same grid node can be scanned multiple times per search.

## 5. Implementations
`harabor/jps` (404, fetched) — no canonical repo retrieved; the papers give full pseudocode; several game-engine ports exist (not verified).

## 6. Preconditions and known limitations
Requires (a) a lattice with translation-invariant moves and equal step costs ('uniform-cost grid'), and (b) the existence of *symmetric alternatives* — the pruning proof uses the grid's exact translational symmetry. Euclidean TSP has neither: no grid, no equal-cost moves, and no metric symmetry that admits a 'turning point' lemma.

## 7. TSP sub-problem match
The nearest TSP object is the **candidate graph** of a Euclidean instance, which is sparse and irregular; there are no straight runs. An analogy: in *grid-like* TSP instances (`g1k` family) tours are near-Manhattan and long collinear runs exist, so a 'jump' over collinear candidate nodes could prune 2-opt tests. This is a candidate-generation pruning (CAND) not a local search.

## 8. Transfer: whole algorithm or mechanism only
analogy-only; the optimality lemma (Lemma 1) fails because the TSP move set is not translation-invariant.

## 9. Target instance families
Only `g1k`-type grid instances with long collinear runs; the harness has exactly one such dev instance (`g1k`), so scope=1.

## 10. Integration with LKH or our stack
Would have to be a new candidate set generator (`CAND`): for each node, follow the k nearest collinear neighbours and skip intermediate ones. LKH's `NEAREST`/`QUADRANT` generators already fill that slot and are measured (R1 P2).

## 11. Expected gain and its source
[HYP] 0 ppm on Euclidean; the mechanism's whole value is in exact symmetry which Euclidean instances do not have. Falsified if evaluated on grid instances and no node-count reduction appears.

## 12. Expected cost
Zero preprocessing, zero memory.

## 13. Minimal falsifiable experiment
Not worth CPU: screens out on precondition (no exact symmetry). A cheap check would be to measure the fraction of 2-opt '3-collinear' candidate tests on `g1k` (≈ 5 min) — only if someone wants grid-family coverage.

## 14. Prior TSP attempts
Searched 'jump point TSP', 'symmetry pruning TSP': none found; the related TSP symmetry literature is about *tour symmetry* (reversal/rotation canonicalisation), which is bookkeeping, not pruning.

## 15. Risks and kill criteria
Precondition failure is the reason to screen; do not revisit unless grid instances become a target family.

## 16. Probe
Screened out.

## 16. Probe
No probe.  Screened by precondition; the file stands as the record that grid-symmetry pruning was considered and why it does not carry.
