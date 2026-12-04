# K6-B4-007 — Fast multipole / Barnes–Hut and hierarchical (H, H², HODLR) distance approximation

- **Domain:** numerical mathematics / scientific computing — hierarchical far-field approximation
- **Route:** B4
- **Owner:** b4-multiscale2
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production (FMM), research-frontier (matrix-query HODLR)
- **Modules:** CAND, COMPRESS
- **Scores:** gain=3 match=4 scope=5 overhead=2 difficulty=3 maturity=4 novelty=4 cheap=3 → priority=18
  (arithmetic: 3+4+4+4+3 − 2 − 3 = 13; the sheet value is **13**.)
- **Sources:** fetched this session —
  - https://arxiv.org/abs/2407.04686 (Chen, Keles, Halikias, Musco et al.). Supported:
    a randomized algorithm producing a near-optimal HODLR approximation of an `n × n`
    matrix from matrix–vector products with `A` and `A^T`; the stated query counts
    `O(k log(n)/β³)` for `(1+β)^{log n}`-optimality and `O(k log⁴(n)/ε³)` for
    `(1+ε)`-optimality, an `O(n poly(log n, k, β))` extra cost, and a matching lower
    bound of `Ω(k log n + k/ε)` queries.
  - https://arxiv.org/abs/2309.14085 was **not** fetched; not cited.
  - Context only (not used for a number): https://arxiv.org/abs/2110.02160.

## 1. Origin problem and history
N-body and integral-equation solvers replaced the `n²` interaction sum by a
hierarchy: cluster the particles, expand far clusters in multipoles, translate
expansions, and apply them with `O(n log n)` or `O(n)` cost. The matrix-language version
is the hierarchical matrix: an `n × n` kernel matrix is block-partitioned so that
off-diagonal blocks are numerically low rank. The recent matrix-query result
(2407.04686) answers "how many matrix–vector products does a near-optimal HODLR
approximation need?" — the relevant question for us, because *we never store the
distance matrix*.

## 2. Core mechanism and data structure
HODLR: a binary cluster tree; at every level the two off-diagonal blocks are replaced
by rank-`k` factors. Construction from matvecs (2407.04686): a "peeling" recursion that
recovers each off-diagonal block from randomised probes, with a perturbation bound for
low-rank approximation making the recursion stable with a stabilised (generalised
Nyström) step. Stored: cluster tree + `2 log n` low-rank factors.
`[LIT]` for the HODLR object and the query counts quoted above (from the abstract).

## 3. Why it wins
The far-field is **smooth**: for Euclidean points, well-separated clusters' distance
blocks are smooth functions of the cluster representatives, hence low rank. The
invariant is the separation condition — rank depends on `separation ratio`, not on n.

## 4. Complexity
Build: `O(k log n / β³)` matvec queries; each matvec with an implicit distance matrix is
itself `O(n c)` via numpy broadcasting — the practical catch. Storage `O(n k log n)`.
At n = 50k, k = 8: ~4 M floats per level structure, tens of MB. `[LIT]` for the query
count, `[LIT-UNVERIFIED]` for the storage estimate.

## 5. Implementations
`H2Opus` (distributed H²), `HLIB` (C++, leventsagun/HLIB on GitHub), `hm-toolbox`
(MATLAB). **None fetched in this session; licences not read.** Our own use would be a
numpy implementation for a *specific* need (candidate ranges on a low-rank block), not
a general library.

## 6. Preconditions and known limitations
(i) Well-separated clusters — fails for dense/thin geometries (`[LIT-UNVERIFIED]`:
elongated sets have poor separation ratios); (ii) low rank of the *kernel* — Euclidean
distance restricted to two well-separated clusters is low-rank with rank growing like
`1/separation ratio`; (iii) the products we need are **not** matvecs of `A` but
range-min queries, which the HODLR algebra does not provide directly.

## 7. TSP sub-problem match
`CAND`. What it would compute: for a query vertex, the candidates from a far cluster
without enumerating all of its members — i.e. an approximate nearest-neighbour answer
per far block. The exact instrument for this already exists (B1's α/Delaunay candidate
generation, `CANDIDATE_SET_TYPE=DELAUNAY`, 0.10 s at 5k and a dual bound matching α to
≤ 0.001 % per `PRIOR_COVERAGE.md`). **Therefore H-matrix distance approximation is
screened-out as a candidate generator**: it would approximate a quantity the
programme can already compute exactly and cheaply.

## 8. Transfer: whole algorithm or mechanism only
`analogy-only` for CAND; `mechanism` remains for one niche: compressing the distance
block *between two subproblems' vertex sets* when exploring merges (MERGE), so that a
merge evaluation does not touch `|X||Y|` entries.

## 9. Target instance families
Uniform (best separation), grid; poor on elongated/clustered boundaries.

## 10. Integration with LKH or our stack
None proposed for CAND. For MERGE: the merge of two tour fragments needs the crossing
costs between their vertex sets; a low-rank block there would cut the `O(|X||Y|)` cost.

## 11. Expected gain and its source
`[HYP]` As CAND: 0 (dominated by Delaunay). As MERGE: predicted 5–20 % fewer merge
evaluations at equal tour quality on n ≥ 5k, falsified if < 2 % on three dev instances.

## 12. Expected cost
Block compression of two clusters of size `m` each: `O(k m)` storage, one Cholesky-ish
factorisation; cheap relative to `m²` evaluations.

## 13. Minimal falsifiable experiment
Instances: 2 dev instances at n ≥ 5k (from `INDEX.json`; generated `u5k`, `c5k` are dev
per `tsp/harness.py`). Control: exact crossing-cost evaluation. Metric: evaluations per
second and tour quality of the merge operator. Threshold: ≥ 3× throughput at ≤ 0.01 %
quality loss; else drop.

## 14. Prior TSP attempts
Searched arXiv this session: "hierarchical matrix" (200 hits scanned), "fast multipole
distance matrix" (no hits), "hierarchical low-rank distances" (no hits). No TSP use
found. In-repo: B1's candidate-generation coverage is the closest work.

## 15. Risks and kill criteria
1. **Rank blow-up at low separation**: within a cluster the block is full rank; only
   inter-cluster blocks compress.
2. **No matvec budget**: our matrices are implicit and free to *build* (n ≤ 5000 cap);
   the query-count advantage of 2407.04686 evaporates when build is `O(n²)` anyway.
Kill if the compressed block is searched more cheaply than it computes (a merged-tour
candidate list would need to be *generated* from it, and generating from a low-rank
factor costs the same as evaluating dense).
