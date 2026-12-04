# B11 — route brief (Round 6, CDM)

**Read first, in this order:** `AGENTS.md` → `research/ROUND6_CHARTER.md` →
`research/domains/PRIOR_COVERAGE.md` → `research/RESEARCH_STATE_ROUND6.md` →
`research/templates/{TECHNIQUE_PROFILE,DOMAIN_REPORT,TRANSFER_HYPOTHESIS}.md`.

**Write scope:** `research/domains/B11-*.md`,
`research/knowledge/K6-B11-*.md`, `research/hypotheses/H6-B11-*.md`,
`research/routes/B11/`, `tsp/routes/r6_b11/`. Nothing else. Do not commit.

**Deliverables:** (1) domain report 150–300 lines; (2) 10–14 technique profiles,
all 15 sections, ≥4 deep dives; (3) 2–3 transfer hypotheses; (4) `REPORT.md` +
`HANDOFF.md`; (5) append your rows to `research/knowledge/INDEX.md` and
`research/hypotheses/INDEX.md`.

**Domain:** signal and image processing, computational topology, bioinformatics

## Seeds (not a ceiling — add what you find)

- Wavelet transform (Haar, Daubechies), wavelet packets, wavelet leaders
- Gaussian/Laplacian pyramids, multiresolution analysis, steerable filters
- Watershed transform, marker-controlled watershed, hierarchical watershed
- Mathematical morphology: dilation/erosion/opening/closing, distance transform, granulometry
- Connected-component analysis, union-find, component trees (max-tree/min-tree)
- Skeletonisation, medial axis, thinning, topological skeletons
- Persistent homology: 0-dim (merge tree), 1-dim (loops), persistence simplification, vineyards
- Mapper algorithm, Reeb graphs, contour trees, discrete Morse theory
- Topological simplification and feature tracking across scales
- Sequence alignment: Needleman–Wunsch, Smith–Waterman, affine gaps, banded alignment
- Beam search, A*-beam hybrids, diverse beam search
- Hidden Markov models, Viterbi, forward-backward, profile HMMs
- Longest common subsequence, diff algorithms, edit distance
- Suffix automata, suffix arrays, FM-index, Burrows–Wheeler transform
- Genome rearrangement: breakpoint distance, sorting by reversals/translocations, DCJ distance
- Phylogenetic tree construction (neighbour joining, parsimony) as hierarchical clustering

## Questions that must be answered somewhere in your report

1. **0-dim persistent homology** of the point set is the cluster merge tree at all scales — exactly the multi-scale hierarchy S1 needs. Is its persistence diagram more stable/predictive than k-means at k=2..20? Cheap to compute (union-find on MST/Delaunay).
2. **1-dim persistence** finds loops/holes. Does the optimal tour wind around high-persistence loops? This is a direct, cheap, falsifiable geometric claim about tour structure.
3. **Tour alignment**: two tours are two strings over the same alphabet (cities). Does banded sequence alignment or breakpoint distance give a better recombination primitive than edge-set symmetric difference (`E4-RE-002` says differences are 3–6 cycles)?
4. **Genome rearrangement** (sorting by reversals) is literally "transform one tour into another by segment reversals", and 2-opt is a reversal. Does the rearrangement literature's *breakpoint graph* theory give an exact distance and an optimal reversal sequence — and does that sequence, applied to a local optimum, ever improve it?
5. **Skeletonisation / medial axis** identifies the "ridge" of a point set. Does the medial-axis tree predict the tour's global shape (the order in which regions are visited)?
6. **Morphological granulometry** measures size distribution of structures. Is there a granulometric signature that classifies instances by the scale at which they are hard?

## Boundary — these belong to another route, do not duplicate

- Geometric structures (α-shapes, Delaunay, Voronoi) → B1; you own the *topological* invariants computed on them.
- Graph clustering → B2; you own persistence-based clustering.
- Multiscale *solvers* → B4.
- Mapper/Reeb as a *decomposition* device is yours, but its use as a solver is B2's.
- Beam search as a search algorithm → B12 (you own sequence-alignment-flavoured beam search).

## Prior-coverage hooks (read the linked records before claiming novelty)

- `E5-A5-001`, `X5-A5-003` — spectral and coarse structure failed as predictors at small n; a persistence-based predictor must be measured against *edge count* as the baseline, not against nothing.
- `E5-A6-002` — differences are single alternating cycles; that is the object any alignment/rearrangement operator must handle.
- `E4-RE-002` — 3–6 small cycles or one large cycle or a plateau.
- `research/notes/mc-prob.md` §"X-1" — optimal tours are not contained in the classical geometric graphs; any topological predictor must not assume containment.
- `T5-AUX-001` — grid-chain instances have an exact product structure: a good testbed for topological invariants (known ground truth).

## Optional probe

At most one ≤2-minute single-process probe on ≤3 dev instances, only if it
changes a ranking. No LKH timing runs. Record command + artifact or write "no
probe".
