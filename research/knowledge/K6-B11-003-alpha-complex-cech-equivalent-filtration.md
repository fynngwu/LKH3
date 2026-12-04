# K6-B11-003 — Alpha complex (Delaunay + circumradius filtration) as the *other* Čech-equivalent topological handle

- **Domain:** computational topology / computational geometry (α-shapes, Delaunay filtration)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production (GUDHI + CGAL); textbook construction
- **Modules:** DECOMP, CLASSIFY
- **Scores:** gain=2 match=3 scope=2 overhead=3 difficulty=4 maturity=4 novelty=2 cheap=3 → priority = 2+3+4+3+2 −3 −4 = **+7**
- **Sources:**
  - https://gudhi.inria.fr/doc/latest/group__alpha__complex.html — Alpha_complex is built from the **finite cells of a Delaunay triangulation**; filtration value = **square of the circumradius** if the circumsphere is empty ("Gabriel"), else the min of the codimension-1 cofaces; "for people only interested in the topology of the Alpha complex (for instance persistence), Alpha complex is **equivalent to the Čech complex** and much smaller"; default kernel `CGAL::Epeck_d` is safe, `Epick_d` faster but filtration values "can exceptionally be arbitrarily bad"; requires CGAL and Eigen. Supported §2, §4, §6 and the caveat in §5.
  - https://gudhi.inria.fr/python/latest/rips_complex_user.html — Rips as the clique complex of a proximity graph, with `max_dimension` default 1. Used for the comparison in §2.
  - https://raw.githubusercontent.com/GUDHI/gudhi-devel/master/LICENSE — MIT for GUDHI itself.

## 1. Origin problem and history

*Evidence in this section: [LIT] for the construction; [LIT-UNVERIFIED] for the history.*

The α-complex is the classical answer to "give me a subcomplex of the Delaunay triangulation whose topology follows the radius of a growing union of balls, but whose size does not grow with the radius". It was invented for shape reconstruction before persistent homology existed, and it is the natural filtration for point sets in low dimension. It matters here because it is the *only* Čech-equivalent filtration whose size is controlled by the Delaunay complex rather than by ε and by the flag expansion. [LIT]

## 2. Core mechanism and data structure

*Evidence in this section: [LIT].*

- Input: points in `R^d` (d = 2 here), no distance matrix required.
- Build the Delaunay triangulation (CGAL); take the **finite** cells. In 2-D this is `O(n)` cells.
- Filtration: each simplex σ gets value `α²(σ)` = squared circumradius if σ is Gabriel, else `min` over its codimension-1 cofaces (the manual gives the exact propagation loop: process dimensions from high to low, propagate `min(f(σ))` down to non-Gabriel faces, then `make_filtration_non_decreasing()` and `prune_above_filtration()`).
- Then standard persistence on the resulting `SimplexTree`.
- The crucial structural fact: because the complex is a subcomplex of the Delaunay triangulation, its edges are Delaunay edges. The programme already knows (X-1 counterexample, `research/notes/mc-prob.md`) that optimal tours are **not** contained in the Delaunay graph, so the α-complex edges are not a candidate set for the tour.

## 3. Why it wins

*Evidence in this section: [HYP].*

Its value over Rips is purely an algorithmic-cleanliness value: for *topological* questions (K6-B11-002) it gives Čech topology with `O(n)` simplices instead of a blow-up. For TSP decisions it adds nothing that K6-B11-001 and K6-B11-002 do not already provide, and it cannot provide candidate edges. The honest reason to keep the record is that K6-B11-002 cannot be costed without it.

**Why over |E|?** It is not a predictor at all; it is an alternative *construction* of the same object. No comparison to |E| is owed here, and the priority score reflects that.

## 4. Complexity

*Evidence in this section: [LIT] for size; [LIT-UNVERIFIED] for Delaunay constants.*

- Delaunay in 2-D: `O(n log n)` expected (randomised incremental).
- α-complex: `O(n)` cells; persistence on `O(n)` cells is `O(n)` to `O(n log n)` in practice.
- The GUDHI caveat is explicit: `exact=false` (default) only guarantees a small multiplicative error on filtration values and "an empty exact interval may become a non-empty approximate interval" — i.e. numerically near-degenerate configurations can produce spurious zero/degenerate bars. For TSPLIB coordinates (integers in a box), cocircular quadruples are *common*, so this matters. Use `Epeck_d` (default, safe) rather than `Epick_d` for this route. [LIT]
- Requires CGAL build (compile-time cost on this host, not read here).

## 5. Implementations

*Evidence in this section: [LIT] for the GUDHI licences read; everything else flagged.*

| package | licence read | note |
|---|---|---|
| GUDHI `Alpha_complex` | GUDHI MIT; **CGAL and Eigen licences not read this session** | module requires CGAL; its licence family is not the same as GUDHI's and must be checked before vendoring |
| `scipy.spatial.Delaunay` | not read | gives the triangulation; we would have to write the α-filtration ourselves (~100 lines) — viable and licence-clean |
| our own | repo-internal | the fallback |

## 6. Preconditions and known limitations

*Evidence in this section: [LIT], [LIT-UNVERIFIED].*
- Needs coordinates. EXPLICIT TSPLIB matrices cannot use it.
- Cocircular / co-linear degeneracies in integer coordinates produce zero-length bars; `exact=true` is very slow (manual) and `exact=false` can create spurious tiny intervals (manual). A practical filter is `min_persistence > k × lattice constant`.
- The α-complex is *not* a candidate-graph generator: its edges are Delaunay edges and optimal tours leave the Delaunay graph in 1–12 % of small random instances (X-1 counterexample). Do not propose it for `CAND`.

## 7. TSP sub-problem match

*Evidence in this section: [HYP].*
`DECOMP` and `CLASSIFY`, exactly as K6-B11-002, but with a cheaper engine. Does not match `CAND`, `LOCAL` or `COARSE`.

## 8. Transfer: whole algorithm or mechanism only

`mechanism` — and the mechanism is shared with K6-B11-002. This record is infrastructure, not an independent idea.

## 9. Target instance families

*Evidence in this section: [HYP].*
Euclidean 2-D only (all TSPLIB `EUC_2D`/`CEIL_2D`/`ATT` instances, the generated families, grid instances where cocircularity is worst). Never EXPLICIT.

## 10. Integration with LKH or our stack

Standalone pre-processing invoked by whatever consumes K6-B11-002's loops; emits the same JSON (interior sets, rim sets, filtration values). No LKH coupling.

## 11. Expected gain and its source

*Evidence in this section: [HYP].*
No independent gain. Its gain is the *cost saving* that makes K6-B11-002 affordable: converting an exponential-size 2-skeleton Rips into an `O(n)` complex. Predicted saving: an order of magnitude in time and memory for the H₁ computation; falsified if the α-complex build (CGAL) costs more than the Rips it replaces at n = 1 000–5 000 on this host.

## 12. Expected cost

*Evidence in this section: [LIT-UNVERIFIED].*
One-time CGAL compile (high on a 24-core shared host) + `O(n log n)` per instance. Memory `O(n)`. Amortised across all instances once built.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP].*
Deferred: this record is only needed if K6-B11-002 passes its own test. If it does: build the α-complex for `c1k` and compare the H₁ diagram to the Rips H₁ diagram at the same `min_persistence` (Jaccard on bars above threshold, ≥ 80 % match expected from the Čech equivalence) and compare wall-clock. No probe was run.

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED].*
Searched the programme: α-shapes appear only as a B1 boundary item; the X-1 counterexample is the relevant prior *negative* and is quoted in §2. No TSP use of α-complex persistence found in the records.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria.*
1. K6-B11-002 is killed ⇒ this record has no consumer; archive it.
2. CGAL cannot be built on this host within the block ⇒ fall back to the scipy-Delaunay + own filtration path.
3. Coordinate degeneracies make the diagram unusable without exact arithmetic ⇒ restrict to generated float-coordinate instances and say so.
