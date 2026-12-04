# K6-B11-012 — Watershed / morphological granulometry as instance classifiers

- **Domain:** signal and image processing (mathematical morphology, watershed)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** textbook / production in image processing
- **Modules:** CLASSIFY
- **Scores:** gain=1 match=2 scope=5 overhead=2 difficulty=2 maturity=4 novelty=2 cheap=3 → priority = 1+2+4+3+2 −2 −2 = **+8**
- **Sources fetched this session:** none for morphology. `## 9` holds the definitions as `[LIT-UNVERIFIED]`.

## 1. Origin problem and history

*Evidence in this section: [LIT-UNVERIFIED].* Watershed segmentation treats the gradient image as a topographic surface and floods it from markers; granulometry measures the size distribution of structures by opening with increasing structuring elements and differencing the "volume". Both are standard morphology. Unverified this session.

## 2. Core mechanism and data structure

*Evidence in this section: definitions [LIT-UNVERIFIED]; the point-set version is ours.*
- **Granulometry on a point set:** for radii `r_1 < r_2 < …`, let `G(r)` = number of connected components (or total weight) of the union of balls `U_r` — i.e. the *component-count curve* of the sample. This curve is exactly the 0-dim persistence "barcode summary" of K6-B11-001 (the number of components is monotone non-increasing in `r`, equal to `n − #merges`), so granulometry **is** 0-dim persistence read as a curve. The "pattern spectrum" (the negative derivative) is exactly the persistence *density* which GUDHI's representations module plots (see K6-B11-001's source on `plot_persistence_density`).
- **Watershed:** marker-controlled flooding of a distance or density field. For a point set, the catchment basins of `ρ` are the clusters and the ridges are K6-B11-009's skeleton.

## 3. Why it wins

*Evidence in this section: [HYP].*
As a CLASSIFY feature the granulometric curve is **cheap** (it is already produced by the merge tree) and is a *multi-scale* description (a vector over `r`), not a scalar. That is its entire case: it is the natural vector-valued instance descriptor from this domain, and it costs nothing extra if K6-B11-001 is computed anyway. **Why over |E|?** `|E|` is a per-tour count; the granulometric curve is a per-instance vector that no tour statistic can produce. But note the trap: any *scalar* summary of it ("number of peaks", "total persistence") is exactly the X5-A5-003 failure mode — a scalar structural statistic that loses to |E|. The claim is therefore only defensible if the classifier consumes the *whole curve* and beats a classifier trained on `|E|` alone, on the same labels.

## 4. Complexity

*Evidence in this section: [HYP].* `O(n log n)` from the MST edge list (sort + sweep); no extra computation beyond K6-B11-001.

## 5. Implementations

*Evidence in this section: —* Not fetched. GUDHI's representations module (fetched source, MIT, K6-B11-001) provides diagram vectorisations if a vector form is needed; the curve itself needs no library.

## 6. Preconditions and known limitations

*Evidence in this section: [HYP].* The curve is invariant under isometry (fine) and sensitive to the number of points and to the domain size (must be normalised). On integer TSPLIB coordinates the curve has flat steps (measured in K6-B11-001: many zero-persistence merges), so the "peaks" are quantisation artefacts.

## 7. TSP sub-problem match

`CLASSIFY` only. Watershed as a *segmentation* is DECOMP, and that is K6-B11-009's job.

## 8. Transfer: whole algorithm or mechanism only

`mechanism` (the curve as a feature). Watershed-as-solver does not transfer; there is no flooding analogue in a tour.

## 9. Unverified background

*Not fetched; no numbers.*
- `[LIT-UNVERIFIED]` Opening with a structuring element of size `r` removes structures smaller than `r`; granulometry is the family of openings indexed by size, and the pattern spectrum is its derivative.
- `[LIT-UNVERIFIED]` Marker-controlled watershed avoids over-segmentation; the h-minima transform suppresses shallow minima.
- `[LIT-UNVERIFIED]` Persistence-based simplification is the topological counterpart of h-minima and opening.

## 10. Integration with LKH or our stack

Feature table `F6-S1` (S1 owns feature extraction; this record offers a feature, not a solver).

## 11. Expected gain and its source

*Evidence in this section: [HYP].* Gain only via **SELECT/BUDGET** (a better instance descriptor → a better budget rule). Predicted: the granulometric curve beats a classifier on the scalar (n, |E|, mean NN distance) by **> 5 points** of accuracy on family labels; falsified if ≤ 2 points. This is a classification claim, and classification accuracy does not by itself yield tour quality — state that plainly.

## 12. Expected cost

*Evidence in this section: [HYP].* Free if K6-B11-001 runs; otherwise `O(n log n)`.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP], pre-registered.* Labels = harness family (`u`, `c`, `g`, `m`, TSPLIB); features = (a) scalar baseline `(n, mean NN dist, |E| of an NN tour)`, (b) the granulometric curve sampled at 20 normalised radii. Classifier: nearest-neighbour or logistic on a dev/val split following `F4-*` protocol. Success: (b) − (a) ≥ 5 accuracy points with the S1 protocol's statistics. Cost ≤ 20 CPU-minutes. Not run.

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED].* The programme has F4-* feature records (~30) and S1's taxonomy work this round; no granulometric feature was proposed. B10 owns feature-based selection; this record defers to it.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria.*
1. The curve is a monotone transform of the MST edge-sorted list plus `n`; a classifier on `n` and the MST edge quantiles matches it ⇒ no added value; kill.
2. Scalar summaries of the curve fail against |E| (X5-A5-003 pattern).
3. Classification accuracy does not translate into tour quality ⇒ keep as a feature-only record and never propose it as a solver.
