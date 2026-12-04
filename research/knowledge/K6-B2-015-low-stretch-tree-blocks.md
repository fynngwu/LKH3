# K6-B2-015 — Low-stretch spanning trees and tree metrics: certify that a proposed block is "tree-like", cheaply

- **Domain:** graph algorithms (tree embeddings, tree-width metrics)
- **Route:** B2
- **Owner:** b2-graph
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production (Alon–Karp–Peleg–West low-stretch trees; not vended here)
- **Modules:** CLASSIFY, DECOMP
- **Scores:** gain=1 match=3 scope=3 overhead=2 difficulty=2 maturity=4 novelty=2 cheap=4 → priority = 1+3+4+2+4 −2 −2 = **+10**
- **Sources:**
  - https://arxiv.org/abs/0803.0929 — Spielman–Srivastava (fetched): the leverage/resistance machinery depends on the tree through the low-stretch sampling; supported the "a spanning tree that approximates the metric" notion.
  - https://arxiv.org/abs/1810.08345 — Kyng–Song (fetched): "each edge of the tree should be reweighted by the inverse of the edge leverage score … a single random tree with this reweighting … $L_T\preceq O(\log n)L_G$" — supported that a single tree can *approximate* the graph's Laplacian (hence its metric) in a rigorous sense.

## 1. Origin problem and history

*Evidence in this section: [LIT-UNVERIFIED] for AKPW; [LIT] 1810.08345 for the tree-approximates-Laplacian result.*
A low-stretch spanning tree preserves distances between every pair up to the average stretch $\bar\sigma$; AKPW gave the first polylog results, and stretch has since become the measurement of how "tree-like" a graph is. It is the standard way to make metric queries cheap on graphs. [LIT-UNVERIFIED for AKPW; LIT for the leverage-reweighted tree approximating $L_G$ (1810.08345)]

## 2. Core mechanism and data structure

*Evidence in this section: [LIT-UNVERIFIED].*
Build a spanning tree $T$ (BFS tree, or the recursive low-stretch construction), then compute for every pair the ratio $\mathrm{dist}_T(s,t)/\mathrm{dist}_G(s,t)$ (the stretch). The summary statistic is the average stretch over tree edges, computable by one tree DP + one MST computation (for every tree edge $e$, the shortest $G$-path between the two sides of $T-e$ is found by the standard cut property: $c(e)$ vs the min edge of the fundamental cut set — if $G$ were the tour, this is exactly 2-opt). [LIT-UNVERIFIED]

## 3. Why it wins

*Evidence in this section: [HYP].*
A block whose candidate subgraph has a low-stretch tree is a block where a path cover and a tree agree — i.e. where `CONTIG`'s port DP has few relevant port pairs (the shortest path between two ports runs inside the block). A block whose stretch is huge is one where the tour must leave and come back — a bad block. The statistic is a *certificate of tree-likeness*, complementary to conductance (K6-B2-008). [HYP]

## 4. Complexity

*Evidence in this section: [LIT-UNVERIFIED].*
BFS tree $O(m)$; stretch by MST/cut-property $O(m\log n)$; nothing else. [LIT-UNVERIFIED]

## 5. Implementations

*Evidence in this section: [DOMAIN] + [LIT] networkx licence.*
`scipy.sparse.csgraph.minimum_spanning_tree` + `breadth_first_order`; networkx `minimum_spanning_tree`. 3-clause BSD for networkx (licence read). No packaged low-stretch construction. [DOMAIN]

## 6. Preconditions and known limitations

*Evidence in this section: [MEASURED] for the forest degeneracy; [HYP] otherwise.*
- On a $k$-NN/$k$-FN union the graph is sparse and the BFS tree is already a good metric tree only if the graph is "fat" — uniform geometry is; clustered is not.
- Measured warning: on the dev instances the adversarial-only $k=2$ graph is a **forest** (cycle rank 0), for which every tree edge has unbounded stretch under the cut property ($T$ = the graph itself, so stretch = 1 for all edges — the statistic is *trivial* on forests). The informative case is the *tour-added* graph, where cycle rank is 800–2915. [MEASURED]
- Stretch is an average; a single high-stretch edge (a bridge) is what matters for blocking, so use the *max* stretch of tour edges, not the average. [HYP]

## 7. TSP sub-problem match

*Evidence in this section: [HYP].*
`CLASSIFY` (per-block tree-likeness feature), `DECOMP` (a veto on blocks whose tour edges have high stretch relative to the block's tree).

## 8. Transfer: whole algorithm or mechanism only

*Evidence in this section: [HYP].*
`mechanism` (a statistic).

## 9. Target instance families

*Evidence in this section: [HYP].*
Grid (highly tree-stretchable), uniform (moderate), clustered (bimodal: intra-cluster low, cross-cluster high — the useful signal).

## 10. Integration with LKH or our stack

*Evidence in this section: [HYP].*
Feature/veto in the partition chooser.

## 11. Expected gain and its source

*Evidence in this section: [HYP].*
[HYP] As a veto, the same as K6-B2-009: cut DP loss by vetoing bad blocks. Falsified if max-stretch of tour edges inside a block does not correlate with that block's exact DP loss (r < 0.3).

## 12. Expected cost

*Evidence in this section: [HYP].*
$O(m\log n)$ per instance; negligible.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP] thresholds, pre-registered before the run.*
On `d1291`, `pr1002`, `att532`: for a geometric partition at block size ~50, compute per block the max stretch of the block's tour edges within the tour-added graph, and the block's exact DP loss; report Pearson $r$ over blocks. Threshold: $r\ge0.3$ on ≥ 2 of 3.

## 14. Prior TSP attempts

*Evidence in this section: [LIT] search + X5-A3-002.*
Searched arXiv ("low-stretch × traveling salesman" — none). The programme's nearest negative is `X5-A3-002` (local loss estimators blind); this is a graph-structural estimator, as K6-B2-009 explains.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria — no evidence tag applies.*
1. Forest case degenerate (stretch trivially 1) ⇒ must always be computed on the tour-added graph.
2. r < 0.3 ⇒ no veto.
3. Anyone uses the tree as a *tour* (DFS order) — that is a construction, B1's space-filling line; refuse.
