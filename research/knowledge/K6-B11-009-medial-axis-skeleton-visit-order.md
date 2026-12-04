# K6-B11-009 — Medial axis / skeleton of the point sample as a predictor of visit order

- **Domain:** signal and image processing (morphological skeletonisation), computational geometry (medial axis)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** textbook / production (image skeletons); research-frontier for point clouds in the presence of noise
- **Modules:** DECOMP, INIT, CLASSIFY
- **Scores:** gain=2 match=3 scope=3 overhead=2 difficulty=3 maturity=3 novelty=3 cheap=4 → priority = 2+3+3+4+3 −2 −3 = **+10**
- **Sources fetched this session:** **none** for the skeleton/medial-axis body of work (see §9). The two construcive claims in §2 — (i) the *lune* test for a point being on the boundary of the union of unit balls, and (ii) the fact that the largest inscribed ball's centre is a medial-axis point — are elementary and are derived in place, not quoted.

## 1. Origin problem and history

*Evidence in this section: [LIT-UNVERIFIED].*
The medial axis of a planar shape is the set of centres of maximal inscribed disks; skeletonisation is its discrete (pixel) counterpart, used for shape description and thinning in image processing. The refinements that matter here — pruning by the "λ-medial axis" to kill spurious branches caused by boundary noise, and one-parameter family shrinkage — belong to the same literature and are not fetched. `[LIT-UNVERIFIED]`

## 2. Core mechanism and data structure

*Evidence in this section: the constructions are ours.*

For a *point sample* there is no shape, so the medial axis must be defined relative to a chosen region "around the sample". Three concrete choices, cheapest first:

1. **Union of balls `U_r = ∪ B(v, r)`.** A city `v` is on the *boundary* of `U_r` iff there is a "lune" test: `v` is not covered by the union of the balls of its neighbours, i.e. `∀u ≠ v: d(u,v) > 2r` is too strict; the correct test is the geometric covering of `B(v,r)` by the balls `B(u,r)`, which in practice is done by the `d`-Lune / Voronoi approach. The *rim* of the sample is then the set of `v` on `∂U_r` and the *medial axis* is the complement's skeleton.
2. **Witness complex (`Rips`/`WitnessComplex`) on landmarks** (GUDHI; K6-B11-001/002's engine): its 1-skeleton *is* a graph whose branches approximate the medial axis for well-sampled shapes — no separate skeleton code needed beyond calling the witness complex and keeping the 0- and 1-dim features above a persistence threshold.
3. **Discrete skeleton by ranking**: order vertices by `ρ(v) = d(v, kth NN)`; the *ridges* of `ρ` (local maxima along the kNN graph) are the skeleton branches, and the *valleys* are the clusters. This is the "ridge of the point set" the BRIEF names, and it is computable with the same `ρ` field as K6-B11-001.

**(b) The ridge → visit order claim.** The medial axis of a clustered instance is a tree whose leaves are clusters; the *order in which regions are visited* by a good tour is a depth-first-ish traversal of that tree with shortcuts. So the testable claim is: the sequence of clusters in the reference tour's order-of-first-visit is close (in tree distance) to a DFS of the skeleton tree.

## 3. Why it wins

*Evidence in this section: [HYP].*

Three honest points, one of which is a reason not to spend much:

- The medial axis of a point set with a **clustered** structure is essentially the *inter-cluster region*: the axis runs between clusters. The sequence of clusters visited by a tour is already well predicted by simple cluster geometry (the "convex-hull order" or the MST order of clusters). So the skeleton's added value over "MST of cluster centres" is small, and the MST of cluster centres is 20 lines.
- The one place the skeleton really carries information is the **inside of a hole** or a **cavity**: the medial axis has a loop there (K6-B11-002). A loop in the axis means the tour must make a decision not visible in the cluster tree — left or right around the loop. That is the same claim as K6-B11-002, reached from a different construction, which is a useful *cross-check*: two independent devices predicting the same thing is evidence the thing is real.
- **Why over |E|?** It would have to be a generator of visit order. Visit order is a sequence, not a count; |E| has nothing to say about it. But a *random* visit order and a *skeleton-DFS* visit order might both be harmless after 2-opt, which is the failure mode: the metric would be "tour cost after descent from the initial tour", and the programme has repeatedly seen initial construction be washed out by the local search.

## 4. Complexity

*Evidence in this section: [LIT-UNVERIFIED].*
- `U_r` boundary / rim: `O(n log n)` with a Delaunay-based lune test, `O(n²)` naive.
- Worst-case complexity of the exact medial axis in 2-D is quadratic even for straight-line polygons; for point samples it is quadratic in the worst case. At n = 5 000 that is 25 M operations — acceptable once, not per trial.
- Skeleton by `ρ` ridges: `O(n log n)`.

## 5. Implementations

*Evidence in this section: —*
No specific medial-axis library was fetched. Candidate paths: `skimage.morphology.medial_axis` (image-based; needs a rasterisation of the point set — a major quality loss at n ≈ 1 000 and a memory cost of `(side)²`), GUDHI witness complexes (already fetched in K6-B11-002's sources), or our own `ρ`-ridge code (~50 lines). **No licence was read for a medial-axis library in this session**, so none is recommended.

## 6. Preconditions and known limitations

*Evidence in this section: [HYP].*
- The medial axis is notoriously unstable: boundary noise creates spurious branches whose length grows as the noise shrinks. On a random sample with no shape, "the skeleton" is noise. Pruning is mandatory and its parameter (the medial axis "λ" or persistence threshold) is a new hyperparameter.
- Rasterisation loses the exactness of the TSPLIB coordinates (integer distances computed from true coordinates); a raster-based skeleton would inject a grid artefact into the prediction, and grid artefacts are exactly what `g1k` instances have. This is a real confound.
- The claim is about *visit order*, not cost. A visit order can be wrong and still cheap after descent.

## 7. TSP sub-problem match

`DECOMP` (regions), `INIT` (visit order → initial tour), `CLASSIFY` (number of skeleton leaves ≈ number of regions). Nothing in `LOCAL`.

## 8. Transfer: whole algorithm or mechanism only

`mechanism` — the visit-order prediction. The skeleton itself, as a shape descriptor, does not transfer (a tour is not a shape).

## 9. Unverified background

*Not fetched this session; no numbers, no DOIs, no page numbers.*
- `[LIT-UNVERIFIED]` The medial axis can be exactly quadratic in complexity even for simple shapes (medial axis instability results).
- `[LIT-UNVERIFIED]` The λ-medial axis prunes by requiring the maximal inscribed ball to be "λ-separated" from the boundary, giving a stable one-parameter family.
- `[LIT-UNVERIFIED]` Skeletons of point samples from ambient noise can be computed via Voronoi/Lune-based constructions or via the medial axis transform of a subset of the Delaunay triangulation.

## 10. Integration with LKH or our stack

Initial-tour generator outside LKH: `skeleton_order(D) -> tour`, then hand to LKH's closest-point initialisation or just write the tour. Interface: same tour-file path as any INIT (K6-B3-005 chain start).

## 11. Expected gain and its source

*Evidence in this section: [HYP].* Predicted **< 0.2 %** over a Hilbert-curve or NN initial tour after 2-opt descent, on clustered and holey families; falsified at < 0.1 %. The source would be *better initial tours* (fewer trials to reach a good basin) — the weakest source available, which is why the priority is 10.

## 12. Expected cost

*Evidence in this section: [HYP].* `O(n log n)`–`O(n²)` once; memory `O(n)` (or `O(side²)` if rasterised, which at n = 5 000 can exceed the 1–3 GB budget if the side is large).

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP], pre-registered.*

| item | value |
|---|---|
| instances | `c1k`, `g1k`, `eil101` |
| prediction | skeleton-leaf order (ridge-based, own code) → tour |
| control | NN tour and Hilbert `tsp/mathtools` order, both followed by the *same* deterministic 2-opt + Or-opt descent |
| success | skeleton order beats **both** controls on ≥ 2/3 instances by > 0.3 % after descent |
| additionally | on a constructed holey instance, the number of tours whose visit order disagrees with the skeleton DFS (a mismatch count) must separate reference tours from NN tours |
| cost | ≤ 30 CPU-minutes |

Not run (probe budget used by K6-B11-001).

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED].* Searched records for "medial", "skeleton": none. The programme's INIT comparisons exist (`K6-B3-005` chained LK, and the harness's `nn_tour`); a skeleton-based order has not been tried.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria.*
1. After 2-opt descent, all initial-tour variants land within noise ⇒ kill; the INIT route is the least leveraged place to spend.
2. Skeleton instability requires pruning parameters that dominate the result ⇒ no principled selection.
3. Rasterisation needed ⇒ grid confound; restrict to non-grid instances or abandon.
