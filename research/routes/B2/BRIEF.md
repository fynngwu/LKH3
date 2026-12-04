# B2 — route brief (Round 6, CDM)

**Read first, in this order:** `AGENTS.md` → `research/ROUND6_CHARTER.md` →
`research/domains/PRIOR_COVERAGE.md` → `research/RESEARCH_STATE_ROUND6.md` →
`research/templates/{TECHNIQUE_PROFILE,DOMAIN_REPORT,TRANSFER_HYPOTHESIS}.md`.

**Write scope:** `research/domains/B2-*.md`,
`research/knowledge/K6-B2-*.md`, `research/hypotheses/H6-B2-*.md`,
`research/routes/B2/`, `tsp/routes/r6_b2/`. Nothing else. Do not commit.

**Deliverables:** (1) domain report 150–300 lines; (2) 10–14 technique profiles,
all 15 sections, ≥4 deep dives; (3) 2–3 transfer hypotheses; (4) `REPORT.md` +
`HANDOFF.md`; (5) append your rows to `research/knowledge/INDEX.md` and
`research/hypotheses/INDEX.md`.

**Domain:** graph algorithms and network science

## Seeds (not a ceiling — add what you find)

- Spectral clustering / normalized cut / Fiedler vector / Laplacian eigenmaps
- Graph separators: vertex separators, nested dissection, balanced separator recursion
- Minimum cut: Stoer–Wagner, max-flow/min-cut, global min-cut, cut trees (Gomory–Hu)
- Multilevel graph partitioning: METIS, KaHIP, Scotch; heavy-edge matching coarsening; refinement (FM/KL is B6's, you own the multilevel *framework*)
- Graph sparsification: spanners, spectral sparsification, effective-resistance sampling, cut sparsifiers
- Community detection: Louvain, Leiden, label propagation, Infomap, modularity
- Graph coarsening: algebraic coarsening, contraction hierarchies, graph reduction
- Tree decomposition / treewidth / branch decomposition / pathwidth
- Matching: blossom, greedy, stable matching; b-matching relaxations
- Incremental and dynamic graph algorithms (maintaining a structure under edge changes)
- Local structure: k-core, degeneracy, clustering coefficient, triangles, motifs
- Expander decomposition, low-stretch spanning trees, oblivious routing
- Graph compression: succinct graphs, WebGraph-style, reference compression

## Questions that must be answered somewhere in your report

1. Can a large TSP be decomposed into subproblems with **provably weak coupling** (a small boundary), and does the theory's boundary-size bound survive contact with Euclidean instances at n≥1k?
2. Effective-resistance sparsification identifies which *long* edges matter for connectivity; α is MST forcing sensitivity. Are these the same edges? If not, is effective resistance a better candidate score than α — and why did the Round-4 scores fail?
3. Does community structure at multiple resolutions give a usable hierarchy for MERGE (as opposed to the geometric partitions that failed in Round 5)?
4. Can dynamic/incremental graph algorithms maintain a tour under local changes cheaply enough to make LKH's per-trial cost (8–13 ms at n=2.4k) collapse?
5. What does treewidth buy at n=1k? (Round 5 measured treewidth 0 at n≤12 — is that an artefact of size or a law?)
6. Is there a graph-theoretic invariant that predicts *which instances* are hard for LKH, computable in O(n log n)?

## Boundary — these belong to another route, do not duplicate

- Geometric separators (coordinates, Delaunay) → B1.
- FM/KL gain-bucket refinement as an algorithm → B6 (EDA owns it); you may cite it as the refinement step of multilevel partitioning.
- Spectral *mesh* segmentation → B5.
- Graph neural networks / learned embeddings → B10.
- Basin connectivity / energy landscapes → B9.

## Prior-coverage hooks (read the linked records before claiming novelty)

- `research/notes/ma-graph.md` — M-A: neighbour cones, exact 2-opt/3-opt thresholds, integer vs fractional exchange, connected-tour feasibility. Also the 5-point metric CE-local non-optimal witness.
- Round 5: `E5-A6-002` (90 instances, n=8–12): tour differences are a **single alternating cycle** (68/90), treewidth 0 in 82/90, **no cut vertex in any**. `X5-A6-001`: contraction alone cannot be a complete exchange.
- `E5-A5-001` / `X5-A5-003`: spectral energy on the 3-NN Laplacian predicts repair cost *worse* than edge count.
- `E5-AUX-001`: partition dominates compression loss, but `X5-A3-002` (local loss estimators are blind) and `X5-A3-001` (loss not monotone in block count, 60/60) block greedy/Dörfler partition rules.
- `T5-A2-001`: exact `CONTIG` block DP exists and is verified — the merge machinery is already built, what is missing is a *partition chooser* and a scale test.
- `T-ME-003`: joint rooted forcing is supermodular; `research/notes/me-dual.md` §"Alpha is the MST forcing sensitivity".
- R4 hierarchical decomposition (`research/notes/r4-large-n.md`): the boundary-repair-excess hypothesis was **rejected** (cross-cell cost share rose while total cost fell).

## Optional probe

At most one ≤2-minute single-process probe on ≤3 dev instances, only if it
changes a ranking. No LKH timing runs. Record command + artifact or write "no
probe".
