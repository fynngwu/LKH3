# K6-B11-011 — Wavelet / pyramid multiresolution of the point set (2-D → coarse levels → refinement)

- **Domain:** signal and image processing (multiresolution analysis, wavelet packets)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** textbook
- **Modules:** COARSE
- **Scores:** gain=1 match=1 scope=4 overhead=2 difficulty=2 maturity=5 novelty=1 cheap=3 → priority = 1+1+5+3+1 −2 −2 = **+7**
- **Sources fetched this session:** none for wavelets. `## 9` lists the background as `[LIT-UNVERIFIED]`.

## 0. Screening note (read first)

This record is `screened-out` on a *prior negative*, not on a new argument. The line it would propose is the coarse-correction line, and `E5-A5-001` closed it with an exhaustive census (at every 2-opt optimum of 10 clustered instances with n ≤ 10, the best "reorder clusters" move was 0; 3-opt improved 5/17, within-cluster moves 4/17). A wavelet pyramid is a *particular way of choosing the coarse levels*; E5-A5-001 says the coarse operator has no teeth at all in that regime, regardless of how the levels are chosen. The only way to reopen it is to show that the coarse operator has teeth at **large n**, which is the experiment in §13 and is cheap only because it needs no wavelets.

## 1. Origin problem and history

*Evidence in this section: [LIT-UNVERIFIED].* Multiresolution analysis decomposes a signal into octaves; the pyramid (Gaussian/Laplacian) is the image-processing workhorse for coarse-to-fine algorithms; for point sets, an octree or a Haar transform on a rasterised density is the natural analogue. All unverified this session.

## 2. Core mechanism and data structure

*Evidence in this section: [LIT-UNVERIFIED] for the transforms; the point-set construction is ours.*
Octree/quadtree of the city coordinates → level `ℓ` cells → one "super-city" per non-empty cell (centroid or a representative). Solve at level `L`, refine to `L+1` by fixing the coarse order and inserting the finer cities. Wavelet packets would choose the *basis* (which levels/sub-bands) adaptively; for a finite point set with a single scale parameter the packet machinery adds nothing over an octree.

## 3. Why it wins

*Evidence in this section: [HYP].*
It would win if the residual error of a local optimum were low-frequency in the pyramid basis (i.e. fixable by re-deciding the coarse order). E5-A5-001 measured the residual at 2-opt optima and found it is *never* coarse-repairable at n ≤ 10; X5-A5-003 found the low-frequency energy of the difference vector was *anti*-correlated with repair cost. **Two independent records say the low-frequency hypothesis is false in this regime.** The only open question is whether n ≈ 10^3–10^4 changes that, and that question is answered by a direct coarse-vs-fine repair census, not by building a pyramid.

## 4. Complexity

*Evidence in this section: [LIT-UNVERIFIED].* Octree: `O(n log n)`. Haar on a raster: `O(N²)` in the raster side `N` — the memory trap (see §6).

## 5. Implementations

*Evidence in this section: —* Not fetched. `pywt`/`scipy.signal` exist; irrelevant given the screen.

## 6. Preconditions and known limitations

*Evidence in this section: [HYP].* Wavelets need a *uniform* domain (a grid). Point sets are not uniform, so rasterisation injects the grid artefact — the same confound as K6-B11-009 and the defining property of the `g1k`/`g10k` family. On EXPLICIT matrices there is no domain at all.

## 7. TSP sub-problem match

`COARSE` only, and that is the closed module.

## 8. Transfer: whole algorithm or mechanism only

`analogy-only`.

## 9. Unverified background

*Not fetched; no numbers.*
- `[LIT-UNVERIFIED]` Haar/orthogonal wavelets form a multiresolution analysis with a two-scale relation; wavelet packets generalise the basis choice.
- `[LIT-UNVERIFIED]` The Laplacian pyramid stores differences between successive low-pass levels; coarse-to-fine refinement is standard in image registration and optical flow.

## 10. Integration with LKH or our stack

None proposed.

## 11. Expected gain and its source

*Evidence in this section: [HYP].* Predicted **0 %** given E5-A5-001; the screen is the prediction.

## 12. Expected cost

*Evidence in this section: [HYP].* Not costed; would be `O(n log n)` if revived.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP], pre-registered — and this is the only experiment worth running, costing no wavelets.*
Take `pr1002`, `c1k`, `eil101`; run a deterministic 2-opt + Or-opt descent to a local optimum `T`; build a 2-level octree partition (depth chosen so that ~10–30 cells at the coarse level); compute the best coarse reordering (permuting cells and directions, exactly the E5-A5-001 move class) and the best 3-opt move; report both. **If the coarse reordering's best gain is again 0 on all three instances, the multiresolution line — in any basis — stays closed at scale, and this record (and K6-B11-012's COARSE part) is permanently archived.** Success threshold for reopening: a coarse reordering that improves on ≥ 2/3 instances *and* whose gain is not reproducible by 3-opt.

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED].* `E5-A5-001` (exhaustive n ≤ 10), `X5-A5-003` (spectral low-frequency energy), and the closed multigrid line (`C-MG-001` adjacent). The programme's Round-5 table lists "coarse reordering" as CLOSED with evidence.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria.*
1. Re-proposing a closed line without a new mechanism (exactly what this record avoids by screening itself).
2. Rasterisation confound on grid instances.
3. Even if reopened, the cost of a pyramid is paid once but the gain must exceed the alternative (a direct coarse census), which is cheaper.
