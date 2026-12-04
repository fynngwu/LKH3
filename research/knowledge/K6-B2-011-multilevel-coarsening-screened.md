# K6-B2-011 — Heavy-edge matching coarsening: the multilevel framework (METIS/KaHIP/Scotch) and why only its *flow* survives on tours

- **Domain:** graph algorithms (multilevel graph partitioning)
- **Route:** B2
- **Owner:** b2-graph
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** production
- **Modules:** COARSE
- **Scores:** gain=1 match=3 scope=4 overhead=2 difficulty=3 maturity=5 novelty=1 cheap=4 → priority = 1+3+5+1+4 −2 −3 = **+9** (scored, then screened out for the reason in §15.1)
- **Sources:**
  - https://arxiv.org/abs/1812.08958 — Saranurak–Wang (fetched): multilevel-style peeling of low-conductance sets; used only to contrast "coarsen to a small graph" with "partition into expanders".
  - `E5-A8-003` (programme record): "multilevel coarsening as a solver" is closed — it is exact containment in the `FIX` objective.
  - `X5-A6-001` (programme record): contraction alone cannot be a complete exchange.

## 1. Origin problem and history

*Evidence in this section: [LIT-UNVERIFIED] — not fetched this session; no benchmark numbers claimed.*
Multilevel partitioning solves a hard NP-hard problem by recursive coarsening (heavy-edge matching: match each vertex to its neighbour across the heaviest edge), partitioning the coarsest graph, then uncoarsening with local refinement (FM/KL, owned by B6). METIS, KaHIP and Scotch are the production systems. [LIT-UNVERIFIED: not fetched this session; no benchmark numbers are claimed]

## 2. Core mechanism and data structure

*Evidence in this section: [LIT-UNVERIFIED].*
Pass 1: build matching $M$ on $G$; $G_1$ has one vertex per matched pair with edge weights summed along the pairing; repeat until $|V|\le 100$. Pass 2: partition the coarsest. Pass 3: project back and refine at each level. The invariant: the projection of a partition of $G_1$ is a *valid* partition of $G$ (a bipartition of matched pairs), and the cut of the projected partition is within a factor of the coarse cut (ratio edge weights). This is a *partitioning* invariant, not a tour invariant. [LIT-UNVERIFIED]

## 3. Why it wins

*Evidence in this section: [LIT-UNVERIFIED].*
For partitioning. The heavy-edge matching removes the "easy" vertices so that the hard decisions are made on a small, dense graph. [LIT-UNVERIFIED]

## 4. Complexity

*Evidence in this section: [LIT-UNVERIFIED].*
$O(m)$ per level, $\log n$ levels. [LIT-UNVERIFIED]

## 5. Implementations

*Evidence in this section: [DOMAIN] (no licence read).*
METIS/KaHIP/Scotch are C/C++ libraries; licence not read this session, so no licence claim is made. `networkx.algorithms.community` has a modularity-based coarsening which is not the same algorithm. [DOMAIN: not verified]

## 6. Preconditions and known limitations

*Evidence in this section: [HYP].*
Requires the objective to be a *cut* (a partition functional). A tour is not a cut functional; the projection of the coarsest tour is not a tour on the fine graph, it is an ordering of the matched pairs whose expansion is $2^{|M|}$ tours. Diminished returns: the coarse problem's optimum is a lower bound on the fine one *only* if the projection is exact, which it is not. [HYP]

## 7. TSP sub-problem match

*Evidence in this section: [HYP].*
`COARSE`: could produce the coarsened *graph* for a coarsened tour planning. That is exactly the line `E5-A8-003` closed.

## 8. Transfer: whole algorithm or mechanism only

*Evidence in this section: [HYP].*
`analogy-only`.

## 9. Target instance families

*Evidence in this section: n/a (screened out).*
—

## 10. Integration with LKH or our stack

*Evidence in this section: n/a (screened out).*
None.

## 11. Expected gain and its source

*Evidence in this section: [HYP].*
[HYP] ≤ 0.5 %; the coarse solution is a lower bound only, and the uncoarsening refinement is B6's.

## 12. Expected cost

*Evidence in this section: [HYP].*
$O(m\log n)$; negligible.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP] thresholds, pre-registered before the run.*
Not run: the line is closed (`E5-A8-003`). If re-opened, the only open question is whether the matching itself is a good *partition* (not a solver) — that is K6-B2-006's lever.

## 14. Prior TSP attempts

*Evidence in this section: [LIT] search; prior records E5-A8-003, X5-A6-001.*
`E5-A8-003` (coarsening as a solver = exact containment in `FIX`), `X5-A6-001` (contraction is not a complete exchange). Searched arXiv for "multilevel × traveling salesman" (Kernighan–Lin/CH heuristics exist but are not this framework). Verdict: no mechanism-level difference; screened out per charter §7(b).

## 15. Risks and kill criteria

*Evidence in this section: kill criteria — no evidence tag applies.*
1. (Screening reason.) The only surviving use of coarsening is as a *partition generator*, which K6-B2-006 (modularity hierarchy) and K6-B2-009 (local audit) cover with a mechanism that is not an exact-containment solver — so this record adds nothing not already in the closed line plus those two.
2. Any proposal to coarsen and then treat the coarse tour as a solution repeats `E5-A8-003`.
3. Any proposal to contract and re-expand as an exchange repeats `X5-A6-001`.
