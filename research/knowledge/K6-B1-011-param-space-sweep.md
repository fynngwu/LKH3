# K6-B1-011 — Euclid-based sweep (2-D / 4-D Delaunay) on subset k-TSP tours

- **Domain:** computational geometry (geometric hardness reductions built from Euclidean point sets)
- **Route:** B1
- **Owner:** b1-geometry
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** research-frontier
- **Modules:** SUBSOLVE, DECOMP
- **Scores:** gain=1 match=2 scope=2 overhead=4 difficulty=5 maturity=1 novelty=4 cheap=2 → priority=1+2+1+2+4−4−5=+1
- **Sources:**
  - https://en.wikipedia.org/wiki/Delaunay_triangulation — lifting to a paraboloid; Delaunay in ℝ^d = lower hull of the lifted points.
  - https://en.wikipedia.org/wiki/Geometric_spanner — constructions in ℝ^d cost O(n log n) but with dimension-dependent pair counts.
  - No source fetched on parametric/search-space sweep or on sub-tour convex position; those claims are deliberately not made.

## 1. Origin problem and history
A recurring idea in computational geometry is to encode combinatorial structure into
*geometry* so that a simple geometric algorithm (Delaunay, sweep, peeling) solves it.
The map "a k-TSP sub-tour ↔ a point set with one point per edge" is attractive
because it turns tour repair into a pure DT problem; its tractability depends on a
convex-position property of sub-tours that this route could not source.

## 2. Core mechanism and data structure
Encode each primarily tour edge as a point in a 2-D (or 4-D = slope+intercept)
parameter space; the claim to test would be that tour repair on the parameter points
is visible as a Delaunay change in the parameter space. The lifting construction
gives the DT as a lower hull in ℝ^{d+1}. [LIT]

## 3. Why it wins
The only plausible invariant is "geometric adjacency in the parameter space
corresponds to combinatorial adjacency in the tour"; without a source or proof for
that invariant the technique has no reason to win, and the per-point cost of a 4-D
Delaunay is high (superlinear, dimension-sensitive).

## 4. Complexity
4-D Delaunay on n points is far more expensive than the 2-D one; the constant is not
usable for graphs over O(n) edges at n ≥ 10k. [LIT-UNVERIFIED] The 2-D variant on
(n, 4) type parameter points is cheap.

## 5. Implementations
Qhull/scipy supporting arbitrary dimensions; CGAL dD triangulation (GPL, named on
the package overview page fetched this session). Both are heavyweight.

## 6. Preconditions and known limitations
- Requires a provable or measurable adjacency correspondence; none sourced.
- Dimension-dependent blow-up.
- Highly sensitive to the encoding's choice of origin/scale.

## 7. TSP sub-problem match
**SUBSOLVE** (repair of a subset) — a very tentative match, because it would
replace a local search by a geometric one.

## 8. Transfer: analogy-only
No mechanism survives beyond a "maybe parameter
space = adjacency" metaphor.

## 9. Target instance families
Not determinable without the missing invariant; uniform EUC_2D at most.

## 10. Integration
None proposed.

## 11. Expected gain
`[HYP]` None claimed; no predictable source of gain.

## 12. Expected cost
High relative to the idea's tractability: 4-D DT at 50k is seconds and large memory.

## 13. Minimal falsifiable experiment
If anyone wants to reopen it: on u1k only, build the parameter points, check whether
every optimal-tour parameter point is retained by a 2-D DT of the parameter set.
Drop on first failure. Cost < 2 CPU-min. Do not run before a source for the
invariant is found.

## 14. Prior TSP attempts
None found. Searched "parametric", "sweep on points", "lifting", "4D Delaunay" in
the programme notes.

## 15. Risks and kill criteria
- **(screened-out)** No invariant sourced; cost high; no measurable mechanism. It is
  recorded here so that a later round does not re-derive the same unreasoned idea.
