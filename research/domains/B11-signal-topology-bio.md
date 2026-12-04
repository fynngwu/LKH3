# B11 — Signal/image processing, computational topology, bioinformatics

- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Technique profiles:** K6-B11-001 … K6-B11-021 (21 records; 5 deep dives)
- **Hypotheses:** H6-B11-001, H6-B11-002, H6-B11-003
- **Probes run:**
  - `OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b11/probe_persistence_drivable.py` → `tsp/routes/r6_b11/data/raw/probe_persistence_drivable.json` (eil101 complete, pr1002 killed at the 150 s cap; single process, n ≤ 1 002)
  - `OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b11/probe_alignment_merge.py` → `tsp/routes/r6_b11/data/raw/probe_alignment_merge.json` (eil101, 6 pairs, 21 s)

## 0. Scope and boundary

Covers: persistent homology (0-dim merge trees, 1-dim loops, α/Rips/distance-to-measure filtrations), persistence representations, Mapper/Reeb, discrete Morse, winding numbers; morphological tools (distance transform, watershed, granulometry, skeletons/medial axis), pyramids/wavelets, steerable filters; sequence alignment (banded, bit-parallel, SIMD), motif/string indexes, HMM/Viterbi, beam-with-prior, repeat graphs, rearrangement/breakpoint theory.

Left to other routes: Delaunay/Voronoi/α-*shapes* as geometric structures → B1 (we own only the topological invariants computed on them); graph clustering → B2; multiscale *solvers* → B4; Mapper/Reeb as a solver → B2 (here only as a decomposition device); beam search as a search algorithm → B12 (here only the alignment-prior variant); ML selection/feature learning → B10, feature table → S1.

Out of reach this block: any LKH run; any holey instance family (the suite has none); a verified read of the genome-rearrangement literature (no source fetched); a medial-axis library licence; CGAL build.

## 1. Why this field matters for the TSP

**The shared computational shape is "objects that are sequences of sets, with a cost that couples far-apart pieces".** Image filtering, persistence and alignment all operate on structures in which the expensive question is global and the cheap questions are local. The TSP's own computational profile — a global order, local gains, and a difference-to-the-optimum that is *fine-scale* (E5-A5-001) — is precisely the profile that defeated this programme's previous two structural hypotheses (spectral energy: X5-A5-003; coarse correction: E5-A5-001). So the field's relevance is not "it is also hard"; it is that this field has **exactly one family of objects that is not a scalar summary**: multi-scale hierarchies (merge trees) and class invariants (winding numbers). Those are the only two things in this domain that cannot be reduced to "a number that correlates with cost". Testable claim 1: a hierarchy *chooses a partition*, and a partition is only useful if the move class inside it has teeth — measured by the teeth test in §3(b), not by a correlation.

**The second shared shape is "two versions of the same cyclic object".** Two tours are two cyclic permutations of the same alphabet; two genomes are two cyclic sequences of the same genes; the field has spent decades on distances and operators between such pairs (breakpoint/reversal theory, banded alignment). The TSP analogue of "recombination" in the programme is edge-set symmetric difference, which E4-RE-002 characterises as 3–6 small cycles. Testable claim 2: the alignment/breakpoint machinery offers *block-structured* operators (contiguous, orientation-aware) that the symmetric difference does not, and their value is measured by child quality at matched descent, never by a correlation.

**The third shared shape is "an order induced by a spatial process"** — which is not, in truth, in this field's literature: it is in robotics (B7) and computational geometry (B1). That is why the skeleton/medial-axis and Mapper lines are scored low here (§3(d)). Testable claim 3: visit-order predictions are washed out by any descent; the only place they can survive is when they change a *class* (winding, itinerary), not a *path*.

## 2. Technique inventory

| ID | technique | mechanism in one line | maturity | modules | priority | status |
|---|---|---|---|---|---|---|
| 001 | 0-dim persistence / merge tree | union-find on MST/kNN field → hierarchy with explicit cut level | production | DECOMP, COMPRESS, CLASSIFY | 15 | deep-dive |
| 002 | 1-dim persistence (loops) | flag complex to dim 2 + standard reduction → birth/death of holes | production | CLASSIFY, CAND, DECOMP | 12 | deep-dive |
| 003 | α-complex | Delaunay cells + circumradius filtration = Čech topology at O(n) size | production | DECOMP, CLASSIFY | 7 | profiled |
| 004 | banded/bit-parallel tour alignment | Myers DP with band → CIGAR of blocks between two tours | production | MERGE, LOCAL, PERTURB | 14 | deep-dive |
| 005 | parasail SIMD + profile reuse | vector DP; reusable query profile | production | MERGE | 11 | profiled |
| 006 | clustering criteria (UPGMA/NJ) | choose the linkage; bottleneck distance between trees | production | DECOMP, CLASSIFY | 12 | profiled |
| 007 | Mapper / Reeb nerve | lens + cover + clusters + nerve | alpha tooling | DECOMP | 3 | screened-out |
| 008 | rearrangement / dependency graph | reversal = 2-opt; compound translocations with a validity graph | textbook/frontier | LOCAL, PERTURB, DECOMP | 16 | deep-dive |
| 009 | medial axis / skeleton | ridges of the distance field → visit order | research-frontier | DECOMP, INIT, CLASSIFY | 10 | deep-dive |
| 010 | repeat-graph multiplicity | how many sub-paths the tour makes per cluster | production (Flye) | DECOMP, CAND | 10 | profiled |
| 011 | wavelets / pyramids | coarse levels + refinement | textbook | COARSE | 7 | screened-out |
| 012 | watershed / granulometry | component-count curve = H0 curve; basins | textbook | CLASSIFY | 8 | profiled |
| 013 | HMM / Viterbi | decode a region sequence | textbook | INIT | 3 | screened-out |
| 014 | suffix automata / FM-index | index all substrings of the tour | production | MEMORY, CAND | 7 | screened-out |
| 015 | beam with template prior | truncated search toward a template | textbook | GLOBAL | 5 | screened-out |
| 016 | discrete Morse | collapse the complex preserving homology | research-frontier | COMPRESS | 2 | screened-out |
| 017 | structure-tensor anisotropy | orientation coherence of the point density | textbook | CLASSIFY | 8 | screened-out |
| 018 | winding number about holes | degree of the tour map, an exact integer invariant | elementary | CLASSIFY, DECOMP | 17 | profiled |
| 019 | distance-to-measure filtration | outlier-robust weighted Rips | production (GUDHI) | CLASSIFY, DECOMP | 11 | profiled |
| 020 | diagram vectorisations | landscapes/bottleneck as features | production | MERGE, CLASSIFY | 13 | profiled |
| 021 | cubical persistence on a raster | bitmap cell complex of the distance transform | production (GUDHI) | CLASSIFY, DECOMP | 9 | profiled |

## 3. Deep dives

**(a) 0-dim persistence — K6-B11-001.** The merge tree is cheap (`O(n log n)` after a kNN sort) and GUDHI's Rips manual (`max_dimension` default 1) confirms the cost split between dimensions. The *reason* it could matter is not that it clusters well (k-means does) but that it scores a **cut** with an explicit level rather than an inside, so on a product-structured instance (`T5-AUX-001`) where the true blocks are separated by a gap the merge level is the ground truth. The *reason it probably does not matter* is measured: on eil101 the local kNN-loss estimator — used to choose `k` among k-means at `k = 2..20` — chose `k = 20`, which had teeth **2**, the worst of the sweep, while the oracle `k = 16` had teeth **19**; and a random Voronoi partition (κ = 6) had teeth **16**, i.e. geometry-blind partitions do at least as well as k-means-chosen ones. The persistence cut itself could not be formed at any requested κ on the kNN filtration (the component count skips κ in multi-way merges — a documented trap in §6 of the record). **Consequence:** the partitions are not the lever (§3(b)).

**(b) What the probe actually establishes, and the kernel trap — K6-B11-001 §13, H6-B11-003.** The probe measures *teeth*, not correlation: `teeth(π) = c(T) − min over 6 block reorders of the descent cost`, where the block reorder is exactly E5-A5-001's coarse class. The key theoretical point that came out of this is the **kernel-permutation trap**: if every group of `π` is a single contiguous run in `T`, then the block reorder class is exactly the set of topological kernels of the cycle and *cannot change the tour*. Well-clustered instances produce contiguous clusters; so the more "accurate" the partition, the more inert the move. E5-A5-001's 17/17 census is consistent with being entirely in this trapped regime, which means that negative result is a statement about *converged, contiguous* incumbents, not about coarse structure in general. The probe never triggered the trap (runs > groups everywhere), confirming the trap is a property of good partitions and non-converged tours are the live regime.

**(c) Tour alignment and rearrangement — K6-B11-004 and K6-B11-008.** The reversal/2-opt identity is exact: reversing a segment of a cyclic tour changes exactly the four adjacencies of a 2-opt move; hence *reversal = 2-opt* as sets of tours, and a "sorting by reversals" sequence towards any target is a metric, not an improvement direction (at a 2-opt optimum every step is either zero-gain or uphill). The surviving mechanism is the **compound translocation** whose simultaneous validity is a dependency-graph question, and the programme already measured that such graphs are of treewidth 0–1 in 90/90 tiny instances (E5-A6-002). The alignment itself was tested: on eil101, alignment-defined block crossover **never** beat the best of 8 random block assignments (6/6 pairs, worst +8 units on a 634-unit tour), and in 4/6 pairs the descent erased all differences (the child equalled the better parent). The block finder is not degenerate (aligning a tour with its own rotation returns "identical"). So the easy regime is saturated; the claimed live regime (n ≈ 10^3, many blocks) was not reachable within the probe budget. **What survives:** the alignment gives *contiguous, orientation-aware* blocks — the form S1's `FIX`/`CONTIG` compression consumes — so its only plausible value is as a bridge between MERGE and COMPRESS, not as a better merge.

**(d) Skeleton / medial axis and Mapper — K6-B11-009, K6-B11-007.** The ridge of `ρ(v) = d(v, kth NN)` is the cheapest realisation of "the skeleton", and the medial axis of a clustered instance is essentially the inter-cluster region, already available as the MST of cluster centres. Mapper needs a lens (a projection) whose choice dominates the answer and has no TSP justification, and the reference implementation is self-described as Alpha. Both predict visit order, and visit order is what a descent erases; hence both are scored ≤ 10 and Mapper is screened out.

**(e) Winding numbers — K6-B11-018.** The only *exact, integer, hyperparameter-free* topological statistic computable on a tour: `w(T, p)` for hole centres `p`. It cannot be an artefact of a threshold, unlike any persistence-based version of the same question. It is the recommended instrument for K6-B11-002's question and is theoretically distinct from X5-A5-003's spectral energy (a class invariant vs a geometric norm over high-frequency differences).

## 4. Prior TSP work

- Tried and failed inside the programme: spectral energy of the difference vector (X5-A5-003: mean |r| 0.15 vs 0.52 for edge count, wrong sign in 7/10); coarse reordering (E5-A5-001: 0 gain at 17/17 2-opt optima, n ≤ 10); local loss estimators for locking (X5-A3-002: proved blind by a 4-node witness).
- Tried and helped (as diagnostics): alternating-cycle decomposition and its dependency graph (E4-RE-002, E5-A6-002) — these are load-bearing for this report's §3(c).
- Never tried (per `PRIOR_COVERAGE.md` B11 rows): topological invariants (persistence, Mapper, Reeb), alignment/breakpoint distance between tours, genome rearrangement, medial axis. The programme's own B5 route has **H6-B5-003 (ICP-style tour alignment, priority 16)** — coordinate alignment of two tours, not string alignment; it competes with H6-B11-002 and should be de-duplicated by S2.
- External: EAX (Nagata–Kobayashi) is the state-of-the-art tour recombination and is the correct baseline for any alignment merge; it was not fetched this session.

## 5. Cross-links to Rounds 1–5

- **E5-A5-001** — reinterpreted, not contradicted: §3(b)'s kernel trap explains why a *correct* partition is inert.
- **X5-A5-003** — the reason any scalar topological predictor must beat `|E|`. This report checks itself against it: H6-B11-001 is written against `|E|` as the baseline, and K6-B11-001/H6-B11-003 does not use a correlation at all — it measures the *outcome* of a move class (teeth) — which is why the partition line is not a re-run of X5-A5-003.
- **X5-A3-002** — extended from "blind" to "anti-correlated at selection time": the measured teeth of k-means-by-local-loss (2) was the worst of a 19-point sweep.
- **E4-RE-002 / E5-A6-002** — supply the regime split that H6-B11-002 needs (few blocks ⇒ nothing to gain).
- **T5-AUX-001** — the grid-chain product is the natural testbed for the kernel trap and for persistence-gap ground truth; S1 should generate one.
- **`research/notes/mc-prob.md` §X-1** — optimal tours leave Delaunay/Gabriel/RNG, so no α/Rips edge set is a candidate set (K6-B11-002/003 respect this).
- **H6-B1-003, H6-B5-001, H6-B6-001** — sibling "partition is the lever" nominations; H6-B11-003 says they are mis-aimed unless they first escape the kernel trap.

## 6. Top-3 nominations

1. **Winding-profile instrument and the holey family — H6-B11-001 (priority 14, K6-B11-018/002/021).** Cheapest decisive test: 20 CPU-min on a constructed 3-hole instance; the instrument check (integer, perturbation-stable) is the gate, and the baseline is `|E|`. Why CPU: it is the only proposal in this round that tests the *topology of the tour* with an exact invariant and zero hyperparameters, and it creates a missing instance family.
2. **Partition-is-not-the-lever — H6-B11-003 (priority 16, K6-B11-001).** 30 CPU-min extends an existing probe; its value is *dispersal*: if it holds, the three sibling partition hypotheses in B1/B5/B6 should be re-scored and the live regime (non-converged, non-contiguous incumbents) becomes the target. The negative half (local loss anti-correlated) is already measured on 1 instance.
3. **Alignment-blocks bridge to COMPRESS — H6-B11-002 (priority 14, K6-B11-004/005).** 40 CPU-min at n ≈ 1 000 with matched *accepted-move* budgets (the first probe's flaw: descent erased 4/6). Why CPU: only if the merge output is in S1's block form does MERGE/COMPRESS integration become possible; otherwise archive and tell S2 that H6-B5-003 is the only alignment survivor.

## 7. Rejected candidates

- **Mapper/Reeb (007)**, **wavelets/pyramids (011)**: COARSE is closed; a wavelet basis is a choice of coarse levels, and E5-A5-001 is about the operator, not the levels. 011 is self-screened against the prior negative. No CPU.
- **HMM/Viterbi (013)**: the all-different constraint and the cyclic objective are not expressible in a first-order chain; any formulation needs repair whose cost is unbanked.
- **Suffix automata / FM-index / sequence kernels (014)**: on a permutation every substring occurs exactly once, so the index is a tautology; and blocking on patterns is unsafe (X5-A3-002).
- **Beam with template prior (015)**: partial state `(S, p)` is exponential; the template prior collapses onto an order available for free; B12 owns the general case.
- **Discrete Morse (016)**: preserves homology, not Hamiltonian cycles — the wrong equivalence relation.
- **Structure-tensor anisotropy (017)**: redundant with second-moment shape features; raster confound on the grid family.
- **Distance-to-measure (019)**, **diagram vectorisations (020)**, **clustering criteria (006)**: kept only as variants of K6-B11-001's criterion; the probe's finding that partitions are not the lever caps all three.
- **Repeat-graph multiplicity (010)**: likely empty (good tours enter each cluster ≤ 2 times) and likely duplicating Or-opt; check costs zero.

## 8. Sources fetched

- https://gudhi.inria.fr/ — library identity/scope.
- https://raw.githubusercontent.com/GUDHI/gudhi-devel/master/LICENSE — **MIT**.
- https://raw.githubusercontent.com/GUDHI/gudhi-devel/master/README.md — library description, install paths.
- https://gudhi.inria.fr/python/latest/rips_complex_user.html — Rips on points or distance matrix; `max_dimension` default 1; sparse/collapse; weighted & DTM Rips constructors.
- https://raw.githubusercontent.com/GUDHI/gudhi-devel/master/src/Rips_complex/doc/Intro_rips_complex.h — diameter threshold, exponential size, Čech approximation, sparse interleaving.
- https://gudhi.inria.fr/python/latest/witness_complex_user.html — weak/strong witness, α-relaxation, landmarks; licence "MIT (GPL v3 for Euclidean versions only)".
- https://gudhi.inria.fr/doc/latest/group__alpha__complex.html — α-complex = Delaunay cells + circumradius; Čech-equivalent; CGAL/Eigen; numerical caveats.
- https://gudhi.inria.fr/python/latest/cubical_complex_user.html — bitmap storage, lower-star extension, periodic boundaries; MIT.
- https://gudhi.inria.fr/python/latest/persistence_graphical_tools_user.html — `persistence(min_persistence=…)`, barcode/diagram/density, `read_persistence_intervals_in_dimension`.
- https://gudhi.inria.fr/python/latest/representations.html — diagram vectorisations/distances/kernels; MIT.
- https://raw.githubusercontent.com/Martinsos/edlib/master/README.md — Myers bit-vector, NW/SHW/HW modes, Ukkonen band, Hirschberg space, O(T·Q), alphabet ≤ 256, "best for large similar sequences".
- https://raw.githubusercontent.com/Martinsos/edlib/master/LICENSE and https://api.github.com/repos/Martinsos/edlib/license — **MIT**.
- https://raw.githubusercontent.com/jeffdaily/parasail/master/README.md — SIMD strategies, profile reuse, single banded NW, gap-open-only rule, no automated test suite.
- https://raw.githubusercontent.com/jeffdaily/parasail/master/LICENSE.md and https://api.github.com/repos/jeffdaily/parasail — Battelle BSD-style text; GitHub `NOASSERTION`.
- https://raw.githubusercontent.com/scikit-tda/kepler-mapper/master/README.md and https://api.github.com/repos/scikit-tda/kepler-mapper/license — Mapper, visualization purpose, Alpha status; **MIT**.
- https://raw.githubusercontent.com/scikit-tda/persim/master/README.md — bottleneck distance, landscapes, images; MIT badge.
- https://raw.githubusercontent.com/biopython/biopython/master/README.rst and https://api.github.com/repos/biopython/biopython/license — Bio.Phylo; Biopython License Agreement + partial BSD-3; `NOASSERTION`.
- https://raw.githubusercontent.com/fenderglass/Flye/master/README.md — repeat graph, unique-edge traversal, "BSD license" (body not read).
- https://en.wikipedia.org/wiki/Breakpoint_graph and https://en.wikipedia.org/wiki/Breakpoint_distance — **fetch attempted, no article exists** (404). Therefore the breakpoint literature is unverified background.

## 9. Unverified background

`[LIT-UNVERIFIED]`, no numbers, no DOIs, no page references:

- Bafna–Pevzner / Hannenhalli–Pevzner polynomial algorithm for **signed** sorting by reversals; Caprara's NP-hardness for **unsigned**; Kececioglu–Sankoff and Christie approximations (K6-B11-008 §9).
- Yancopoulos–Attie–Friedberg DCJ distance.
- Medial-axis complexity and the λ-medial axis (K6-B11-009 §9).
- Haar wavelets / multiresolution analysis; Laplacian pyramid (K6-B11-011 §9).
- Morphological opening/granulometry and h-minima (K6-B11-012 §9).
- Viterbi/beam search; profile HMMs (K6-B11-013/015 §9).
- Suffix automata, BWT/FM-index, spectrum kernels (K6-B11-014 §9).
- Forman discrete Morse theory and the Morse complex (K6-B11-016 §9).
- Steerable filters and structure tensors (K6-B11-017 §9).
- Winding number/point-in-polygon conventions (K6-B11-018 §9).
- EAX (Nagata–Kobayashi) as the recombination baseline (§4).

## 10. Measured summary (every number in the report, with its source)

| quantity | value | instance / scope | source |
|---|---|---|---|
| NN + 2-opt + Or-opt tour cost `T` | 651 | eil101, first-improvement, 2-opt + Or-opt (seg ≤ 3) | probe_persistence_drivable.json |
| k-means k̂ chosen by local kNN loss | 20 (loss decreases monotonically over k = 2..20) | eil101 | same |
| teeth(k-means @ k̂=20) | **2** | eil101 | same |
| teeth(k-means oracle, k = 16) | **19** (= 2.6 % of 651) | eil101 | same |
| teeth(random Voronoi) κ = 2/3/4/6/8 | 4 / 4 / −2 / 16 / 9 | eil101 | same |
| persistence cut at κ ∈ {2,3,4,6,8} | not formable (component count skips κ) | eil101, kNN field k = 8 | same |
| normalised H0 persistence profile (top 7) | 0.125, 0.042, 0.042, 0.042, 0.0, 0.0, 0.0 | eil101, ρ = d(v,8th NN) | same |
| probe wall time | 34.0 s (eil101); pr1002 killed at 150 s cap | single process | probe2.log |
| alignment merge vs best-of-8 random blocks | 0,0,+8,+1,0,0 (6 pairs); align never better | eil101, 30-iteration ILS chains | probe_alignment_merge.json |
| alignment block count per pair | 32, 92, 50, 36, 48, 91 | eil101 | same |
| pairs where the descent erased the merge | 4 / 6 | eil101 | same |
| loop control (aligned tour vs its own rotation) | "identical", 0 blocks | eil101 | same |

## 11. What a successor must not repeat

1. Do not measure a partition by a local loss estimator and call it a choice: X5-A3-002 says blind, and this route **measured it choosing the worst k of a 19-point sweep** on eil101.
2. Do not run a merge experiment "to a local optimum" at small n: 4/6 pairs were erased by the descent. Match **accepted-move counts**.
3. Do not build a persistence cut on a kNN graph and expect κ components: the merge can skip κ.
4. Do not propose a holey claim on the existing harness suite: it has no holey family; construct one first.
5. Do not quote the breakpoint/reversal literature: it was not fetched; K6-B11-008's §9 says so explicitly.
