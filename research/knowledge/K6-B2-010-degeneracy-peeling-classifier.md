# K6-B2-010 — Degeneracy ordering and $k$-core peeling as a cheap instance classifier candidate

- **Domain:** graph algorithms (degeneracy, peeling)
- **Route:** B2
- **Owner:** b2-graph
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** textbook
- **Modules:** CLASSIFY
- **Scores:** gain=1 match=2 scope=4 overhead=1 difficulty=1 maturity=5 novelty=2 cheap=5 → priority = 1+2+5+2+5 −1 −1 = **+13**
- **Sources:**
  - None fetched for degeneracy itself ("searched arXiv for a canonical 2020s survey; not retrieved"). The two fetched pages that touch it are https://arxiv.org/abs/1908.09325 (bounded-degree $k$-opt algorithms; cited "pathwidth of even graphs") and https://arxiv.org/abs/1812.08958 (peeling as a subroutine of expander decomposition). Neither states degeneracy facts; the facts below are `[LIT-UNVERIFIED]`.

## 1. Origin problem and history

*Evidence in this section: [LIT-UNVERIFIED] (textbook); no source fetched.*
The $k$-core of a graph is its maximal subgraph of minimum degree $\ge k$; cores are nested, computable by iterative degree peeling in $O(n+m)$, and the degeneracy is the largest $k$. The *degeneracy ordering* produced by the peel gives a vertex order in which every vertex has at most $\deg$ later neighbours, which makes sparse-matrix and clique algorithms linear in the number of edges kept. Textbook. [LIT-UNVERIFIED]

## 2. Core mechanism and data structure

*Evidence in this section: [LIT-UNVERIFIED] except the [MEASURED] dev rows.*
Maintain degrees in a bucket queue: repeatedly remove a minimum-degree vertex, decrement its neighbours' degrees. Output order $v_1,\dots,v_n$ (peel order) and per vertex the "back-degree" $b_i = \#\{\text{neighbours later in the order}\}$. Facts: $\max_i b_i$ = degeneracy; $\sum_i b_i = m$; the order is a *treewidth upper bound generator* (fill-in of the order). [LIT-UNVERIFIED]

**On a TSP.** On the committed candidate graph $W_c$ the peel order is the cheapest possible graph structure pass. Measured: at $k=2$ the $W_c$ of the three dev instances is $2$-connected with $\lambda_2 n\in\{35364, 70893, 11735\}$, i.e. no low-degree core to peel — the degeneracy is dominated by the average degree ($m/n \approx 3.2$–$3.3$). The informative object is the *adversarial* graph (no tour), which is a forest and peels away entirely. So degeneracy distinguishes "candidate graph" from "tour-augmented graph", not one instance from another — unless holes/clusters create low-degree cores. [MEASURED for the structure facts]

## 3. Why it wins

*Evidence in this section: [HYP].*
It is the only $O(n+m)$ pass that produces a *total order* and a *degree profile* at once, both of which are inputs to other records (fill-in estimation for K6-B2-007; core decomposition for K6-B2-001). It does not win on accuracy. [HYP]

## 4. Complexity

*Evidence in this section: [LIT-UNVERIFIED].*
$O(n+m)$ with a bucket queue; milliseconds at $n=10^4$.

## 5. Implementations

*Evidence in this section: [LIT] networkx licence.*
`networkx.algorithms.core.core_number` / `k_core` (3-clause BSD, licence read). Trivially re-implementable in numpy/scipy sparse.

## 6. Preconditions and known limitations

*Evidence in this section: [HYP].*
- On a sparse random geometric graph the degeneracy is close to the average degree; no information beyond $m/n$. [HYP]
- The order is not a tour order and must never be used as one (that is B1's space-filling line).

## 7. TSP sub-problem match

*Evidence in this section: [HYP].*
`CLASSIFY`: degeneracy profile + "peel-then-tour" ratio as features for the instance taxonomy (S1). No other module.

## 8. Transfer: whole algorithm or mechanism only

*Evidence in this section: [HYP].*
`mechanism` (a feature), not an algorithm.

## 9. Target instance families

*Evidence in this section: [HYP].*
All; expected to separate clustered (low-degree inter-cluster vertices) from uniform (uniform degrees).

## 10. Integration with LKH or our stack

*Evidence in this section: [HYP].*
Feature extractor input: S1's feature table (`tsp/features/`). No LKH patch.

## 11. Expected gain and its source

*Evidence in this section: [HYP].*
[HYP] Contributes ≤ 1 % selector improvement; falsified if the feature is constant over the S1 taxonomy.

## 12. Expected cost

*Evidence in this section: [HYP].*
Negligible.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP] thresholds, pre-registered before the run.*
Compute the degeneracy, mean back-degree and peel-order-honoured fraction on the harness suite's uniform/clustered/grid families at $n=1000$; report the AUC of each feature for family classification. Threshold: ≥ 0.7 AUC for at least one feature, else drop.

## 14. Prior TSP attempts

*Evidence in this section: [LIT] search (none found).*
Searched arXiv for "degeneracy × traveling salesman": none. The programme's `F4-*` features are geometric; no graph-topological feature is closed.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria — no evidence tag applies.*
1. Constant across families ⇒ no information.
2. Confounded with $m/n$, which the harness already reports ⇒ subsumed by S1's cheap features.
3. Misused as a construction order ⇒ violates the B1 boundary.
