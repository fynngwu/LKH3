# K6-B2-008 — Expander decomposition and graph pruning: cluster into well-connected parts, keep only a small boundary

- **Domain:** graph algorithms (cut-matching, expanders)
- **Route:** B2
- **Owner:** b2-graph
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** research-frontier (nearly-linear algorithms exist; engineering maturity low)
- **Modules:** DECOMP, COARSE
- **Scores:** gain=2 match=4 scope=4 overhead=3 difficulty=4 maturity=2 novelty=4 cheap=3 → priority = 2+4+2+4+3 −3 −4 = **+8**
- **Sources:**
  - https://arxiv.org/abs/1812.08958 — Saranurak & Wang, "Expander Decomposition and Pruning" (fetched): $(\phi,\epsilon)$-decomposition into clusters each of conductance $\ge\phi$ with only $\widetilde O(\phi)$ fraction of edges crossing, in $\widetilde O(m/\phi)$ time; the pruning step is "the key tool for maintaining an expander decomposition on dynamic graphs"; algorithm built "from first principles … very likely to be practical".
  - https://arxiv.org/abs/2602.15015 — Bansal, Jambulapati, Saranurak (fetched): flow-expander decomposition with overhead $\phi\log^{1+o(1)}n$, matching the $\Omega(\log n)$ lower bound for cut-expander decompositions up to $\log^{o(1)}$; prior polynomial algorithms needed $O(\phi\log^{1.5}n)$ / $O(\phi\log^{2}n)$. Supported both the guarantee and the *lower bound*: no decomposition can have sub-$\log n$ overhead in general.
  - https://arxiv.org/abs/1711.09189 — Chang (fetched via search page): hierarchical $k$-edge-connected-component decomposition in $O(\log\delta(G))\times T_{kecc}(G)$. Supported the "edge-connectivity hierarchy" variant.

## 1. Origin problem and history

*Evidence in this section: [LIT] 1812.08958.*
Expander decomposition is the standard way to make graph algorithms local: separate the graph into pieces that mix quickly, pay an $\epsilon$ fraction of edges for the cuts. It drives nearly-linear Laplacian solvers, maximum flow, and dynamic connectivity. It replaced "just find a sparse cut" with a bicriteria guarantee (every cluster is a $\phi$-expander AND only $\widetilde O(\phi)m$ edges cross). [LIT]

## 2. Core mechanism and data structure

*Evidence in this section: [LIT] for the algorithm shape.*
Iterative "trim and cut": (1) remove vertices of degree below $\epsilon\phi$ and low-conductance sets found by a cut-matching game / flow routine; (2) recurse on the remaining graph until every component is a $\phi$-expander; (3) the removed edges form the boundary. Practical representation: per-cluster induced adjacency lists plus a boundary edge list; the recursion tree is the analysis object. A "pruning" routine (1812.08958) maintains the decomposition under edge changes. [LIT]

## 3. Why it wins

*Evidence in this section: [LIT] 2602.15015 for the lower bound; [HYP] for the TSP reading.*
It bounds what a solver must pay for *crossing*: $\widetilde O(\phi)$ of the volume, with a lower bound of $\Omega(\log n)$ proving that no general method does better (2602.15015). In a TSP, a cluster with high conductance has no cheap re-linearisation structure (the tour must wander inside it many times), while a low-conductance
set has a small boundary. [HYP]

## 4. Complexity

*Evidence in this section: [LIT].*
Nearly-linear in $m$ per decomposition at constant $\phi$; the $\log^{1+o(1)} n$ overhead is the price. At $n=10^3$, $m\approx4\times10^3$: milliseconds. [LIT for the asymptotics]

## 5. Implementations

*Evidence in this section: [DOMAIN] (no licence asserted).*
No packaged Python expander decomposition found in the environment's stack; the cut-matching game is ~200 lines. Not built here. [DOMAIN: not verified for any licence]

## 6. Preconditions and known limitations

*Evidence in this section: [LIT] for the lower bound; [HYP] for the objective-mismatch claim.*
- The guarantee is about *conductance*, not about tour cost: a high-conductance cluster is one where the tour cannot be confined, which is *bad* for a block DP, so the decomposition is the *complement* of what `CONTIG` wants: a partition into blocks with a SMALL boundary is exactly a partition whose clusters are low-conductance — the opposite of the guarantee. The usable object is therefore the **boundary** (which edges to keep) rather than the clusters. [HYP — this is the key limitation]
- The $\Omega(\log n)$ lower bound means the boundary is never asymptotically small. [LIT]

## 7. TSP sub-problem match

*Evidence in this section: [HYP].*
`DECOMP` only, and in the inverted sense of §6. It could define which candidate edges are "structural" (the boundary) for K6-B2-002/004.

## 8. Transfer: whole algorithm or mechanism only

*Evidence in this section: [HYP].*
`analogy-only`. The mechanism that survives is "spend $\epsilon m$ edges to make the rest easy" — and the TSP wants the opposite spend.

## 9. Target instance families

*Evidence in this section: [HYP].*
Clustered and holey instances (where the expander decomposition finds the holes' boundaries).

## 10. Integration with LKH or our stack

*Evidence in this section: [HYP].*
Nowhere this block.

## 11. Expected gain and its source

*Evidence in this section: [HYP].*
[HYP] 0 ppm; expected to be a negative that sharpens "partition selection" (it shows why conductance is the wrong objective for blocking). Falsified-if-positive: if boundary edges selected by conductance coincide with the tour edges that a `CONTIG` DP must re-insert (measurable), then conductance is the right *edge* selector even if the wrong cluster criterion.

## 12. Expected cost

*Evidence in this section: [HYP].*
$O(m)$ per decomposition, negligible; implementation cost is the real barrier (200+ lines of flow machinery).

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP] thresholds, pre-registered before the run.*
No LKH: on `d1291`, compute a $(\phi=0.1)$ decomposition by a cheap spectral recursive bisection, and report the fraction of tour edges that lie on the boundary. Threshold: if < 5 % of tour edges lie on the boundary, the tour is *not* organised by conductance and the record is a clean negative; if > 30 %, investigate.

## 14. Prior TSP attempts

*Evidence in this section: [LIT] search + the R4 record.*
Searched arXiv ("expander decomposition × traveling salesman" — none). Programme: R4 boundary-repair hypothesis rejected (`research/notes/r4-large-n.md`), which is closely related: the boundary share of cost rose while total cost fell.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria — no evidence tag applies.*
1. The decomposition costs more to implement than the question is worth (this block's own verdict: yes).
2. The boundary coincides with the tour edges (making the positive variant indistinguishable from "just use the tour").
3. Any use as a solver would conflict with `X5-A6-001` (contraction is not a complete exchange).
