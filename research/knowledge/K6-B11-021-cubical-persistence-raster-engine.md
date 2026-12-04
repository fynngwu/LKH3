# K6-B11-021 — Cubical complex / periodic cubical persistence executed on a rasterised field of the tour

- **Domain:** signal and image processing + computational topology (cubical persistence, h0/min-tree)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production (GUDHI `CubicalComplex`, `PeriodicCubicalComplex`)
- **Modules:** CLASSIFY, DECOMP
- **Scores:** gain=1 match=3 scope=4 overhead=1 difficulty=3 maturity=3 novelty=3 cheap=3 → priority = 1+3+3+3+3 −1 −3 = **+9**
- **Sources:**
  - https://gudhi.inria.fr/python/latest/cubical_complex_user.html — cubical complex as "**bitmaps**": the whole complex stored as "a vector of the filtration values" plus the bitmap dimensions, from which dimension, neighbourhood, boundary and co-boundary of every cube are determined by modulo arithmetic; filtration given "**at the maximal cubes or at the vertices, and it is then extended by the lower star filtration to all cubes**"; example `CubicalComplex(top_dimensional_cells=np.array(...))` giving "dimension 2 - 49 simplices" for a 3×3 input (i.e. `(2n+1)^d` cells); **periodic boundary conditions**: `PeriodicCubicalComplex(..., periodic_dimensions=[True, False])` treats opposite sides as the same, making a torus when periodic in all directions. Licence MIT. Referenced theory: Kaczynski–Mischaikow–Mrozak *Computational Homology*; Wagner–Chen–Vuçini on efficient cubical persistence (both listed in the manual's bibliography — cited as the manual's references, not fetched).
  - https://gudhi.inria.fr/python/latest/persistence_graphical_tools_user.html — diagram/barcode/density plotting of the resulting diagrams.

## 1. Origin problem and history

*Evidence in this section: [LIT].*
Cubical complexes are the natural topology of images: an `m × m` array of pixels is a 2-dimensional cell complex, and its sublevel/superlevel persistence is the image's topological description. GUDHI's implementation stores the complex in bitmap form and computes everything by indexing — the cheapest complex in the library. The periodic variant is for images on a torus. [LIT]

## 2. Core mechanism and data structure

*Evidence in this section: [LIT] for the object; the TSP field is ours.*

- **Field.** Rasterise the instance into an `m × m` grid (the domain bounding box). Two candidate scalars per cell:
  - `h0(cell)` = count of cities in the cell (a discrete density, noise-dominated);
  - `d1(cell)` = distance from the cell centre to the nearest city (a distance transform) — this is the *discrete version of K6-B11-009's medial axis*: the maximal cells of `d1` are the skeleton, and the persistence pairs of the superlevel set of `−d1` are the holes and the skeleton branches. In 2-D, superlevel-set persistence of a distance transform gives exactly the **min-tree/max-tree/gap-trees** of mathematical morphology. [DOMAIN: the cell complex; the equality with the distance-transform skeleton is a definition-level observation]
- **Periodicity.** If the *instance domain is periodic* (the harness's grid family and some cluster families are rectangular, not toroidal), a periodic complex gives the skeleton's wraparound in one call; if the domain is genuinely bounded (TSPLIB), the non-periodic complex is the right one. Mixing them up creates a boundary artefact that looks like a feature.

## 3. Why it wins

*Evidence in this section: [HYP].*

The one mechanism: **the distance-transform persistence diagram is a completely different, and much cheaper, realisation of K6-B11-002's hole finder.** It needs no simplicial complex, no CGAL; GUDHI's cubical complex stores `(2m+1)²` values for an `m²` image and does the reduction on that. For `m = 256`, that is 263 k cells — well inside the memory cap, and about the size at which TSPLIB instances actually have their structure. So this record is the *fallback engine* for the hole question if the Rips 2-skeleton blows up (K6-B11-002 §4), and it is also the natural engine for K6-B11-009's skeleton.

**Why over |E|?** It is an engine, not a statistic; the statistic is K6-B11-002's. Priority is capped by this.

## 4. Complexity

*Evidence in this section: [LIT] for the bitmap size; [HYP] for the reduction cost.*
Cells `≈ (2m+1)²` for an `m × m` image. Standard 2-D cubical persistence reduction is near-linear in cells in practice; at `m = 256` that is 263 k cells, milliseconds to seconds.

## 5. Implementations

*Evidence in this section: [LIT].* GUDHI `CubicalComplex(top_dimensional_cells=…)` / `PeriodicCubicalComplex(..., periodic_dimensions=…)`, `simplex_tree.persistence()`; MIT (page). Rasterisation: `scipy.spatial.cKDTree` + numpy histogram (or `scipy.ndimage` for the distance transform).

## 6. Preconditions and known limitations

*Evidence in this section: [LIT], [HYP].*
- **Rasterisation is lossy and injects a grid.** This is the same confound as K6-B11-009/012/017, and it is acute here because the grid family (`g1k`) is already on a lattice: the raster and the instance share a scale, so any persistence feature may be the instance's lattice, not its structure. The mitigation is to choose `m` so that the cell size is not a multiple or a divisor of the instance's lattice spacing, and to test on non-grid families first.
- Periodic vs bounded: documented to change the complex's topology (torus vs rectangle) — must be chosen from the instance, never by default. [LIT]
- The filtration at vertices uses a lower-star extension automatically; putting the field at cells vs vertices gives different (dual) diagrams — a real, easy-to-miss choice.
- The raster side `m` is a hyperparameter with a first-order effect; report the diagram's rank vs `m` as a stability check.

## 7. TSP sub-problem match

`DECOMP` (via the holes/skeleton at K6-B11-009/002), `CLASSIFY` (diagram features).

## 8. Transfer: whole algorithm or mechanism only

`mechanism`: an alternative engine. Everything it computes is already specified by K6-B11-002/K6-B11-009.

## 9. Target instance families

*Evidence in this section: [HYP].* TSPLIB Euclidean instances at `n` in the thousands (cities per cell ≈ 10 for `m` chosen sensibly), clustered, holey (constructed). Avoid `g1k`/`g10k` for development, use them for a confound check.

## 10. Integration with LKH or our stack

A module `raster_persistence(D_or_XY, m, field, periodic) -> diagram`, consumed by K6-B11-002 and K6-B11-009. Standalone.

## 11. Expected gain and its source

*Evidence in this section: [HYP].* No independent gain; its gain is *affordability* of the hole/skeleton questions (an order of magnitude cheaper than a 2-skeleton Rips at `n` ≥ 1 000). Falsified if the rasterisation error changes the diagram's significant bars (compare with the Rips diagram on `eil101`, where both are computable).

## 12. Expected cost

*Evidence in this section: [HYP].* `O(m²)` memory (263 k doubles ≈ 2 MB at `m = 256`); seconds per instance.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP], pre-registered.* On a constructed annulus instance with known hole radius `R`: compute the superlevel H₁ of `−d1` at `m ∈ {64, 128, 256}` and check that the birth radius of the loop is within one cell size of `R` at all three `m` (a *recovery* test with ground truth, not a correlation). If the loop is not recovered at `m = 256`, the rasterisation is too lossy and the engine is rejected. Cost ≤ 10 CPU-minutes. Not run.

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED].* None; the closest prior is K6-B11-001's probe, which used a k-NN graph rather than a raster.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria.*
1. Rasterisation loses the hole on the ground-truth annulus ⇒ engine rejected.
2. Grid confound on lattice instances.
3. It is an engine with no claim of its own — if K6-B11-002 is killed, archive it too.
