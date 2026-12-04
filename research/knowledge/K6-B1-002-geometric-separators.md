# K6-B1-002 — Geometric separators with a proved boundary size (strip and closed-shape separators)

- **Domain:** computational geometry (separator theorems for point sets and fat objects)
- **Route:** B1
- **Owner:** b1-geometry
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** textbook
- **Modules:** DECOMP, BUDGET
- **Scores:** gain=3 match=5 scope=4 overhead=2 difficulty=4 maturity=3 novelty=4 cheap=4 → priority=3+5+3+4+4−2−4=+13
- **Sources:**
  - https://en.wikipedia.org/wiki/Geometric_separator — bounded-width strip theorem (≤ 1.3 a d n points in a width-a strip, ≤ 2n/3 on each side, d = minimum pairwise distance), closed-shape separator (O(√n) intersected squares, ≤ 2n/3 each side), line separators give only O(N) intersection, rectangle separator optimality, algorithmic O(Nd) variants.
  - https://en.wikipedia.org/wiki/Planar_separator_theorem — contrast: planar graphs have O(√n) vertex separators into ≤ 2n/3; separator hierarchies feed nested dissection and branch decompositions.
  - Local: `research/domains/PRIOR_COVERAGE.md` §0.7 (hierarchical decomposition boundary cycles: standing negative).

## 1. Origin problem and history
Separator theorems exist to make divide-and-conquer correct on geometric input: a
recursive algorithm that must pay for the boundary needs a provable bound on the
boundary. [LIT] The planar separator theorem gives O(√n) vertices per split for
planar graphs [LIT]; the geometric versions give a *line or strip* whose crossing
count is bounded in terms of the point-set's *minimum spacing* d, not in terms of
graph structure. [LIT] The 2-D strip form is the one usable for a point set with no
graph attached — which is the TSP's situation before an instance is solved.

## 2. Core mechanism and data structure
**Strip separator.** Given points Q with minimum pairwise distance d, an even
number n, and a constant a > 0, there is a strip between two parallel lines at
distance a such that at most 2n/3 of the points lie on each side and at most
**1.3·a·d·n** points lie inside the strip. [LIT] The constant 1.3 is published;
d is the instance's minimum spacing — the *number of boundary points scales with
a·d·n*, i.e. with how thick the strip is relative to how dense the points are.

Proof skeleton (to re-implement the construction): take a centerpoint o of Q (every
line through o has ≤ 2n/3 points on each side; existence is Helly); bound the
probability that a random line through o comes within a/2 of a given point; get the
expected strip population; pigeonhole to an actual line. [LIT] The algorithmic
version is: compute a centerpoint (or a good enough approximation), sweep line
orientations, choose the one minimising strip population.

**Closed-shape separator.** For n disjoint axis-parallel squares there is a
rectangle R with ≤ 2n/3 squares inside, ≤ 2n/3 outside and O(√n) squares crossing
the boundary. [LIT] The proof is a pigeonhole over n concentric inflations of a
minimal 2-fat rectangle — also directly implementable, and it is the *fat-object*
analogue that applies after a TSP instance has been turned into "protect each
accepted tour edge by a fat region" (see §7).

**The key structural fact.** Line separators (guillotine cuts) are much weaker:
for disjoint rectangles a line may have to intersect Θ(N) objects, and there are
inputs where no line separating more than one rectangle crosses fewer than N/4.
[LIT] So a "cut the plane in half and solve each half" decomposition is *not* the
separator idea; the strip *width* versus *spacing* ratio is what buys the bound.

## 3. Why it wins
The invariant is a **potential-function statement**: for every edge of the tour
that crosses the strip, the edge has length ≥ the strip width a (it must cross two
parallel lines at distance a). So

  boundary cost ≤ (number of crossing edges) × (typical long-edge length)

and the number of crossing edges, for a tour, is bounded by the number of strip
points times the tour degree, while the *cost* of those edges is lower-bounded by a.
Recursively, the sum over the separator tree of boundary costs is bounded by
Σ over levels of (strip population × a), and choosing a ∝ 1/level makes the geometric
series terminate. This is the exact mechanism that nested dissection uses in
linear algebra and that branch decomposition uses in exact TSP. [LIT]
(Background the programme already has: hierarchical decomposition in the `FIX`
objective was **closed** as an *exact solver* (`E5-A8-003`); the present claim is
only about boundary *width*, a different statement.) [DOMAIN]

## 4. Complexity
Centerpoint exact computation is generally expensive; the constructive
approximation in O(n) or O(n log n) is what practitioners use. [LIT-UNVERIFIED]
Strip selection by sweeping orientations is O(n log n) per orientation family.
Closed-shape separator: O(Nd) to find, per node of the tree [LIT]. Memory O(n).
On this host, at n = 50k and a = 4d: 1.3 × 4 × d × n points in the strip — this
number depends entirely on how many distinct nearest-neighbour distances the
instance has. **Grid instances have d equal to the spacing for every point, so the
strip at a = 4d holds ≈ 4√n points at a√n spacing** — the bound is loose but
useful. Clustered instances have a tiny d inside the clusters and a huge d
between them, so a strip through the interior of a cluster can hold a large
fraction of the instance. This is the first precondition failure (§6).

## 5. Implementations
- **No separator package found.** The CGAL package overview page fetched this session
  (`https://doc.cgal.org/latest/Manual/packages.html`) lists convex hulls, triangulations,
  alpha shapes, mesh generation and Delaunay refinement but no geometric-separator package.
  Searched, no authoritative implementation retrieved.
- **Original theorem sources**: the fetched Geometric_separator page attributes the strip
  theorem to a paper by Fu (reference list item [8] on that page) and the closed-shape
  theorem to Smith–Wormald and Chan. Those papers were **not** fetched; the constants used
  here (2n/3, 1.3, O(√n)) are as stated on the fetched page only.
- Ground truth about **planar** separators (for contrast) is from the fetched
  Planar_separator_theorem page.
- This repo: nothing yet; `tsp/routes/r6_b1/strip_probe.py` is proposed in §13, not written.

## 6. Preconditions and known limitations
- **Minimum spacing d > 0.** TSPLIB EUC_2D *integer rounding* means many pairs
  have the same integer distance and near-duplicate coordinates exist; d in
  coordinates may be 1 unit. Then 1.3·a·d·n ≈ a·n, i.e. the strip may contain a
  constant fraction of all points. The theorem is asymptotic in d relative to
  the extent; TSP instances with n points in a 10⁵ × 10⁵ box have d ≈ extent/√n
  only for uniform data.
- **The bound is on *points*, not on *tour edges*.** A tour edge crossing the
  strip is not necessarily incident to a point inside the strip — it can cross a
  narrow part of the strip between points. [LIT] The potential argument in §3
  therefore needs an extra assumption (tour edges are "local"), which is exactly
  the near-optimal-tour locality result this programme has not yet treated as a
  theorem here. [LIT-UNVERIFIED]
- EXPLICIT matrices: no coordinates, technique inapplicable.
- Recursion depth log n; each level's strip costs O(n) to select → O(n log n) total.

## 7. TSP sub-problem match
**DECOMP**, and specifically the *boundary-size provability* the brief asked for
(Q4). What it computes: a sequence of nested strips whose total point count per
level is bounded in terms of instance spacing. What it does **not** give: a bound
on the cost of reconnecting across the strip, which is the quantity that actually
matters for tour quality.

## 8. Transfer: mechanism only
`analogy-only` for the full theorem; `mechanism` for the *construction*: even if
the constant does not transfer, the choice "least-populated strip over all
orientations at a fixed width" is a genuinely different partition rule from
k-means/spectral/quadtree partitions this programme has tried. What does not
survive: the O(√(a·d·n)) claim, unless the instance's spacing profile is measured.

## 9. Target instance families
Uniform and clustered EUC_2D, 5k–50k; the probe-relevant question is whether the
*spacing profile* d(x) varies by more than 10× across an instance, which is the
condition under which the strip bound is informative. Grid instances are the
degenerate best case (uniform d).

## 10. Integration with LKH or our stack
A wrapper that writes a sequence of nested subsets (strip interior / outside) as
`FIX`-style constraints for `tsp/mathtools/coarsen.py`'s exact compressed-tour
solvers, or as LKH patch arenas. Interface: a `*.strip` file with point ids per
level. The BUDGET use is different: use the strip-interior point count as a
*proven* work-bound for an exact sub-solve (if the strip has ≤ 60 points, the
reconnection is exactly solvable by DP).

## 11. Expected gain and its source
`[HYP]` The gain source is *budget allocation*: knowing a sub-instance has
provably ≤ 60 boundary points means the exact reconnection can be run in
microseconds and the remainder of the time reallocated. Predicted 0.2–1 % at
120 s on 10k+ instances, falsified if < 0.05 % on u5k and c5k.

## 12. Expected cost
Strip selection O(n log n) per level, O(n log n) total; exact reconnection DP
2^60 — infeasible; realistic strip sizes are 200–2000 points at n ≥ 10k, so the
"exactly solvable" regime only exists at small n or with a again large. This is
the main cost risk: the bound is *correct but loose*, and loose bounds do not buy
CPU.

## 13. Minimal falsifiable experiment
Instances: **u5k, c5k, g1k**. Control: the Round-4 partition actually used
(`E5-AUX-001` partition experiment).
- Measure for each instance and a ∈ {2d, 4d, 8d}: (i) minimum strip population
  over 360 orientations, (ii) the number of *tour edges crossing the strip* on the
  LKH reference tour, (iii) the point population predicted by 1.3·a·d·n.
- Pre-registered: the separator is *informative* iff actual strip tour crossings
  ≤ predicted point count / 6 for at least 2 of 3 instances; if instead actual
  crossings exceed the point count, the potential argument breaks and the
  direction is dropped.
- Cost: < 5 CPU-minutes. Command shape:
  `OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b1/strip_probe.py --instances u5k,c5k,g1k`
- Artifact: `tsp/routes/r6_b1/data/strip.json`.

## 14. Prior TSP attempts
Round-4 hierarchical decomposition with boundary cycles is the closest, and is a
**standing negative** (`PRIOR_COVERAGE.md` §0.7). The mechanism-level difference
claimed here is that the prior work cut for *balance* and paid an unbounded
boundary, whereas this line cuts for *minimum crossing count at fixed width* — the
bound is the object of interest, not a byproduct. Whether that difference is
enough is exactly what §13 decides. Beyond that, searched notes for "separator",
"strip", "nested dissection", "centerpoint"; found none in geometry. [DOMAIN]

## 15. Risks and kill criteria
1. **Loose bound** — as in §12. Stop if predicted population / actual crossings
   > 20 on two instances (the bound is a true-but-useless statement there).
2. **d is the wrong currency** — if the instance's spacing varies by orders of
   magnitude, the *global* d understates the strip's true population and the
   construction is dominated by us having chosen the wrong width. Stop if a
   locally-adaptive width does not restore the ratio in §13's sense.
3. **No tension with the standing negative** — if E1 shows strip partitions
   produce boundary cycles statistically indistinguishable from Round-4's, the
   direction is the same closed line with a new label.
