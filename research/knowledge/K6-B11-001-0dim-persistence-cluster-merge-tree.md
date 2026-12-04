# K6-B11-001 — 0-dim persistent homology (cluster merge tree) as a multi-scale hierarchy

- **Domain:** computational topology (persistent homology, single-linkage dendrogram)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production (GUDHI ≥ 3.x; also 30 lines of union-find)
- **Modules:** DECOMP, COMPRESS, CLASSIFY
- **Scores:** gain=2 match=3 scope=5 overhead=1 difficulty=1 maturity=4 novelty=3 cheap=5 → priority = 2+3+4+5+3 −1 −1 = **+15**
- **Sources:**
  - https://gudhi.inria.fr/ — GUDHI is a generic open-source C++ library with a Python interface for TDA and higher-dimensional geometry (library identity and scope).
  - https://raw.githubusercontent.com/GUDHI/gudhi-devel/master/LICENSE — licence text read: MIT, "Copyright (c) 2014 The GUDHI developers."
  - https://gudhi.inria.fr/python/latest/rips_complex_user.html — RipsComplex accepts **a point cloud or a distance matrix**, expands to a flag complex only up to `max_dimension` (default 1, so all 1-dim holes of the graph are lost at the default), gives `sparse` approximations with a relabelled interleaving guarantee and documents `collapse_edges()` + `expansion()` as producing *the same persistence diagram* more cheaply. Supported the "0-dim is cheap, 1-dim is expensive" split and the argument in §4.
  - https://gudhi.inria.fr/python/latest/witness_complex_user.html — witness complexes need a **landmark set** and the weak/strong witness definitions with α-relaxation. Supported §2 (a variant that is O(n·k) on landmarks).
  - https://raw.githubusercontent.com/GUDHI/gudhi-devel/master/src/Rips_complex/doc/Intro_rips_complex.h — "a **subset** of points whose diameter is smaller than some given threshold"; the full Rips complex is exponential in the number of vertices; sparse Rips is (1,1/(1−ε))-interleaved. Supported the size warning in §6.
  - Local probe (this session): `tsp/routes/r6_b11/probe_persistence_drivable.py`, artefact `tsp/routes/r6_b11/data/raw/probe_persistence_drivable.json`; numbers in §13.

## 1. Origin problem and history

*Evidence in this section: [LIT] for the objects; [LIT-UNVERIFIED] for the developmental history.*

Persistent homology assigns to a filtration of a space a diagram of `(birth, death)` pairs that records the scales at which a topological feature appears and disappears, and is stable under perturbation of the input. In dimension 0 the features are connected components: the diagram is exactly the **merge tree** (dendrogram) of single-linkage clustering, together with the "elder rule" that decides which component survives a merge. The field that needed this was shape and data analysis on point clouds, where the question is "how many clusters, at which scales, and which ones are real" — a question a single `k` cannot answer. [LIT for the definition of the Rips filtration and the elder rule as implemented by GUDHI; LIT-UNVERIFIED for the exact historical phrasing of the stability theorem.]

The relevance to TSP is narrow and must be stated narrowly: 0-dim persistence answers *"what are the clusters at every scale, and how separated are they?"*, which is all a decomposition device can honestly claim. It does **not** answer "where does the tour cost live". That is the reason this record is scored on DECOMP and not on LOCAL, and the reason its priority is not higher.

## 2. Core mechanism and data structure

*Evidence in this section: [DOMAIN] for the standard construction; the implementation described is ours.*

Three equivalent implementations; the cheapest one we can own is a union-find over the MST:

1. **MST (ours).** Build an MST of the complete metric with Prim on a candidate graph, or on a cheap geometric graph (Delaunay for Euclidean; the k-NN graph union for EXPLICIT matrices where no coordinates exist). Sort the MST edges by weight; union-find through them; the merge tree is the sequence of unions, and each non-root component's persistence is `weight(merge) − weight(its birth)`. Cost `O(m log m)` after the graph, `O(n)` memory.
2. **kNN-structured filtration (used in the probe).** `ρ(v) = d(v, k-th nearest neighbour)`, a density-like function on a subset of the vertices; sort the edges by their upper endpoint value `max(ρ(u), ρ(v))`; union-find again. This is what the probe actually computed, and it is the variant that survives gaps: `ρ` does not count the gap between clusters, so well-separated clusters stay separate until a high level.
3. **GUDHI `RipsComplex(points=…, max_dimension=1)` / `create_from_array(distance_matrix)`** — the production path when we want the "standard" Rips diagram or higher dimensions. [LIT]

The output used downstream is a *pair* `(number of components κ, the cut level τ_κ)` per interesting scale; the tree is only the vehicle.

## 3. Why it wins

*Evidence in this section: [HYP] — the reasoning, not a measurement.*

Three mechanisms, in decreasing order of plausibility:

- **A. It is the coarsening inside S1's exact product structure.** On instances with a known block product (`T5-AUX-001` grid-chain), the clusters are *separable*: the merge level of the true blocks is far above the merge level of intra-block noise, so the persistence diagram has a gap where the ground-truth partition sits. Any estimator that scores candidates by *intra-cluster* distance (`k`-means inertia, per-vertex kNN loss) cannot see this gap; a merge level can, because it scores the *cut*, not the inside. This is the single reason to prefer persistence to `k`-means and is testable on the grid-chain family with known ground truth.
- **B. The diagram is stable.** Inserting or moving one city changes a merge level by at most its distance to the nearest neighbour chain; a `k`-means partition can change wholesale. A hierarchy is then safe to use as a *lock set* in `COMPRESS` because the partition used for a long time does not jump.
- **C. The number of components at τ is a cheap CLASSIFY feature** that a scalar like edge count cannot imitate, because |E| is a per-tour quantity, whereas κ(τ) is an instance quantity.

Mechanism A is the only one that could move tour quality; B and C are safety and classification. That distinction is what the priority formula does not express, and it is the first thing a successor must respect.

## 4. Complexity

*Evidence in this section: [LIT] for GUDHI's flags; [MEASURED] for our probe timings; [LIT-UNVERIFIED] for textbook Prim/Delaunay constants.*

- MST from a complete `D`: `O(n²)` time, `O(n)` extra memory (Prim without an adjacency list) — 5 000² ≈ 25 M distance reads, a second or two in numpy vectorised form.
- MST from Delaunay (`scipy.spatial.Delaunay`, Euclidean only): `O(n log n)` expected; typical Delaunay size is ~3n edges.
- Union-find pass: `O(m α(n))`, `O(n)` memory. The whole 0-dim diagram of a 1002-city instance including the kNN field and the sort is a fraction of a second; the probe's per-instance cost is dominated by the local-search descents (34 s for eil101 including 20 k-means restarts × 19 values of k), not by the persistence.
- GUDHI Rips: the one-skeleton graph is `O(n²)` in the worst case *before* the threshold is applied; for n = 5 000 the full distance matrix at `max_edge_length` large is not feasible in memory with 1–3 GB free. Use `max_dimension=1` with a threshold, or the sparse construction. [LIT for the flags and the exponential-size warning]

## 5. Implementations

*Evidence in this section: [LIT] from the fetched pages.*

| package | language | licence actually read | what we would use it for |
|---|---|---|---|
| GUDHI (`gudhi-devel`) | C++, Python bindings | **MIT** (`LICENSE`: "Copyright (c) 2014 The GUDHI developers") | production Rips / cubical / witness complexes, `SimplexTree.persistence()` |
| `scipy.spatial` (Delaunay, MST via `scipy.sparse.csgraph`) | Python | not read this session | the cheap geometric graph and the MST itself |
| our own union-find (`tsp/mathtools/`, `tsp/routes/r6_b11/probe_persistence_drivable.py`) | Python | repo-internal | the 0-dim diagram and the κ(τ) statistic, no dependency |

Vendoring: we do **not** need GUDHI for 0-dim. The probe shows the statistic can be computed from the distance matrix and a k-NN graph in <100 lines. GUDHI becomes necessary only if 1-dim or 2-dim persistence on cubical data is pursued (K6-B11-002). Note the differential licences inside GUDHI: the user manuals show MIT for the Rips and cubical complexes, but the **witness complex manual states "MIT (GPL v3 for Euclidean versions only)"** and that the Euclidean versions require Eigen and CGAL. We will not vendor Euclidean witness complexes.

## 6. Preconditions and known limitations

*Evidence in this section: [DOMAIN] for the metric assumptions; [MEASURED] for the probe's failure to find a gap.*

- **Metric.** Persistence needs a metric. EXPLICIT TSPLIB matrices are symmetric and satisfy the triangle inequality in almost every instance in `data/raw/tsplib/`, but "almost every" is not a proof; a non-metric matrix makes the Rips construction undefined in the sense of shape reconstruction, though the union-find still returns a dendrogram.
- **No coordinates.** k-means needs coordinates; EXPLICIT matrices do not have them. The persistence variant using `ρ(v)` from the distance matrix needs only `D`, so it is strictly more general — an advantage worth recording, though it is a coverage argument, not a quality argument.
- **Gaps.** With one distance per pair, a cluster boundary and a chain of close points look identical unless the field is chosen to make the gap visible. `ρ = d(v, k-th NN)` does this only partially: measured on eil101, the persistence profile normalised by `ρ_max` is `[0.125, 0.042, 0.042, 0.042, 0.0, 0.0, …]` — the top merges are separated but only slightly relative to the total range, and the levels are **integer-quantised** because the TSPLIB matrix is integer. On an integer matrix with coordinates in a few hundred units, many merge levels coincide, so the "scale" is coarse. [MEASURED]
- **The κ(τ) trap.** Asking for "the first level with κ components" on a *k-NN-graph* filtration fails whenever the k-NN graph is disconnected: the component count starts above κ and jumps over it, so no level with exactly κ components exists. Measured: on eil101 all of κ ∈ {2,3,4,6,8} returned `None` — the k-NN graph's single-linkage never has exactly that many components at any merge step. The fix is to use a *complete* graph (Prim order over a sparsified complete metric) or to accept "the smallest κ' ≥ κ" and report κ'. [MEASURED]

## 7. TSP sub-problem match

*Evidence in this section: [HYP].*

- `DECOMP` / `COMPRESS`: the partition used to lock blocks in S1's compressed problem. Persistence offers *which scale* to lock at, i.e. the level in the merge tree after which no further merges are worth making.
- `CLASSIFY`: the pair `(κ(τ), τ/ρ_max)` per instance family.
- It does **not** match `LOCAL` or `CAND`: nothing in the diagram says which tour edge to change.

## 8. Transfer: whole algorithm or mechanism only

*Evidence in this section: [DOMAIN] for the mechanism, [HYP] for the boundary.*

`mechanism`. The whole algorithm (persistence simplification, vineyards, diagram comparison) is a data-analysis pipeline with a different objective; what survives is (i) the merge tree with an explicit cut level and (ii) the elder rule's convention that ties the cut to the *root* of each component, which makes the partition well-defined when several merges share a level. What does not survive: any claim that the diagram's ordering is related to the tour's cost.

## 9. Target instance families

*Evidence in this section: [HYP].*

- Best chance: multi-scale / clustered families (`c1k`, `c5k`, `m5k`) and the grid-chain family (known ground truth, `T5-AUX-001`).
- Uniform: one scale, the diagram has a single prominent merge — degenerate but not harmful.
- Grid: the diagram has a lattice-constant scale; use it to pick the block size (a genuinely different decision from `k`), but the grid is also where `k`-means does fine.
- Hole/ring instances: 0-dim says nothing about the hole; that is K6-B11-002.

## 10. Integration with LKH or our stack

*Evidence in this section: [HYP] for the interface; [LIT-UNVERIFIED] for LKH file names.*

A standalone preprocessing stage: read `D` from the instance, compute `ρ`, union-find, emit `blocks.json` = `{level: τ, partition: [labels]}`. Downstream this is exactly the input S1's `tsp/mathtools/coarsen.py` expects (`FIX`/`CONTIG` locks on a partition). Nothing inside `SRC/` changes. For CLASSIFY, the pair goes into the feature table `F6-S1`.

## 11. Expected gain and its source

*Evidence in this section: [HYP].*

Predicted direction: better `COMPRESS` safety (fewer locked partitions that cut the optimum), not better tours per se. Magnitude: **0–1 %** on clustered/multi-scale instances at equal budget; falsified if < 0.1 % on 6 dev instances, or if the teeth measurement (K6-B11-001 §13/H6-B11-001) shows the move class is inert for every κ. The gain, if any, comes from *fewer wasted trials* on compressions that lock out the optimum.

## 12. Expected cost

*Evidence in this section: [MEASURED] for the probe, [LIT-UNVERIFIED] for the extrapolation.*

Per instance, once: `O(n²)` for the matrix if not already built (the harness already builds it for n ≤ 5 000), `O(n log n)` k-NN, `O(n log n)` sort + union-find. Probe: total wall 34 s for eil101 with 20 k-means restarts dominating; the persistence part is well under 1 s. Memory `O(n)` beyond the matrix. Amortised: the hierarchy is computed once per instance, not per trial.

## 13. Minimal falsifiable experiment

*Evidence in this section: [MEASURED] — the probe was run; the result is negative in a precise sense.*

The trap in this line is that a partition can look plausible and change nothing. So the experiment measures **teeth**, not correlation: `teeth(partition) = c(T) − min over 6 random block reorders of the descent cost`, where the move class is the E5-A5-001 coarse move (permute groups, flip directions, keep internal order) and the descent is deterministic NN + 2-opt + Or-opt. `teeth > 0` means the reordering found a better basin.

Command (the only probe of this route, run once):

```
OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b11/probe_persistence_drivable.py
```

Results (eil101, n=101; `T` = NN + first-improvement 2-opt + Or-opt, cost 651):

| partition | teeth |
|---|---|
| k-means at k̂ = 20 (chosen by the local kNN loss; the loss is monotonically decreasing in k, so the estimator always picks k = 20) | **2** |
| k-means oracle over k = 2..20 (best teeth, not selectable) | **19** (k = 16) |
| random Voronoi, κ = 2 / 3 / 4 / 6 / 8 | 4 / 4 / −2 / 16 / 9 |
| persistence κ ∈ {2,3,4,6,8} | **undefined** (no level with exactly κ components on the k-NN filtration) |

Reading, with the trap stated: on this instance **the local loss estimator picked the worst-performing k of the whole sweep** (teeth 2 at k = 20 versus 19 at k = 16), i.e. the estimator is not merely blind (X5-A3-002), it is anti-correlated here — this is direct corroboration of the programme's prior negative. The oracle gap (2 vs 19) is 17 units on a 651-unit tour, about 2.6 % of the tour cost, so the move class is *not* inert at this instance size, unlike E5-A5-001's n ≤ 10 census. But the random Voronoi control reaches 16 at κ = 6, i.e. **a partition that ignores the geometry entirely beats k-means-by-local-loss**. The persistence partition could not be formed at all at the requested κ. The one thing the probe cannot say is that persistence is *better*; it can only say that "which partition" matters far less than "that the coarse move exists", and that k-mean's own selection rule picks badly.

**Second instance not obtained.** The same run continued to `pr1002` (n = 1002) and was killed by the 2-minute cap (`timeout 150`, exit 124) before that instance finished; the artefact therefore holds `eil101` only. The cost is in the block-reorder descents (7 descents × 20 values of k + 6 oracles), not in the persistence. Recorded rather than retried: at most one probe is permitted, and a second attempt would need its k-sweep and reps reduced first.

Success threshold (pre-registered for the next attempt): persistence-partition teeth > k-means-k̂ teeth **and** > random-Voronoi control teeth at the same κ, on ≥ 4 of 6 dev instances.

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED] for the prior TSP-side literature.*

Searched the programme's own records (`E5-A5-001`, `X5-A5-003`, `X5-A3-002`) and found: coarse reordering never improves a 2-opt optimum at n ≤ 10 (E5-A5-001); the spectral energy of the difference vector predicts repair cost worse than edge count (X5-A5-003); local loss estimators are blind to joint lock cost (X5-A3-002). The present record is **not** the spectral line (it uses a dendrogram, not an eigenvalue) and is **not** the local-loss line (it uses a cut level, not intra-cluster sums). What it shares with E5-A5-001 is the move class, and the probe therefore re-measures that move class at n = 101 rather than assuming the n ≤ 10 result transfers. External TSP literature on persistence-based clustering was not fetched this session.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria — no evidence tag applies.*

1. The move class is inert regardless of partition (E5-A5-001 at scale) ⇒ nothing to select; kill at the teeth stage.
2. The persistence cut cannot be formed on the k-NN filtration (measured on eil101) ⇒ change to a complete-graph Prim order, re-measure; if still undefined at most κ, the statistic is unusable and only the coarse `(κ, τ)` counts survive as a CLASSIFY feature.
3. The integer-quantised merge levels make "the scale" an artefact of the rounding of the TSPLIB matrix — must be checked on the generated float-coordinate instances (`c1k`, `m5k`) before any CLASSIFY use.
