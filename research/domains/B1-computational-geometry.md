# B1 — Computational geometry and spatial data structures

- **Route:** B1
- **Owner:** b1-geometry
- **Date:** 2026-12-04
- **Technique profiles:** K6-B1-001 … K6-B1-014 (14; deep dives = 001, 002, 003, 004, 005)
- **Hypotheses:** H6-B1-001, H6-B1-002, H6-B1-003
- **Probes run:** one. `OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b1/probe_recall.py --instances u1k,c1k,g1k`
  → `tsp/routes/r6_b1/data/recall.json`, `tsp/routes/r6_b1/data/SUMMARY.md`. Single process,
  ~50 s wall for all three instances, no LKH run. Instances: u1k, c1k, g1k (all dev split).

## 0. Scope and boundary
This report covers geometric *constructions* on a Euclidean point set that are
candidates for a TSP sub-problem: proximity graphs, spanners, cone graphs, WSPDs,
separators, hierarchical spatial indexes, shape descriptions (α-shapes, medial axis),
constrained triangulations and locality-preserving orders. It deliberately leaves to
other routes: persistent homology / Mapper / Reeb (B11 — although K6-B1-007 gives the
single-scale version B11 can build on), spectral and graph separators (B2; B1 owns only the
*geometric* separator), mesh simplification, QEM and BVH construction quality (B5), candidate
*re-ranking* (CLOSED in Round 4), and nearest-neighbour indexes for ML (B10). Out of reach
this block: any *wall-clock* claim about geometry inside LKH (charter §6 forbids timing runs
for B1), and any instance at n > 3k in the probe (the ≤ 2-minute / ≤ 3-instance limit).

## 1. Why this field matters for the TSP
**Claim 1 — geometry is the only part of the problem that is *precomputable*.** A tour
search decides, millions of times, whether an edge is worth having. In a metric space that
decision has an exact geometric form: |ac| < |ab| ⇔ c lies inside the ball B(a,|ab|)
[LIT-UNVERIFIED for the trivial equivalence; used numerically in K6-B1-014]. A geometric
index turns the linear scan into O(log n + k) (K6-B1-014), and a geometric graph reduces
the *number* of decisions by O(n) (K6-B1-004, K6-B1-005). [HYP] Testable claim: **candidate
generation cost, not move quality, is the part of LKH's per-trial budget that geometry can
reduce** — measured by instrumenting per-trial time into reactivation / move search /
candidate access, which is H6-B1-002 step 0.

**Claim 2 — every geometric *certificate* for a tour edge is false; this is now proved
inside the programme.** [DOMAIN] `X-MC-001` (optimal edge in none of weak-DT, Gabriel, RNG, β=1.5)
and `X4-GE-001` (no β ∈ [1,2] lune filter is sound) close the per-edge soundness line. This
block adds the quantitative companion: *how much* of the optimum each graph holds. Answer at
n = 1000 [MEASURED]: Delaunay 0.981 / 0.966 / 0.999 of tour cost (u1k / c1k / g1k), Θ5
0.995 / 0.867 / 0.999, KNN5 0.947 / 0.814 / 0.999, WSPD gateway 0.240 / 0.334 / 0.087.
[HYP] Testable claim: **the deficit of a per-node graph is the between-cluster tour mass**, which is
geometrically estimable — H6-B1-003.

**Claim 3 — the transferable object is not a graph but a *hierarchy of regions with a
certificate*.** Stretch promises a path, and a tour needs a cycle [LIT]; the programme's own
history (`PRIOR_COVERAGE.md` §0.4: OPT Δ LKH-LS is a few small cycles or one large
same-basin cycle) says the residual work is *between* regions, not inside them. A WSPD pair
covers every point pair exactly once and bounds the pair's aspect ratio [LIT], so a merge
schedule over pairs is a decomposition whose boundary is bounded by the number of pairs
(O(s²n) in the plane [LIT]). [HYP] Testable claim: a WSPD-ordered merge beats a distance-greedy
merge at equal budget on clustered data and *not* on uniform data — H6-B1-001.

**Claim 4 — the one place geometry still owes the programme something is the *boundary
size*.** Round 4 cut for balance and paid an unbounded boundary (standing negative,
`PRIOR_COVERAGE.md` §0.7). Geometric separator theorems bound the boundary in terms of
*spacing* (≤ 1.3·a·d·n points in a width-a strip, with d the minimum pairwise distance [LIT])
and *fat objects* (O(√n) intersected squares [LIT]). [HYP] Testable claim: the bound is informative
iff actual strip-crossing tour edges are far fewer than the point bound — K6-B1-002 §13.

## 2. Technique inventory
| ID | technique | mechanism in one line | maturity | modules | priority | status |
|---|---|---|---|---|---|---|
| K6-B1-001 | WSPD gateway / pair decomposition | fair-split tree; one edge per well-separated pair; pair-as-merge-instruction | textbook | DECOMP, CAND | +16 | deep-dive |
| K6-B1-002 | geometric separators | least-populated width-a strip; boundary ∝ a·d·n | textbook | DECOMP, BUDGET | +13 | deep-dive |
| K6-B1-003 | space-filling-curve order | Hilbert/Morton key as position *and* tour-slot index; bundle = cell boundary | production | INIT, MERGE, RESTORE, MEMORY | +15 | deep-dive |
| K6-B1-004 | candidate-graph recall spectrum | measure tour recall of DEL/KNN/Θ/Yao/WSPD at equal size | research-frontier | CAND, CLASSIFY, SELECT | +15 | deep-dive (measured) |
| K6-B1-005 | Θ-graphs / half-Θ | one edge per cone by bisector projection | textbook | CAND | +10 | deep-dive |
| K6-B1-006 | greedy / WSPD spanners | closest pair without a t-path; quadratic pair stream | textbook | MERGE, DECOMP | +7 | profiled |
| K6-B1-007 | α-shape filtration | DT faces sorted by smallest empty-circle radius; hole/neck curve | textbook | CLASSIFY, DECOMP | +12 | profiled |
| K6-B1-008 | medial axis / farthest-point Voronoi | concentric empty disks as local lower bounds | textbook / frontier | CLASSIFY, DECOMP | +6 | profiled |
| K6-B1-009 | quadratic corner tree (2-D quadtree) as arena index | cell ⇔ contiguous key interval ⇒ O(log n) cut/insert of tour segments | production | DECOMP, RESTORE, MEMORY | +12 | profiled |
| K6-B1-010 | WSPD playlist init | scale-ordered pair sweep builds the tour directly | research-frontier | INIT, MERGE | +13 | nominated |
| K6-B1-011 | parameter-space sweep (2-D/4-D Delaunay on keys) | encode tour edges as points; repair = DT change | research-frontier | SUBSOLVE | +1 | screened-out |
| K6-B1-012 | constrained DT of the tour | tour as break lines; pocket per tour edge | textbook | LOCAL, PERTURB, RESTORE | +11 | profiled |
| K6-B1-013 | RNG / Gabriel / β-lune filters | lens-empty edge filter | textbook | CAND | +9 | screened-out |
| K6-B1-014 | k-d tree / BVH arena server | exact ball enumeration for gain-positive partners | production | LOCAL, BUDGET | +11 | profiled |

## 3. Deep dives
**004 (measured).** The probe is the only thing in this route backed by numbers, so it is the
spine. What it establishes beyond `X-MC-001`/`X4-GE-001`: (i) Delaunay dominates every other
O(n) graph on *cost-weighted* recall in all three families and is the only one above 96 % on
clustered data; (ii) the gap between Delaunay and per-node graphs is 14–16 points on
clustered data and ≈ 0 on grid, which is a family signal strong enough to be a classifier
feature; (iii) Θ5, the best-behaved spanner at k = 5, does **not** beat Delaunay, so there is
no reason to import cone graphs; (iv) the WSPD gateway graph — the *edge* view of the WSPD —
is an order of magnitude worse (9–33 % of edges), which is what demotes the WSPD from CAND to
DECOMP and forces the pair/merge framing. The admission sweep in the same artifact is a
**null result with a confound** (any geometric graph absent ⇒ KNN admits at k = 4–5) and is
recorded as a calibration, not evidence (K6-B1-004 §13).

**001 (WSPD).** Mechanism: fair-split tree (split the longest side of the node's box, slide
on degeneracy) + `find(u,v)` emitting when `gap ≥ s·max(radius)`. Invariant: every point pair
in exactly one emitted pair, and inside a pair all cross distances are within (1+2/s) of each
other. Why that is valuable for TSP is *not* stretch: it is that the pairs, ordered by scale,
give a **canonical merge order for every scale at once**. Complexity O(n log n) build, O(s²n)
pairs, O(n) memory — the only O(n)-memory complete distance relation in the inventory. The
precondition that fails on TSP: pairs are a statement about *distances*, and the TSP is a
statement about a *cycle*; nothing in the WSPD constrains the Hamiltonian content. Measured
consequence: gateway edges are a poor tour-edge set ([MEASURED] §1 Claim 2), so any
implementation must carry the pair, not the edge.

**002 (separators).** The reason this is worth a hypothesis is a *potential-function*
argument that the programme has never applied to a partition: each strip-crossing tour edge
has length ≥ a, so the crossing cost is (number of crossings)×(≥ a), and the number of
crossings is bounded by strip population × degree, with strip population ≤ 1.3·a·d·n [LIT].
Recursing with a ∝ 1/level makes the per-level costs a geometric series. The precondition
that fails: d (minimum spacing) is a global constant, and clustered instances have d small
inside clusters and huge between them, so a strip through a cluster may hold a constant
fraction of all points; on TSPLIB EUC_2D the integer rounding also makes d ≈ 1. Second
precondition: a tour edge may cross a thin strip *between* points, so the potential argument
needs a locality lemma about near-optimal tours that this route could not source.
Third: the bound is correct but loose, and loose bounds do not buy CPU.

**003 (space-filling).** The one-directional locality theorem ("close in 1D ⇒ close in 2D,
not conversely" [LIT]) is exactly the direction a merge needs and not the direction a
candidate list needs, which is why the Hilbert order is *useless* as a candidate generator
and *usable* as a merge/restore index. The mechanism that goes beyond the textbook use: an
edge's picture is the longest key prefix shared by its endpoints; edges with long prefixes
are local. Cutting the tour at a prefix level ℓ produces cells whose boundary is a set of
*ports*, and re-linking is an asymmetric TSP over ports, solvable by DP — a contraction with
a boundary bounded by 4 per cell for non-crossing tours. The precondition that fails: on
clustered data most points live in a few cells and the bundle structure degenerates to the
cluster order; and Round 4's closed "coarse reordering" line is structurally close, which is
why the port-fixing is load-bearing and the kill criterion is "if B is not small, abandon".

**005 (Θ).** The distinguishing detail — Yao picks the nearest point in a cone, Θ picks the
nearest *projection onto the bisector* [LIT] — matters because the stretch bound 1/(1−2
sin(π/k)) is stated for the projection rule, and a hand-rolled "nearest in cone" would be a
different graph that the measured recall numbers would not describe. The precondition that
fails on TSP is the one that fails for every spanner: a short path is not a short cycle.

## 4. Prior TSP work
- **Delaunay-based candidate generation**: proposed as a heuristic, and since Round 4
  available in LKH as `CANDIDATE_SET_TYPE = DELAUNAY`, which removes the O(n²) candidate
  floor (0.10 s at 5k vs 4.1 s for α) with the dual bound matching α to ≤ 0.001 %
  (`PRIOR_COVERAGE.md` §B1). Tried and helped (as a speed measure, not tour quality).
- **Lens / RNG filters**: tried, proved unsound (`X4-GE-001`), measured non-deployable
  (`F4-GE-001`: +0.258 conditional tour rate at ~10² ns/edge). Tried and failed.
- **Hilbert-order initial tours**: standard practice; LKH ships `MOORE` and `SIERPINSKI`
  initial-tour algorithms (read in `vendor/lkh3-official/SRC/ReadParameters.c`). Tried and
  subsumed.
- **Geometric edge scores (≈30)**: measured at seed noise (`research/features/F4-*`).
- **Coarse/spectral structure as a predictor of repair cost**: negative (`X5-A5-003`,
  `E5-A5-001`).
- **Never tried**: WSPD merge schedules, geometric strip separators with a width bound,
  bundle-level contracts, quadtree-ordered tour restoration, exact ball enumeration, α-shape
  scale features, disk-packing bounds.

## 5. Cross-links to Rounds 1–5
- `X-MC-001`, `X4-GE-001`, `F4-GE-001` — **confirmed and quantified**, not contradicted: the
  probe measures how much of the optimum the family retains, which the counterexamples do
  not.
- `notes/mb-geom.md` L-MB-001-A/B — the uncrossing lemma and the "optimal edges are Gabriel
  up to right-angle ties" statement are used in K6-B1-012 as a *warning*: near-optimal tours
  make the CDT almost equal to the DT, i.e. the structure is least informative where the
  solver ends up.
- `E4-RK-001`, `E4-AUX-001` — admission saturation at k ≥ 5 is the blocker H6-B1-002 must
  argue past; the argument is that exact ball enumeration is a *query* replacement, not an
  admission extension, and the hypothesis carries an explicit kill if that turns out false.
- `PRIOR_COVERAGE.md` §0.7 (hierarchical decomposition boundary cycles) — H6-B1-001's
  mechanism-level difference is stated and is itself a kill criterion.
- `E5-AUX-001`, `X5-A3-001/-002` — B2's "partition selection is the loss driver" is the
  motivation for H6-B1-001's DECOMP framing; B1 offers a *geometric* schedule rather than a
  learned selection.
- `data/analysis/candidate_coverage.json` — purity 39.8–40.1 % at k = 5 on pr1002, att532,
  pr2392, rl5915; consistent with the probe's finding that recall is high while precision is
  not the issue.
- The stated standing negative "FMM / H-matrix at n = 50k" is not touched by any B1 profile,
  and B1 has no O(n²)-memory technique left to propose (K6-B1-006 is capped at n ≤ 1k by
  memory, and says so).

## 6. Top-3 nominations
1. **H6-B1-002 — exact ball enumeration (k-d tree arena server)** [K6-B1-014]. Cheapest
   decisive experiment in the whole route: ≤ 3 CPU-min, no LKH change, one diagnostic that
   counts gain-positive reconnections outside the k = 5 candidate list on incumbents of u5k
   and c5k. If the count is ≥ 2 %, it is a per-trial cost lever at n ≥ 10k, the programme's
   most-cited cost problem; if not, the candidate-truncation question is closed for geometry
   in an afternoon. Expected gain 8–20 % more trials at 10k, no tour-quality claim.
2. **H6-B1-001 — WSPD merge schedule** [K6-B1-001, K6-B1-010]. The only B1 direction with a
   *provable* boundary bound on a decomposition, and therefore the only geometric line that
   can take pressure off B2's partition-selection problem. Cheap first step (E1, structural,
   no LKH); decisive arm ~90 CPU-min with two controls.
3. **H6-B1-003 — between-cluster mass as a selector feature** [K6-B1-004, K6-B1-007]. The
   probe already supplies the signal it predicts; the experiment either produces a cheap S1
   taxonomy feature and a provider rule, or demonstrates that provider choice is an empty
   axis of the S2 matrix — a useful negative either way. Cheapest of the three: ~1 CPU-min
   for the feature, ~24 CPU-min for the switch arm.

## 7. Rejected candidates
- **Yao/Θ as candidate generators (K6-B1-005)** — dominated by Delaunay on all measured
  families, including the spanner's own best case.
- **Greedy spanner (K6-B1-006)** — quadratic pair stream; at n = 20k, 1.6 GB, above the
  host's free memory. Only reopenable as a WSPD-generated approximation.
- **Medial axis (K6-B1-008)** — the point-set medial axis is noisy, and de-noising requires a
  hand-tuned scale, which is the exact failure mode Round 4 kept hitting. Kept only for its
  disk-packing bound, which is likely vacuous (priors from the closed dual-bound line).
- **Parameter-space / 4-D Delaunay sweep (K6-B1-011)** — screened out: no sourced invariant
  linking parameter adjacency to tour adjacency, and high per-point cost in 4-D. No reason to
  spend CPU.
- **RNG/Gabriel/β-lune filters (K6-B1-013)** — proved unsound, screened out again with a
  fresh measurement so that the next round cannot re-derive them.
- **Apollonius diagram / additively weighted Voronoi** — no TSP object has variable weights;
  the only candidate use is fairness (weighted points), which is a different problem.
- **"Order-k Delaunay" (from `notes/mb-geom.md`'s open conjecture)** — not profiled: the DT it
  would compound is already measured at 96–99.9 % recall; an order-2 graph would add many
  edges to recover a few percent, and `E4-AUX-001` closes admission expansion.

## 8. Sources fetched
1. https://en.wikipedia.org/wiki/Delaunay_triangulation — DT definition, empty-circle characterisation, DT is a 1.998-spanner, Voronoi duality, cocircular degeneracy.
2. https://en.wikipedia.org/wiki/Well-separated_pair_decomposition — WSPD definition (s, ρ, separation), split tree, O(s^d n) pairs, O(n log n), one-edge-per-pair spanner.
3. https://en.wikipedia.org/wiki/Geometric_spanner — stretch definition; greedy spanner O(n² log n), optimal edges/weight/degree; Θ and WSPD spanners O(n log n).
4. https://en.wikipedia.org/wiki/Geometric_separator — strip separator (≤ 1.3·a·d·n, 2n/3 per side), closed-shape separator (O(√n)), line separators weak (Θ(N)), O(Nd) construction.
5. https://en.wikipedia.org/wiki/Z-order_curve — Morton key, contiguous quadtree intervals, `less_msb` comparison, linear/compressed quadtree, O(log n) updates.
6. https://en.wikipedia.org/wiki/Alpha_shape — α-shape via generalised disks, α-complex = DT faces by smallest empty-circle radius, homotopy equivalence, edelsbrunner attribution.
7. https://en.wikipedia.org/wiki/Space-filling_curve — Peano/Hilbert, FASS curves, bounds on non-injective SFCs.
8. https://en.wikipedia.org/wiki/Hilbert_curve — locality ("converse not always true"), L-systems, Skilling's method, Hilbert R-tree use.
9. https://en.wikipedia.org/wiki/Planar_separator_theorem — O(√n) planar separators, 2/3 balance, nested dissection, separator hierarchies.
10. https://en.wikipedia.org/wiki/Theta_graph — cone definition, projection rule, ≤ k·n edges, k ≥ 7 stretch, half-Θ_6 is a 2-spanner, O(n log n) sweep.
11. https://en.wikipedia.org/wiki/Yao_graph — Yao-k nearest-in-cone, stretch ≤ 1/(cosθ−sinθ), k ≥ 6.
12. https://en.wikipedia.org/wiki/K-d_tree — BSP invariant, median split, worst cases, lifecycle.
13. https://doc.cgal.org/latest/Manual/packages.html — CGAL 6.2.1 package list with per-package licences (Alpha Shapes GPL, Apollonius GPL, Spatial Searching GPL); used to check implementation availability.
14. https://doc.cgal.org/latest/Spatial_searching/index.html — sliding-midpoint splitter, approximate k-NN (1+ε), incremental neighbour search, `min/max_distance_to_rectangle`, orthogonal distance update.
15. https://doc.cgal.org/latest/Manual/license.html — CGAL dual GPL/LGPL licence scheme, commercial alternative, per-file licence notices.
16. https://en.wikipedia.org/wiki/Constrained_Delaunay_triangulation — CDT definition (visibility/blocking), O(n log n), linear for simple polygon, break-line use.
17. https://raw.githubusercontent.com/scipy/scipy/main/LICENSE.txt — SciPy BSD-3-clause-style licence text (used by the probe).
18. https://raw.githubusercontent.com/qhull/qhull/master/COPYING.txt — Qhull permissive licence terms (Delaunay engine behind scipy).

**Fetches that failed and are therefore *not* cited**: `en.wikipedia.org/wiki/I-Tree` (wrong
page, unrelated forestry project), `doc.cgal.org/latest/Kd_tree/` (404),
`sarielhp.org/p/97/ckspdcs/slides/read-wspd.pdf` (404), `users.cs.duke.edu/~pankaj/publications/papers/spd.pdf`
(404), a 2023 Wayback snapshot of the Duke WSPD tech report (404), and the Wikipedia article
"Space efficient well-separated pair decomposition" (does not exist).

## 9. Unverified background
Standard knowledge I used but did **not** fetch this session; no page numbers, no numbers
from memory.
- `[LIT-UNVERIFIED]` Callahan & Kosaraju, "A decomposition of multidimensional point sets with
  applications to k-nearest-neighbors and n-body potential fields" — the original WSPD paper.
  Its statement is reproduced (via the fetched Wikipedia page) but the paper was not read; a
  successor should read it before citing constants.
- `[LIT-UNVERIFIED]` Miller, Teng, Thurston & Vavasis, "Separators for sphere-packings and
  nearest neighbor graphs" — the circle-packing separator. Named by the fetched
  Planar_separator_theorem page; not read.
- `[LIT-UNVERIFIED]` Fu (strip separators) and Smith–Wormald / Chan (closed-shape separators) —
  cited in the fetched Geometric_separator page's reference list; not read.
- `[LIT-UNVERIFIED]` Narasimhan & Smid, *Geometric Spanner Networks* — the standard monograph;
  its ISBN appears on two fetched pages but the book was not read.
- `[LIT-UNVERIFIED]` Skilling's Hilbert index algorithm — named by the fetched Hilbert page,
  algorithm not read.
- `[LIT-UNVERIFIED]` Guibas & Stolfi / Shewchuk robustness material for exact predicates —
  background for the "cocircular degeneracy" caveat; not fetched.
- `[LIT-UNVERIFIED]` The claim that TSP local search has historically used k-d trees as
  neighbour-list accelerators is from memory; no source retrieved for K6-B1-014.
