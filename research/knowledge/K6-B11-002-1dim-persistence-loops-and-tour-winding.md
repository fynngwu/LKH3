# K6-B11-002 — 1-dim persistent homology: loops, holes and whether the tour winds around them

- **Domain:** computational topology (H₁ persistence of the Rips / Čech filtration)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production (GUDHI), with an exact small-case check we can own
- **Modules:** CLASSIFY, CAND, DECOMP
- **Scores:** gain=2 match=3 scope=2 overhead=3 difficulty=2 maturity=4 novelty=4 cheap=4 → priority = 2+3+4+4+4 −3 −2 = **+12**
- **Sources:**
  - https://gudhi.inria.fr/python/latest/rips_complex_user.html — "The Vietoris-Rips complex is a simplicial complex built as the **clique-complex of a proximity graph**"; "expands the simplicial complex (adds the simplices corresponding to cliques) when required. The expansion can be stopped at dimension `max_dimension`, **by default 1**"; `collapse_edges()` + `expansion()` "gives the same persistence diagram as one would get with a plain use of RipsComplex, with a complex that is often significantly smaller". Supported §2 and the cost argument in §4.
  - https://raw.githubusercontent.com/GUDHI/gudhi-devel/master/src/Rips_complex/doc/Intro_rips_complex.h — Rips as a subset of points "whose diameter is smaller than some given threshold", "exponential in the number of vertices" ⇒ restricted by threshold and skeleton; "most often used as an approximation of the **Čech** complex … they share the same 1-skeleton and are multiplicatively 2-interleaved or better". Supported §6 (what a hole in Rips means geometrically).
  - https://gudhi.inria.fr/doc/latest/group__alpha__complex.html — Alpha complex from Delaunay cells; "for people only interested in the topology … Alpha complex is **equivalent to the Čech complex** and much smaller". Supported the alternative construction in §2 and its licence/CGAL note in §5.
  - https://gudhi.inria.fr/python/latest/witness_complex_user.html — landmark-based weak/strong witness complex (landmarks are the vertices; witnesses decide the simplices). Supported the sparse-H₁ option.
  - https://gudhi.inria.fr/python/latest/persistence_graphical_tools_user.html — `simplex_tree.persistence(min_persistence=…)` and the barcode/diagram/density plotters. Supported the interface in §10.
  - https://raw.githubusercontent.com/GUDHI/gudhi-devel/master/LICENSE — MIT.

## 1. Origin problem and history

*Evidence in this section: [LIT] for the complexes; [LIT-UNVERIFIED] for the general history.*

H₁ persistence answers "does this point set have a hole, of what radius, and how robust is it?" The filtration is the radius-ε union of balls; the Vietoris–Rips complex on the ε-neighbourhood graph is a cheap surrogate for that union, and it produces a birth and a death for each loop: a loop is born when a ring closes and dies when the enclosed cavity is filled. In the origin field the consumer is shape analysis: the hole of a torus, the annulus in a donut-shaped dataset. [LIT for the two complexes and the role of `max_dimension`; LIT-UNVERIFIED for the shape-analysis history.]

For TSP the object of interest is not the homology of the *point set* but whether the *tour* wraps around it. Those are different questions, and conflating them is this record's main risk.

## 2. Core mechanism and data structure

*Evidence in this section: [DOMAIN].*

1. Build the ε-neighbourhood graph `G_ε` (equivalently the 1-skeleton of Rips, i.e. d ≤ ε).
2. Expand to the flag complex truncated at dimension `max_dimension=2` if 2-simplices are needed to *kill* loops (for H₁ you need 2-simplices; a graph alone has H₁ = cycle space, which is not what a hole is).
3. Reduce the boundary matrix of the resulting filtration (standard persistence algorithm), or use GUDHI's `SimplexTree.persistence()`, which gives `(dim, (birth, death))` pairs.
4. Truncation is not optional: build `G_ε` up to some `max_edge_length` **first**, then `collapse_edges()` then `expansion(max_dimension=2)`; GUDHI documents this as giving the same diagram at lower cost. [LIT]

The statistic we would use is a list of **persistent loops**: for each loop `γ`, the pair `(r_birth, r_death)` and a representative cycle. Only loops with `r_death/r_birth` well above 1 (or absolute persistence above a threshold) are "real holes".

## 3. Why it wins

*Evidence in this section: [HYP], with the reason stated against the |E| baseline.*

The claim that is cheap and falsifiable is not "H₁ predicts cost" but: **on an instance with a real hole, the optimal tour is an annulus-covering circle for that hole, so it crosses every radial line from the hole's centre exactly once and uses only edges that stay on the rim.** If that is true, then a persistent loop's representative cycle *separates* the instance into inside/outside, and the tour's inside portion and outside portion are two separate paths whose junction points are predicted by the hole, not by the clusters. That is a genuine mechanism: the 2-opt move that would "fix" a tour crossing a hole badly is not visible in the tour's own edge set as a local pattern.

**Why a scalar over |E|?** `|E|` is per-tour and counts everything; a persistent loop is per-instance and carries a *radius* and a *location*, so it cannot be reproduced by any count of tour edges. Unlike the spectral energy of X5-A5-003, which is a scalar summary of the difference vector, a loop locality gives a **set of vertices** (those inside the hole) which a decomposition or a kick can act on. The moment it is reduced to a scalar ("number of loops", "total persistence"), it becomes the spectral failure mode again, and we must not let it.

## 4. Complexity

*Evidence in this section: [LIT] for the flags and the exponential-size warning; [LIT-UNVERIFIED] for host constants.*

- `G_ε` construction from coordinates: `O(n log n + m)` with a k-d tree if ε is small, `O(n²)` if ε is large enough that ε-neighbourhood is a large fraction of all pairs.
- Expansion and boundary-matrix reduction: the complex can be exponential in `n` — GUDHI's own intro says so. With `max_dimension=2` and a modest ε, the simplex count is dominated by triangles, which is where the cost is. `collapse_edges()` first is the documented mitigation. [LIT]
- For a 1 002-city instance on a 1–3 GB host, the practical recipe is ε ≈ a few kNN distances, `max_dimension=2`, and a hard cap on simplex count; anything else will run out of memory before it runs out of time.
- Alpha complex instead of Rips: Delaunay has `O(n)` cells in 2-D, so H₁ (and H₂) of the α-complex is near-linear in practice and is *provably* Čech-equivalent for topology purposes. This is the recommended path for Euclidean instances, but it needs CGAL (see §5). [LIT]

## 5. Implementations

*Evidence in this section: [LIT].*

| package | licence (read) | note |
|---|---|---|
| GUDHI Rips / SimplexTree | MIT | `RipsComplex(points=…, max_edge_length=…).create_simplex_tree(max_dimension=2)`; `collapse_edges()` before `expansion()` |
| GUDHI Alpha_complex | MIT module; requires **CGAL** and Eigen (their licences not read here) | Čech-equivalent, much smaller (LIT) |
| GUDHI Witness_complex (Euclidean) | **GPL v3 for the Euclidean versions** (manual); MIT otherwise | do not vendor Euclidean witness complexes; use non-Euclidean classes with our own landmark lists if needed |
| union-find cycles / `scipy.sparse.csgraph` | n/a | only gives the cycle space, not persistence |

Vendoring: GUDHI's Python package is the only realistic route for H₁ at n ≥ 1 000; our own boundary-matrix code is fine for n ≤ ~200 and is what an independent check should use.

## 6. Preconditions and known limitations

*Evidence in this section: [DOMAIN], [LIT] for the Čech/Rips relationship.*

- **A hole must exist and be visible at a scale.** Uniform random points on a square have a small, noisy H₁ with many short-lived loops; the dominant feature is at the boundary scale and is an artefact of the sampling domain. H₁ is meaningful on *holey* instances (annuli, scenes with obstacles) and on clustered instances separating cavity-rich regions, not on uniform ones.
- **Rips ≠ Čech.** Rips is an approximation of the Čech complex; the two are multiplicatively 2-interleaved on the 1-skeleton (LIT). A persistent loop of Rips at radius `r` is a loop of the union-of-balls at a radius between `r/2` and `r`. Any statement about "the tour winds around the hole of radius R" must say which complex produced R.
- **EXPLICIT instances have no coordinates** and therefore no α complex and no Euclidean witness complex. The Rips complex on the distance matrix is still definable but the "hole" has no geometric interpretation.
- **The tour wraps or not is independent of the point set's homology.** A tour can avoid encircling a hole by going around the outside, and an optimal tour can cut through a hole-adjacent corridor if points sit there. The claim in §3 is a *statement about families where the hole is empty*, and that precondition must be checked, not assumed.

## 7. TSP sub-problem match

*Evidence in this section: [HYP].*
- `DECOMP`: the inside/outside split of a persistent loop is a decomposition the tour must respect.
- `CAND`: the rim edges (near the loop's representative cycle) are a candidate set with an unusual property — they are exactly the edges that let the tour "walk around" the hole cheaply.
- `CLASSIFY`: `(number of loops with death/birth > 1.5, max total persistence)`.
- Nothing in H₁ says which of two clusters is visited first, so it is not `COARSE`.

## 8. Transfer: whole algorithm or mechanism only

*Evidence in this section: [DOMAIN], [HYP].*
`mechanism`. The computation transfers unchanged (GUDHI runs on the TSPLIB matrix). What is *not* transferable is the objective: shape analysis wants the diagram; we want a *subset of vertices* and a *rim edge set*. The whole-algorithm transfer (treat the diagram as a fingerprint) is the spectral failure mode in a different dress.

## 9. Target instance families

*Evidence in this section: [HYP].*
- Best: holey instances — which the harness suite does **not** contain (S1 note: uniform / clustered / grid / mixed only). This is an instance-family gap worth flagging to S1: a ring-with-clusters instance would make the claim directly testable.
- Second best: `c1k`, `c5k` if clusters leave real cavities between them.
- Worst: `u1k`, `u5k` (uniform; H₁ is a boundary artefact) and EXPLICIT matrices.

## 10. Integration with LKH or our stack

*Evidence in this section: [HYP].*
Standalone stage, not an LKH patch. Output: for each loop above the persistence threshold, the *interior vertex set* and the *rim vertex set*, as a JSON next to the instance. S1's `coarsen.py` can take the interior set as a lock or as an `FIX` group; a kick generator (PERTURB) can "rotate" the inside path. GUDHI call shape for the prototype: `RipsComplex(points=X, max_edge_length=eps)` → `create_simplex_tree(max_dimension=2)` → `persistence(min_persistence=…, max_dimension=2)` (names as in the fetched manual).

## 11. Expected gain and its source

*Evidence in this section: [HYP].*
Predicted direction: better tours on holey / cavity-rich families only; **0 % on uniform/random geometry** by construction. Magnitude bracket: **0.3–2 %** on a holey family at equal budget; falsified if < 0.1 %. The gain comes from *fewer trials*: the solver starts or restarts from a tour already organised around the hole, instead of discovering the hole's rim by local search.

## 12. Expected cost

*Evidence in this section: [LIT] for the simplex blow-up; [LIT-UNVERIFIED] for host timing.*
Once per instance. For n = 1 000–5 000, a 2-skeleton Rips at a small ε is seconds to minutes and tens to hundreds of MB; this is the most expensive object in this route and the reason `overhead=3`. Amortised if the loop structure is used once (a partition or an initial tour), repeated and futile if used per trial.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP], pre-registered.*

No probe was run for this record (the route's one probe went to K6-B11-001). The cheapest decisive test:

| item | value |
|---|---|
| instances | a **constructed** holey family (ring of clusters with an empty core) plus `c1k`, `c5k`; n = 1 000 |
| computation | GUDHI Rips H₁; take the loop with the largest persistence; its interior set `I` and rim set `R` |
| measurement | (a) in the incumbent tour T, count the number of T-edges that cross any ray from the hole centre (a "winding violation" count, exactly computable), versus the same count for the reference tour (interpretation only, never a solver input); (b) cost of T with `I` forced to a single contiguous block (a FIX lock) vs without |
| control | the same number of random convex blobs of the same size, so the lock has the same size and the only difference is the loop structure |
| threshold | loop-interior lock improves cost on ≥ 2/3 holey instances by > 0.1 %, and the random-blob control does not (paired, same budget) |
| cost | ≤ 1 CPU-hour, memory ≤ 1 GB |

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED].*
Searched the programme's records for "persistent homology", "loop", "hole": none. Searched for topological *decomposition* devices: B1's Delaunay work and the X-1 counterexample (`research/notes/mc-prob.md`) show optimal tours are not contained in Delaunay/Gabriel/RNG graphs — relevant because it means a rim made of Rips/α edges can be *right around the hole* without being *in the tour* for other reasons. External TSP + persistent-homology literature was not fetched this session.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria.*
1. The harness suite has no holey instance family ⇒ the claim cannot be tested on dev data; construct the family first or drop the line.
2. The cost of a 2-skeleton Rips exceeds the entire block budget at n ≥ 1 000 on this host ⇒ use α complex (needs CGAL, GPL-adjacent) or restrict to n ≤ 500.
3. Winding-violation count does not separate reference tours from incumbent tours on the holey family ⇒ the tour does not "wind around" the hole in the claimed way, and only the CLASSIFY features survive.
