# K6-B11-006 — Hierarchical clustering / dendrogram toolkits (Biopython `Bio.Phylo`, scipy linkage) as the *criterion* layer for K6-B11-001

- **Domain:** bioinformatics (phylogenetics, hierarchical clustering)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** DECOMP, CLASSIFY
- **Scores:** gain=1 match=3 scope=5 overhead=1 difficulty=1 maturity=5 novelty=1 cheap=4 → priority = 1+3+5+4+1 −1 −1 = **+12**
- **Sources:**
  - https://raw.githubusercontent.com/biopython/biopython/master/README.rst — Biopython is "freely available Python tools for computational molecular biology"; **`Bio.Phylo`** is present and "uses matplotlib to plot phylogenetic trees"; supports Python 3.10–3.14; test suite described (`Tests/run_tests.py`). Supported §2 and §5.
  - https://api.github.com/repos/biopython/biopython/license — licence file content read: "Biopython is currently released under the '**Biopython License Agreement**'" with "some files … explicitly **dual licensed** … or the '**BSD 3-Clause License**'". GitHub SPDX: `NOASSERTION`. Supported §5.
  - https://raw.githubusercontent.com/scikit-tda/persim/master/README.md — persim (scikit-tda): "Persistence Images, Persistence Landscapes, **Bottleneck distance**, Modified Gromov–Hausdorff distance, Sliced Wasserstein Kernel, Heat Kernel"; badge states **License: MIT**. Supported the comparison of *criteria* between dendrograms in §2/§7.

## 1. Origin problem and history

*Evidence in this section: [LIT].*
Phylogenetics needs to build trees from distance matrices (neighbour joining, UPGMA), compare trees and compute distances between them — the same data structure as the 0-dim persistence dendrogram of K6-B11-001, but with a century of statistics about *which tree is better*. Biopython is the accessible toolkit for the tree objects (`Bio.Phylo`), and its README documents that it exists and ships a test suite. [LIT]

## 2. Core mechanism and data structure

*Evidence in this section: [DOMAIN], [LIT] for the persistence-side taxonomy.*

Two things this toolkit family gives that a bare merge tree does not:

1. **Tree distances.** Comparing two dendrograms (e.g. the merge tree of the instance before and after a perturbation, or the merge tree of the instance vs. the tree implied by a tour's block structure) is a standard operation in phylogenetics. On the topology side, the corresponding rigorous object is the **bottleneck distance** between persistence diagrams, which persim implements. [LIT for persim's list]
2. **Tree construction variants** other than single linkage: UPGMA (average linkage) and NJ (neighbour joining). The 0-dim persistence tree is *exactly* single linkage. If the TSP's "natural" blocks are closer to average linkage (e.g. compact clusters with internal spread), the dendrogram-based decomposition of K6-B11-001 should use UPGMA, not persistence. That is a cheap, one-line change with a measurable consequence, and it turns "persistence" into a *choice of criterion* rather than an orthodoxy.

## 3. Why it wins

*Evidence in this section: [HYP].*
The honest answer is **it probably does not win on its own**; its value is that it converts the persistence line from "the merge tree is the answer" to "the merge tree is *one* criterion; the criterion is a hyperparameter". The programme has been burned by orthodoxy (spectral) — the cheap insurance is to test two or three linkage criteria at once inside the same experiment. The thought process: a linkage is a (cluster, cluster) → level function; persistence's choice is `min` over cross-pairs (single linkage), which is *median-robust to a single bridge point* — exactly the right property when clusters are connected by a thin chain. UPGMA (mean) would cut that chain differently. On a chain-bridged clustered instance the two criteria give different blocks, and the teeth test (K6-B11-001 §13) can rank them in one run.

**Why over |E|?** It is not a predictor; it is a re-parameterisation of the predictor. No |E| comparison is owed, and novelty=1 reflects that.

## 4. Complexity

*Evidence in this section: [LIT-UNVERIFIED].*
scipy's `linkage` on a condensed matrix is `O(n²)` time, `O(n²)` memory in the naive path (1 002² = 8 MB, 5 000² = 200 MB — at the cap). Single linkage can be done `O(n log n)` via MST (K6-B11-001) and should be, to avoid the 200 MB. UPGMA/NJ need the full matrix at our permitted sizes.

## 5. Implementations

*Evidence in this section: [LIT].*
| package | licence (read) | use |
|---|---|---|
| Biopython (incl. `Bio.Phylo`) | *Biopython License Agreement*, parts dual BSD-3; GitHub `NOASSERTION` | tree objects, NJ/UPGMA, plotting |
| scipy (`linkage`, `dendrogram`) | not read this session | linkage calculations (already in `.venv`) |
| persim | MIT (README badge) | bottleneck distances between diagrams |

Vendoring not needed: these are compute-time dependencies, not shipped code.

## 6. Preconditions and known limitations

*Evidence in this section: [HYP].*
- `Bio.Phylo` plotting needs matplotlib; irrelevant to the decision.
- UPGMA assumes an ultrametric, which TSPLIB distances are not; the tree is then a heuristic hierarchy, not a model. State it.
- NJ on n = 5 000 is `O(n³)`; not usable beyond n ≈ 2 000 without a shortcut.

## 7. TSP sub-problem match

`DECOMP` (which partition), `CLASSIFY` (compare diagrams across instances). Not `LOCAL`.

## 8. Transfer: whole algorithm or mechanism only

`mechanism`: the criterion comparison. The phylogenetic machinery (bootstrap, model fitting) does not transfer.

## 9. Target instance families

*Evidence in this section: [HYP].* Clustered (`c1k`, `c5k`), multi-scale (`m5k`), grid-chain (ground truth, `T5-AUX-001`).

## 10. Integration with LKH or our stack

Same JSON interface as K6-B11-001 (`blocks.json`), with an extra field `criterion ∈ {single, upgma, nj}` so that the teeth test can rank criteria.

## 11. Expected gain and its source

*Evidence in this section: [HYP].* Predicted: choosing the criterion by teeth recovers part of the 2.6 %-of-tour-cost gap the probe measured between a bad partition and a good one (K6-B11-001 §13). But that gap was measured on **k-means**, and the probe showed random Voronoi can beat k-means — so the evidence currently suggests *criterion choice matters less than the noise floor of the move class*. Predicted gain **0–0.5 %**; falsified if < 0.1 %.

## 12. Expected cost

*Evidence in this section: [HYP].* `O(n²)` once; nothing per trial.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP], pre-registered.* Fold into K6-B11-001's next run: same three partitions {single-linkage, UPGMA, NJ at κ groups} on `c1k`, `eil101`, `pr1002`; measure teeth with 6 reorders; success = the best criterion beats the random-Voronoi control on ≥ 2/3 instances. No separate probe.

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED].* Clustering for TSP is well-known (B2 owns graph clustering); the programme's coarse-reordering line (E5-A5-001) used *given* clusters and never questioned the criterion. No phylogenetic-tree use found in the records.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria.*
1. Teeth of all criteria lie within the noise of the reorder randomisation ⇒ criterion choice is not identifiable; kill.
2. `O(n²)` memory for linkage at n = 5 000 collides with the host's memory constraint ⇒ restrict to n ≤ 1 000.
3. The random-Voronoi control beats every criterion (as on eil101) ⇒ the move class, not the partition, is the limiting factor; hand the finding to K6-B11-001's kill criteria.
