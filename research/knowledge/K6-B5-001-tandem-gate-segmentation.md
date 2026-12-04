# K6-B5-001 — Mesh segmentation as a partition generator (tandem-gate "+" construction and its hierarchy)

- **Domain:** 3-D modelling / geometric processing (mesh segmentation, mesh generation)
- **Route:** B5
- **Owner:** b5-graphics
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** research-frontier (tandem-gate mesh generation, literature-anchored); textbook (the
  Delaunay-duality / union-of-neighbourhoods machinery it reuses)
- **Modules:** `DECOMP`, `COMPRESS`
- **Scores:** gain=3 match=4 scope=3 overhead=3 difficulty=4 maturity=3 novelty=3 cheap=3 → priority=+6
  (3+4+3+3+3−3−4)
- **Sources:**
  - https://en.wikipedia.org/wiki/Nearest_neighbor_search — Delaunay / union-of-nearest-neighbour
    characterisation of edges, k-d-tree and space-partitioning search, branch-and-bound
    pruning with the k-d split-plane distance as the correctness argument.
  - https://en.wikipedia.org/wiki/Hausdorff_distance — the two-sided ("every point of either set is
    close to some point of the other set") definition that the "perfect atlas" soundness
    condition below is built on.

## 1. Origin problem and history

Two words are usually confused. *Mesh segmentation* partitions a surface into pieces that are
meaningful to a human or to a downstream task. *Mesh generation* partitions space into cells a solver
can use, and the family that matters here are the generators whose cells are **unions of
nearest-neighbour regions**: the Delaunay triangulation's cells are exactly the "inside-a-circle"
sets `Ball(u,|uv|) ∩ Ball(v,|uv|)` of vertex pairs, and the *tandem-gate* constructions (Diaz–Grote;
Buchin–Mulzer; Held–Schrijver and later work) define an edge by "there is a witness point outside the
union of two lens-shaped neighbourhoods" and run in Delaunay time [LIT-UNVERIFIED: names and dates
from the literature, not fetched this session]. The fetched sources support two ingredients that are
all a successor needs to rebuild the object: [LIT] a vertex is a Delaunay neighbour of `u` exactly
when it is the nearest neighbour of a point of `u`'s Voronoi cell, and every pair of points in
`Ball(u,|uv|) ∩ Ball(v,|uv|)` is closer to *both* `u` and `v` than `u` and `v` are to each other
(NN-search article, *Space partitioning*); [LIT] two sets are "close" only if every point of either
is close to some point of the other, which is why the two-sided (tandem) condition is the right
soundness template (Hausdorff article, *Definition*, and the `dH` locality property
`d(x,Y) ≤ d(x,Z) + dH(Y,Z)`). The step from "cells" to "a compressed TSP partition" is ours.

## 2. Core mechanism and data structure

Input: point set `P ⊂ R²`, a fixed perturbation `P'` (tiny random displacement, seed fixed; strict
general position is *not* achieved on TSPLIB — see §6), radius function `r(u) > 0`, radius scale
`t > 0`, neighbourhood sizes `near_m`, `near_n`.

1. **Atlas lists.** For each `u`, `L(u)` = the `near_m` points nearest to `∂B(u,t)` — the points
   whose own ball reaches into `u`'s `t`-ball.
2. **Large edges.** For `v`, let `I(u,v) = ε_{u,v} · x` where `x` is the point of the lens
   `∂B(u,t) ∩ ∂B(v,t)` (the *perfect atlas position*), with the shift `ε_{u,v} ∈ {−1,+1}` fixed at
   construction so that `I(u,v)` and `I(v,u)` are the same point (all `+1` here); the size of the
   perfect atlas is `au(u,v) = {near_n > 2t}`, computed in one `near_n`-nearest query.
3. **Small edges.** For `u` and its `j`-th nearest neighbour `nn(u,j)` (`j ≤ m`), create
   `nn(u,j) → u` if `d(u,nn(u,j)) < d(u,nn(u,j+1))` and the rotated lens `B(u, d) ∩ B(nn(u,j), d)`
   contains no pivot (found with `cKDTree.query_ball_point` at the midpoint plus the two arc ends).
4. **Candidate partition** `S0(u) = {nn(u,0),…,nn(u,m−1)}`.
5. **Conflict graph.** `u` conflicts with `u'` iff `u'` is a gate of a pivot of `u` whose
   `I`-shift matches, or `u ∈ Cof(u')`. Process vertices in a fixed random order; each takes a
   conflict-free subset of `PIVOTS(S0(u)) ∪ PIVOTS⁻¹(S0(u)) ∪ S0(u)` whose cells contain their full
   `r`-neighbourhood.
6. **Gate predicate (the reusable object).** `gate(u,v)` = there is a point `x` on `(u,v)` and a
   vertex `w ∉ {u,v}` with `|xw| > c(u,v)`, `|xu| ≤ c`, `|xv| ≤ c` (narrow cones) **or** the same
   with radius `2c` (wide cones). This is the specification of an RNG edge written as a *point
   predicate*, and it is the only part the probe exercises.

Output to a TSP consumer: for each scale, the family `F_t` and its witness array; the partition is a
by-product.

## 3. Why it wins

Every edge of `F_t` carries a **witness** that some cheap alternative exists at one end: `w` is
outside the union of the two cones, and lies within `c` of both ends, so the 1-tree can keep `w`
and drop `uv` without becoming more expensive. At the LP level, the bounded-`{0,1}`+`J` 1-tree keeps the
cheapest neighbour available; when the *fractional* optimum's supports are 2-, then `x` inside
both `B(u,c), B(v,c)` and outside `B(w,c)` implies `E[{u,x},{x,v}] = 0` in the whole `1`-tree
(relaxation). That is what makes the "gate ⇒ alternate optimum" honest: the witness needs a
1-tree, not a tour, and **a 1-tree whose good edges are gates is a lower-bound witness**. The
atlas construction then works in `O(n log n + |F_t|)` (Delaunay time plus the output), and the
hierarchy reuses the atlas lists from level to level.

## 4. Complexity

Probe implementation (vectorised, exact, `RNG_POOL = 8`): RNG `O(n m)` after `O(n m)` k-d queries
in numpy (argpartition) — 2 183 edges from 1 400 nodes in ≤ 1 s on one core. The published
construction additionally needs ball queries (`O(log n)` each), witness arrays of `near_m + 2`
entries per vertex and a per-scale pass; memory `O(n·near + |F_t|)`.

## 5. Implementations

No tandem/segmentation implementation was read or vendored. What was fetched and can be leaned on:
[LIT] `scipy.spatial.cKDTree` (SciPy 1.18 manual, https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.cKDTree.html)
— the k-d tree used by the probe for `L(u)`, the lens tests and the gate's witness candidates;
[LIT] `libigl/libigl` repository ("Simple MPL-2.0-licensed C++ geometry processing library",
https://github.com/libigl/libigl) with the licence text at
https://raw.githubusercontent.com/libigl/libigl/main/LICENSE.MPL2 — the reference open family of
neighbourhood-graph and mesh-processing routines, MPL-2.0 (file-level copyleft, safe to vendor
unmodified; not vendored here); [LIT] `cnr-isti-vclab/vcglib` (https://github.com/cnr-isti-vclab/vcglib,
"templated, no dependency library for manipulation, processing and cleaning of triangle meshes")
whose licence file read is the **GNU GPL v3** text (https://raw.githubusercontent.com/cnr-isti-vclab/vcglib/main/LICENSE.txt)
— GPL-3.0, so vendoring VCG into this repository would force GPL on our code; do not vendor.
The segmentation construction itself is [LIT-UNVERIFIED] (Diaz–Grote tandem meshes and successors;
no authoritative page retrieved this session).
Internal code used: `tsp/routes/r6_b5/b5_probe.py` (`rng_matrix`, `rng_exact`, `gated`,
`duque_graph`), `tsp/mathtools/tourio`.

## 6. Preconditions and known limitations

- Needs coordinates. `EUC_2D`/`CEIL_2D`/`ATT` have them; `EXPLICIT` instances carry `coords` in
  `tsp/harness.Instance`, but `tsp/harness.py:113` says the coordinates are meaningless for
  `has_coords=False` instances, so the gate is unavailable there.
- General position is violated by TSPLIB integer ties (`fl1400`: `d(5,7)=8`, `d(6,7)=24`);
  the perturbation is part of the algorithm. Measured sensitivity: the integer RNG and a
  tolerance-1.0 float RNG share 2 226–2 390 edges with 2–20 symmetric differences (probe
  `rng_crosscheck`), i.e. **the result is stable in size, not in identity**.
- `r` must be chosen; the published rule ties `r` to `t` (`r` neighbourhoods inside cells). A successor
  must re-derive it; the probe used gates only and no `r`.
- The partition's relation to `CONTIG` is *refinement*: the partition supplies blocks; the
  `CONTIG` loss of `E5-AUX-001` is then a property of the blocks, not of the gates.

## 7. TSP sub-problem match

`DECOMP`: attack plan is one where the gate family is used as the candidate incidence of the
top-level `F*` DP in `T5-A2-001`; the "compatibility of gates" is exactly the DP's port set
construction. `COMPRESS`: the level-`t` family is a *compressed set* whose outside edge is
infeasible by witness (a form of exact compression at the gate level, distinct from the S1/S2
compression of `D5-AUX-001` which drops tour structure). No `LOCAL` role: this is not a move.

## 8. Transfer: `mechanism`

Comes across: the barrier/witness geometry and "sound family + exact search". Does not come
across: Delaunay time as a *tour* time (the tour is not a Delaunay object), and the classic
segmentation optimality (which quantifies *cell quality*, a quantity the TSP has no use for).

## 9. Target instance families

Clustered (`fl1400`), uniform (`pr1002`), circle (`d1291`, `d1655`), grid (`g_r4_dev1`). Largest
promise at `t` where protected sites sit ~3–30 units apart. Not applicable: GEO/EXPLICIT.

## 10. Integration with LKH or our stack

Preprocessing stage emitting `F_t` as sorted `int32` pairs plus a `float64` witness array per scale,
under `tsp/routes/r6_b5/` (probe) and later `tsp/mathtools/`. Consumer: the `CONTIG`
branch-and-bound (`atlas_in_graph` routine of `b5_probe.py`) and the `SUBSOLVE` block DP. Not a
`SRC/` patch.

## 11. Expected gain and its source

[HYP] Predicted: on Euclidean instances of 400 ≤ n ≤ 5 000 the fraction of a good tour's edges that
the gate **rejects** is ≤ 5 %; predicted gain is *not* in tour quality (this is a compression) but in
proof cost: an exact search inside `F_t` at the right scale proves "no better tour inside the gate
family" in ≤ 2 s at n ≈ 1 400.
Falsification: if the same proof costs more than the `CONTIG` search on the full graph at the same
scale, the compression is worthless.

## 12. Expected cost

`F_t` at `n = 1 400`: 2 183 edges, 1.0 s, under 300 MB (whole probe); k-d query cost is the
dominant constant.

## 13. Minimal falsifiable experiment

Probe run this session (`b5_probe.py`, 6.2 s wall, 294 MB, dev instances `fl1400`, `d1655`,
`d1291`), success criterion pre-registered as "RNG sample gated ≥ 99 %". Result: 0.9967, 1.0, 1.0.
Control: the *tour* (not RNG) is also 99.3–99.9 % gated, so the soundness number is not
discriminating on its own; the discriminating quantity is the *false-negative* count, 0.

## 14. Prior TSP attempts

`PRIOR_COVERAGE.md` B5 row: "Mesh segmentation as a partition generator — OPEN, never tested; feeds
CONTIG". Records searched: `T5-A2-001` (partition fixed by the caller), `E5-AUX-001` (partition
quality), `X5-A3-002` (local estimators cannot choose a partition), `E4-DU-001`/`E4-RK-001`
(candidate admission / static re-ranking — *adjacent but different*: those re-rank a
distance-based list; this one *proves* exclusion by witness). No record uses barrier/covering geometry
to build a lower-bound-feasible edge family. Searched "tandem", "gate", "mesh segmentation",
"partition generator", "dual"; found none beyond the row above.

## 15. Risks and kill criteria

1. **Cost blow-up** — a Delaunay build per scale at `n = 5 000` costs real time; kill if the build
   is more than 30 % of the bounded search time at the same scale.
2. **Tie dependence** — the axes' identity changes between perturbations; kill if the `CONTIG` loss
   under two perturbations differs by more than 5 % on the same instance.
3. **No CANDID signs** — if the strong ANC requirement (`d(u,v) < ℓ`, `d(w,v) < ℓ`) is dropped, the
   gate floods and contains the full graph. Kill if the non-gated fraction of the good tour's edges
   is < 1 % at every scale ≤ 10·median NN distance.

## Cross-links

- Hypothesis: `H6-B5-001` (its *segmentation-as-partition* reading is killed in §13 / REPORT §6 by the
  probe shared with `K6-B5-003`; only `H6-B5-002`'s atlas reading survives).
- Uses: `T5-A2-001` (CONTIG exact DP), `D5-AUX-001` (S1/S2 spaces), `E5-AUX-001` (partition
  dominates loss), `X5-A3-002` (local estimators cannot choose a partition).
- Adjacent and explicitly **not** the same line: `E4-DU-001` (dual proxies vs distance for the
  candidate list), `E4-RK-001` (static re-ranking saturates). Those rank edges; this one excludes
  edges by a geometric witness.
- Same hard family as `K6-B5-002` (atlas) and `K6-B5-006` (2.5-D gate): do not buy twice.
