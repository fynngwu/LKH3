# K6-B4-015 — Algebraic distance as a coarse-space preconditioner (wavelets / spectral coarsening)

- **Domain:** numerical mathematics — algebraic wavelet preconditioners and algebraic distance
- **Route:** B4
- **Owner:** b4-multiscale2
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** research-frontier
- **Modules:** DECOMP, COMPRESS
- **Scores:** gain=1 match=2 scope=3 overhead=2 difficulty=3 maturity=2 novelty=2 cheap=3 → priority=3
  (arithmetic: 1+2+2+2+2 − 3 − 2 = 4; the sheet value is **4**.)
- **Sources:** searched this session — arXiv query `all:"hierarchical matrix"` returned
  related entries but **no algebraic-distance or algebraic-wavelet source was fetched**;
  the open-source lenses (`AlgebraicDistance` in PETSc; `pyamg`'s AMG solver on the
  Laplacian) were **not** fetched. Therefore no `[LIT]`/`[DOMAIN]` factual claim is made
  below; the content is `[LIT-UNVERIFIED]` and numeric-free.

## 1. Origin problem and history
`[LIT-UNVERIFIED]` Algebraic distance cheaply estimates graph distance by a few Jacobi
sweeps on random vectors; it gives AMG a geometry-free notion of nearness. Algebraic
wavelets (smoothed aggregation) build coarse basis functions from aggregates; they
give a multiscale decomposition of functions on the graph.

## 2. Core mechanism and data structure
`[LIT-UNVERIFIED]` a few sweeps of `x ← omega x + (1−omega) P x` on random `x`, then
`d(u,v) = ||x_u − x_v||`; aggregates by algebraic distance; a Gaussian elimination
by aggregates produces the coarse basis.

## 3. Why it wins
`[LIT-UNVERIFIED]` The distance is cheap, robust to anisotropy, and geometry-free.

## 4. Complexity
`[LIT-UNVERIFIED]` `O(sweeps × nnz)`, one vector per step.

## 5. Implementations
PETSc `PCGAMG` `AlgebraicDistance`; `PyAMG` smoothed aggregation. Licences not read;
not fetched this session.

## 6. Preconditions and known limitations
Requires a graph on which distance is meaningful; our tour is *already* a geometric
object, so a geometry-free distance is not obviously needed. And `X5-A5-003` measured
that the Laplacian energy of the tour-difference vector is a *worse* predictor than edge
count — the nearest measured object in the programme.

## 7. TSP sub-problem match
`DECOMP`: use algebraic distance to propose the anchor partition instead of tour-cut
arcs (K6-B4-004). This is an alternative partition *source* for the same scheme.

## 8. Transfer: whole algorithm or mechanism only
`mechanism` (partition source).

## 9. Target instance families
EXPLICIT-matrix instances (no coordinates) — the only family where a geometry-free
partition adds anything over Euclidean clustering.

## 10. Integration with LKH or our stack
Input to K6-B4-004's anchor partition.

## 11. Expected gain and its source
`[HYP]` 0 over the tour-derived partition (which uses only the tour and the matrix).

## 12. Expected cost
A few sweeps, `O(nnz)`.

## 13. Minimal falsifiable experiment
Only if K6-B4-004's tour-derived partition fails: swap the partition source on the same
2 dev instances. Not worth separate CPU.

## 14. Prior TSP attempts
`X5-A5-003` (spectral energy worse than edge count) is the measured negative that makes
this line unpromising. Searched arXiv/sources this session: none fetched.

## 15. Risks and kill criteria
**Screened-out**: no fetched authoritative source, spectral handling of the tour
already measured negative, and the tour itself is a free geometry-free partition
source (K6-B4-004) that dominates it.
