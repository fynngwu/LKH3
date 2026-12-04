# K6-B2-014 — Label propagation as an instance-classification feature generator

- **Domain:** network science (community detection, cheap variant)
- **Route:** B2
- **Owner:** b2-graph
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** CLASSIFY
- **Scores:** gain=1 match=2 scope=4 overhead=1 difficulty=1 maturity=4 novelty=1 cheap=5 → priority = 1+2+4+1+5 −1 −1 = **+11**
- **Sources:**
  - https://arxiv.org/abs/0803.0476 — Blondel et al. (fetched): modularity-based detection outperforms "all other known community detection methods in terms of computation time"; used here as the baseline label propagation would be compared against. Supported §3's cost comparison framing.
  - https://arxiv.org/abs/1810.08473 — Traag et al. (fetched): the "fast local move" of Leiden is essentially a label-propagation variant with a refinement step. Supported: label propagation is a component of a production algorithm, not a standalone one.

## 1. Origin problem and history

*Evidence in this section: [LIT-UNVERIFIED] for the original; [LIT] 1810.08473 for its role in Leiden.*
Label propagation (Raghavan–Albert–Kumara) is the cheapest community label scheme: every vertex takes the most frequent label among its neighbours, repeated until no change. It is $O(m)$ per sweep, converges quickly, is non-deterministic (ties), and has no quality guarantee. It is the "least effort" baseline every network paper reports. [LIT-UNVERIFIED for the original paper; LIT for its role as a component of Leiden's fast local move (1810.08473)]

## 2. Core mechanism and data structure

*Evidence in this section: [LIT-UNVERIFIED].*
State: label array$\ell: V\to\{1..n\}$; arrays of neighbour label counts (a small dict per vertex, flushed on update). Update: $\ell(v) \leftarrow \arg\max_{\text{label }l} \#\{u\sim v:\ell(u)=l\}$ with a tie-break rule (deterministic rule needed: smallest label). Iterate to fixpoint or $T$ sweeps. Asynchronous (random order) vs synchronous (oscillates on bipartite graphs). [LIT-UNVERIFIED]

**On a TSP**: run on $W_c$ with weights $c_e$ and read the final partition's **cut fraction** as a feature. Cheap enough to run at every level of a candidate ladder.

## 3. Why it wins

*Evidence in this section: [HYP].*
It is a *feature generator*, not a partition: the number of label clusters and the cut-fraction profile over $T$ sweeps is an $O(m)$ fingerprint of how well the candidate graph supports a partition. It is deterministic if the tie-break and sweep order are fixed. [HYP]

## 4. Complexity

*Evidence in this section: [LIT-UNVERIFIED].*
$O(m)$ per sweep; a handful of sweeps. Milliseconds at $n=10^4$.

## 5. Implementations

*Evidence in this section: [LIT] networkx licence.*
`networkx.algorithms.community.label_propagation_communities` (3-clause BSD, licence read). [DOMAIN]

## 6. Preconditions and known limitations

*Evidence in this section: [HYP].*
- Oscillation on bipartite-like candidate graphs (grid instances); must cap sweeps.
- Non-deterministic ties; must fix a rule before using as a feature.
- No guarantee; the partition can be a giant label. [HYP]

## 7. TSP sub-problem match

*Evidence in this section: [HYP].*
`CLASSIFY` only.

## 8. Transfer: whole algorithm or mechanism only

*Evidence in this section: [HYP].*
`mechanism` (a feature).

## 9. Target instance families

*Evidence in this section: [HYP].*
All.

## 10. Integration with LKH or our stack

*Evidence in this section: [HYP].*
S1 feature extractor.

## 11. Expected gain and its source

*Evidence in this section: [HYP].*
[HYP] ≤ 1 % selector gain; falsified if the feature profile is constant across families.

## 12. Expected cost

*Evidence in this section: [HYP].*
Negligible.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP] thresholds, pre-registered before the run.*
On the harness suite (uniform/clustered/grid at $n=1000$): AUC of "number of label clusters" and "cut fraction after $T=10$ sweeps" between families; threshold ≥ 0.7 for one of them.

## 14. Prior TSP attempts

*Evidence in this section: [LIT] search (none found).*
Searched arXiv ("label propagation × traveling salesman" — none). No programme record.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria — no evidence tag applies.*
1. Constant across families.
2. Instability under seed ⇒ must not be a feature.
3. Used as a partition for DP without the exact gate of K6-B2-003 ⇒ not allowed here.
