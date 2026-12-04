# K6-B11-020 — Bottleneck / landscape distances between persistence diagrams as a MERGE acceptance test

- **Domain:** computational topology / statistical TDA (diagram vectorisation, implementation manual)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production (GUDHI representations; scikit-tda persim)
- **Modules:** MERGE, CLASSIFY
- **Scores:** gain=1 match=3 scope=4 overhead=1 difficulty=1 maturity=4 novelty=3 cheap=4 → priority = 1+3+4+4+3 −1 −1 = **+13**
- **Sources:**
  - https://gudhi.inria.fr/python/latest/representations.html — "Vectorizations, distances and kernels that work on persistence diagrams, compatible with scikit-learn and tensorflow … provides implementations of most of the vector representations for persistence diagrams in the literature, in a scikit-learn format. More specifically, it provides tools, using the scikit-learn standard interface, to **compute distances and kernels on persistence diagrams**, and to convert these diagrams into vectors in Euclidean space." A diagram is a numpy array of shape `(n,2)`; points at infinity are `(n,1)`. `Landscape(num_landscapes=..., resolution=...).fit_transform(diags)` example given. `ProminentPoints`, `DiagramSelector` (finite/essential), `Padding` documented. Supported §2. Licence MIT (page).
  - https://raw.githubusercontent.com/scikit-tda/persim/master/README.md — persim: "Persistence Images, Persistence Landscapes, **Bottleneck distance**, Modified Gromov–Hausdorff distance, Sliced Wasserstein Kernel, Heat Kernel, Diagram plotting"; badge **License: MIT**.
  - https://gudhi.inria.fr/python/latest/persistence_graphical_tools_user.html — `read_persistence_intervals_in_dimension(persistence_file=…, only_this_dim=1)` and diagram/barcode/density plotting.

## 1. Origin problem and history

*Evidence in this section: [LIT].*
A persistence diagram is a multiset of points; to compare two shapes statistically the field needed a metric and a vectorisation. The bottleneck distance (the optimal matching that minimises the largest diagonal distance) is the stable one; landscapes and images are the vector forms that feed machine learning. GUDHI and persim both implement them. [LIT]

## 2. Core mechanism and data structure

*Evidence in this section: [LIT].*
- **Bottleneck distance** `d_B(D1, D2)`: min over matchings (allowing points to match the diagonal) of the max `L_∞` distance. Computable by binary search on the threshold + bipartite matching.
- **Landscape** `λ(t)` at `resolution` sample points, `num_landscapes` layers; concatenated into a vector. `[LIT]`
- **Persistence image**: a Gaussian-smoothed weighted histogram at pixel centres over (birth, persistence).
- **Diagram selection**: `DiagramSelector(point_type='finite'|'essential')` splits the infinite bar from the rest.

## 3. Why it wins

*Evidence in this section: [HYP].*

Two uses, one sound and one risky:

- **CLASSIFY (sound).** The diagram is a *shape* of the instance; a vectorisation gives a feature vector that is (i) stable — bottleneck stability is a theorem, so a tiny coordinate perturbation cannot flip the feature — and (ii) not a function of any single statistic. The programme's feature table is scalar-heavy; this is the cheapest multi-scale vector available. But: K6-B11-012's warning applies, and the classifier must beat `|E|`-plus-`n`.
- **MERGE acceptance (risky, and the interesting one).** After a recombination of two parents, one could accept the child if its "topological signature" is closer to the parents' — the intuition being "stay in the same basin". This is a heuristic with no theorem: the topology of the *point set* is the same for every tour, and what a diagram could describe here is the tour's own structure (e.g. the diagram of the *density of tour edges* under a Rips filtration). If that is the object, then this record reduces to "summary statistics of the tour", and that is precisely the class that failed in X5-A5-003. So the acceptance idea is carried here **only** as a falsifiable comparison of block-alignment acceptance (K6-B11-004) vs diagram-distance acceptance, with the prior that it will lose.

**Why over |E|?** The vector is per-instance and multi-scale; `|E|` is per-tour and scalar. But "more information" is exactly what the spectral energy had, and it still lost (X5-A5-003). The honest statement: this record has no mechanism of its own; it is an instrument, and its value is the stability theorem, not a prediction.

## 4. Complexity

*Evidence in this section: [LIT-UNVERIFIED].* Bottleneck: `O(m^{1.5} log m)` style matching algorithms for `m` diagram points; landscapes `O(m + resolution·layers)`; persistence image `O(m + pixels)`.

## 5. Implementations

*Evidence in this section: [LIT].* GUDHI `representations` (MIT), persim (MIT badge). Both depend only on numpy/scikit-learn.

## 6. Preconditions and known limitations

*Evidence in this section: [LIT].* Essential (infinite) points must be handled separately (`DiagramSelector`); diagrams of different cardinality are fine (the manual says so); the filenames/classes are version-dependent; `plot_persistence_density` needs scipy.

## 7. TSP sub-problem match

`CLASSIFY` (feature vector). `MERGE` only as a comparator in an experiment, not as a proposed operator.

## 8. Transfer: whole algorithm or mechanism only

`mechanism` for classification; `analogy-only` for acceptance.

## 9. Target instance families

*Evidence in this section: [HYP].* All families for classification; none specifically for acceptance.

## 10. Integration with LKH or our stack

Feature table `F6-S1` (classification use). No solver coupling.

## 11. Expected gain and its source

*Evidence in this section: [HYP].* Classification: predicted +3–8 accuracy points over scalar features on family labels; falsified at ≤ 2. Acceptance: predicted worse than alignment acceptance; the record would be archived on that basis without spending more.

## 12. Expected cost

*Evidence in this section: [HYP].* Sub-second per diagram at the sizes produced by K6-B11-001.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP], pre-registered.* Classification: same protocol as K6-B11-012 §13 with (c) landscape vector (10 layers × 50 samples) on the H₀ diagram; success = (c) − (a) ≥ 5 points. Acceptance: on the 10 tour pairs of K6-B11-004 §13, compare "accept child if its diagram distance to both parents is below the median / accept the child unconditionally" — success = the gated version beats unconditional by > 0.3 %. Neither run.

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED].* No records; ML-on-TSP features are a B10 concern.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria.*
1. Vectorisation beats scalars but not `n` + `|E|` ⇒ no added information; archive.
2. Diagram distances are dominated by the number of points (sample size), not by structure ⇒ normalise and re-test once; if it persists, kill.
3. Acceptance gating is another selection rule on criteria with no mechanism — the programme's most-repeated failure; the prior is negative.
