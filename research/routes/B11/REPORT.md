# B11 route report — signal/IP, computational topology, bioinformatics (Round 6, block 1)

- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** block 1 complete; nothing committed (Lead commits at the block boundary)
- **Domain report:** `research/domains/B11-signal-topology-bio.md`
- **Records:** `research/knowledge/K6-B11-001 … -021` (21 profiles, 5 deep dives, 7 screened-out)
- **Hypotheses:** `H6-B11-001` (winding profile), `H6-B11-002` (alignment-block crossover), `H6-B11-003` (partition is not the lever)

## 1. What was produced

| artefact | count / path |
|---|---|
| domain report | `research/domains/B11-signal-topology-bio.md` (161 lines) |
| technique profiles | 21 in `research/knowledge/`, each with the 15 template sections |
| deep dives | 5: K6-B11-001 (0-dim persistence), -002 (1-dim loops), -004 (alignment), -008 (rearrangement), -009 (skeleton) |
| transfer hypotheses | 3 with 15 sections each and pre-registered thresholds |
| probes | 2 scripts + 3 artefacts under `tsp/routes/r6_b11/` |
| indexes | rows appended to `research/knowledge/INDEX.md` and `research/hypotheses/INDEX.md` |
| notebook | `research/routes/B11/NOTES.md` |
| handoff | `research/routes/B11/HANDOFF.md` |

## 2. The route's own verdict in one paragraph

This domain's honest contribution is **not** a structural predictor. It is (i) one reinterpretation of the programme's own strongest negative (E5-A5-001 is explained by the kernel-permutation trap: a *correct* partition makes the coarse move provably inert), (ii) one exact, hyperparameter-free tour invariant (the winding number about hole centres) plus the missing holey instance family needed to test it, and (iii) a negative measurement of the alignment-merge primitive in the one regime where it was affordable (n = 101). Everything else in this route is either infrastructure (GUDHI/Edlib/parasail, licences read) or screened out.

## 3. Probe 1 — teeth of partitions (K6-B11-001 §13, H6-B11-003)

```
OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b11/probe_persistence_drivable.py
```

eil101 (n = 101), T = NN + first-improvement 2-opt + Or-opt, cost 651. `teeth = c(T) − min over 6 block reorders of the descent cost`.

| partition | teeth |
|---|---|
| k-means at k̂ = 20 (chosen by local kNN loss) | 2 |
| k-means oracle over k = 2..20 | 19 (k = 16) |
| random Voronoi κ = 2 / 3 / 4 / 6 / 8 | 4 / 4 / −2 / 16 / 9 |
| persistence cut at κ ∈ {2,3,4,6,8} | not formable (component count skips κ) |

Findings:
- The local loss estimator picked the **worst** k of the sweep — direct corroboration, and an extension, of X5-A3-002 (blind) to "can be anti-correlated at selection time".
- A geometry-blind random partition matched or beat k-means-chosen ones (16 vs 2): **partition quality is not the lever in this regime**.
- The oracle gap (2 → 19) is 2.6 % of the tour: the coarse move class is *not* inert at n = 101 on a non-converged incumbent — unlike E5-A5-001's n ≤ 10 census, and this is consistent with the kernel trap (eil101's k-means groups are not contiguous: 40 runs for 20 groups).
- pr1002 was killed by the 150 s cap before completing; the artefact holds eil101 only. Not retried (one-probe budget).

## 4. Probe 2 — alignment-block crossover (H6-B11-002)

```
OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b11/probe_alignment_merge.py
```

eil101, 6 pairs, two independent 30-iteration ILS chains, 8 random block assignments per pair:

| pair | blocks | cA | cB | align | min random | align − randmin |
|---|---|---|---|---|---|---|
| 0 | 32 | 651 | 634 | 634 | 634 | 0 |
| 1 | 92 | 651 | 629 | 629 | 629 | 0 |
| 2 | 50 | 651 | 641 | 649 | 641 | +8 |
| 3 | 36 | 651 | 633 | 633 | 632 | +1 |
| 4 | 48 | 651 | 640 | 640 | 640 | 0 |
| 5 | 91 | 651 | 635 | 635 | 635 | 0 |

Alignment never beat the best random assignment; 4/6 pairs were erased by the descent. Loop control (align a tour with its own rotation → "identical") passed, so the block finder is not degenerate-constant. **Interpretation:** the easy regime is saturated; the hypothesis now rests entirely on n ≈ 1 000 and on matching *accepted-move* counts rather than descending to a local optimum.

## 5. Top-3 nominations

1. **H6-B11-001 — winding profile, with edge count as the baseline** (prio 14; K6-B11-018/002/021). Cost 20 CPU-min on one constructed holey instance; first gate is an instrument check (integer, perturbation-stable `w`) that costs nothing. Rationale: the only exact, threshold-free topological statement about the tour, and it creates the missing instance family.
2. **H6-B11-003 — partition is not the lever** (prio 16; K6-B11-001). Cost 30 CPU-min, extends an existing probe. Rationale: it decides, for the whole programme, whether the partition-based sibling hypotheses (H6-B1-003, H6-B5-001, H6-B6-001) are aimed at the wrong object; the negative half is already measured on eil101.
3. **H6-B11-002 — alignment blocks as a MERGE↔COMPRESS bridge** (prio 14; K6-B11-004/005). Cost 40 CPU-min at n ≈ 1 000 with matched accepted moves. Rationale: the only alignment proposal whose output is in the block form S1's compression consumes; if it fails, S2 should treat H6-B5-003 as the only alignment survivor.

## 6. Cross-route instructions this report emits

- **To S1:** add a holey family (ring of clusters with an empty core; H = 1, 3, 5) and a grid-clustered product instance (à la T5-AUX-001). Both are prerequisites for H6-B11-001 and H6-B11-003 and are cheap to generate.
- **To S2:** score every "partition quality" row (H6-B1-003, H6-B5-001, H6-B6-001, and this route's K6-B11-001/006/019) with the teeth test, not with a correlation; and de-duplicate H6-B11-002 against H6-B5-003 (coordinate vs string alignment of tours).
- **To S3:** if any merge experiment is run, match accepted-move counts, not "to local optimum" (probe 2's failure).
- **To B11's successor:** `HANDOFF.md` lists the exact next actions and the 5 things not to repeat.

## 7. What could not be verified

- The genome-rearrangement literature (breakpoint graph, sorting by reversals, DCJ): two Wikipedia fetches returned 404 and no primary source was fetched. K6-B11-008's `## 9 Unverified background` carries it, with no numbers and an explicit note that it is not evidence for any claim in that record.
- Medial axis / skeleton library licences (no library fetched).
- CGAL and Eigen licences (GUDHI α-complex dependency).
- parasail's licence classification (GitHub reports `NOASSERTION`); the licence text was read and is a Battelle BSD-style licence with a citation requirement.
- Flye's licence body (README says BSD; body not read).
- Any quantitative claim about EAX, sweep/Hilbert initial tours, or SIMD speed-ups: none is made.
- pr1002 in probe 1 (timed out) and any instance beyond eil101 in probe 2.

## 8. Files

- `research/domains/B11-signal-topology-bio.md`
- `research/knowledge/K6-B11-001-0dim-persistence-cluster-merge-tree.md`
- `research/knowledge/K6-B11-002-1dim-persistence-loops-and-tour-winding.md`
- `research/knowledge/K6-B11-003-alpha-complex-cech-equivalent-filtration.md`
- `research/knowledge/K6-B11-004-banded-tour-alignment-edlib.md`
- `research/knowledge/K6-B11-005-parasail-simd-profile-alignment.md`
- `research/knowledge/K6-B11-006-hierarchical-clustering-criteria-biopython-persim.md`
- `research/knowledge/K6-B11-007-mapper-reeb-nerve-decomposition.md`
- `research/knowledge/K6-B11-008-tour-rearrangement-reversals-dependency-graph.md`
- `research/knowledge/K6-B11-009-medial-axis-skeleton-visit-order.md`
- `research/knowledge/K6-B11-010-repeat-graph-multiplicity-flye.md`
- `research/knowledge/K6-B11-011-wavelet-pyramid-multiresolution.md`
- `research/knowledge/K6-B11-012-watershed-granulometry-classify.md`
- `research/knowledge/K6-B11-013-hmm-viterbi-visit-order.md`
- `research/knowledge/K6-B11-014-suffix-automata-fm-index-kernels.md`
- `research/knowledge/K6-B11-015-beam-search-template-prior-morphological-pruning.md`
- `research/knowledge/K6-B11-016-discrete-morse-complex-collapse.md`
- `research/knowledge/K6-B11-017-structure-tensor-anisotropy-classify.md`
- `research/knowledge/K6-B11-018-winding-number-of-tour-about-loops.md`
- `research/knowledge/K6-B11-019-distance-to-measure-filtration.md`
- `research/knowledge/K6-B11-020-persistence-diagram-vectorisation-classify.md`
- `research/knowledge/K6-B11-021-cubical-persistence-raster-engine.md`
- `research/hypotheses/H6-B11-001-winding-profile-vs-edge-count.md`
- `research/hypotheses/H6-B11-002-alignment-block-crossover.md`
- `research/hypotheses/H6-B11-003-partition-is-not-the-lever.md`
- `research/routes/B11/NOTES.md`, `REPORT.md`, `HANDOFF.md`
- `tsp/routes/r6_b11/probe_persistence_drivable.py`, `tsp/routes/r6_b11/probe_alignment_merge.py`
