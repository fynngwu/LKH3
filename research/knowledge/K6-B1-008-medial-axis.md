# K6-B1-008 — Medial axis / farthest-point Voronoi as a bottleneck locator

- **Domain:** computational geometry (Voronoi-based skeletons)
- **Route:** B1
- **Owner:** b1-geometry
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** textbook (Voronoi); research-frontier (medial axis of a point set)
- **Modules:** CLASSIFY, DECOMP
- **Scores:** gain=2 match=3 scope=3 overhead=3 difficulty=4 maturity=2 novelty=3 cheap=3 → priority=2+3+2+3+3−3−4=+6
- **Sources:**
  - https://en.wikipedia.org/wiki/Delaunay_triangulation — Voronoi vertices are the DT circumcenters; Voronoi edges arise from adjacency of DT triangles; degenerate (collinear/cocircular) cases named.
  - https://en.wikipedia.org/wiki/Alpha_shape — name-checked "medial axis" is *not* covered there; only the α-complex/α-body relation was used.

## 1. Origin problem and history
The medial axis is the locus of centres of maximal empty disks; it is the
canonical "skeleton" of a shape and has been used for decades in shape analysis,
motion planning (roadmaps) and meshing. For a *finite point set* the medial axis is
not a simple curve — every Voronoi edge is part of it — and the useful object is
the *farthest-point* Voronoi diagram / medial axis of the convex hull, whose edges
are the bisectors between hull-adjacent sites. [LIT-UNVERIFIED] (only the
point-set Voronoi/Delaunay duality was fetched; the farthest-point construction is
background.)

## 2. Core mechanism and data structure
Two usable objects:
1. **Point-set Voronoi diagram V** (dual of the DT): vertices = circumcenters,
   edges = between adjacent triangles. Its "thick" parts (large empty disks) mark
   where the point set is sparse — i.e. large gaps. [LIT]
2. **DT dual of the largest empty circles filled by a WSPD or k-d tree**: the
   locally largest circumradius relative to local spacing is a gap indicator. This
   is exactly the `rad(p,q)` feature family `F4-GE-*` already measured, so object 1
   must be distinguished carefully from it.

The *new* object is the **farthest-point** diagram: partition the plane by *which
point is farthest*, which yields, per hull site, an unbounded cell whose width is
an outer boundary "clearance". Large cells at a convex corner indicate the tour
must turn around a wide empty region; small cells indicate a dagger-shaped spike
where any tour must go out and back. This is the geometry of TSPLIB holes.

## 3. Why it wins
Invariant: a tour visiting all points must contain, for every empty disk of radius
ρ whose boundary touches three points, a subpath connecting those three points of
length ≥ 2ρ (you must go around, or in and out). Summing over a set of disjoint
empty disks gives a **lower bound on OPT** — a bound of the same family as
1-trees but purely geometric and *locally computable*. Heads-up for the
programme: joint dual bounds were closed as having no computational payoff
(`T-ME-003`, `DR-FUSION-001`), but those are 1-tree bounds; disjoint-disk bounds are
unbounded in principle and are not the closed line.

## 4. Complexity
Voronoi/DT O(n log n); farthest-point Voronoi only over the hull h, O(h log h).
Disk packing selection (greedy largest-first) O(n log n). Memory O(n). All
constants are those of the DT already built for candidate generation, so the
incremental cost is O(n log n) on top of a 0.1 s-at-5k DT.

## 5. Implementations
CGAL Voronoi diagram adaptor and 2D Apollonius graph (GPL, listed on the CGAL
package overview page fetched this session). The farthest-point diagram is not a
separate package in that list; it is obtainable from the DT of the hull. [LIT]

## 6. Preconditions and known limitations
- Coordinates required.
- The point-set medial axis is **noisy** — it has a branch per Voronoi edge, which
  is why medial-axis work in practice always pays for a simplification. Removing
  branches means thresholding a disk radius, which puts the method back to "choose
  a scale" (the α problem of K6-B1-007).
- Disjoint disks only lower-bound OPT when the disks are genuinely disjoint; random
  circumcenters are not.
- EXPLICIT matrices excluded.

## 7. TSP sub-problem match
**CLASSIFY** — the identity and size of the largest empty disks is a hole/bottleneck
feature. **DECOMP** — large disjoint empty disks, when they exist, are the
*only* decomposition of the plane that a tour cannot cut cheaply, which is the
opposite of the separator stance in K6-B1-002: separators cut where the tour is
*forced short*, disks bound where the tour is *forced long*.

## 8. Transfer: mechanism
`mechanism`; both a feature and a bound generator. The bound generator is
`analogy-only` unless the disjointness is verified.

## 9. Target instance families
Holey, annular, boundary-rich, elongated. Uniform instances have no large empty
disks beyond the standard Poisson limit and the method should return nothing —
which is itself a classification signal.

## 10. Integration with LKH or our stack
(i) An S1 feature extractor (largest disjoint empty disk radius / instance extent).
(ii) A bound generator for the `*.lb` file consumed by the harness's anytime
analysis (never as a solver input, per `algorithm_eval_protocol.md` — a lower bound
is not a reference optimum, but it must still be flagged).

## 11. Expected gain and its source
`[HYP]` Bound side: an early, non-vacuous lower bound would let anytime curves be
reported with a gap; predicted improvement in *bound tightness* (crude measure:
bounded below by the 1-tree bound is not required; we predict the disk bound is
≥ 1 % of OPT on holey instances and ≈ 0 on uniform). Tour side: predicted 0 %.

## 12. Expected cost
O(n log n) on top of the DT. Python 2–3 s at 5k. Amortised.

## 13. Minimal falsifiable experiment
Instances: u1k, c1k plus one S1-generated annular instance. Compute greedy
maximal disjoint-circumdisk packing; compare its sum bound B_disk to OPT
(published optima are fine for *interpretation*, per charter §2.5). Pre-registered:
B_disk ≥ 0.01 × OPT on the annular instance and the bound must not exceed OPT
(sanity). If B_disk < 0.001 × OPT on u1k and c1k, the bound is vacuous there and
the profile is a classifier only. Cost < 2 CPU-min.

## 14. Prior TSP attempts
None found ("medial axis", "Voronoi", "empty disk", "disk packing" in the notes).
`F4-GE-*` covers circumradius-based edge features; this profile uses radii as a
*sum*, not as an edge score, which is a different object.

## 15. Risks and kill criteria
1. **Vacuous bound** — B_disk ≪ 1 % of OPT; then only the classifier survives.
2. **Noisy skeleton** — simplification reintroduces a hand-tuned scale.
3. **Overlaps the closed dual-bound line** — if B_disk turns out to be a
   reparametrisation of the 1-tree bound on these instances, drop it (test: ratio
   B_disk / 1-tree bound ≈ constant across 5 instances).
