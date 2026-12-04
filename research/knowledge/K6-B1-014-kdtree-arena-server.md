# K6-B1-014 — k-d tree / bounding-volume hierarchy as an exact branch-and-bound arena server for LK moves

- **Domain:** computational geometry / computer graphics-adjacent (spatial acceleration structures)
- **Route:** B1 (cross-ref B5 for BVH construction quality)
- **Owner:** b1-geometry
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** LOCAL, BUDGET
- **Scores:** gain=2 match=4 scope=5 overhead=2 difficulty=3 maturity=4 novelty=3 cheap=3 → priority=2+4+4+3+3−2−3=+11
- **Sources:**
  - https://en.wikipedia.org/wiki/K-d_tree — splitting rules, median-of-rectangle, invariant, worst cases, lifecycle O(log n) average.
  - https://doc.cgal.org/latest/Spatial_searching/index.html — sliding-midpoint splitter; approximate k-NN with (1+ε) guarantee; incremental neighbour search (k+1-th without recomputation); orthogonal distance update `rd_hi = rd_p − dists_lo[cd]² + (cv − q[cd])²`.
  - https://en.wikipedia.org/wiki/Z-order_curve — linear quadtree built from sorted order (alternative build).

## 1. Origin problem and history
k-d trees are the workhorse exact/approximate neighbour index [LIT]. In TSP they
appear historically as the "neighbour list" acceleration for 2-opt candidate
generation. [LIT-UNVERIFIED]

## 2. Core mechanism and data structure
Balanced binary BSP with median-of-longest-side splits and a sliding rule to avoid
degenerate nodes [LIT]; each node stores a bounding rectangle. Node-level *exact*
bounds: `min_distance_to_rectangle` and `max_distance_to_rectangle` [LIT-featured in
the CGAL example code read this session] give, for any query point q and node N,
lower and upper bounds on the distance to any point in N. **The TSP use is these
bounds as pruning for an LK move's gain test**: a move that removes edge (a,b) and
adds (a,c) has gain ≥ 0 only if |ac| < |ab|, so all candidate partners c must lie in
the ball B(a, |ab|). A BVH prune visits only the nodes intersecting that ball, so
enumerating *all* improving single-edge replacements is O(bucket_size × nodes_hit),
not O(n).

The upgrade over a plain candidate list: LKH's candidate set is a *truncated* list;
an exact ball enumeration is *complete* for single-edge gain, so the remaining
incompleteness is purely the multi-edge gain coupling (3-opt, LK depth).

## 3. Why it wins
The invariant is the **ball containment** property: |ac| < |ab| ⇔ c ∈ int B(a,|ab|),
exactly. No approximation is needed; the index just turns a linear scan into a
range query. This is true for every metric, so the technique survives on everything
except EXPLICIT no-coords matrices.

## 4. Complexity
Build O(n log n) (median splits) or O(n) after a sort [LIT]. Query O(log n + k) with
k = points in ball; the constant matters: at uniform density the ball of radius d1(a)
contains ≈ 6.75 points — so k is small — but on clustered data a ball around an
in-cluster point can contain a large fraction of the instance, and range pruning
has no way to skip that. Space O(n).

## 5. Implementations
CGAL `Kd_tree` / `Orthogonal_incremental_neighbor_search` (GPL per the package
overview page fetched this session); scipy `cKDTree`; LKH's own
`nearest-neighbour` candidate generator already computes a fixed-length ball.

## 6. Preconditions and known limitations
- **Complete ball enumeration is complete only for single-edge gain.** LKH's gains
  are accumulated over multiple sequential exchanges; the ball bound does not carry.
- Clustered instances break density assumptions (see §4).
- Dynamic k-d trees degrade under insert/delete sequences [LIT].
- Metrics: ATT is `sqrt((dx²+dy²)/10)` — a scaled Euclidean, fine; GEO is spherical
  — a k-d tree on lat/lon is wrong near poles; CEIL_2D is fine.

## 7. TSP sub-problem match
**LOCAL** — exact enumeration of improving 1-exchanges within a ball.
**BUDGET** — the number of nodes visited is a natural per-move work cap.

## 8. Transfer: mechanism
`mechanism`. 

## 9. Target instance families
Uniform and mixed (best); clustered (density blow-up); GEO (excluded without a
3-D embedding).

## 10. Integration with LKH or our stack
The decisive fact from the prior record: LKH's `LinKernighan.c` reactivates
**all** nodes after each tour improvement (`PRIOR_COVERAGE.md` §B7: "Round-4
handoff; `LinKernighan.c:60-70` reactivates all nodes"), and incremental trial cost
across trials is the programme's **highest-value untested lever**. A k-d tree does
not fix that, but it *bounds* it: with a ball query, "reactivate all nodes" becomes
"reactivate nodes within the ball", an O(k) change rather than O(n).

## 11. Expected gain and its source
`[HYP]` Cheaper trials: predicted 5–15 % more trials/second at n ≥ 20k if reactivation
is a measurable share of trial time; falsified if trial-time profiling shows
reactivation < 5 %. No tour-quality claim.

## 12. Expected cost
Build < 0.3 s at 50k (C); Python 1–2 s at 5k. Per query ~log n node tests plus k.

## 13. Minimal falsifiable experiment
Instances: u5k, c5k (dev). Profile only (instrument the r4-src build's per-trial
CSV to attribute time to reactivation vs. move search). Pre-registered: the
mechanism is worth implementing iff reactivation ≥ 10 % of trial time on ≥ 1
instance. Cost: one instrumented 60-s run per instance, single process, ≈ 4
CPU-min. This is a *profile*, not a timing comparison between algorithms.

## 14. Prior TSP attempts
- Candidate admission saturated at k ≥ 5 (`E4-RK-001`, `E4-AUX-001`) — this profile
  is *not* about admission; it is about exact enumeration outside any truncated
  list, which that line never tested.
- `CANDIDATE_SET_TYPE=NEAREST-NEIGHBOR` is the ball special case with fixed k — the
  closed line.
- LKH's `dont-look` bits are the closest structural analogue; per the prior coverage,
  they are *not* carried across trials. [DOMAIN]

## 15. Risks and kill criteria
1. **Reactivation is cheap** — if the profile says < 5 %, stop (§13).
2. **Ball enumeration is dominated by LKH's α+gains** — α nearness encodes the same
   ball bound with a better multi-edge gain, so single-edge exactness may be
   already implicit; this must be argued, not assumed.
3. **Clustered blow-up** — the ball query degenerates to a linear scan; measure k on
   c5k before promising anything.
