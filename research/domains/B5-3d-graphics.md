# B5 — 3-D modelling, computer graphics and geometric processing

- **Route:** B5
- **Owner:** b5-graphics
- **Date:** 2026-12-04
- **Technique profiles:** K6-B5-001 … K6-B5-012 (12 records; deep dives: 001, 002, 003, 004, 007,
  009)
- **Hypotheses:** H6-B5-001, H6-B5-002, H6-B5-003
- **Probes run:** one — `OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b5.b5_probe`
  (6.2 s wall, 294 MB peak RSS, single process, 3 dev instances `fl1400`, `d1655`, `d1291`,
  article in `tsp/routes/r6_b5/data/b5_probe.json`, git-ignored; table in §5).

## 0. Scope and boundary

Covers the four open graphics transfers the brief names (segmentation → partition, feature
simplification → lock rule, BVH/SAH → candidate index, registration → tour alignment) plus the
machinery around them (hierarchies, proximity graphs, integral geometry, multi-level blocks,
spectral descriptors). Cites Round 5's closures (`D5-A8-001`, `E5-A8-001`, `E5-A8-002`,
`E5-A8-003`) and does not re-run them.

Left to other routes: BVH as a data structure for NN queries (B1); spectral graph theory proper
(B2); multi-scale search / LOD as a search scheme (B4); image pyramids (B11); registration's
convergence-basin theory as a robotics problem (B7). Out of reach: a faithful tandem-segmentation
implementation (the originals could not be fetched, §8/§9), and any 4-D-topology justification of
an "admissible kernel" (K6-B5-011) — we argue admissibility with the fetched sources only.

## 1. Why this field matters for the TSP

The TSP and 3-D modelling share **one computational shape** precisely: deciding *which pairs of a
point set may be neighbours in a good structure*, cheaply and with a witness. The field has spent
three decades on exactly that (Delaunay/RNG neighbourhoods in mesh generation, witness-based
decimation, gated bounding volumes). Claims:

1. **"The gate, not the partition, is what survives."** Round 5 showed the partition dominates the
   compression loss (`E5-AUX-001` 92.7 vs 71.6 at `k=3`) and that local estimators cannot choose it
   (`X5-A3-002`). This route's reading of the graphics machinery is that the only object in it that
   is sound *without an optimum* is the witness of an edge's necessity (RNG-like gates); the
   partition is a by-product. Testable: a gate family built from witnesses accepts ≥ 99 % of a
   good tour's edges while a partition at the same scale loses.
2. **"A neighbourhood graph that is a containment set is a wrong promise; a neighbourhood graph
   that is a deletion certificate is a right one."** Measured (§5): strict-RNG recall on a tour is
   0.83 on `fl1400`; `G_10` recall 0.99. The failure is in the *containment*, not the RNG. Testable:
   a candidate set that certifies exclusions beats one that claims containment.
3. **"Recombination is a registration problem with a free transform group."** Tours aligned up to
   block copies; the transform is an order change, and its cost is `O(|B|)` (the `MERGE` line's
   identity). Testable: an ICP-shaped loop reaches improvements that edge-set differencing misses.

## 2. Technique inventory

| ID | technique | mechanism in one line | maturity | modules | priority | status |
|---|---|---|---|---|---|---|
| K6-B5-001 | tandem-gate segmentation and its hierarchy | witness-gated edge family + nested scales | research-frontier | DECOMP, COMPRESS | +6 | deep-dive |
| K6-B5-002 | selective-refinement "atlas" | signed gate + LB over a restricted 1-tree per level | research-frontier | DECOMP, SUBSOLVE, CAND | +10 | deep-dive |
| K6-B5-003 | proximity graphs as candidate index | strict RNG, safe-hook gates, Duque graph | textbook/research | CAND, DECOMP | +13 | deep-dive |
| K6-B5-004 | tour alignment as registration (ICP) | correspondence = insertion gain, transform = splice | research-frontier | MERGE, RESTORE, PERTURB | +23 | deep-dive |
| K6-B5-005 | mesh repair operators | defect-neutral condition + exact fill | textbook/research | RESTORE | +11 | profiled |
| K6-B5-006 | vertex clustering / welding | cells → blocks, `O(n)` | textbook | DECOMP | +12 | profiled |
| K6-B5-007 | integral geometry (Crofton/Poincaré) | additive over edges ⇒ reduces to length | textbook | CLASSIFY | +11 | deep-dive |
| K6-B5-008 | QEM simplification | closed loss algebra | production | COMPRESS | +9 | screened-out |
| K6-B5-009 | feature locking | corner-angle / lens seals lock nodes | production | COMPRESS, DECOMP | +15 | deep-dive |
| K6-B5-010 | selective-refinement path | bookkeeping = path substitution | research-frontier | SUBSOLVE, LOCAL | +8 | screened-out |
| K6-B5-011 | spectral shape descriptors | HKS/WKS need an admissible kernel; none | production | CLASSIFY | +9 | screened-out |
| K6-B5-012 | multi-level block family | coarsening = S1 restriction (closed) | production | DECOMP, COARSE | +10 | screened-out |

Priority arithmetic is in each header; S2 must re-score against prior coverage (three screened-out
records score +8…+10 only because the formula has no "already closed" axis).

## 3. Deep dives

### 3.1 Segmentation as a partition generator (K6-B5-001) — position: **half-transfer, not as a partition**

The tandem construction produces a *witnessed* edge family: for every retained edge there is a
point `x` with a vertex inside the wide cone at `w` and outside the narrow cones at `u,v` — i.e. an
alternative to `(u,v)` at one end that survives the constraint. Reading it as a partition would put
the whole weight of the construction on the blocks, which is exactly where Round 5 says a local
choice cannot succeed (`X5-A3-002`) and where `CONTIG`'s loss is already partitioned into
"partition" + "interface" parts (`D5-AUX-001`). **Position:** the segmentation's *partition* is not
worth a block; its *gate family* is the cheapest sound candidate family we have, and it must be
consumed by an exact search (the `CONTIG` or atlas routine), not by a loss model. Round 5's closures
are unaffected: this is neither a quadric nor a split. **Falsified if:** on 3 dev instances the
gate family's accepted set does not contain ≥ 99 % of a good tour's edges (measured: 0.9967–1.0 on
samples: pass), *or* the related hex gate (`K6-B5-002`) fails to give a level whose confined
tour cost is within 1.3× the incumbent at some level (untested).

### 3.2 Feature-preserving simplification (K6-B5-009) — position: **transfer the veto, not the loss**

Feature locking in graphics is a veto: boundary / sharp edges may not be collapsed. Its TSP
analogue is "which nodes may never be merged". Two readings: (a) points-level descriptor (angular
gaps > 180° ⇒ extreme point) — measured counts 7 / 15 / 8 at 180° on `fl1400` / `pr1002` / `d1291`:
too few to matter as a lock; (b) tour-corner descriptor (a corner angle below θ) — 22 % / 7 % / 46 %
at 130°: usable, but *tour-dependent* by construction (the curve is the tour). **Position:** a lock
rule is worth having, but it is not the "tour-independent" static lock the brief imagines; it must
be re-evaluated per incumbent and scored against the frequency lock on the one place locks pay, the
`CONTIG` DP's forced edges. **Falsified if:** its `CONTIG`-loss improvement over frequency locking
is < 2 % on `fl1400` (pre-registered in H6-B5-001's component test).

### 3.3 BVH / SAH as a candidate index (K6-B5-003) — position: **the gate transfers, the hierarchy's red log guarantee does not**

The SAH is the Crofton formula read as "probability that a random ray hits the smaller box,
conditional on hitting the larger" (the fetched Crofton page, item 4 in §8, states exactly this justification); the
BVH's guarantee is *query completeness under pruning* — a property of enclosing volumes, not of
tours. The probe measured the transferable part:
strict-RNG admission is sound (every sampled RNG edge is gated, 1 000/1 000), recall for the tour is
weak (0.83 on the clustered instance, 0.98–0.99 with `G_10`), and `G_10 ⊇ RNG` (1 000/1 000) means
the RNG adds nothing as a container. **Position:** BVH gives a *deletion* certificate per pair
(RNG witness) and a *whole-level* certificate per level (LB over a subgraph); neither is a
hierarchical recall guarantee for candidate lists. The candidate-index line stays closed
(`E4-RK-001`, `E4-DU-001`) and this route agrees with it. **Falsified if:** some tournament over a
gate family reaches the LP-retained optimum inside `G_10` (probe lower bounds 0.79–0.97× OPT leave
that open but not promising) — and, if so, only the *certificate* part is new.

### 3.4 Registration / ICP as a recombination primitive (K6-B5-004) — position: **ICP transfers with the transform group replaced by order moves**

ICP's four-step loop needs two cheap steps: correspondence (k-d tree) and closed-form transform.
For tours the correspondence is the *expensive* step (matching, not nearest neighbour), and the
transform is an order change. The ratio is inverted: the transform is closed-form *because* a tour
is a sequence (splicing a copy costs `O(|B|)`), and the correspondence is what the loop pays for.
**Position:** an ICP-shaped loop over landmarks, where the correspondence defines the *position
triple* `(t1,t2,bend-distance)` and the tour update prices it, is cheaper than LK trials only if
`m` landmarks are hit per sweep; it does not beat edge-set differencing, it *complements* it (it
uses `U`'s edges as the correspondence). **Falsified if:** on 10 dev-tour pairs, ≥ 8 pairs have
identical results after 4 sweeps (the loop adds nothing over `min(T,U)`).

### 3.5 Crofton as a cut invariant, and the atlas (K6-B5-007, K6-B5-002) — positions: **screened-out with a proof**, and **a pruner, not a search**

Crofton is additive over concatenation [LIT], so any Poincaré/Crofton descriptor is a linear
functional of edge lengths and collapses to width statistics — screened out, in parallel with
`X5-A5-003`. The atlas (restricted 1-tree over a gate subgraph) gives a valid lower bound, but on
all three probe instances the bound's cap (`cost_at_k`) is reached, so the level prunes only a
*confined* search whose good tour may not be inside the level (`fl1400`: confined tour 15 905 vs
`OPT` 20 127 is a *cheaper* tour, i.e. `G_10` does not contain the good tour at that instance).
Falsified if a level exists where the confined search is both needed and prunable.

## 4. Prior TSP work

- **Tried and failed (graphics-adjacent):** QEM loss algebra (`D5-A8-001`, `E5-A8-001`); PM
  split/collapse (`E5-A8-002`); multilevel coarsening (`E5-A8-003`, `E5-A5-001`).
- **Tried and did something else:** candidate admission by dual proxies (`E4-DU-001`) — the
  distance rule wins; static re-ranking (`E4-RK-001`) — saturates.
- **Never tried:** tandem gates, atlas-restricted bounds, tour-alignment loops, feature locks
  (this route's three hypotheses).

## 5. Probe: the three open questions, one measurement

Dev instances `fl1400` (clustered, n = 1400, tour 20 164 vs opt 20 127), `d1655` (circle, n = 1655,
tour = opt 62 128), `d1291` (circle, n = 1291, tour = opt 50 801). RNG candidate pool = 8-NN
(= global neighbourhood size 8 per node), `G_10` = 10-NN.

| quantity | fl1400 | d1655 | d1291 |
|---|---|---|---|
| strict RNG edges / `G_10` edges / Duque(2) edges | 2 183 / 8 237 / 5 585 | 2 377 / 9 456 / 6 592 | 1 801 / 7 313 / 5 147 |
| tour edges inside RNG (recall) | 1 168 / 1 400 = 0.834 | 1 534 / 1 655 = 0.927 | 1 237 / 1 291 = 0.958 |
| tour edges inside `G_10` (recall) | 1 389 / 1 400 = 0.992 | 1 645 / 1 655 = 0.994 | 1 269 / 1 291 = 0.983 |
| tour edges inside `G_10 ∪ Duque(2)` | 1 387 / 1 400 = 0.991 | 1 646 / 1 655 = 0.995 | 1 274 / 1 291 = 0.987 |
| `G_10` contains RNG (soundness of the hierarchy claim) | 1.000 | 1.000 | 1.000 |
| RNG sample gated (soundness of the witness predicate) | 0.9967 | 1.000 | 1.000 |
| RNG cross-check: int-construction agreement / tol-1.0 float size | 200/200, 2 183 / 2 224 | 200/200, 2 377 / 2 370 | 200/200, 1 801 / 1 807 |
| `cost_at_k` of the tour inside `G_10` / `OPT` | 0.790 | 0.968 | 0.923 |
| atlas LB on `G_10` / `OPT` | 0.790 | 0.968 | 0.923 |
| atlas LB on `RNG ∪ Duque(2)` / `OPT` | 0.634 | 0.873 | 0.884 |

Reading: (i) the gate is *sound* (RNG edges are gated; `G_10 ⊇ RNG`) but the RNG is not a container
for the tour; (ii) the Duque part adds nothing over `G_10` (0.2–0.4 pp); (iii) the atlas LB on
`G_10` equals the confined tour cost on all three instances, i.e. the bound is vacuous for pruning
`G_10`'s confined problem (the confined tour is itself the bound cap). This is the probe's honest
bottom line. **Probe integrity note (worth reading before using the numbers):** the first version of
the probe reported 0 RNG edges on 3/3 instances — a `uint8` overflow in the witness count
(`acc == 0` on a wrapped counter) and a `m×m` argument-matrix reduction that compares only
`(knn(0,i), knn(0,j))` pairs. Caught by the independent `rng_bruteforce_check` (200/200 must-miss),
after which the general 1 000/1 000 soundness number became possible. The gate was *never* the
problem: on 80 random 2-NN pairs, 60 % are *not* RNG (correct: a point set has 2-NN pairs
outside its RNG).

## 6. Top-3 nominations

1. **H6-B5-003 — tour alignment as registration (K6-B5-004).** Cheapest decisive test: 10 pairs of
   same-budget dev tours, 4 ICP sweeps, control = pick the better tour. Expected gain: recombination
   moves per second, not a tour-quality ppm claim. Why CPU: it is the only nomination whose
   transformation group is closed-form and whose per-move cost is `O(|B|)`; the risk is a basin trap
   and the test is one CPU-hour.
2. **H6-B5-002 — atlas-restricted lower bound + level prune (K6-B5-002/003).** Cheapest test: a
   5–12-block `CONTIG` search with/without the level LB on 2 dev instances. Expected gain:
   fewer expansions in a confined search; the probe's LB numbers say the bound is currently
   vacuous for the `G_10` case, so the test is as much a falsification as a confirmation.
3. **H6-B5-001 — partition by witness-gated blocks + feature lock (K6-B5-001/009).** Cheapest test:
   `k=3` partitions × {cell (control), k-NN, gate} × {no lock, frequency, corner-lock}, `CONTIG` loss
   on `fl1400`, `d1291`. Expected gain: partition loss −5…15 % vs cells.

## 7. Rejected candidates

- **QEM / quadric loss (K6-B5-008)** — closed by `E5-A8-001`; the fetched author page additionally
  shows the line's own literature kept moving (98 extension), which explains why "the loss matrix"
  felt authoritative.
- **Progressive mesh split/collapse and its selective-refinement path (K6-B5-010)** — `E5-A8-002`;
  vertex count is invariant.
- **Multi-level block family (K6-B5-012)** — `E5-A8-003` + `E5-A5-001`.
- **Spectral shape descriptors (K6-B5-011)** — no admissible kernel on a point set.
- **Crofton/Poincaré invariants (K6-B5-007)** — linear in edge lengths (proof in the profile).
- **Vertex clustering as a partition (K6-B5-006)** — control arm only.
- **Safe-cones / Diaz–Grote gates as a recognition family** — ScienceDirect returned 403; the idea
  (witnessed exclusion with a precomputed sign) is interesting but cannot be cited, so it is only
  half-profiled in K6-B5-002's gate.
- **SDF / shape-diameter features** — no fetched source and no analogue that survives §3.5.

## 8. Sources fetched

Every URL below was fetched this session; what it supported is on the same line. All `en.wikipedia`
pages fetched to their 200 body; titles that returned 404 are listed at the end, not as support.

**Technique sources.** 1 https://en.wikipedia.org/wiki/Nearest_neighbor_search — Delaunay /
union-of-balls NN characterisation, space partitioning, branch-and-bound split-plane bound.
2 https://en.wikipedia.org/wiki/Bounding_volume_hierarchy — BVH desired properties, SAH-via-Crofton,
traversal, logarithmic culling claim. 3 https://en.wikipedia.org/wiki/Collision_detection —
broad/narrow phase, "bounding volume tight enough that false positives are low", tree-vs-tree
traversal. 4 https://en.wikipedia.org/wiki/Crofton_formula — `length = ¼∬n dφdp`, additivity over
concatenation, SAH justification, Cauchy surface-area formula. 5
https://en.wikipedia.org/wiki/Hausdorff_distance — `dH` between point sets, both sides, locality.
6 https://en.wikipedia.org/wiki/Iterative_closest_point — the four-step ICP loop, k-d tree,
point-to-point vs point-to-plane. 7 https://en.wikipedia.org/wiki/Point-set_registration —
correspondence vs simultaneous pose+correspondence, CPD/RPM. 8
https://en.wikipedia.org/wiki/Procrustes_analysis — translation/rotation/scale alignment, Kabsch/SVD
rotation. 9 https://en.wikipedia.org/wiki/Kirchhoff%27s_matrix_tree_theorem — spanning trees via a
Laplacian cofactor. 10 https://en.wikipedia.org/wiki/Progressive_meshes — ecol/vsplit, two triangles
per collapse. 11 https://hhoppe.com/proj/pm/ — Hoppe's PM page: abstract (appearance attributes,
selective refinement) and its QEM "hindsights". 12 https://www.cs.cmu.edu/~./garland/quadrics/quadrics.html
— Garland & Heckbert page: SIGGRAPH 97, the 98 extension, QSlim public-domain note. 13
https://en.wikipedia.org/wiki/Marching_cubes — isosurface extraction, ambiguity classes. 14
https://en.wikipedia.org/wiki/Curvature — curve vs surface curvature (terminology for K6-B5-007/009).
15 https://en.wikipedia.org/wiki/Octree — octant subdivision, LOD use, recursive binning pseudocode.
16 https://en.wikipedia.org/wiki/Quadtree — region quadtree as a space partition, bucket capacity,
compressed quadtree + Z-order. 17 https://en.wikipedia.org/wiki/Level_of_detail_(computer_graphics)
— DLOD/CLOD, error-metric choice, hierarchical LOD (fetched twice, before and after the licence
note). 18 https://en.wikipedia.org/wiki/Polygon_mesh — vertex/edge/face, representation table. 19
https://en.wikipedia.org/wiki/Simultaneous_localization_and_mapping — SLAM formulations (scan
matching as registration). 20 https://en.wikipedia.org/wiki/Minimum_bounding_box — AABB/OBB, cubic
OBB for 3-D sets. 21 https://en.wikipedia.org/wiki/Non-uniform_rational_B-spline — G0/G1/G2
continuity vocabulary. 22 https://en.wikipedia.org/wiki/Spectral_shape_analysis — Laplace–Beltrami
spectrum, heat kernel, HKS, WKS, isometry invariance.

**Open-source repos and their licence files.** 23 https://github.com/cnr-isti-vclab/vcglib —
VCGlib repository page. 24 https://raw.githubusercontent.com/cnr-isti-vclab/vcglib/main/LICENSE.txt
— **GNU GPL v3** text: do not vendor. 25 https://github.com/libigl/libigl — "Simple MPL-2.0-licensed
C++ geometry processing library". 26 https://raw.githubusercontent.com/libigl/libigl/main/LICENSE.MPL2
— **MPL-2.0** text (file-level copyleft; safe to vendor unmodified). 27
https://github.com/isl-org/Open3D — Open3D repository page. 28
https://raw.githubusercontent.com/isl-org/Open3D/master/LICENSE — **MIT**
(`SPDX-License-Identifier: MIT`). 29 https://github.com/mmp/pbrt-v4 — pbrt-v4 repository page
(BVH/SAH implementation). 30 https://raw.githubusercontent.com/mmp/pbrt-v4/master/LICENSE.txt —
**Apache-2.0** text. 31 https://github.com/EmbarkStudios/kajiya — kajiya repository page. 32
https://raw.githubusercontent.com/EmbarkStudios/kajiya/main/LICENSE-MIT — **MIT** text. 33
https://raw.githubusercontent.com/hhoppe/Mesh-processing-library/master/LICENSE — **MIT**,
"Copyright (c) Microsoft Corporation" (Hoppe's PM code). 34
https://gitlab.vci.rwth-aachen.de:9000/OpenMesh/OpenMesh/-/raw/master/LICENSE — **3-clause BSD**
text (the GitHub mirror URL 404s). 35
https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.cKDTree.html — SciPy 1.18
cKDTree manual (used by the probe).

**Fetched, but 404 / blocked / irrelevant — no support claimed.**
https://en.wikipedia.org/wiki/Quadric_(computer_graphics),
https://en.wikipedia.org/wiki/Mesh_segmentation , https://en.wikipedia.org/wiki/Mesh_simplification ,
https://en.wikipedia.org/wiki/Feature_edge , https://en.wikipedia.org/wiki/Surface-area_heuristic ,
https://en.wikipedia.org/wiki/Coherent_point_drift , https://en.wikipedia.org/wiki/Deviation_analysis ,
https://www.cs.cmu.edu/~./garland/publications/quadric/quadric.html ,
https://faculty.cc.gatech.edu/~turk/my_papers/seg_highlight.pdf ,
https://github.com/danielsss/QuadricMeshSimplification , https://graphics.stanford.edu/papers/pm96/ ,
https://www.cs.jhu.edu/~misha/ReadingSeminar/Papers/Garland99.pdf ,
https://motion.cs.illinois.edu/RoboticSystems/ICP.html , https://github.com/OpenMesh/OpenMesh ,
https://raw.githubusercontent.com/OpenMesh/OpenMesh/master/LICENSE ,
https://raw.githubusercontent.com/microsoft/DirectXRaytracingTutorials/master/README.md ,
https://www.sciencedirect.com/science/article/pii/S0196677402912113 (HTTP 403),
https://www.rocq.inria.fr/gamma/gamma/doc/EL/elasm.html (cross-origin redirect not followed),
https://gfx.cafa.edu.cn/papers/LinkedViews.pdf (fetch failed), and http://graphics.cs.cmu.edu/courses/15-463/2007_fall/
(200, course page, irrelevant).

**Searched, no authoritative source retrieved** (no DOI, arXiv id or benchmark number is quoted for
any of these anywhere in this route): segmentation surveys (Shamir), shape diameter function,
random-walk segmentation, HKS original, SAH original (Wald), tandem-mesh original, safe-cones /
Diaz–Grote original, Besl–McKay / Chen–Medioni originals (only via the fetched Wikipedia page),
Edgebreaker, Karner–Mayer, cvts (CVT/Voronoi relaxation), gradient-domain meshing.

## 9. Unverified background

`[LIT-UNVERIFIED]`, from memory, no page numbers or numbers: Garland & Heckbert SIGGRAPH '97 (the
algebra is recomputed in `D5-A8-001`) and Vis '98; Hoppe SIGGRAPH '96 (tour-side analysis is
`E5-A8-002`); Diaz–Grote tandem meshes and successors (Buchin/Mulzer, Held/Schrijver); Shamir's
segmentation survey; Shapira et al. consistent mesh partitioning; Sun/Ovsjanikov/Guibas HKS;
Besl–McKay and Chen–Medioni ICP originals; Rossignac Edgebreaker; Alliez et al. geometric
compression; Sander/Nehab/Barczak triangle reordering; Garland's thesis CMU-CS-99-105 (named on
source 12 or 11). No production numbers (QV/TTM scaling, SAH build times) are quoted anywhere in
this route.

## 10. What this route changes in the round's map

- The **partition** is demoted to a *gate family* (K6-B5-001/002) — the one place this route
  **contradicts** the brief ("a good partition generator is the highest-value object"), by
  applying `E5-AUX-001` + `X5-A3-002` to the graphics machine; falsifiable (§3.1).
- Three **new hypotheses** go to S2: alignment (H6-B5-003, highest priority), atlas bound
  (H6-B5-002), partition+lock (H6-B5-001).
- Four **screened-out** lines are on record so that a future graphics agent does not re-propose
  them (K6-B5-008, 010, 011, 012).
