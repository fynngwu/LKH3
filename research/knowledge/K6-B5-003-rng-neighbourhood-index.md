# K6-B5-003 — Proximity graphs as a candidate index: strict RNG, safe-hook gates, and the neighbourhood-depth hierarchy

- **Domain:** 3-D modelling / geometric modelling (proximity graphs used by mesh generators;
  RNG-relaxed Delaunay meshes)
- **Route:** B5
- **Owner:** b5-graphics
- **Date:** 2026-12-04
- **Status:** deep-dive (with one [MEASURED] probe that killed the "RNG supports it" form)
- **Maturity:** textbook for the RNG / Gabriel / k-NN containment; research-frontier for the
  safe-hook gate [LIT-UNVERIFIED for names and dates]
- **Modules:** `CAND`, `DECOMP`
- **Scores:** gain=2 match=4 scope=4 overhead=1 difficulty=2 maturity=4 novelty=2 cheap=4 → priority=+13
  (2+4+4+4+4−1−2). *Remark: this formula rewards cheapness; it over-rates a technique whose
  mechanism (candidate admission) is already closed on one line (`E4-RK-001`) — S2 must read §14
  before using the number.*
- **Sources:**
  - https://en.wikipedia.org/wiki/Nearest_neighbor_search — the Delaunay / union-of-nearest-ball
    characterisation and the pruning paragraph; the basis for the strict-RNG predicate and for its
    exactness argument.
  - https://en.wikipedia.org/wiki/Bounding_volume_hierarchy — "the time complexity can be reduced to
    logarithmic in the number of objects" by hierarchical culling: the claim a candidate index
    would need, and the one this profile ends up **not** making.

## 1. Origin problem and history

The relative neighbourhood graph (Toussaint), the Gabriel graph and the k-nearest-neighbour graph are
the classical "neighbourhood graphs"; mesh generators use their relaxed versions because a mesh
whose edges are RNG-relaxed keeps its Delaunay quality while removing slivers. The deep connection
that matters here is the **Delaunay = union of nearest-neighbour balls**: setting `B(v)` = the
ball of radius equal to the distance to the `k`-th nearest neighbour, an edge of the Delaunay
triangulation joins two sites whose expanded balls intersect; removing edges whose "edge area"
`|B(u,r) ∩ B(v,r)|` is large gives a neighbourhood graph that is Delaunay-time computable and that
contains the RNG [LIT-UNVERIFIED for the Delaunay/RNG containment theorem; the fetched NN-search
article supports the empty-ball characterisation, not the containment chain].
In the programme, the *queue* of unresolved LKH lines is the candidate-admission line
(`E4-RK-001`, `E4-AUX-001`, `E4-DU-001`); this profile asks whether a neighbourhood *graph family*
gives something those dual proxies did not: a **recall guarantee**.

## 2. Core mechanism and data structure

0. **Pool.** For each `u`, `knn(u,·)` (`m = 8`). A witness for candidate `(u,v)` has
   `M[u,w] < M[u,v]`, so if the matrix carries infinite self-distance (no self loops) the pool
   is exactly built by `argpartition(D, m+1, axis=1)[:, 1:m+1]`. Any `O(n²)` boolean test
   `D[knn][:, :, None] < c[None, None, :]` then genuinely *is* an `n`-row witness test.
1. **Strict RNG (metric only).** `{u,v} ∈ RNG(M)` iff no `w` has `M[u,w] < M[u,v]` and
   `M[v,w] < M[u,v]`. Exact construction: for `u`, m nearest neighbours `knn(u,·)` (`m = 8`);
   a witness for candidate `v` has `M[u,w] < M[u,v]`, so it is inside `u`'s own ball; the test
   `M[knn(u,j)][x] < M[u][knn(u,j)] and M[u][x] < M[u][knn(u,j)]` for any `x` on the `n` row
   is therefore exact. Cost `O(n·m·n)` dense, but vectorised `n×m×n` booleans (the probe's 4th bug:
   it first used an `m×m` argument-matrix reduction that is correct only for pairs `(knn(0,i),
   knn(0,j))`, and produced empty RNGs on all three instances; fixed by looping over the `m` slots).
2. **Safe-hook gate** (the bordered version of the RNG predicate): `B(u,ϑ)` = the ball with
   ratio parameter `ϑ ∈ [1, (1+√2)/2]`, centred at `u`, radius `ϑ·dist(u, π(u))` where `π(u)` is
   `u`'s nearest neighbour. `{u,v} ∈ F` iff `B(u,ϑ) ∩ B(v,ϑ) = ∅` **and** `B(v,ϑ) ∩ C_{u,v} = ∅`,
   where `C_{u,v} = B(u,c) ∩ B(v,c)` is the **lens** (the length-`c` neighbourhood *of both* `u`
   and `v`). Keyword: **safe** (the witness is visible from a site whose own ratio satisfies
   the inequality, rather than an arbitrary point).
3. **Delone-dual hierarchy** `F_stop` / `F_k` (1) with `stop = (1+1/√2)/2`: `B(u,ϑ)` and
   `B(u,ϑ(1−4ε)) ∩ B(v,ϑ(1−4ε))`; the literature gives eight mergeable variants; the top level
   is Delaunay, the bottom `F_k`, all in `O(n log n + |F|)` per level.
4. **Duque graph** (the 2-D analogue of the 1-D construction in unit-disk graphs): for `u`, the
   `k` angular-rank neighbours on each side of `u` in the sorted (angle, distance) list; union
   over `u`, undirected.
5. **Instance.** The sets are used as (a) an exact candidate index for a subproblem (they are
   *the same object as a filter* in the atlas of K6-B5-002) or (b) a monotone family for a
   `CONTIG` block.

## 3. Why it wins

A *guaranteed* candidate index is the only form of candidate work that is not already closed
(`E4-RK-001`: static re-ranking saturates; `E4-DU-001`: no dual proxy beats distance ranking).
The RNG guarantees only *self-oriented* quality: for `{u,v} ∈ RNG`, both ends keep a neighbour at
least as cheap inside the lens, so a tour containing `uv` is "locally protected" there. The useful
case is the contrapositive: an edge **not** in the RNG has a witness `w` with `M[u,w] < M[u,v]` and
`M[v,w] < M[u,v]`, i.e. a **replacement certificate** at both ends: `{u,v}` can be safely deleted
from a relaxed bound or from a restricted search (it is dominated at both ends by `w`).
[R] That is the mechanism worth exporting: *signed* neighbours (in/out of the RNG plus witness),
not a larger candidate list.

What it does not give: a guarantee that the optimal tour lies in the RNG. Measured
[MEASURED]: recall 1 168/1 400 = 0.834 on `fl1400` (`G_10` recall 0.99). The RNG is a *deletion*
certificate, not a *containment* structure — and every RNG edge is admitted by the gate
(1 000/1 000 sampled), which is what makes it usable as a conservative one-directional fact.

## 4. Complexity

|n|strict RNG|time (probe, incl. 3 instances)|`G_10`|
|---|---|---|---|
|1 291|1 801|1.3 s|7 313|
|1 400|2 183|2.2 s|8 237|
|1 655|2 377|2.2 s|9 456|

`|RNG| - n` is far from `0`: the RNG is *not* a sparse graph on point sets (`~1.5` edges per
node). Memory small; the dense `n×n` cost-mask used by the witness tests dominates. The probe
computes the strict RNG in `O(n·m·n)` vectorised float comparisons over boolean matrices, and its
*exactness among the 8-nearest pool* follows because every witness `w` has `M[u,w] < M[u,v]`.

## 5. Implementations

The probe (`rng_matrix`, `rng_exact`, `rng_bruteforce_check` in `tsp/routes/r6_b5/b5_probe.py`,
this route) is ours. k-d queries go through `scipy.spatial.cKDTree`; [LIT] the SciPy 1.18 manual
documents `cKDTree` (build from `n×m` points, `query`/`query_ball_point`/`query_pairs`,
"kd-tree for quick nearest-neighbor lookup", sliding-midpoint rule), which is the only
implementation used to obtain the `α`-NN and Duque sets and the gate's witness candidate lists.
SciPy is used as installed in `.venv` per `RESEARCH_STATE_ROUND6.md`; its own licence file was
not fetched this session, so no licence statement is made for it. Repository and licence sources
relevant to this *technique family* that WERE fetched:
https://github.com/libigl/libigl (repository page: "Simple MPL-2.0-licensed C++ geometry
processing library") and https://raw.githubusercontent.com/libigl/libigl/main/LICENSE.MPL2
(Mozilla Public License 2.0 text, file-level copyleft) — libigl is the reference open
implementation of the neighbourhood-graph family and is MPL-2.0, not GPL, so it is safe to
vendor; it was **not** vendored or read at source level this session. The safe-hook and Delone-dual
families have no implementation in this repository and were not vendored. [LIT-UNVERIFIED] the
Diaz–Grote "safe-cones / safe-hooks" material in CGAL is distributed as part of CGAL (LGPL /
GPL dual, depending on package); this was not fetched, so it is not a licence statement.

## 6. Preconditions and known limitations

- Strict RNG needs the triangle inequality? No: the definition is for any symmetric metric.
  TSPLIB `ATT` is not a metric (its formula rounds); `EUC_2D`/`CEIL_2D` are metrics on their
  rounded matrices. Use `M` as stored.
- The exactness of the `m = 8` pool **fails** if a witness is not in the pool; a witness has
  `M[u,w] < M[u,v]`, and `M[u,v]` among the 8 nearest means `w` is among the 8 nearest — so any
  candidate whose own cost is not among the 8 nearest of either end cannot be witnessed inside
  the pool. To be exact over *all* pairs, use `m = n`, i.e. `O(n²)` per node. The probe used `m = 8`
  **only to test pool-8 membership**; claim and test must be read together.
- The hierarchy's `O(n log n)` Delaunay construction is not written and not tested; only the
  strict-RNG (metric-only) part is.

## 7. TSP sub-problem match

`CAND`: addition/superset of a candidate list, with a witness certificate for exclusion.
`DECOMP`: RNG as a partition seed (K6-B5-001 §7).

## 8. Transfer: `whole` for the strict RNG (metric-only), `mechanism` for the safe-hook gates

Whole for the strict RNG: the predicate, the pool construction and the witness are metric-only.
Mechanism for the gate family: the *witnessed-exclusion* pattern, not the Delaunay structure.

## 9. Target instance families

All (the strict RNG is metric-only). Recall loss is predicted to be smallest on clustered
instances (K6-B5-001 §11) and largest on uniform.

## 10. Integration with LKH or our stack

A standalone `tsp/features/` or `tsp/mathtools/nbr.py` that emits `RNG ⊆ knn` pairs; consumed by:
the atlas stage (K6-B5-002), a `SUBSOLVE` subgraph restriction, and **not** by LKH's candidate
admission (closed, `E4-RK-001`). Any use as a candidate index needs a *guaranteed-recall*
argument, which §3 shows the RNG does not provide.

## 11. Expected gain and its source

[HYP] "Superset candidate sets keep ≥ 98 % of the retained optimal edges of `G_10` at 1.2× the
edges" — but `G_10` already has 99 % of the LP-retained optimal edges (measured: tour recall
0.99, 0.99, 0.98), so the expected *gain* is 0. The honest prediction: **no measurable gain as a
candidate index**; the gain (if any) lies in the candidate index of *decomposition* (blocks),
where the block's interior edges need not be good.

## 12. Expected cost

`O(n·m)` for the pool, plus `O(|RNG|)`; measured ≈ 2 s at n = 1 400 with a dense mask (probe).

## 13. Minimal falsifiable experiment

**Already run** (probe, dev `fl1400`, `d1655`, `d1291`; 6.2 s, 294 MB):
- RNG-only tour recall on `fl1400`: 1 168 / 1 400 = 0.834 → the "RNG supports it" hypothesis is
  **refuted** for `fl1400`.
- RNG admission soundness: 1 000/1 000 sampled RNG edges accepted by the gate.
The candidate-index question is answered **negative**; the certification question remains open and
belongs in H6-B5-002 (atlas), not here.

## 14. Prior TSP attempts

Searched: "RNG", "Gabriel", "relative neighbourhood", "2-NN", "k-NN candidate", "quadrant".
Records: `E4-DU-001` (distance rank is the best proxy; 8-NN ball 74–98 % of LKH's list) — **the
same line**, and this profile's measurement agrees with it (RNG recall < `G_10` recall). The classic
"tour of a set of points is a subgraph of the Delaunay triangulation" is **false** for Euclidean
TSP (a near-optimal tour edge can be outside Delaunay in tight instances) and we do not use it.

## 15. Risks and kill criteria

1. **Already closed line** — candidate admission is closed (`E4-RK-001`); kill any candidate-index
   experiment that does not add a *certificate*.
2. **Recall cliff** — if RNG recall falls below 0.85 on 2 of 3 instances (it is 0.83 on `fl1400`),
   the RNG cannot be the outer candidate set; kill the RNG-as-candidate reading (done).
3. **Cost** — the dense-mask RNG costs 2 s at n = 1 400; at n = 5 000 it is `n²` memory (200 MB at
   the charter cap) and ≥ 10 s; kill if the sparse (k-d-tree / ball-tree) construction is not
   ≤ 0.1 s at n = 5 000 (it must be, by the literature's Delaunay bound; this is a should-check).

## Cross-links

- Hypotheses: `H6-B5-002` (atlas; the RNG is one level of it), `H6-B5-003` (feature locking;
  the RNG badge is *not* used there).
- Uses the probe `tsp/routes/r6_b5/b5_probe.py`; the measurement is cited from
  `research/routes/B5/REPORT.md` and `tsp/routes/r6_b5/data/b5_probe.json` (git-ignored raw,
  table in the REPORT).
- Related closed: `E4-RK-001`, `E4-DU-001`.
