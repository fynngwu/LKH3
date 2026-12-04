# K6-B11-019 — Distance-to-measure (DTM) filtration: persistence that survives outliers and non-uniform sampling

- **Domain:** computational topology / statistical TDA (weighted Rips, DTM)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production (GUDHI: `DistanceToMeasure`, `WeightedRipsComplex`, `DTMRipsComplex`)
- **Modules:** CLASSIFY, DECOMP
- **Scores:** gain=1 match=3 scope=4 overhead=1 difficulty=2 maturity=3 novelty=3 cheap=4 → priority = 1+3+3+4+3 −1 −2 = **+11**
- **Sources:**
  - https://gudhi.inria.fr/python/latest/rips_complex_user.html — sections "**Weighted Rips Complex**" (`WeightedRipsComplex(distance_matrix=…, weights=…)`) and "**DTM Rips Complex**": "`DTMRipsComplex` builds a simplicial complex from a point set or a full distance matrix … constructs a **weighted Rips complex giving larger weights to outliers, which reduces their impact on the persistence diagram**"; example `DistanceToMeasure(2, q=2, metric="precomputed")` and `dtm.fit_transform(dist)` to obtain the weights. Supported §2 and §5.
  - https://gudhi.inria.fr/python/latest/representations.html — the representations module (landscapes, persistence images, kernels) as the consumer of diagrams (MIT per page).

## 1. Origin problem and history

*Evidence in this section: [LIT] for the capability; [LIT-UNVERIFIED] for the theory.*

Plain Rips/α persistence is dominated by isolated points: one outlier creates a long bar that swamps the diagram. The distance-to-measure replaces the distance to the set with the distance to a smoothed measure, giving every point a weight equal to its distance to the `k` nearest points — so outliers get large weights and are pushed to the end of the filtration. GUDHI implements this as a weighted Rips and documents the effect explicitly. [LIT]

## 2. Core mechanism and data structure

*Evidence in this section: [LIT].*
`w(v) = (1/k Σ_{i=1..k} d(v, v_i)^q)^{1/q}` (the DTM of order `k`), then the weighted Rips has filtration `max(w(u), w(v))` on edges and the usual diameter rule above. This is exactly the *same field* used in the probe for K6-B11-001 (`ρ(v) = d(v, kth NN)`) up to the averaging and the power; `q = ∞` gives the k-th nearest distance, which is what the probe used. So the probe already computed a DTM-style filtration in the `q = ∞` case. [LIT for the constructor; equality of the fields is an observation]

## 3. Why it wins

*Evidence in this section: [HYP].*
Its specific value to TSP is **robustness of the hierarchy to sparse regions**: real instances (and TSPLIB ones) have a few far-flung points, and a hierarchy that puts them in the same cluster as their neighbours at a high level creates spurious blocks. DTM fixes that by construction. But note the probe's evidence: with the `q = ∞` field, eil101's persistence profile was `[0.125, 0.042, 0.042, 0.042, 0, 0, …]` normalised — i.e. **no clean gap between the top merges** — and random Voronoi partitions matched or beat every geometric partition in teeth. DTM would not change that: a smoother field makes the profile *flatter*, if anything.

**Why over |E|?** Same as K6-B11-001: the output is a partition, and the measurement is teeth. DTM is a variant of the criterion, not an independent claim.

## 4. Complexity

*Evidence in this section: [LIT-UNVERIFIED].* DTM weights need k-NN distances: `O(n log n)` with a k-d tree, `O(n²)` from a matrix (2.4 s at n = 2 400 measured elsewhere in the programme for k-NN). Weighted Rips: the same simplex blow-up as Rips minus the outliers.

## 5. Implementations

*Evidence in this section: [LIT].* GUDHI `gudhi.point_cloud.dtm.DistanceToMeasure`, `gudhi.weighted_rips_complex.WeightedRipsComplex`, `gudhi.dtm_rips_complex.DTMRipsComplex`; GUDHI licence MIT (read in K6-B11-001's sources).

## 6. Preconditions and known limitations

*Evidence in this section: [LIT], [HYP].*
- `k` is a new hyperparameter with a real effect on the diagram; the GUDHI examples use small `k`.
- Works from a full distance matrix, so EXPLICIT instances are covered (a genuine advantage over k-means and over α-complexes).
- The output is a diagram; the partition still needs a cut rule (K6-B11-001's κ(τ) trap applies: a weighted filtration can also skip component counts).

## 7. TSP sub-problem match

`CLASSIFY` (robust multi-scale descriptor) and `DECOMP` (partition).

## 8. Transfer: whole algorithm or mechanism only

`mechanism` — a robust variant of K6-B11-001's field. Not independent.

## 9. Target instance families

*Evidence in this section: [HYP].* Instances with outliers / very uneven density (`m5k`, `c5k`), EXPLICIT matrices, TSPLIB geographic instances.

## 10. Integration with LKH or our stack

Same `blocks.json` interface as K6-B11-001, field `rho_mode ∈ {knn∞, dtm}`.

## 11. Expected gain and its source

*Evidence in this section: [HYP].* Predicted: more stable partitions across instances, but **no measurable tour gain** given the probe's finding that partition choice is not the limiting factor. Gain bracket 0–0.2 %; falsified if the teeth comparison shows no difference from the `q=∞` field.

## 12. Expected cost

*Evidence in this section: [HYP].* `O(n log n)` once.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP], pre-registered.* Same protocol as K6-B11-001 §13, comparing `q = ∞` and DTM (`k = 10`, `q = 2`) fields on `c1k`, `m5k`, `eil101`; success = DTM teeth exceed `q=∞` teeth by > 1 unit on ≥ 2/3 AND beat the random-Voronoi control. Not run.

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED].* None in the records; it is the robustness wing of the persistence line.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria.*
1. Partition choice is not the limiting factor (probe evidence) ⇒ no tour gain; archive.
2. Another hyperparameter (`k`, `q`) with no TSP meaning.
3. Overlaps K6-B11-001 so completely that two records may be one.
