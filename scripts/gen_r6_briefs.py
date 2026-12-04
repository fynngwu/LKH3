#!/usr/bin/env python3
"""Generate Round-6 route briefs (B1-B12). Run once; idempotent."""
import os

ROOT = "/home/wufy/projects/LKH3/research/routes"

HEAD = """# {route} — route brief (Round 6, CDM)

**Read first, in this order:** `AGENTS.md` → `research/ROUND6_CHARTER.md` →
`research/domains/PRIOR_COVERAGE.md` → `research/RESEARCH_STATE_ROUND6.md` →
`research/templates/{{TECHNIQUE_PROFILE,DOMAIN_REPORT,TRANSFER_HYPOTHESIS}}.md`.

**Write scope:** `research/domains/{route}-*.md`,
`research/knowledge/K6-{route}-*.md`, `research/hypotheses/H6-{route}-*.md`,
`research/routes/{route}/`, `tsp/routes/r6_{low}/`. Nothing else. Do not commit.

**Deliverables:** (1) domain report 150–300 lines; (2) 10–14 technique profiles,
all 15 sections, ≥4 deep dives; (3) 2–3 transfer hypotheses; (4) `REPORT.md` +
`HANDOFF.md`; (5) append your rows to `research/knowledge/INDEX.md` and
`research/hypotheses/INDEX.md`.

**Domain:** {domain}

## Seeds (not a ceiling — add what you find)

{seeds}

## Questions that must be answered somewhere in your report

{questions}

## Boundary — these belong to another route, do not duplicate

{boundary}

## Prior-coverage hooks (read the linked records before claiming novelty)

{prior}

## Optional probe

At most one ≤2-minute single-process probe on ≤3 dev instances, only if it
changes a ranking. No LKH timing runs. Record command + artifact or write "no
probe".
"""

ROUTES = {}

ROUTES["B1"] = dict(
    domain="computational geometry and spatial data structures",
    seeds="""- Delaunay triangulation, order-k Delaunay, constrained/weighted Delaunay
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
- Delaunay-based "empty-lune" and "annulus" edge filters (already partly measured, see hooks)""",
    questions="""1. Which geometric structures give **provable** candidate-edge recall (a tour of cost ≤ (1+ε)·OPT lies inside the graph)? State the theorem, its constant, and the graph size at n=1k/10k.
2. Can a spanner with stretch (1+ε) and O(n) edges replace or complement LKH's α-candidate set, and at what ε does the recall guarantee stop paying for the extra edges?
3. What identifies **narrow passages, holes, boundaries and spatial bottlenecks** cheaply — medial axis, α-shape, or a 1-dimensional persistence (coordinate with B11)?
4. Can geometric separators give a decomposition with a *provable* boundary size, unlike the measured hierarchical decompositions of Round 4?
5. Does a space-filling-curve order give a tour-ordered index that makes recombination (MERGE/RESTORE) O(n) instead of O(n log n)? What is the cost in tour quality?
6. Which of these run in O(n log n) with constants usable at n=50k on 2 GB RAM?""",
    boundary="""- Persistent homology / Mapper / Reeb graphs → B11 (you may *use* their output, not define them).
- Spectral clustering and graph separators as *graph* objects → B2; you own the *geometric* separator.
- Mesh simplification / QEM / BVH → B5.
- Candidate *ranking* inside LKH (learning to rank) is closed (Round 4); you may propose candidate *generation*, not re-ranking.
- Nearest-neighbour search indexes for ML → B10.""",
    prior="""- `research/notes/mb-geom.md` — M-B: uncrossing, β*=√2 lens condition, Delaunay/Gabriel/RNG membership, Yao/k-skeleton. Read §"Proofs worked out".
- `X-MC-001` / `research/notes/mc-prob.md` — an optimal tour edge in *none* of weak Delaunay, Gabriel, RNG, β=1.5. So no single classical graph contains all optimal edges.
- `X4-GE-001` — PROVEN: no β∈[1,2] single-edge lune filter is sound. `F4-GE-001` rng-lune-empty: +0.258 conditional tour rate at ~10² ns/edge, not deployable.
- Round 4: candidate admission saturated at k≥5 (`E4-RK-001`, `E4-AUX-001`); `CANDIDATE_SET_TYPE=DELAUNAY` removes the O(n²) α floor (0.10 s vs 4.1 s at n=5k) with the dual bound matching α to ≤0.001 %.
- `F4-GE-002..007`, `F4-RK-*` — a large family of geometric edge scores already measured at seed-noise level.
- `E5-A5-001`, `X5-A5-003` — coarse/spectral structure did not predict anything at small n; do not re-propose spectral geometry without a mechanism argument.""",
)

ROUTES["B2"] = dict(
    domain="graph algorithms and network science",
    seeds="""- Spectral clustering / normalized cut / Fiedler vector / Laplacian eigenmaps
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
- Graph compression: succinct graphs, WebGraph-style, reference compression""",
    questions="""1. Can a large TSP be decomposed into subproblems with **provably weak coupling** (a small boundary), and does the theory's boundary-size bound survive contact with Euclidean instances at n≥1k?
2. Effective-resistance sparsification identifies which *long* edges matter for connectivity; α is MST forcing sensitivity. Are these the same edges? If not, is effective resistance a better candidate score than α — and why did the Round-4 scores fail?
3. Does community structure at multiple resolutions give a usable hierarchy for MERGE (as opposed to the geometric partitions that failed in Round 5)?
4. Can dynamic/incremental graph algorithms maintain a tour under local changes cheaply enough to make LKH's per-trial cost (8–13 ms at n=2.4k) collapse?
5. What does treewidth buy at n=1k? (Round 5 measured treewidth 0 at n≤12 — is that an artefact of size or a law?)
6. Is there a graph-theoretic invariant that predicts *which instances* are hard for LKH, computable in O(n log n)?""",
    boundary="""- Geometric separators (coordinates, Delaunay) → B1.
- FM/KL gain-bucket refinement as an algorithm → B6 (EDA owns it); you may cite it as the refinement step of multilevel partitioning.
- Spectral *mesh* segmentation → B5.
- Graph neural networks / learned embeddings → B10.
- Basin connectivity / energy landscapes → B9.""",
    prior="""- `research/notes/ma-graph.md` — M-A: neighbour cones, exact 2-opt/3-opt thresholds, integer vs fractional exchange, connected-tour feasibility. Also the 5-point metric CE-local non-optimal witness.
- Round 5: `E5-A6-002` (90 instances, n=8–12): tour differences are a **single alternating cycle** (68/90), treewidth 0 in 82/90, **no cut vertex in any**. `X5-A6-001`: contraction alone cannot be a complete exchange.
- `E5-A5-001` / `X5-A5-003`: spectral energy on the 3-NN Laplacian predicts repair cost *worse* than edge count.
- `E5-AUX-001`: partition dominates compression loss, but `X5-A3-002` (local loss estimators are blind) and `X5-A3-001` (loss not monotone in block count, 60/60) block greedy/Dörfler partition rules.
- `T5-A2-001`: exact `CONTIG` block DP exists and is verified — the merge machinery is already built, what is missing is a *partition chooser* and a scale test.
- `T-ME-003`: joint rooted forcing is supermodular; `research/notes/me-dual.md` §"Alpha is the MST forcing sensitivity".
- R4 hierarchical decomposition (`research/notes/r4-large-n.md`): the boundary-repair-excess hypothesis was **rejected** (cross-cell cost share rose while total cost fell).""",
)

ROUTES["B3"] = dict(
    domain="operations research, exact algorithms and mathematical programming",
    seeds="""- Concorde: branch-and-cut + Chained Lin–Kernighan, its actual control flow
- Subtour-elimination (SEC) separation, blossom inequalities, comb inequalities, cutting-plane management
- Held–Karp 1-tree relaxation; subgradient, volume algorithm, bundle methods
- Lagrangian relaxation and Lagrangian decomposition; penalty iteration
- Benders decomposition; Dantzig–Wolfe decomposition; column generation; branch-and-price
- Set-partitioning formulation of the TSP and its LP; the "cycle cover + patching" route
- Constraint programming: all-different, `circuit` constraint, propagation strength, cost-based filtering
- Dynamic programming over subsets (Held–Karp exact), DP with dominance, bounded-width DP
- Branch and bound: best-first vs depth-first, strong branching, pseudocost branching, dominance rules
- Reduced-cost fixing / variable fixing / probing
- Primal–dual methods; dual ascent; LP-based rounding
- Large neighbourhood search: ruin-and-recreate, Shaw removal, adaptive LNS, local branching, RINS
- Feasibility pump; MIP heuristics; "solution polishing\"""",
    questions="""1. Which OR mechanisms give a **cheap, useful** bound at n=1k–10k in seconds — not a proof, just a ranking signal strong enough to prune candidates or fix edges? Quantify the bound's tightness versus its cost.
2. Round 5 showed 1-tree lock/ban certificates are *vacuous at maturity* (`E5-A4-001`). Is there an intermediate-maturity regime (first 10 % of the budget) where reduced-cost fixing is non-vacuous and pays? This is the sharpest open OR question we have.
3. Can column generation on a set-partitioning relaxation produce a **pool of promising paths/cycles** that a heuristic recombines — i.e. a candidate set with a dual certificate rather than a distance rank?
4. What does CP propagation on a `circuit` constraint actually fix on a 1k-node Euclidean instance, and at what cost?
5. Concorde is the only system that reliably beats LKH at large n. What in its architecture (not its theorems) is responsible — the LP, the separation order, the Chained LK start, or the branching? Name the transferable part.
6. Is there a decomposition (Benders/Dantzig–Wolfe) whose subproblems are *tours on subsets*, and does it compose with the Round-5 `CONTIG` exact block solver?""",
    boundary="""- SAT/CP conflict learning as a mechanism → B8 (you own CP *propagation*, B8 owns clause learning).
- Graph partitioning for decomposition → B2.
- Multilevel/multiscale numerics → B4.
- Statistical-physics-inspired search → B9.
- Any LKH timing comparison is out of scope this block.""",
    prior="""- `research/notes/me-dual.md` — M-E: the real α is MST forcing sensitivity with an O(n) exception; LP normalisation conventions; `dual.certified_exclusion` looked right and was not.
- `T-ME-003`, `DR-FUSION-001` — joint rooted forcing is supermodular and sound; **no measured computational payoff**.
- `L5-A4-001`, `E5-A4-001`, `X5-A4-001` — forced-edge/ban certificates are sound for any full-graph bound `L`, and **vacuous at `c(T)=OPT`**; exclusion is anti-monotone so it certifies dead ends, never locks.
- `E4-RE-002` — `OPT Δ LKH-LS` is 3–6 small cycles, or one large cycle in the same basin, or a near-zero plateau.
- `research/notes/r2-block-lns.md` — exact segment/window re-optimisation on mature tours: **0 ppm** yield.
- `T5-AUX-001` — grid-chain lock safety has an exact product law `(4/5)^r` for frequency-scored locks.
- LKH's α-candidate pipeline *is* a Held–Karp ascent; its cost (1.3 s @1.3–2.4k, ~24 s @5k) and the DELAUNAY escape are in `research/notes/lead-round4-candidates.md`.""",
)

ROUTES["B4"] = dict(
    domain="numerical mathematics, multiscale methods and scientific computing",
    seeds="""- Multigrid: V/W/F cycles, restriction/prolongation, smoothing, coarse-grid correction
- Algebraic multigrid: strength of connection, coarsening, interpolation, compatible relaxation
- Domain decomposition: Schwarz (additive/multiplicative), coarse spaces, FETI/BDDC
- Adaptive mesh refinement: a-posteriori error indicators, refine/coarsen, hanging nodes
- Continuation and homotopy methods: parameter sweeps, predictor-corrector, pseudo-arclength
- Operator splitting (Strang, ADI), splitting into solvable subproblems
- Trust-region methods; inexact Newton; line search; convergence control
- Fast multipole method; Barnes–Hut; hierarchical far-field approximation
- Hierarchical matrices (H, H², HSS); low-rank approximation (SVD, CUR, randomized)
- Multiscale finite element; numerical homogenisation; coarse spaces from local solves
- Algebraic distance; wavelets as preconditioners; graph-Laplacian multigrid
- Parareal / time-parallel integration; spectral deferred correction
- A-posteriori error estimation as a *budget allocation* device""",
    questions="""1. What is the TSP analogue of **smooth error** — the error component that local relaxation cannot reduce and that a coarse solve can? Round 5 answered "none at a 2-opt optimum" (`E5-A5-001`) for one coarse move set. Is that a law or a property of the move set? Design the experiment that separates the two.
2. Can a restriction/prolongation pair be derived from the **tour itself** (edge-contraction of the tour, not a geometric partition), so that coarse correction is always tour-feasible?
3. AMR's a-posteriori error indicator is a *budget allocator*: can an estimator computed from LKH's own trial stream (gain per region, per scale) allocate trials better than the uniform schedule? This is the `BUDGET` module and it does not depend on the coarse-move question.
4. Does the FMM/hierarchical-matrix idea give an O(n log n) approximation of the full distance matrix sufficient for candidate generation at n=50k under 2 GB?
5. Is there a homotopy between "easy" TSP structure (e.g. all points on a line) and the instance, along which a solution can be tracked and the tracking path predicts the hard decisions?
6. Does multigrid theory predict *when* coarse correction must fail (e.g. when the coarse space cannot represent the error), and can that prediction be tested on our instances?""",
    boundary="""- Mesh simplification / QEM as a geometric loss → B5 and Round 5's A8 (closed).
- Spectral graph clustering → B2.
- Wavelets as a signal transform → B11; you own wavelets as *preconditioners/coarse spaces*.
- Statistical-physics sampling → B9.
- Time-parallel/incremental *search* reuse → B7 (D*Lite).""",
    prior="""- `E5-A5-001` — **exact negative**: at all 17 two-opt optima of 10 clustered instances (428 580 tours), the best "reorder clusters only" gain is **0**; 3-opt still improves 5/17; binomial null `p = 1.14e-12`. Coarse improvement is *depleted* at optima.
- `X5-A5-003` — spectral energy on the 3-NN Laplacian predicts repair cost worse than edge count.
- `E5-A8-003` — multilevel coarsening is *exact containment* in the `FIX` objective, which explains A5's 17/17 zeros.
- `T5-A8-001` — min-plus merge is the path Schur complement (exact); `E5-A8-001` — the QEM analogy fails at the quadratic structure.
- `D5-AUX-001`, `T5-A2-001` — `FIX`/`CONTIG`/`ORDER` and the exact `CONTIG` DP; the coarse solver exists, the coarse *correction* does not.
- R4 candidate notes: the α pipeline has an O(n²) floor that DELAUNAY removes; preprocessing cost is the dominant term at n≥5k (`research/notes/lead-round4-candidates.md`).""",
)

ROUTES["B5"] = dict(
    domain="3-D modelling, computer graphics and geometric processing",
    seeds="""- Quadric error metrics, edge collapse, half-edge collapse, vertex clustering, vertex welding
- Mesh simplification (Garland–Heckbert), feature-preserving decimation, boundary-constrained simplification
- Progressive meshes, vertex splits, selective refinement, view-dependent LOD
- Mesh segmentation: normalized cuts, shape diameter function, random-walk segmentation, hierarchical segmentation, variational segmentation
- Mesh parameterization: LSCM, ABF, conformal, distortion metrics
- Remeshing: isotropic remeshing, edge flips, tangential relaxation, CVT/Voronoi relaxation
- Geometric compression: Edgebreaker, progressive geometry compression, connectivity coding
- Bounding volume hierarchies: SAH build, BVH traversal, spatial splits
- Point-cloud registration: ICP, its convergence basin, feature-based alignment, RANSAC alignment
- Shape analysis: heat kernel signature, wave kernel, spectral shape descriptors
- Surface reconstruction: Poisson, ball-pivoting, alpha-shape reconstruction
- Mesh repair: hole filling, self-intersection removal, non-manifold repair""",
    questions="""1. Round 5 closed QEM as a *loss algebra* and progressive-mesh *split* as a tour operator (`E5-A8-001`, `E5-A8-002`). What remains genuinely open: (a) segmentation as a **global partition generator** for `CONTIG`, (b) **feature-preserving simplification** as a rule for *which nodes must never be merged*, (c) BVH as a candidate index with guaranteed recall, (d) registration/alignment as a recombination primitive. Take a position on each.
2. Is there a TSP quantity that behaves like *curvature* or *shape diameter*, i.e. a local geometric signature that identifies a node that must keep its own identity in any near-optimal tour?
3. ICP aligns two point sets by alternating correspondence and transform. Tours are two cyclic orders of the same set: is there an "ICP for tours" that finds the best cyclic alignment cheaply, and does it beat edge-set differencing (`E4-RE-002`)?
4. What is the TSP analogue of *mesh connectivity* — is there information in the tour's edge structure that a vertex-only (point-set) view destroys?
5. Does hierarchical mesh segmentation give a *scale-free* partition hierarchy that is more stable than k-means/spectral partitions, and can it be validated without optima?""",
    boundary="""- QEM arithmetic and the Schur/min-plus algebra → Round 5 A8 (closed; cite, do not redo).
- BVH *as a data structure for NN queries* → B1; you own the SAH build and the traversal/pruning policy as a candidate index.
- Spectral graph theory → B2.
- Level-of-detail for *search* (multiscale) → B4.
- Image pyramids / wavelets → B11.""",
    prior="""- `D5-A8-001`, `E5-A8-001` — a sum of quadrics makes `R` a squared norm: it can neither give "free individually, costly jointly" nor `R(ef)=max(R(e),R(f))`; measured over 5400 exact pairs a quadratic-in-length model is exact 0.0–0.3 % of the time.
- `E5-A8-002` — progressive-mesh split has no tour analogue.
- `E5-A8-003` — multilevel coarsening is exact containment in the `FIX` objective.
- `D5-AUX-001`, `T5-A2-001` — the two/three compressed spaces and the exact `CONTIG` solver that a segmentation-based partition would feed.
- `E5-AUX-001` — the partition dominates the loss (mean 92.7 vs 71.6 at k=3), so a *good partition generator* is the highest-value object in this area; `X5-A3-002` says local loss estimators cannot pick it.
- `E4-RE-002` — what the difference between two good tours actually looks like (3–6 small cycles).""",
)

ROUTES["B6"] = dict(
    domain="electronic design automation: VLSI/PCB physical design",
    seeds="""- Fiduccia–Mattheyses partitioning, Kernighan–Lin, gain buckets, multi-level FM
- Analytical placement: quadratic placement, spreading/legalisation, force-directed placement, ePlace/electrostatics analogy
- Multilevel placement; clustering-based placement; timing-driven placement
- Global routing: rip-up and reroute, negotiated congestion (PathFinder: present + history congestion), Lagrangian-based routing
- Detailed routing: maze routing (Lee/A*), channel routing, design-rule-aware routing, via minimisation
- Steiner trees: RMST, FLUTE, rectilinear Steiner minimal tree, buffer insertion
- Congestion estimation and congestion-driven optimisation; congestion maps as error indicators
- Hierarchical/hierarchical-timing-driven flows; partitioning with terminal propagation
- Simulated-annealing placement (TimberWolf), quadratic placement + legalisation
- Clock-tree synthesis; buffering; wirelength models (HPWL, RSMT)
- Design-rule checking as a constraint system; incremental ECO (engineering change order)""",
    questions="""1. **Negotiated congestion** is a penalty-iteration scheme on a shared resource with a *history term*. TSP's shared resource is node degree (every node used exactly twice). Is there a formulation in which over-used nodes accumulate history penalties and a tour emerges from rip-up/reroute — and how does it differ from Held–Karp Lagrangian degree penalties (which LKH already runs)?
2. The **history term** is the part with no TSP counterpart yet: it remembers *past* congestion across iterations. Map it to `MEMORY`. Is there a cheap, bounded-memory version that improves LKH's perturbation target selection?
3. Rip-up-and-reroute is destroy-and-repair. Round 2's exact segment LNS got **0 ppm**. What does EDA do differently — net ordering, rip-up radius, congestion-driven net selection, acceptance rule — and which difference is the operative one?
4. Congestion maps are *a-posteriori error indicators* over space. Do they outperform the trial-gain heuristics LKH uses for its perturbation choice?
5. HPWL/RSMT wirelength models are cheap surrogates for routing cost. Is there a cheap surrogate for tour cost that ranks partitions better than the true cost does (for `DECOMP`/`CLASSIFY`)?
6. Placement's quadratic-then-legalise pattern = continuous relaxation then discrete repair. Does that pattern have a TSP analogue that survives contact with the tour structure?""",
    boundary="""- FM/KL as a *graph partitioning algorithm* → B2 (you own the gain-bucket implementation and the EDA usage).
- A*/maze routing as a *search algorithm* → B7 (you own routing-specific congestion mechanisms).
- Multilevel frameworks → B2; electrostatics/continuum analogies → B4.
- SAT-based DRC → B8.""",
    prior="""- `research/notes/r2-block-lns.md` — exact block LNS, 0 ppm on mature tours.
- `E4-RE-002` — the structure of what is left to fix.
- `E5-A5-001` — coarse-scale moves are empty at 2-opt optima; a congestion-driven rip-up is a *fine*-scale destroy, so it is not covered by that negative.
- `E5-A7-002` — a zero-gain structural exit is *worse* than a double bridge at matched move count (P(return) 0.553 vs 0.124). Any destroy-and-repair proposal must beat that control.
- `research/notes/lead-round4-candidates.md` — per-trial cost 8–13 ms at n≈2.4k; a cheaper trial multiplies the budget. This is the strongest unclaimed lever in the programme.
- LKH already has patching and non-sequential moves (`RESEARCH_STATE_ROUND5.md` §0.6) — check before claiming novelty.""",
)

ROUTES["B7"] = dict(
    domain="robotics, path planning and autonomous navigation",
    seeds="""- A*, Dijkstra, bidirectional search, ALT (landmark) heuristics, contraction hierarchies for speedup
- Anytime search: ARA*, Anytime Repairing A*, anytime dynamic programming, suboptimality bounds
- Incremental search: D* Lite, LPA*, Lifelong Planning A*, D* — reuse of previous search results
- Jump Point Search, symmetry breaking in uniform-cost grids
- Sampling-based planning: PRM, PRM*, RRT, RRT*, asymptotically optimal sampling, informed RRT*, BIT*
- Lattice planners, motion primitives, state-lattice search, Hybrid A*
- Trajectory optimisation: CHOMP, STOMP, TrajOpt, sequential convex programming
- Elastic bands, potential fields, vector field histograms
- Model predictive control / receding-horizon optimisation; rolling-horizon decomposition
- Hierarchical planning (HTN, task-and-motion planning), options
- Multi-agent path finding: conflict-based search (CBS), prioritised planning, MAPF lower bounds
- Visibility graphs, cell decomposition, roadmap sparsification""",
    questions="""1. **D* Lite / LPA*** reuse a search tree when the world changes locally. LKH re-descends from scratch every trial (8–13 ms at n=2.4k) even though a double-bridge changes 4 edges. Can an incremental search structure (with consistent/inconsistent node bookkeeping) make a trial cost proportional to the changed region? This is the highest-value engineering transfer in the round if it works.
2. **Anytime search with a suboptimality bound**: ARA* returns a solution within ε of optimal at any time and tightens ε. Does the TSP analogue (an incumbent plus a bound on how far it can be from the best reachable tour) exist, and can it drive `BUDGET`?
3. **Conflict-based search** repairs a multi-agent solution by branching on conflicts. Merging subtours is a conflict-resolution problem: is CBS's two-level structure (high-level conflict tree, low-level constrained search) a better `MERGE` than patching/GPX?
4. **Receding-horizon / MPC**: optimise a window, commit the first part, re-plan. LKH's tour is global; is a rolling-horizon local search over a *tour window* different from the closed exact-window experiments (0 ppm)?
5. What is the TSP analogue of a **heuristic function**? `h(n)` in A* is a lower bound to go; is there a cheap admissible estimate of "cost still to be added if I keep this partial tour", and does it prune anything?
6. Sampling-based planners trade completeness for speed with a *coverage* guarantee. Does a PRM*-style sparsification of the candidate graph preserve near-optimal tours at O(n) edges?""",
    boundary="""- A*/Dijkstra as a shortest-path primitive → B1/B3 as needed; you own the *reuse*, *anytime* and *conflict* mechanisms.
- Contraction hierarchies → B2.
- Trajectory optimisation's numerical core (trust region, SCP) → B4.
- MAPF's combinatorial core (matching, flow) → B2/B3.
- MCTS → B12.""",
    prior="""- Round 4 `research/notes/lead-round4-candidates.md` — per-trial cost and the "persistent don't-look bits / perturbation-local repair" bet, listed as the highest-value **untested** lever. Read it before proposing anything about trial cost; it already contains the argument.
- `F4-LS-001/002/003` — elapsed-trial fraction, repeat detection, last-improvement fraction: measured features at seed-noise level.
- `E5-A7-002` — zero-gain exits are worse than double bridges; any "reuse the previous tour" scheme must beat that.
- `E4-RE-002` — the difference structure that an incremental structure would have to represent.
- R1 (`research/notes/r1-anytime-scheduling.md`) — anytime scheduling measurements; stall-triggered restarts were negative.
- LKH's `LinKernighan.c:60-70` reactivates **all** nodes every trial (Round-4 handoff) — the concrete target for incremental don't-look bits.""",
)

ROUTES["B8"] = dict(
    domain="constraint solving, SAT, compilers and program optimisation",
    seeds="""- CDCL: unit propagation, watched literals, 1-UIP conflict analysis, learned clauses
- Branching heuristics: VSIDS, EVSIDS, LRB, phase saving, chronological backtracking
- Restart policies: Luby, glucose-style EMA/LBD triggers, universal restarts
- Clause database management: LBD, tiered deletion, clause minimisation
- Preprocessing/inprocessing: variable elimination, subsumption, bounded variable addition, vivification
- Incremental solving: assumptions, unsat cores, proof logging (DRAT), cube-and-conquer
- MaxSAT, SMT, answer-set programming; optimisation via repeated SAT calls
- Local search for SAT: WalkSAT, probSAT, breakout method
- Constraint propagation: arc consistency, all-different, circuit, cost-based filtering
- Memoisation and transposition tables; hash-consing; dynamic programming with dominance
- E-graphs, equality saturation, rewrite systems, extraction of optimal programs
- Superoptimisation, peephole search, profile-guided optimisation
- Register allocation as graph colouring; instruction scheduling as sequencing
- Compiler phase ordering as a search problem (itself TSP-shaped)""",
    questions="""1. What is a **conflict** in TSP local search, precisely enough to learn from? A failed 2-opt move is not a conflict; a *pair of edges that cannot coexist in any improving tour* might be. Is there a sound clause form, and if not, what is the strongest sound approximation (a nogood over a small edge set verified by exhaustive local check)?
2. VSIDS decays activity and keeps recently-useful variables hot. LKH's candidate scores are static. Is there a **dynamic activity score over edges or over moves** that is cheap to maintain and beats the static ordering — given that Round 4 found static re-ranking at seed-noise level?
3. **Phase saving** remembers the last assignment. Is there a TSP analogue (remember the last successful move direction / kick type per region) with measurable effect?
4. Restart schedules: LKH restarts on stagnation with a fixed rule. Luby/glucose restarts are *proven* good for SAT. What is the correct transfer — the schedule, the trigger statistic (LBD analogue), or the interaction with clause learning?
5. E-graphs compactly represent many equivalent programs. Is there an e-graph-like structure that represents many *equivalent tours* (same cost, different order) compactly enough to search the plateau (`E5-A7-001` says optima are 3 edges apart but not zero-gain connected)?
6. Register allocation's graph colouring is degree-constrained assignment; TSP is degree-2 assignment plus connectivity. Does the colouring literature's *spilling* heuristic (which nodes to relax) map to which nodes to let LKH's patching handle?""",
    boundary="""- CP propagation for the `circuit` constraint → B3 (you own clause learning, activity, restarts, e-graphs).
- Memoisation as an HPC technique → B12.
- Local search metaheuristics (tabu, breakout) → B9.
- ML-guided branching (learned heuristics) → B10.""",
    prior="""- `E5-A7-001/002/003`, `T5-A7-001` — exact zero-gain census, matched-move-count migration, single cost level, exact minimax barriers. The plateau is real and *not* zero-gain connected.
- `E5-A6-002` — differences are single alternating cycles; no cut vertices. A clause over an edge set would have to be about that cycle.
- `research/notes/r1-anytime-scheduling.md` — stall-triggered restarts negative; the *trigger statistic* was crude, which is exactly the gap a LBD analogue would fill.
- `F4-LS-002` repeat detection, `F4-QV-001/002` kick closure separation — measured features, seed-noise level.
- `E4-RK-001`, `E4-AUX-001` — static candidate ranking closed; a *dynamic* activity score is not covered by that negative, but must beat the static ordering by more than seed noise.
- `X5-A5-002` integrity alarm H and `notes/tool-mathtools.md` alarm I — check any instrument you reuse for identity-returning descriptors.""",
)

ROUTES["B9"] = dict(
    domain="statistical physics, probability and complex systems",
    seeds="""- Simulated annealing, threshold accepting, adaptive cooling schedules
- Parallel tempering / replica exchange; simulated tempering; population annealing with resampling
- Sequential Monte Carlo, particle filters, importance sampling, resampling schemes
- Cross-entropy method; estimation-of-distribution algorithms (EDA); probabilistic model building
- Basin hopping; monotonic sequence basins; disconnectivity graphs / energy landscape analysis
- Extremal optimisation; tabu search; breakout method; record-to-record travel
- Belief propagation, survey propagation, cavity method, 1-step RSB
- Wang–Landau, umbrella sampling, free-energy estimation, large-deviation sampling
- Ant colony optimisation and pheromone-based construction
- Genetic algorithms, recombination operators, population diversity control
- MCMC convergence diagnostics; effective sample size; autocorrelation
- Random-graph models and configuration models for instance generation""",
    questions="""1. **Population annealing** keeps a weighted population and resamples by cost. At a fixed trial budget, is a resampled population better than independent LKH restarts? The mechanism (variance reduction by resampling) is absent from LKH's design.
2. **Replica exchange** across temperatures lets a cold replica borrow structure from a hot one. LKH has one temperature (acceptance rule). What is the correct transfer at fixed budget — and does it need multiple full tours in memory (cost)?
3. The **cross-entropy method** builds a distribution over edges and iterates. Round 4 closed *learned candidate ranking*; is a cross-entropy edge distribution a different object (it changes the *sampling* of tours, not the ranking of edges)?
4. **Disconnectivity graphs** are a hierarchy of basins. `E5-A7-001` gives exact barriers between optima. Does the landscape's basin hierarchy predict which perturb-and-descend moves pay, better than trial-gain history?
5. What is the correct **null model** for "this feature predicts search success"? M-F built tie- and stop-aware record-order tests; does any new physics-inspired statistic need the same treatment before it can be believed?
6. Ant-colony pheromone is a *memory of good edges with evaporation*. LKH's α is static. Is evaporating pheromone a cheap dynamic replacement for α that does not re-open the closed candidate-ranking line?""",
    boundary="""- Record-order hazard statistics and entropy conventions → M-F (closed; cite).
- Basin connectivity and barrier computation → M-D (closed; cite).
- ML-based distribution learning → B10; you own the probabilistic-model *mechanism*.
- Multiscale numerical solvers → B4.
- SAT local search → B8.""",
    prior="""- `research/notes/mf-inf.md` — M-F: record-order hazard law with tie- and stop-aware nulls; the old law and age verdict are **not established**; entropy conventions (marginal vs joint) matter.
- `research/notes/md-dyn.md` — M-D: basin connectivity, K(n), barrier heights, directed vs undirected transitions.
- `C-MF-002` replica overlap concentration; `C-MF-003` age is not a state variable (refuted).
- `E5-A7-002` — zero-gain exit vs double bridge at matched move count: 0.553 vs 0.124 return probability.
- `E5-A5-001` — coarse-scale structure empty at 2-opt optima.
- EAX (`tsp/baselines/eax/`) is a population method already measured: it cannot beat LKH at equal quality in the measured cells and is O(n²) memory. Any population proposal must explain why it escapes EAX's fate.""",
)

ROUTES["B10"] = dict(
    domain="machine learning, information retrieval and algorithm selection",
    seeds="""- Algorithm portfolios: SATzilla-style feature-based selection, per-instance scheduling, parallel portfolios
- Automated algorithm configuration: SMAC, irace, ParamILS, racing, Hyperband/BOHB
- Bayesian optimisation; surrogate models; Gaussian processes; expected improvement
- Contextual bandits, EXP3, UCB, Thompson sampling for online algorithm choice
- Learning to rank (closed for candidates — do not redo; the *selection* use is open)
- Meta-learning: learn-to-learn, transfer across instance families, few-shot
- Instance embeddings: graph kernels, spectral embeddings, feature hashing, autoencoders
- Mixture of experts, gating networks, dynamic algorithm switching
- Active learning for expensive experiments; experimental design
- Locality-sensitive hashing, HNSW, IVF, product quantisation, approximate NN search
- Feature selection, feature cost accounting, cheap-vs-expensive feature ladders
- Conformal prediction / calibrated uncertainty for performance prediction
- Decision trees, rule lists, small interpretable models (preferred over deep models)
- Performance prediction and survival analysis of runs""",
    questions="""1. With a library of specialist solvers (to be built), what is the **ideal-selector upper bound** per instance class, and how much of it is reachable with ≤10 cheap features? Specify the estimator and its cost.
2. Which features are *cheap* (O(n log n), <1 % of budget) and predictive? Coordinate with S1's taxonomy; do not invent features S1 already measures.
3. Is mid-run **switching** (contextual bandit over trial outcomes) better than a static per-instance choice? What is the exploration cost, and does it fit in a 60 s budget?
4. Round 4's negative was about ranking candidates *inside* one solver. Is algorithm *selection* across solvers subject to the same saturation, and what evidence would distinguish the two?
5. Approximate NN search (HNSW/LSH) is how IR handles billion-scale retrieval. Does an ANN index give a better candidate set at n=50k than a KD-tree or a grid — measured on recall of near-optimal tour edges?
6. What is the honest cost of the selector itself (feature extraction + model), and at what budget does it stop being worth it? Give the break-even formula.""",
    boundary="""- Candidate ranking inside LKH → closed (Round 4); do not re-open.
- Instance features and their computation → S1 (you consume, you do not re-implement).
- Spectral embeddings as *graph* methods → B2.
- ANN as a *geometric* data structure → B1 (you own the IR/ANN systems view and the recall measurement).
- Statistical-physics sampling → B9.""",
    prior="""- `E4-RK-001`, `E4-AUX-001` — candidate admission saturated at k≥5; ordering at seed-noise level; learning candidates closed.
- `research/notes/lead-round4-candidates.md` — "within-instance rank normalisation is mandatory; `rank:ndcg` degenerates on all-positive groups; EXPLICIT instances (pa561, si535, si1032, si175) have no usable coordinates".
- `F4-*` (≈30 feature records) — a large measured feature set at seed-noise level; reuse the *measurement protocol*, not the features.
- `E5-A5-001` — spectral energy failed as a predictor; beware "predictor looks plausible, is worse than edge count".
- Harness splits (`tsp/harness.py` `SUITE`): dev = eil101, pr1002, pr2392, pcb3038, fnl4461, u1k, u5k, c1k, c5k, g1k; val = att532, vm1084, rl5915, pla7397, u20k, c20k, m5k; **test = brd14051, u10k, c10k, g10k, m10k, u50k (frozen)**.
- `research/algorithm_eval_protocol.md` — preconditions, controls, reporting.""",
)

ROUTES["B11"] = dict(
    domain="signal and image processing, computational topology, bioinformatics",
    seeds="""- Wavelet transform (Haar, Daubechies), wavelet packets, wavelet leaders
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
- Phylogenetic tree construction (neighbour joining, parsimony) as hierarchical clustering""",
    questions="""1. **0-dim persistent homology** of the point set is the cluster merge tree at all scales — exactly the multi-scale hierarchy S1 needs. Is its persistence diagram more stable/predictive than k-means at k=2..20? Cheap to compute (union-find on MST/Delaunay).
2. **1-dim persistence** finds loops/holes. Does the optimal tour wind around high-persistence loops? This is a direct, cheap, falsifiable geometric claim about tour structure.
3. **Tour alignment**: two tours are two strings over the same alphabet (cities). Does banded sequence alignment or breakpoint distance give a better recombination primitive than edge-set symmetric difference (`E4-RE-002` says differences are 3–6 cycles)?
4. **Genome rearrangement** (sorting by reversals) is literally "transform one tour into another by segment reversals", and 2-opt is a reversal. Does the rearrangement literature's *breakpoint graph* theory give an exact distance and an optimal reversal sequence — and does that sequence, applied to a local optimum, ever improve it?
5. **Skeletonisation / medial axis** identifies the "ridge" of a point set. Does the medial-axis tree predict the tour's global shape (the order in which regions are visited)?
6. **Morphological granulometry** measures size distribution of structures. Is there a granulometric signature that classifies instances by the scale at which they are hard?""",
    boundary="""- Geometric structures (α-shapes, Delaunay, Voronoi) → B1; you own the *topological* invariants computed on them.
- Graph clustering → B2; you own persistence-based clustering.
- Multiscale *solvers* → B4.
- Mapper/Reeb as a *decomposition* device is yours, but its use as a solver is B2's.
- Beam search as a search algorithm → B12 (you own sequence-alignment-flavoured beam search).""",
    prior="""- `E5-A5-001`, `X5-A5-003` — spectral and coarse structure failed as predictors at small n; a persistence-based predictor must be measured against *edge count* as the baseline, not against nothing.
- `E5-A6-002` — differences are single alternating cycles; that is the object any alignment/rearrangement operator must handle.
- `E4-RE-002` — 3–6 small cycles or one large cycle or a plateau.
- `research/notes/mc-prob.md` §"X-1" — optimal tours are not contained in the classical geometric graphs; any topological predictor must not assume containment.
- `T5-AUX-001` — grid-chain instances have an exact product structure: a good testbed for topological invariants (known ground truth).""",
)

ROUTES["B12"] = dict(
    domain="high-performance computing, databases, scheduling and the open frontier",
    seeds="""- Cache-oblivious algorithms, cache-friendly layouts, blocking, Morton order for locality
- SIMD/vectorisation, branch-free code, bit-parallelism (bitset tours, popcount DP)
- Work stealing, task parallelism, parallel branch and bound, parallel local search
- Lock-free data structures, concurrent hash maps, memory pooling
- Transposition tables, Zobrist hashing, hash-consing, memoisation, dominance caching
- Monte Carlo tree search: UCT, PUCT, progressive widening, transposition-aware MCTS
- Streaming algorithms, sketches (HyperLogLog, count-min), reservoir sampling
- Data compression: LZ, arithmetic/range coding, delta encoding of tours
- Coding theory: error-correcting codes, LDPC decoding as belief propagation, rateless codes
- Network scheduling: fair queuing, backpressure, max-weight scheduling, load balancing
- Logistics/production scheduling: VRP insertion heuristics, savings algorithm, OR-tools, shift scheduling
- Online algorithms and competitive analysis: k-server problem, metrical task systems, work-function algorithm
- Query optimisation: join ordering as a permutation problem with a cost model, DP/greedy/interesting orders
- Learned indexes, LSM trees, external-memory algorithms
- Succinct data structures; rank/select; wavelet trees
- Competitive-programming exact techniques: meet-in-the-middle, bitset DP, pruning by bound""",
    questions="""1. **Join ordering** is a permutation problem with a cost model solved by DP over subsets with pruning — structurally the closest thing to TSP outside OR. What does the DB literature know about *when DP over subsets stops scaling and what replaces it* (greedy + interesting orders, genetic optimisers) that TSP has not exploited?
2. **k-server / metrical task systems** come with *potential-function* proofs that bound the cost of an online strategy by the offline optimum. Is there a potential function usable as an evaluation heuristic (a lower bound on remaining cost) for offline TSP?
3. **MCTS** with transposition awareness is a general anytime search that handles huge branching factors. Does a PUCT-style selection over *move families* (2-opt, 3-opt, or-opt, kicks) beat LKH's fixed move schedule at fixed budget? This is a `BUDGET`/`GLOBAL` mechanism with a clear control.
4. **Bitset/bit-parallel** exact DP is how competitive programming solves n≤20–24 TSP. Does a bit-parallel *local* DP (window of 20 cities) at 10⁶ windows/s change the economics of exact window optimisation (which got 0 ppm in Round 2)?
5. **Cache-oblivious layout** of the candidate graph and tour arrays: what is the actual speedup on this host, and does it multiply the trial budget enough to matter? Measure, don't guess.
6. **Work stealing / parallel portfolios**: at 24 cores but 2 GB free, what is the honest parallel speedup of independent LKH runs, and does a portfolio beat a single long run at equal total CPU?

Note: you are also the route that must *find* fields nobody assigned. Spend up to 20 % of the block on that, and write what you find as K6-B12 records with a `## 0` note saying it is an unassigned field.""",
    boundary="""- Database *theory* of query optimisation is yours; graph partitioning inside a query optimiser → B2.
- MCTS as a game-playing algorithm is yours; MCTS for SAT → B8.
- Compression of *tours* is yours; compression of *point sets* → B1/B5.
- Online algorithms (k-server) are yours; their metric-space geometry → B1.""",
    prior="""- `research/notes/r1-anytime-scheduling.md` — budget-aware anytime scheduling; stall-triggered restarts negative.
- Round-4 handoff: per-trial cost 8–13 ms at n≈2.4k, 14–23 ms with α; `LinKernighan.c:60-70` reactivates all nodes every trial. The cheapest-trial lever is **untested** and is partly an HPC question (data layout, incremental state).
- `E5-A5-001` — exact window/segment local optimisation on mature tours got 0 ppm (Round 2), which is the baseline any bit-parallel window scheme must beat.
- `research/notes/lead-round4-candidates.md` — DELAUNAY candidate generation 0.10 s vs α 4.1 s at n=5k; preprocessing dominates at large n.
- Host: 24 cores, 15 GB RAM with 1–3 GB free, load 1.5–8. Memory is the binding constraint; timing must be serial and interleaved.""",
)


def main():
    for route, spec in ROUTES.items():
        d = os.path.join(ROOT, route)
        os.makedirs(d, exist_ok=True)
        low = route.lower()
        text = HEAD.format(
            route=route,
            low=low,
            domain=spec["domain"],
            seeds=spec["seeds"],
            questions=spec["questions"],
            boundary=spec["boundary"],
            prior=spec["prior"],
        )
        with open(os.path.join(d, "BRIEF.md"), "w") as f:
            f.write(text)
        print("wrote", route, len(text))


if __name__ == "__main__":
    main()
