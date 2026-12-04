# K6-B1-007 — α-shape and α-complex filtration as a bottleneck / passage detector

- **Domain:** computational geometry (shape reconstruction)
- **Route:** B1
- **Owner:** b1-geometry
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** textbook
- **Modules:** CLASSIFY, DECOMP
- **Scores:** gain=2 match=3 scope=4 overhead=1 difficulty=3 maturity=4 novelty=3 cheap=4 → priority=2+3+4+4+3−1−3=+12
- **Sources:**
  - https://en.wikipedia.org/wiki/Alpha_shape — definition via generalised disks (α=0 ⇒ convex hull); α-complex = DT faces whose smallest empty enclosing circle has radius ≤ 1/α; homotopy equivalence of α-shape and α-complex; CGAL 2D Alpha Shapes package exists and is GPL (read on the CGAL package overview page fetched this session).
  - https://en.wikipedia.org/wiki/Delaunay_triangulation — DT facts used for the dual view.
  - https://doc.cgal.org/latest/Manual/packages.html — CGAL 6.2.1 package overview page listing "2D Alpha Shapes" with licence GPL (this session).

## 1. Origin problem and history
α-shapes were defined to give a one-parameter family of "reasonable" outlines of a
point set, from the convex hull (α = 0) to the union of points and edges (α → ∞),
so that a data analyst can see which points are "on the boundary" and which
"holes" are real at a given scale. [LIT] They are the standard tool in surface
reconstruction and in scatter-plot shape description.

## 2. Core mechanism and data structure
Compute the Delaunay triangulation; each simplex s (edge or triangle) gets a
*characteristic radius*: the radius of the smallest empty circle containing s.
The α-complex at parameter 1/α keeps all simplices with radius ≤ 1/α; a simplex
appears exactly once as α grows, so the *filtration* is a sorted list of
(radius, simplex). The α-shape is the boundary of the α-complex (α-body vs
α-shape distinction is made in the source). [LIT]

**Cheap TSP-side use.** The sorted list is a **persistence-free 1-parameter sweep
of "how much space is there between points"**. Three derived quantities need no
topology machinery:
- `fill radius` r_fill = smallest radius at which the α-complex becomes connected
  in the DT graph (a union–find over the radius-sorted DT edges, O(n α(n)));
- `hole count` h(ρ) = number of complementary components of the α-complex at radius
  ρ — a hole count curve;
- `neck radius` per hole = the radius at which that hole closes.
All three are computed from one DT and one sort, in C in well under a second at
50k. [HYP] (the *complexity claims* are ours; the α-complex definition is [LIT]).

## 3. Why it wins
The invariant is **monotone nesting**: complexes at increasing α are nested
subcomplexes of the DT, so the sweep is a filtration and every statistic of it is
monotone in α. Monotonicity is what lets a single scalar threshold be meaningful
across instances (a threshold on r_fill scales with the instance's spacing). The
redundancy removed is the choice of a *scale*: instead of one partitioning
resolution chosen by hand (the failure mode Round 4 kept hitting), the whole
profile is available and the decision is "which α", made once.

## 4. Complexity
DT O(n log n); sort O(n log n); union–find O(n α(n)); hole counting needs the
dual complex, O(number of triangles). [LIT] for DT; the sweep cost is ours. Memory
O(n). The `Alpha_shape_2` CGAL class additionally builds and maintains `alpha_status`
of every face and can be moved along the filtration in O(1) per face — this is the
constant that matters (per-face update, not per-α recomputation). [LIT] (named in
the package overview; the class documentation was not fetched.)

## 5. Implementations
- **CGAL 2D Alpha Shapes**: `https://doc.cgal.org/latest/Manual/packages.html` (fetched) lists
  it, states it encodes the whole family of alpha-complexes of a Delaunay or regular
  triangulation and retrieves the filtration, and gives its licence as **GPL** in the package
  overview's licence column. `https://doc.cgal.org/latest/Manual/license.html` (fetched)
  explains the dual GPL/LGPL scheme and the commercial alternative. High-level packages such
  as this one are GPL — which matters if anything were linked into LKH.
- **GUDHI** alpha complex: named by the fetched Alpha_shape page as an external link;
  **not visited**, so no licence claim is made.
- Not used by this route; the probe does not build α-shapes (the DT it builds is one α
  level).

## 6. Preconditions and known limitations
- Coordinates required.
- **α is a *distance* scale, not a *density* scale**: clustered instances have
  multiple legitimate α values and a single α reports either the within-cluster or
  the between-cluster structure, never both.
- On grid instances, cocircular degeneracies make the characteristic radius of many
  simplices equal (all radius = half the grid diagonal of a 2×2 block) — ties must
  be broken consistently for the filtration to be well-defined.
- The α-shape is *the* tool for "which outline": it does not say anything about
  tour structure by itself.

## 7. TSP sub-problem match
**CLASSIFY** — the curve h(ρ) and r_fill are instance-scale features that S1's
taxonomy wants for "boundary-rich / holey / elongated" classes. **DECOMP** — holes
of the α-complex are candidate bottlenecks: a tour must either go around the hole
or through the narrowest neck, and the neck radius is a *lower bound on the tour
length contribution* of that traversal. That is the only quantitative statement
B1 can offer for spatial bottlenecks (B11 owns the persistence version).

## 8. Transfer: mechanism
`mechanism`: the filtration as a scale-parameterised index. `whole` is wrong — no
tour comes out of an α-shape.

## 9. Target instance families
Holey/annular/multi-scale (by construction); clustered (as scale diagnostics);
uniform (h(ρ) is a trivial curve — no content); grid (degenerate ties).

## 10. Integration with LKH or our stack
Feature extractor feeding S1 (`tsp/features/`): emit `r_fill`, `h(ρ)` at 8 α
levels, `n_holes(ρ=2·d)`. Interface: one function on coordinates, O(n log n).
For DECOMP: emit hole necks as forbidden corridors for patching.

## 11. Expected gain and its source
`[HYP]` As a feature: unblocks S1's taxonomy (claimed structure class "holey" is
absent from the harness suite). As a mechanism: predicted 0–0.2 %, because a tour
through a neck is already found by LKH's candidate list (necks are short edges).
Do not expect tour gains.

## 12. Expected cost
In C, DT + sweep < 0.5 s at 50k; Python ~2–4 s at 5k. One-shot, amortised.

## 13. Minimal falsifiable experiment
Feature-only, no LKH: compute r_fill and h(ρ) on u1k, c1k, g1k and on a
purpose-built annular instance (S1 owns generation). Pre-registered: the annular
instance must give h(ρ) > 0 on a radius band ≥ 10 % of the extent, while all three
harness instances give h = 0 there. If the harness instances also show holes, the
suite is holey and the taxonomy claim changes. Cost < 2 CPU-min.
Artifact: `tsp/routes/r6_b1/data/alpha_features.json`.

## 14. Prior TSP attempts
None found ("alpha shape", "α-shape", "filtration" searched in notes). The nearest
prior work is `F4-*` geometric features (edge-level, not global scale features).
B11 owns persistent homology; this profile deliberately stays at the
*single-scale, monotone* level to avoid duplicating it.

## 15. Risks and kill criteria
1. **No holes anywhere** — then h(ρ) ≡ 0 and the feature is a constant; stop.
2. **Duplicates F4 features** — if r_fill is a monotone function of already measured
   `F4-GE-*` length statistics, it adds nothing.
3. **Tie handling on grid** — if the filtration is not stable under perturbation,
   it cannot be a taxonomy feature.
