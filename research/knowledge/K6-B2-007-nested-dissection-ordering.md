# K6-B2-007 — Nested dissection: separator-based elimination order, and what its fill bound says about the TSP's Laplacians

- **Domain:** graph algorithms (separators, sparse factorisation)
- **Route:** B2
- **Owner:** b2-graph
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** DECOMP, BUDGET
- **Scores:** gain=1 match=3 scope=3 overhead=2 difficulty=2 maturity=5 novelty=2 cheap=3 → priority = 1+3+5+3+2 −2 −2 = **+10**
- **Sources:**
  - https://arxiv.org/abs/1402.0402 — Dibbelt, Strasser, Wagner, "Customizable Contraction Hierarchies" (fetched): "Customizable Contraction Hierarchies use **nested dissection orders** as suggested by Bauer et al."; in-depth experimental analysis on large road and game maps. Supported: nested dissection orders are the production-grade tool for turnkey metric structures and are directly used by CH variants.
  - https://arxiv.org/abs/2502.10519 — Bläsius et al., CCH survey (fetched via search page): state of the art of CCH, combines recent advances; supported that the elimination-order pipeline is mature.
  - https://arxiv.org/abs/0808.4134 — Spielman–Teng, "Spectral Sparsification of Graphs" (fetched via search page): sparsifiers in $\tilde O(m)$ time; used as the "nearly-linear Laplacian" anchor.

## 1. Origin problem and history

*Evidence in this section: [LIT] 1402.0402 (nested dissection used by CCH); [LIT-UNVERIFIED] for George's result.*
Nested dissection (George 1973) orders a symmetric matrix's elimination by separators: split, eliminate each side recursively, eliminate the separator last. For planar and near-planar graphs this yields $O(n^{3/2})$ fill versus $O(n^2)$ for band orderings, and it is the default ordering in every sparse direct solver for 2-D/3-D meshes. It then migrated: CH/customizable CH route planners use nested-dissection orders to build their preprocessing in three phases, and modern Laplacian solvers use it as the outer structure of their recursive sparsification. [LIT-UNVERIFIED for George; LIT for the CH usage (1402.0402)]

## 2. Core mechanism and data structure

*Evidence in this section: [LIT-UNVERIFIED] for the recurrence; [LIT] for usage.*
Order = recursive removal of a balanced separator $S$ with $|S| \le \sigma n$: recursively order $A$, then $B$, then $S$. The fill (clique) at the separator step is $|S|^2$; the storage recurrence $F(n) \le 2F(\alpha n) + \sigma^2 n^2$ gives $O(n^2)$ storage in the worst case and $O(n^{3/2})$ for $\sigma \sim 1/\sqrt n$ (planar separator theorem). Data structure: a tree of separators (the same tree is the analysis object). [LIT-UNVERIFIED for the recurrence; LIT for usage]

## 3. Why it wins

*Evidence in this section: [HYP].*
It turns a 2-D geometry into an ordering whose *elimination tree is the geometry*. Any solver that factors a Laplacian of the candidate graph (K6-B2-004's leverage, a flow problem, the 2-matching LP) gets a direct factor in near-linear-in-edge-count time instead of $O(n^3)$. It also gives a natural decomposition for a DP: the separator is the block interface, which is exactly the `CONTIG` port state. [HYP]

## 4. Complexity

*Evidence in this section: [HYP].*
Storage $O(\sigma n^2)$; time same order. At $n=5000$ and $\sigma = 1/\sqrt n$, $n^{3/2}\approx 3.5\times10^5$ — trivial; at $\sigma=0.1$, $2.5\times10^6$ — trivial. So for the candidate graph the factorisation is free; the real cost is *finding* balanced separators, which is the hard part and is B1's (geometric) or K6-B2-009 (spectral) problem. [HYP]

## 5. Implementations

*Evidence in this section: [DOMAIN].*
`scipy.sparse.linalg.splu` with `permc_spec` column ordering; METIS-family orderings via `scipy.sparse.csgraph` are not exposed as a nested-dissection perm (not verified). The CH tradition (1402.0402) has open implementations; none fetched, no licence asserted. [DOMAIN]

## 6. Preconditions and known limitations

*Evidence in this section: [MEASURED] for the lambda2 rows; [HYP] for the separator inference.*
- Requires *balanced* separators of size $o(n)$; on uniform Euclidean point sets with `k`-NN candidates the candidate graph is not near-planar and separator sizes may be $\Theta(n)$ (a random geometric graph at `k=2` is sparse but expander-like). Measured indirect evidence: $\lambda_2 n$ is 35 364 / 70 893 / 11 735 on the three dev instances' tour-added graphs, i.e. the graph is well connected — separators are not small. [MEASURED for $\lambda_2 n$; HYP for the separator inference]
- The order is static: it does not adapt to the tour. [HYP]

## 7. TSP sub-problem match

*Evidence in this section: [HYP].*
`DECOMP` weakly (a separator tree is a decomposition), `BUDGET` (it makes any Laplacian-based certificate cheap). It does not by itself produce a tour.

## 8. Transfer: whole algorithm or mechanism only

*Evidence in this section: [HYP].*
`mechanism`: the elimination order and its tree. The CH *query* machinery (bidirectional search with shortcuts) is a point-to-point tool and has no TSP analogue.

## 9. Target instance families

*Evidence in this section: [HYP].*
Grid and near-planar instances; clustered instances where the cross-cluster cut is the separator. Not uniform Euclidean.

## 10. Integration with LKH or our stack

*Evidence in this section: [HYP].*
Inside K6-B2-004's certificate stage (to factor $L_{W_c}$), and inside any future flow-based separator work. No LKH patch.

## 11. Expected gain and its source

*Evidence in this section: [HYP].*
[HYP] No direct tour-quality gain; it is a *budget* enabler for other records. Falsified as a standalone proposal if the separator tree's blocks cost no less to re-linearise than the geometric blocks (likely on uniform).

## 12. Expected cost

*Evidence in this section: [HYP].*
Separator finding is the cost (spectral or flow based, $O(m)$ per level with a Laplacian solve); elimination itself negligible at $n\le 5000$.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP] thresholds, pre-registered before the run.*
No LKH: take the tour-added candidate graph of `d1291`, compute a spectral bisection tree to depth 3, report separator sizes vs the geometric (coordinate-median) tree at the same depth. Threshold: spectral separators smaller than geometric on ≥ 2 of 3 instances; else this record is subsumed by B1's geometric separators.

## 14. Prior TSP attempts

*Evidence in this section: [LIT] search + `research/notes/r4-large-n.md`.*
Searched arXiv ("nested dissection × linear system" title query returned 0; "treewidth × TSP" 0). Programme: R4's hierarchical geometric decomposition (boundary repair **rejected**: cross-cell cost share rose while total cost fell — `research/notes/r4-large-n.md`); `E5-AUX-001`. This record does not propose boundary repair, only the ordering; the R4 negative is about repair, and the ordering question was never asked there.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria — no evidence tag applies.*
1. Separators are large on uniform instances ⇒ nothing to order.
2. Geometry already gives the same tree (B1 owns it) ⇒ subsumed.
3. Someone uses the traversal order as a tour construction: that is the space-filling-curve line (`K6-B1-003`), not this.
