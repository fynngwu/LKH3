# K6-B2-012 — Contraction hierarchies: shortcut correctness, and why the elimination order is the transferable object (not the shortcuts)

- **Domain:** graph algorithms (turn-by-turn routing)
- **Route:** B2
- **Owner:** b2-graph
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production (CCH is the state of the art in route planning)
- **Modules:** COARSE, RESTORE
- **Scores:** gain=1 match=2 scope=3 overhead=3 difficulty=3 maturity=5 novelty=2 cheap=2 → priority = 1+2+5+2+2 −3 −3 = **+6**
- **Sources:**
  - https://arxiv.org/abs/1402.0402 — Dibbelt, Strasser, Wagner (fetched): customizable CH in three phases; uses **nested dissection orders**; supports weight changes by recomputing shortcuts without re-ordering. Supported: the shortcut-preserves-distances invariant and the order-then-customize split.
  - https://arxiv.org/abs/1002.1021 — Geisberger, "Heuristic Contraction Hierarchies with Approximation Guarantee" (fetched via search page): contracting a vertex adds shortcuts that preserve *shortest-path distances* exactly; the heuristic variant gives a $(1+\epsilon)$ guarantee when shortcuts are avoided. Supported the invariant statement (exactness for distances, approximation when shortcuts are dropped).
  - https://arxiv.org/abs/2502.10519 — CCH survey (fetched via search page): state of the art, combining CH and CRP. Supported maturity.

## 1. Origin problem and history

*Evidence in this section: [LIT] 1402.0402/1002.1021/2502.10519.*
Routing needs point-to-point shortest paths in near-constant query time. CH precontracts the graph: remove vertices in an order, add a shortcut whenever a removed vertex is the unique shortest connection between two neighbours. The resulting hierarchy is queried bidirectional-upward. Scheduling/contracting is expensive; CCH splits it into order (geometry) + customization (weights), because orders are cheap and stable. [LIT]

## 2. Core mechanism and data structure

*Evidence in this section: [LIT] for the invariant; [LIT-UNVERIFIED] for the order heuristics.*
Order $v_1,\dots,v_n$; when contracting $v_i$, for every pair $u,w$ of its neighbours with $c(u,v_i)+c(v_i,w) < c(u,w)$ or with $c(u,w)$ "not via a higher vertex", add shortcut $(u,w)$ with that weight and record witness $v_i$. Invariant: for any $s,t$, the shortest path is preserved (shortcuts stand in for the contracted vertex). Restore: unpack shortcuts lazily to get the original path. Data structure: adjacency lists with shortcut records and a witness field; a priority queue for the order (edge-difference, level, fill-in). [LIT for the invariant; LIT-UNVERIFIED for the order heuristics]

## 3. Why it wins

*Evidence in this section: [HYP].*
It amortises *all* point-to-point path questions over one precomputed structure. A TSP is not a path problem — it is a cycle problem — so the query benefit does not transfer. What transfers is the **order** (nested dissection) and the **shortcut-as-witness** idea: a contructed edge that stands in for a path. [HYP]

## 4. Complexity

*Evidence in this section: [LIT] + [HYP] for expander behaviour.*
Preprocessing $O(m\log n\cdot h)$ with $h$ the hierarchy height (small on road networks, potentially large on expander-like graphs); customization linear in the number of shortcut edges. [LIT for the CH complexity shape; HYP for expander behaviour]

## 5. Implementations

*Evidence in this section: [DOMAIN] (no licence read).*
RoutingKit (C++, licence not read this session). `networkx` has no CH. Nothing vendored. [DOMAIN: not verified]

## 6. Preconditions and known limitations

*Evidence in this section: [MEASURED] for the lambda2 rows; [HYP] otherwise.*
- CH's efficiency comes from road-network structure: small treewidth-ish separators, low shortcut counts. A uniform 2-D Euclidean candidate graph with $m\approx3n$ is *more* expander-like, so the shortcut count may grow. Measured indirect: $\lambda_2 n\ge 1.1\times10^4$ on the dev tour-added graphs — well connected, i.e. the opposite of a road network's bottlenecks. [MEASURED for $\lambda_2 n$]
- The witness/shortcut is a *path* object; a tour is a collection of such paths. No exact "shortcut the tour" analogue exists (and `X5-A6-001` forbids contraction as an exchange). [HYP]

## 7. TSP sub-problem match

*Evidence in this section: [HYP].*
`COARSE` weakly (the order makes a hierarchy), `RESTORE` (shortcut unpacking is a path-restoration primitive that `MERGE`/`RESTORE` do not currently have). [HYP]

## 8. Transfer: whole algorithm or mechanism only

*Evidence in this section: [HYP].*
`mechanism` for the order (overlaps K6-B2-007) and for path restoration; `analogy-only` for the query speedup.

## 9. Target instance families

*Evidence in this section: [HYP].*
Grid/road-like instances where the candidate graph is near-planar.

## 10. Integration with LKH or our stack

*Evidence in this section: [HYP].*
Not in LKH. Would be a post-processing path-restoration step for merge-based constructions.

## 11. Expected gain and its source

*Evidence in this section: [HYP].*
[HYP] 0 ppm for tour quality; the only measurable claim is that a CH order keeps the candidate-graph Laplacian factorisation fill below the geometric order (measurable as nnz of an LU at $n=1291$). Falsified if fill is equal or worse.

## 12. Expected cost

*Evidence in this section: [HYP].*
Ordering $O(m\log n)$; shortcuts $O(\text{added edges})$.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP] thresholds, pre-registered before the run.*
No LKH: on `d1291`, compute `splu` fill (nnz $L$+$U$) for (a) the CH-style order, (b) the nested-dissection order (K6-B2-007), (c) the default COLAMD. Threshold: CH order fill ≤ 1.1× the better of (b); otherwise subsumed by (b).

## 14. Prior TSP attempts

*Evidence in this section: [LIT] search + X5-A6-001.*
Searched arXiv ("contraction hierarchies × TSP" — none). Programme: `X5-A6-001` is the closest negative (contraction ≠ exchange); it does not forbid using CH-style orders for *factorisation*, which is the only surviving use.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria — no evidence tag applies.*
1. Shortcuts explode on expander-like instances ⇒ nothing.
2. Subsumed by K6-B2-007's nested dissection (same order, simpler argument) ⇒ merge and drop.
3. Anyone uses CH to "solve" the TSP by chaining shortest paths between candidate points — that is the classical patching heuristic, not this mechanism, and it is already in the multi-fragment line of LKH's `INIT`.
