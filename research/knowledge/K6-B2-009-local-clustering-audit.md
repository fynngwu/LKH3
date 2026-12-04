# K6-B2-009 — Local cut and local clustering: audit a proposed partition using only a ball, not the whole instance

- **Domain:** graph algorithms (local graph clustering, lazy random walks)
- **Route:** B2
- **Owner:** b2-graph
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production (local clustering is in every network toolbox)
- **Modules:** DECOMP, CLASSIFY
- **Scores:** gain=2 match=4 scope=4 overhead=1 difficulty=2 maturity=3 novelty=3 cheap=4 → priority = 2+4+3+3+4 −1 −2 = **+13**
- **Sources:**
  - https://arxiv.org/abs/1812.08958 — Saranurak & Wang (fetched; also K6-B2-008): the decomposition is built from *local* low-conductance set finding inside random-walk balls ("our algorithm is developed from first principles based on relatively simple and basic techniques, thus making it very likely to be practical"). Supported: local routines already carry the decomposition.
  - https://arxiv.org/abs/2307.01218 — Cai, Chen, Peng (fetched via search page): effective resistance of an adjacent pair cannot be approximated in sublinear queries on general graphs — $\Omega(n)$ queries for $1.01$-approximations even at degree ≤ 3, with a $(1+\epsilon)$ sublinear algorithm for "degree 2 except the pair". Supported the *negative* precondition: local methods need expansion, and on low-degree cores they fail.
  - https://arxiv.org/abs/2307.09110 (fetched via search page) — Kenneth & Krauthgamer: submodular-hypergraph cut sparsification, spread parameter. Only context for the "spread" notion; not used quantitatively.

## 1. Origin problem and history

*Evidence in this section: [LIT] 1812.08958 for the family being 'simple and basic'; [LIT-UNVERIFIED] for classical bounds.*
Local clustering asks: given a seed vertex, find a set of small conductance containing it, in time proportional to the size of the answer rather than the graph. The workhorse is the *lazy random walk sweep*: compute the walk's probability vector for $T$ steps, sort by probability/degree, evaluate conductance at every prefix, return the best prefix. Guarantees are bicriteria and depend on the volume of the found set. [LIT-UNVERIFIED for the classic guarantee; LIT for the algorithmic family being "simple and basic" (1812.08958)]

## 2. Core mechanism and data structure

*Evidence in this section: [LIT] for the family; [LIT-UNVERIFIED] for the exact bound.*
For seed $s$: probability $p_T = (I + AD^{-1})^T / 2^T$ approximated by, e.g., a push routine on a sparse vector, in time $O(\mathrm{vol})$ of the ball. Sweep: order vertices by $p_T(v)/d(v)$, for each prefix $S_k$ compute $\mathrm{vol}(S_k)$ and the cut, keep the minimum-conductance prefix. Data structure: a sparse vector with a maintainable approximate degree list; a priority structure for the sweep. [LIT for the family; LIT-UNVERIFIED for the exact bound]

## 3. Why it wins

*Evidence in this section: [HYP].*
For **auditing** a proposed block from `CONTIG` and for **choosing** between two proposed partitions on a criterion that does not need the whole instance: a block that contains a seed whose local ball has much lower conductance than the block means the block is too coarse; a block with no such seed is locally minimal. This is the "cheap probe of partition quality" that local estimators lacked (`X5-A3-002`). [HYP]

## 4. Complexity

*Evidence in this section: [LIT].*
$O(\mathrm{vol})$ per seed with the push routine; with $b$ seeds, $O(b\cdot\mathrm{vol})$. [LIT for the family]

## 5. Implementations

*Evidence in this section: [DOMAIN] + [LIT] networkx licence.*
No packaged lazy-walk sweep in scipy; networkx (3-clause BSD, licence read) has `algorithms.community.louvain` only. A 100-line push routine is the deliverable. [DOMAIN]

## 6. Preconditions and known limitations

*Evidence in this section: [LIT] 2307.01218 for the lower bound; [HYP] otherwise.*
- The guarantee is bicriteria: the emitted set has small conductance but could be tiny or huge, so the audit signal must be normalised by volume. [HYP]
- On low-degree cores the local walk provably cannot certify resistance-like quantities in sublinear time (2307.01218), and the `k`-NN/$k`-FN graph at `k=2` is degree ~6 — so "local" here means *small*, not *sublinear*. [LIT]
- The audit's verdict and the DP's loss are different objectives; a partition can be locally fine and globally bad for the DP. [HYP]

## 7. TSP sub-problem match

*Evidence in this section: [HYP].*
`DECOMP` (proposes and audits) and `CLASSIFY` (a per-block feature: the gap between block conductance and best local ball conductance).

## 8. Transfer: whole algorithm or mechanism only

*Evidence in this section: [HYP].*
`mechanism` — the sweep and the local conductance statistic.

## 9. Target instance families

*Evidence in this section: [HYP].*
Clustered (strongest); uniform (expected to find no low-conductance balls ⇒ audit silent = blocks are locally fine, consistent with the uniform case where all partitions are ~equally bad).

## 10. Integration with LKH or our stack

*Evidence in this section: [HYP].*
In the partition chooser, as a *veto*: reject a proposed partition if some block has a local ball of conductance ≤ half the block's. No LKH patch.

## 11. Expected gain and its source

*Evidence in this section: [HYP].*
[HYP] Improves partition selection enough to cut the exact DP's loss by ≥ 30 % against the Round-5 geometric partition on clustered dev instances; falsified if the veto fires on the good and bad partitions equally often (then it is uninformative). The gain comes from *fewer bad blocks* solved exactly.

## 12. Expected cost

*Evidence in this section: [HYP].*
Milliseconds per block; $O(n\log n)$ for all seeds. Negligible.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP] thresholds, pre-registered before the run.*
No LKH. On 3 dev instances with a geometric partition at block size ~50: for each block, compute the best local ball conductance from 5 seeds inside the block, and the exact `CONTIG` DP loss for that block (existing `tsp/mathtools/coarsen.py`). Pre-registered: within-block correlation between ball conductance and block loss is positive with $r \ge 0.3$ on ≥ 2 of 3 instances. Otherwise the veto has no predictive value and the record is screened out.

## 14. Prior TSP attempts

*Evidence in this section: [LIT] search + X5-A3-002.*
Programme: `X5-A3-002` (local loss estimators are blind to joint lock cost) — **mechanism difference**: that test used *per-block loss estimates from lock data*; this uses a *graph-structural* quantity (conductance of a walk ball) that never reads a lock. If the correlation is ≥ 0.3 the earlier negative is scoped to lock-based estimators, not to all local signals. Searched arXiv for "local clustering × traveling salesman": none.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria — no evidence tag applies.*
1. Correlation < 0.3 ⇒ the audit is another blind local estimator; stop.
2. The veto never fires ⇒ no signal.
3. The veto removes good blocks on clustered instances (cluster size ≫ useful block) ⇒ restate as "detect over-coarse blocks only".
