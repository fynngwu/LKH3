# K6-B11-017 — Sobel / steerable-filter orientation coherence of the point set as an instance descriptor

- **Domain:** image processing (differential filters, steerable filters)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** textbook
- **Modules:** CLASSIFY
- **Scores:** gain=1 match=2 scope=4 overhead=2 difficulty=2 maturity=5 novelty=1 cheap=3 → priority = 1+2+5+3+1 −2 −2 = **+8**
- **Sources fetched this session:** none for image filtering. `## 9` holds the background as `[LIT-UNVERIFIED]`.

## 1. Origin problem and history

*Evidence in this section: [LIT-UNVERIFIED].* Edge detectors and steerable filters compute local orientation from image gradients; structure tensors summarise orientation coherence over a window. Unverified this session.

## 2. Core mechanism and data structure

*Evidence in this section: ours.*
Rasterise the city density, smooth it, compute gradients `(g_x, g_y)` and the structure tensor `J = Σ w·(g g^T)` in a window; its eigenvector ratio is an anisotropy measure (`(λ1−λ2)/(λ1+λ2)`). On an elongated instance this is a number near 1; on a uniform one near 0 — i.e. a **shape descriptor**.

## 3. Why it wins

*Evidence in this section: [HYP].* It is a scalar (or a few scalars) summarising global shape. The programme already has shape features (convex-hull elongation, aspect ratio, MST edge distribution) computed without a raster, and the raster injects a grid confound exactly on the grid family. Any claim that the structure-tensor anisotropy adds information over hull elongation must be made as a classifier comparison (as in K6-B11-012 §13), and the prior is that it does not: elongation is a second moment, anisotropy of the smoothed density is proportional to a smoothed second moment.

## 4. Complexity

*Evidence in this section: [LIT-UNVERIFIED].* Linear in raster size `O(N²)`, not in `n`.

## 5. Implementations

*Evidence in this section: —* Not fetched; `scipy.ndimage` would do it.

## 6. Preconditions and known limitations

*Evidence in this section: [HYP].* Raster resolution is a hyperparameter; the answer depends on it. Point sets with `n` ≈ 10^3 in a large domain produce very sparse rasters.

## 7. TSP sub-problem match

`CLASSIFY` only.

## 8. Transfer: whole algorithm or mechanism only

`analogy-only`.

## 9. Unverified background

*Not fetched; no numbers.*
- `[LIT-UNVERIFIED]` Steerable filters synthesise a response at any orientation from a small basis.
- `[LIT-UNVERIFIED]` Structure tensor eigenvectors give the dominant orientation; the eigenvalue ratio measures coherence.

## 10. Integration with LKH or our stack

Feature table only; S1 owns `F6-*`.

## 11. Expected gain and its source

*Evidence in this section: [HYP].* Predicted: no accuracy gain over hull elongation ⇒ screened out.

## 12. Expected cost

*Evidence in this section: [HYP].* `O(N²)` per instance; small.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP].* Only if revived: classifier with (hull elongation, aspect, MST quantiles) vs + anisotropy on the S1 families; success = +3 points. Not run.

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED].* Shape/length features are in the F4-* family; a raster-based orientation feature has not been tried.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria.*
1. Redundant with second-moment shape features.
2. Raster confound.
3. CLASSIFY is B10's and S1's module; duplication risk.
