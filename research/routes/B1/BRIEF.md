# B1 — route brief (Round 6, CDM)

**Read first, in this order:** `AGENTS.md` → `research/ROUND6_CHARTER.md` →
`research/domains/PRIOR_COVERAGE.md` → `research/RESEARCH_STATE_ROUND6.md` →
`research/templates/{TECHNIQUE_PROFILE,DOMAIN_REPORT,TRANSFER_HYPOTHESIS}.md`.

**Write scope:** `research/domains/B1-*.md`,
`research/knowledge/K6-B1-*.md`, `research/hypotheses/H6-B1-*.md`,
`research/routes/B1/`, `tsp/routes/r6_b1/`. Nothing else. Do not commit.

**Deliverables:** (1) domain report 150–300 lines; (2) 10–14 technique profiles,
all 15 sections, ≥4 deep dives; (3) 2–3 transfer hypotheses; (4) `REPORT.md` +
`HANDOFF.md`; (5) append your rows to `research/knowledge/INDEX.md` and
`research/hypotheses/INDEX.md`.

**Domain:** computational geometry and spatial data structures

## Seeds (not a ceiling — add what you find)

- Delaunay triangulation, order-k Delaunay, constrained/weighted Delaunay
- Voronoi diagram, farthest-point Voronoi, Apollonius diagram
- Relative Neighborhood Graph, Gabriel graph, β-skeletons, Yao graph / θ-graph
- Minimum spanning tree, greedy spanner, bounded-degree spanner, WSPD (well-separated pair decomposition)
- Geometric separators (Miller–Thurston–Vavasis), separator trees, nested dissection
- Quadtree / octree / compressed quadtree, KD-tree, R-tree / R*-tree, BSP, BVH (cross-ref B5)
- Space-filling curves: Hilbert, Morton/Z-order, Sierpinski; locality-preserving orders
- Convex hull, onion decomposition, α-shapes, straight skeleton, medial axis
- Sweep-line / plane sweep, trapezoidal decomposition, arrangement of segments
- Approximate nearest-neighbour indexes (cover trees, HNSW is B10's) as candidate-edge accelerators
- Geometric spanner *stretch* guarantees and what they imply for tour cost
- Delaunay-based "empty-lune" and "annulus" edge filters (already partly measured, see hooks)

## Questions that must be answered somewhere in your report

1. Which geometric structures give **provable** candidate-edge recall (a tour of cost ≤ (1+ε)·OPT lies inside the graph)? State the theorem, its constant, and the graph size at n=1k/10k.
2. Can a spanner with stretch (1+ε) and O(n) edges replace or complement LKH's α-candidate set, and at what ε does the recall guarantee stop paying for the extra edges?
3. What identifies **narrow passages, holes, boundaries and spatial bottlenecks** cheaply — medial axis, α-shape, or a 1-dimensional persistence (coordinate with B11)?
4. Can geometric separators give a decomposition with a *provable* boundary size, unlike the measured hierarchical decompositions of Round 4?
5. Does a space-filling-curve order give a tour-ordered index that makes recombination (MERGE/RESTORE) O(n) instead of O(n log n)? What is the cost in tour quality?
6. Which of these run in O(n log n) with constants usable at n=50k on 2 GB RAM?

## Boundary — these belong to another route, do not duplicate

- Persistent homology / Mapper / Reeb graphs → B11 (you may *use* their output, not define them).
- Spectral clustering and graph separators as *graph* objects → B2; you own the *geometric* separator.
- Mesh simplification / QEM / BVH → B5.
- Candidate *ranking* inside LKH (learning to rank) is closed (Round 4); you may propose candidate *generation*, not re-ranking.
- Nearest-neighbour search indexes for ML → B10.

## Prior-coverage hooks (read the linked records before claiming novelty)

- `research/notes/mb-geom.md` — M-B: uncrossing, β*=√2 lens condition, Delaunay/Gabriel/RNG membership, Yao/k-skeleton. Read §"Proofs worked out".
- `X-MC-001` / `research/notes/mc-prob.md` — an optimal tour edge in *none* of weak Delaunay, Gabriel, RNG, β=1.5. So no single classical graph contains all optimal edges.
- `X4-GE-001` — PROVEN: no β∈[1,2] single-edge lune filter is sound. `F4-GE-001` rng-lune-empty: +0.258 conditional tour rate at ~10² ns/edge, not deployable.
- Round 4: candidate admission saturated at k≥5 (`E4-RK-001`, `E4-AUX-001`); `CANDIDATE_SET_TYPE=DELAUNAY` removes the O(n²) α floor (0.10 s vs 4.1 s at n=5k) with the dual bound matching α to ≤0.001 %.
- `F4-GE-002..007`, `F4-RK-*` — a large family of geometric edge scores already measured at seed-noise level.
- `E5-A5-001`, `X5-A5-003` — coarse/spectral structure did not predict anything at small n; do not re-propose spectral geometry without a mechanism argument.

## Optional probe

At most one ≤2-minute single-process probe on ≤3 dev instances, only if it
changes a ranking. No LKH timing runs. Record command + artifact or write "no
probe".
