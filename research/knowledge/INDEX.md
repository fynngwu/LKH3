# Knowledge index — Round 6 technique profiles

One row per `K6-*` record. Appended by each route at the end of its block; the
Lead sorts and de-duplicates at the block boundary.

Column meanings: `prio` = the charter's priority formula
(`gain+match+maturity+cheap+novelty−overhead−difficulty`); `mod` = primary solver
module (charter §3); `status` = profiled | deep-dive | screened-out | nominated.

| ID | technique | domain | mod | prio | status |
|---|---|---|---|---|---|
| K6-B8-001 | CDCL clause learning (1-UIP, watched literals, asserting clauses) | SAT | LOCAL, MEMORY | 9 | deep-dive |
| K6-B8-002 | Sound nogoods for tour LS: template clause S4, extension-exhaustion certificate | SAT / conflict formalisation | LOCAL, MEMORY | 13 | deep-dive |
| K6-B8-003 | LBD/VSIDS activity with decay, as per-template violation count | SAT | MEMORY, LOCAL | 14 | deep-dive |
| K6-B8-004 | E-graphs / equality saturation as a plateau representation | compilers | COMPRESS, GLOBAL | 5 | deep-dive |
| K6-B8-005 | Phase saving (last successful partner per vertex) | SAT | MEMORY, LOCAL, PERTURB | 16 | profiled |
| K6-B8-006 | Restart schedules: Luby, glucose EMA vs LKH stagnation | SAT | RESTART, MEMORY | 11 | profiled |
| K6-B8-007 | Clause database management (LBD tiers, deletion, lifetime policy) | SAT | MEMORY, COMPRESS | 10 | profiled |
| K6-B8-008 | Preprocessing / vivification of nogoods; negative edges | SAT | CAND, COMPRESS, MEMORY | 11 | profiled |
| K6-B8-009 | Incremental solving, unsat cores, cube-and-conquer | constraint solving | DECOMP, BUDGET, GLOBAL | 8 | profiled |
| K6-B8-010 | Band automaton: shortest paths through the cost band above the incumbent | program optimisation | SUBSOLVE, BUDGET | 12 | profiled |
| K6-B8-011 | WalkSAT / probSAT / breakout clause weighting | SAT local search | PERTURB, MEMORY | 12 | screened-out |
| K6-B8-012 | Register allocation spilling and instruction scheduling | compilers | LOCAL, BUDGET, SELECT | 10 | profiled |
| K6-B8-013 | Proof logging (DRAT-style) and certified exclusion records | SAT | MEMORY, LOCAL | 12 | profiled |
| K6-B8-014 | Hash-consing and dominance-pruned memoisation of partial exchanges | compilers / DP | MEMORY, SUBSOLVE, COMPRESS | 14 | profiled |
| K6-B1-001 | Well-separated pair decomposition: fair-split tree + one-gateway-per-pair graph, and pair-as-merge-schedule | computational geometry | DECOMP, CAND | 16 | deep-dive |
| K6-B1-002 | Geometric separators with a proved boundary size (width-a strip, ≤1.3·a·d·n points; closed-shape O(√n)) | computational geometry | DECOMP, BUDGET | 13 | deep-dive |
| K6-B1-003 | Space-filling-curve order: Hilbert/Morton key as tour-slot index; edge bundle = quadtree prefix ⇒ cell-port contraction | spatial databases / CG | INIT, MERGE, RESTORE, MEMORY | 15 | deep-dive |
| K6-B1-004 | Candidate-graph recall spectrum (Delaunay/KNN/Θ/Yao/WSPD gateway), measured on u1k/c1k/g1k | computational geometry (measured) | CAND, CLASSIFY, SELECT | 15 | deep-dive |
| K6-B1-005 | Θ-graphs and half-Θ cone spanners as degree-bounded candidate generators | computational geometry | CAND | 10 | deep-dive |
| K6-B1-006 | Greedy / WSPD geometric spanners as merge skeletons (quadratic pair stream) | computational geometry | MERGE, DECOMP | 7 | profiled |
| K6-B1-007 | α-shape / α-complex filtration as a scale and hole-neck detector | computational geometry | CLASSIFY, DECOMP | 12 | profiled |
| K6-B1-008 | Medial axis / farthest-point Voronoi as bottleneck locator and disjoint-disk lower bound | computational geometry | CLASSIFY, DECOMP | 6 | profiled |
| K6-B1-009 | Compressed quadtree as tour-sequence arena index (cell ⇔ contiguous key interval ⇒ O(log n) cut/insert) | spatial databases | DECOMP, RESTORE, MEMORY | 12 | profiled |
| K6-B1-010 | WSPD playlist: scale-ordered pair sweep as a direct tour construction | computational geometry | INIT, MERGE | 13 | nominated |
| K6-B1-011 | Parameter-space (2-D/4-D Delaunay on tour-edge keys) sweep on subset tours | computational geometry | SUBSOLVE | 1 | screened-out |
| K6-B1-012 | Constrained Delaunay triangulation of the incumbent tour (tour as break lines, pocket per edge) | computational geometry | LOCAL, PERTURB, RESTORE | 11 | profiled |
| K6-B1-013 | RNG / Gabriel / β-skeleton lune filters as candidate scores | computational geometry | CAND | 9 | screened-out |
| K6-B1-014 | k-d tree / BVH arena server: exact ball enumeration for gain-positive partners | spatial data structures | LOCAL, BUDGET | 11 | profiled |
| K6-B7-001 | D* Lite / LPA* bookkeeping recycled across kicks (rhs/g consistency, km) | robotics | RESTORE, MEMORY, LOCAL, PERTURB, BUDGET | 13 | deep-dive |
| K6-B7-002 | ARA* / AD* ε-bounded anytime search (INCONS + ε decrease) | robotics | BUDGET, GLOBAL, RESTART, MEMORY | 11 | deep-dive |
| K6-B7-003 | Conflict-Based Search as a subtour patch/merge primitive | robotics | MERGE, SUBSOLVE, GLOBAL | 12 | deep-dive |
| K6-B7-004 | Hybrid A* analytic shot: exact repair of the relaxed part, then validate | robotics | LOCAL, SUBSOLVE, RESTORE, MERGE | 15 | deep-dive |
| K6-B7-005 | ALT / landmark triangle-inequality lower bounds | robotics | CAND, BUDGET | 10 | profiled |
| K6-B7-006 | Bidirectional search (meet-in-the-middle) | robotics | SUBSOLVE | 8 | screened-out |
| K6-B7-007 | Jump Point Search / exact lattice-symmetry pruning | robotics | CAND, LOCAL | 9 | deep-dive |
| K6-B7-008 | PRM* / RRT* shrinking-radius roadmap sparsification | robotics | CAND, INIT | 9 | profiled |
| K6-B7-009 | BIT* batch + heuristic-ordered lazy edge queue | robotics | CAND, BUDGET, SUBSOLVE | 10 | deep-dive |
| K6-B7-010 | State lattices / motion primitives; abstraction ≠ objective | robotics | SUBSOLVE, LOCAL | 9 | profiled |
| K6-B7-011 | Elastic bands (path-shape deformation) | robotics | LOCAL, RESTORE | 8 | profiled |
| K6-B7-012 | Potential fields / navigation functions | robotics | LOCAL, INIT | 8 | profiled |
| K6-B7-013 | Receding-horizon (MPC-style) rolling-window tour optimisation | robotics | BUDGET, LOCAL, DECOMP | 12 | deep-dive |
| K6-B7-014 | HTN / task-and-motion-planning commitment hierarchy | robotics | DECOMP, COARSE | 4 | screened-out |
| K6-B7-015 | Simple Temporal Networks (difference constraints) | robotics | SUBSOLVE | 3 | screened-out |
| K6-B7-016 | D* (Stentz original) RAISE/LOWER replanning | robotics | RESTORE, MEMORY | 6 | profiled |
| K6-B2-001 | Committed candidate-graph structure: components → cut vertices/bridges → cycle rank, used as an instance classifier | graph algorithms / network science | CLASSIFY, CAND, BUDGET | 13 | deep-dive |
| K6-B2-002 | Dynamic connectivity under 2-opt: spanning-forest certificate, small-to-large repair | graph algorithms (dynamic connectivity) | LOCAL, DECOMP | 10 | deep-dive |
| K6-B2-003 | Petersen/parity decomposition gate + the GA trickle witness (2-opt gain 0, delta 27) | graph algorithms (matching, matroid parity) | DECOMP, SUBSOLVE | 6 | deep-dive |
| K6-B2-004 | Spanning-tree second moment / Kirchhoff leverage and a log^2-n random-tree ball certificate | graph algorithms & probability | SUBSOLVE, GLOBAL, BUDGET | 15 | deep-dive |
| K6-B2-005 | Effective-resistance leverage-score edge importance with ER sampling | graph algorithms & probability | CAND, COMPRESS | 12 | profiled |
| K6-B2-006 | Modularity / Leiden multi-resolution hierarchy as CONTIG partition generator | network science | DECOMP, COARSE | 14 | profiled |
| K6-B2-007 | Nested dissection elimination ordering for candidate-graph Laplacians | graph algorithms | DECOMP, BUDGET | 10 | profiled |
| K6-B2-008 | Expander decomposition and pruning (boundary, not clusters, is the usable output) | graph algorithms | DECOMP, COARSE | 8 | profiled |
| K6-B2-009 | Local cut / lazy-walk sweep as a block audit (veto over-coarse blocks) | graph algorithms (local clustering) | DECOMP, CLASSIFY | 13 | profiled |
| K6-B2-010 | Degeneracy / k-core peeling as an O(n+m) classifier feature | graph algorithms | CLASSIFY | 13 | profiled |
| K6-B2-011 | Multilevel heavy-edge-matching coarsening (METIS/KaHIP/Scotch framework) | graph algorithms | COARSE | 9 | screened-out |
| K6-B2-012 | Contraction hierarchies: shortcut order + path restore, not query speedup | graph algorithms (routing) | COARSE, RESTORE | 6 | profiled |
| K6-B2-013 | Gomory–Hu cut tree / Stoer–Wagner as canonical partition oracle | graph algorithms (minimum cuts) | DECOMP, CLASSIFY | 11 | profiled |
| K6-B2-014 | Label propagation as an O(m) classifier-feature generator | network science | CLASSIFY | 11 | profiled |
| K6-B2-015 | Low-stretch spanning trees: max in-block stretch as a block veto | graph algorithms | CLASSIFY, DECOMP | 10 | profiled |
| K6-B6-001 | Negotiated congestion (PathFinder: base×acc×pres, history, schedule) | EDA routing | GLOBAL | 13 | deep-dive |
| K6-B6-002 | Rip-up radius + net ordering (bottleneck-radius destroy) | EDA routing | PERTURB | 20 | deep-dive |
| K6-B6-003 | Persistent history MEMORY for perturbation targeting | EDA routing | MEMORY | 19 | deep-dive |
| K6-B6-004 | Analytical placement with a rising density weight λ | EDA placement | COMPRESS | 6 | screened-out |
| K6-B6-005 | Fiduccia–Mattheyses gain buckets + best-prefix pass | EDA partitioning | DECOMP | 11 | profiled |
| K6-B6-006 | PathFinder-from-above: interface reach (measured negative) | EDA routing | GLOBAL | 4 | deep-dive |
| K6-B6-007 | Maze routing (Lee / weighted) as a repair kernel | EDA routing | RESTORE | 10 | profiled |
| K6-B6-008 | Buffer insertion DP / Pareto frontiers | EDA timing | SUBSOLVE | 5 | profiled |
| K6-B6-009 | RMST/FLUTE wire-length surrogates | EDA estimation | CLASSIFY | 10 | profiled |
| K6-B6-010 | Congestion maps as a-posteriori error indicators | EDA placement | CLASSIFY | 12 | profiled |
| K6-B6-011 | Legalisation as spread-then-snap / min-cost flow | EDA placement | RESTORE | 0 | screened-out |
| K6-B6-012 | Abacus row-based legalisation DP | EDA placement | LOCAL | 6 | screened-out |
| K6-B6-013 | SA placement, adaptive cooling, basin generator | EDA placement | GLOBAL | 7 | profiled |
| K6-B6-014 | Terminal propagation as DECOMP primitive | EDA partitioning | DECOMP | 11 | screened-out |
| K6-B5-001 | Tandem-gate segmentation: witness-gated edge family + hierarchy | 3-D graphics | DECOMP | 6 | deep-dive |
| K6-B5-002 | Selective-refinement atlas: signed gate + 1-tree LB over a restricted subgraph | 3-D graphics | DECOMP | 10 | deep-dive |
| K6-B5-003 | Proximity graphs as candidate index: strict RNG, safe-hook, Duque | 3-D graphics | CAND | 13 | deep-dive |
| K6-B5-004 | Tour alignment as registration: ICP loop with order-move transform | 3-D graphics | MERGE | 23 | deep-dive |
| K6-B5-005 | Mesh repair discipline: defect-neutrality condition + exact fill | 3-D graphics | RESTORE | 11 | profiled |
| K6-B5-006 | Vertex clustering / welding as cell partition (control arm) | 3-D graphics | DECOMP | 12 | profiled |
| K6-B5-007 | Crofton / Poincare integrals as cut invariants (reduce to length; proof) | 3-D graphics | CLASSIFY | 11 | deep-dive |
| K6-B5-008 | QEM simplification: loss algebra closed; swap/priority machinery only | 3-D graphics | COMPRESS | 9 | screened-out |
| K6-B5-009 | Feature locking: tour-corner angle + lens seals as never-merge veto | 3-D graphics | COMPRESS | 15 | deep-dive |
| K6-B5-010 | Selective-refinement example path: bookkeeping = path substitution | 3-D graphics | SUBSOLVE | 8 | screened-out |
| K6-B5-011 | Spectral shape descriptors (HKS/WKS): no admissible kernel | 3-D graphics | CLASSIFY | 9 | screened-out |
| K6-B5-012 | Multi-level simplification as block family: = S1 restriction (closed) | 3-D graphics | DECOMP | 10 | screened-out |
| K6-B3-001 | Concorde root cut-pulse (cascade separation + pricing) | OR/exact methods | DECOMP | 9 | deep-dive |
| K6-B3-002 | Subtour/blossom/comb separation family | OR/exact methods | SUBSOLVE | 2 | deep-dive |
| K6-B3-003 | Cut pool / tentative-cut management | OR/exact methods | MEMORY | 14 | deep-dive |
| K6-B3-004 | Edge elimination vs certified bound (reduced-cost fixing) | OR/exact methods | CAND | 13 | deep-dive |
| K6-B3-005 | Chained LK primal start | OR/exact methods | INIT | 14 | profiled |
| K6-B3-006 | Partial-graph bound + separation oracle (price-to-certify) | OR/exact methods | SUBSOLVE | 12 | profiled |
| K6-B3-007 | Held–Karp 1-tree ascent with root formation | OR/exact methods | BUDGET | 12 | profiled |
| K6-B3-008 | Lagrangian decomposition with fixing ratios | OR/exact methods | DECOMP | 7 | profiled |
| K6-B3-009 | Set partitioning / column generation as certified path pool | OR/exact methods | CAND | 6 | profiled |
| K6-B3-010 | circuit / alldifferent propagation and cost-based filtering | OR/exact methods | CAND | 6 | profiled |
| K6-B3-011 | Dantzig–Wolfe / Benders with tours on subsets | OR/exact methods | DECOMP | 8 | profiled |
| K6-B3-012 | Best-first/DFS B&B with strong branching | OR/exact methods | GLOBAL | 3 | screened-out |
| K6-B3-013 | MIP primal heuristics (feasibility pump/RINS/local branching) | OR/exact methods | RESTORE | 6 | screened-out |
| K6-B3-014 | Cost-class close-node LNS with incremental path filters (OR-tools) | OR/exact methods | CAND | 13 | deep-dive |
| K6-B3-015 | Reduced-cost fixing + toehold at intermediate maturity | OR/exact methods | CAND | 16 | deep-dive |
| K6-B10-001 | Ideal-selector upper bound (per-cell best-of-library oracle vs LOIO vs best fixed) | ML/algorithm selection | SELECT | 17 | deep-dive |
| K6-B10-002 | HNSW proximity-graph index for candidate recall | ML/algorithm selection | CAND | 14 | deep-dive |
| K6-B10-003 | Contextual bandit / dynamic switching mid-run | ML/algorithm selection | SELECT | 8 | deep-dive |
| K6-B10-004 | SMAC-style model-based algorithm configuration with racing | ML/algorithm selection | BUDGET | 14 | deep-dive |
| K6-B10-005 | TPE density-ratio configuration sampler | ML/algorithm selection | BUDGET | 14 | deep-dive |
| K6-B10-006 | Cheap-feature ladder and selector break-even formula | ML/algorithm selection | CLASSIFY | 16 | deep-dive |
| K6-B10-007 | Conformal prediction for calibrated selector claims | ML/algorithm selection | SELECT | 13 | deep-dive |
| K6-B10-008 | LSH / product quantisation for recall (2-D: screened) | ML/algorithm selection | CAND | 10 | profiled |
| K6-B10-009 | Instance embeddings for cross-family transfer | ML/algorithm selection | CLASSIFY | 4 | screened-out |
| K6-B10-010 | Small interpretable models before deep ones | ML/algorithm selection | SELECT | 15 | deep-dive |
| K6-B10-011 | Seed-noise floor of a per-instance selection decision | ML/algorithm selection | SELECT | 17 | deep-dive |
| K6-B10-012 | Hyperband / successive halving, multi-fidelity racing | ML/algorithm selection | BUDGET | 13 | deep-dive |
| K6-B10-013 | Per-instance scheduling with incumbent hand-off | ML/algorithm selection | SELECT | 13 | profiled |
| K6-B10-014 | Mixture-of-experts gating over solvers | ML/algorithm selection | SELECT | 4 | screened-out |
| K6-B10-015 | Survival analysis of runs (trials-to-target, stopping) | ML/algorithm selection | BUDGET | 13 | profiled |
| K6-B10-016 | Active cell design for the selector dataset | ML/algorithm selection | CLASSIFY | 15 | profiled |
| K6-B4-001 | AMR a-posteriori estimator as budget allocator | numerical/AMR | BUDGET | 20 | deep-dive, nominated |
| K6-B4-002 | Compatible relaxation / coarse-space quality measure | numerical/AMG | COARSE | 14 | deep-dive |
| K6-B4-003 | Optimal interpolation + bootstrap AMG | numerical/AMG | COARSE | 12 | deep-dive |
| K6-B4-004 | Tour-derived (port-table) coarse space | numerical/multiscale | COARSE | 11 | deep-dive, nominated |
| K6-B4-005 | AMR refine/coarsen as anytime policy | numerical/AMR | DECOMP | 10 | profiled |
| K6-B4-006 | Domain decomposition / Schwarz | numerical/DD | DECOMP | 8 | screened-out |
| K6-B4-007 | FMM / hierarchical-matrix distance approximation | numerical/H-matrix | CAND | 13 | deep-dive (CAND half screened-out) |
| K6-B4-008 | Continuation / homotopy | numerical | PERTURB | 6 | profiled (analogy-only) |
| K6-B4-009 | Inexact Newton forcing-term controller | numerical | SUBSOLVE | 14 | profiled |
| K6-B4-010 | VNS / bubble block-exchange neighbourhood | numerical/optim | LOCAL | 1 | screened-out |
| K6-B4-011 | Parareal / parallel-in-time | numerical/PinT | COARSE | 5 | deep-dive (analogy-only) |
| K6-B4-012 | Stochastic trust-region controller | numerical/optim | BUDGET | 17 | deep-dive, nominated |
| K6-B4-013 | Quality-diversity multiscale archive | evolutionary/numerical | MEMORY | 10 | deep-dive |
| K6-B4-014 | Gauss–Southwell / compatible coarsening (C/F sift) | numerical/AMG | DECOMP | 11 | profiled |
| K6-B4-015 | Algebraic distance / wavelet preconditioner | numerical/spectral | DECOMP | 4 | screened-out |
| K6-B9-001 | Population annealing with resampling (weighted restart stack, residual sampling, pull-back at new optimum) | stat. physics / SMC | GLOBAL, RESTART, BUDGET, PERTURB | 15 | deep-dive |
| K6-B9-002 | Replica exchange / parallel tempering at fixed budget | stat. physics / MCMC | GLOBAL, RESTART, BUDGET | 7 | profiled |
| K6-B9-003 | Cross-entropy over candidate-edge distributions as a tour sampler | stat. physics / CE | INIT, CAND, MEMORY | 10 | deep-dive |
| K6-B9-004 | Disconnectivity graph (sampled merge-tree) as basin hierarchy for kick targeting | landscape analysis | PERTURB, MEMORY, CLASSIFY | 9 | deep-dive |
| K6-B9-005 | Record null models: bag replay + constant-offset/plateau null for new predictors | probability / records | MEMORY, BUDGET | 12 | deep-dive |
| K6-B9-006 | Basin hopping / record-restart law with Beta-occupancy trigger | stat. physics / landscape | GLOBAL, PERTURB, RESTART, MEMORY | 13 | deep-dive |
| K6-B9-007 | Simulated annealing / threshold accepting as outer schedules | stat. physics | GLOBAL, RESTART | 9 | profiled |
| K6-B9-008 | Landscape smoothing (homotopic convex) as multi-objectivisation | ergodic theory | INIT, COARSE, BUDGET, LOCAL | 8 | deep-dive |
| K6-B9-009 | Sequential Monte Carlo / particle-filter anytime budget allocation | probability / SMC | BUDGET, RESTART | 7 | profiled |
| K6-B9-010 | EPS / constant-heat-capacity and selective tempering | stat. physics | GLOBAL, BUDGET | 5 | screened-out |
| K6-B9-011 | Extremal optimisation as targeted-worst perturbation | stat. physics | PERTURB, RESTART, MEMORY | 8 | profiled |
| K6-B9-012 | Spectral (PPAR elbow) stagnation detection | complex systems | BUDGET, RESTART, SELECT | 6 | profiled |
| K6-B9-013 | Metropolis-hat sequential K-version selection | probability / selection | BUDGET, SELECT | 6 | screened-out |
| K6-B9-014 | Marginal–joint entropy reconciliation as ensemble regime label | information theory | MEMORY, CLASSIFY | 9 | profiled |
| K6-B9-015 | Weighted reservoir sampling on edge streams | probability / streaming | CAND, MEMORY | 11 | profiled |
| K6-B9-016 | Configuration-model / geometry null generators for calibration | random graphs | CLASSIFY | 8 | profiled |
| K6-B12-001 | Join-order enumeration: DP over subsets → its cliff (~12 FROM items) → greedy/interesting orders/genetic optimiser; gated exactness | databases (query optimisation) | SUBSOLVE, DECOMP | 15 | deep-dive |
| K6-B12-002 | k-server work-function potentials as remainder-cost lower bound (closed: amortised, not pointwise; offline k-server poly) | online algorithms | SUBSOLVE, BUDGET | 5 | deep-dive |
| K6-B12-003 | PUCT/UCB selection over move families at fixed per-family caps | AI search / bandits | BUDGET, GLOBAL | 14 | deep-dive |
| K6-B12-004 | Bit-parallel 20-city window DP: 10^6 windows/s refuted by arithmetic; layer sweep = 4× memory and cost | competitive programming / cache-aware DP | SUBSOLVE, BUDGET | 9 | deep-dive |
| K6-B12-005 | SoA tour/node layout — measured 8.4–15.3 % on the 2-opt kernel; renumbering zero (probe) | HPC memory layout | BUDGET | 13 | deep-dive |
| K6-B12-006 | Parallel portfolios of independent LKH runs at equal total CPU; work stealing needs a thread-safe LKH | HPC / scheduling | SELECT, RESTART, BUDGET | 11 | profiled |
| K6-B12-007 | Step-wise optimal search + variance estimation: gate exact solving on cheap-planner disagreement | databases / AI search | BUDGET, SELECT, CLASSIFY | 12 | profiled |
| K6-B12-008 | RMQ + 3-coordinate kick description: O(1) kick-site selection at the tour's worst edges [unassigned field] | succinct data structures / astroinformatics | PERTURB, BUDGET | 15 | profiled |
| K6-B12-009 | Traveling Tournament Problem: set-of-tours decomposition with a TSP oracle [unassigned field] | sports scheduling | INIT, DECOMP, MERGE | 9 | profiled |
| K6-B12-010 | Versioned DP: exact block answers keyed by content across incumbent versions [unassigned field] | databases (MVCC) | MEMORY, SUBSOLVE, COMPRESS | 9 | profiled |
| K6-B12-011 | MTS "master algorithm" synthesis: deterministic regret scheduler over move families [unassigned field] | online algorithms | BUDGET, SELECT, MEMORY | 7 | profiled |
| K6-B12-012 | Streaming heavy hitters over the tour's edge-length stream [unassigned field] | data streams | CLASSIFY, MEMORY | 15 | profiled |
| K6-B12-013 | Mergeable heaps / bucket queues / tournament trees for the k-opt frontier [unassigned field] | data structures / HPC | LOCAL, BUDGET | 11 | profiled |
| K6-B12-014 | Meet-in-the-middle + memoised recombination of tour fragments (screened: exponential in fragment count) | competitive programming | MERGE, SUBSOLVE | 8 | screened-out |
| K6-B11-001 | 0-dim persistence (cluster merge tree) as multi-scale hierarchy | topology | DECOMP, COMPRESS, CLASSIFY | 15 | deep-dive |
| K6-B11-002 | 1-dim persistence: loops, holes, and whether the tour winds around them | topology | CLASSIFY, CAND, DECOMP | 12 | deep-dive |
| K6-B11-003 | Alpha complex: Cech-equivalent O(n) filtration behind 1-dim persistence | topology | DECOMP, CLASSIFY | 7 | profiled |
| K6-B11-004 | Banded/bit-parallel tour alignment (Myers, Edlib) as MERGE primitive | bioinformatics | MERGE, LOCAL, PERTURB | 14 | deep-dive |
| K6-B11-005 | parasail: SIMD + profile reuse for tour-to-tour alignment | bioinformatics | MERGE | 11 | profiled |
| K6-B11-006 | Hierarchical-clustering criteria (single/UPGMA/NJ) as the partition criterion layer | bioinformatics | DECOMP, CLASSIFY | 12 | profiled |
| K6-B11-007 | Mapper/Reeb nerve as a decomposition device | topology | DECOMP | 3 | screened-out |
| K6-B11-008 | Tour rearrangement: breakpoint/reversal view; compound translocations via a dependency graph | bioinformatics | LOCAL, PERTURB, DECOMP | 16 | deep-dive |
| K6-B11-009 | Medial axis / skeleton -> visit-order prediction | signal/IP | DECOMP, INIT, CLASSIFY | 10 | deep-dive |
| K6-B11-010 | Repeat-graph multiplicity (Flye) as a tour description | bioinformatics | DECOMP, CAND | 10 | profiled |
| K6-B11-011 | Wavelet/pyramid multiresolution = the closed coarse line | signal/IP | COARSE | 7 | screened-out |
| K6-B11-012 | Watershed / granulometry as instance classifiers (granulometry = H0 persistence curve) | signal/IP | CLASSIFY | 8 | profiled |
| K6-B11-013 | HMM/Viterbi visit-order decoding | signal/IP | INIT | 3 | screened-out |
| K6-B11-014 | Suffix automata / FM-index / sequence kernels on tour strings | bioinformatics | MEMORY, CAND | 7 | screened-out |
| K6-B11-015 | Beam search with template prior / morphological pruning (B12 overlap) | signal/IP | GLOBAL | 5 | screened-out |
| K6-B11-016 | Discrete Morse complex / collapse as compression | topology | COMPRESS | 2 | screened-out |
| K6-B11-017 | Sobel / steerable-filter orientation coherence as descriptor | signal/IP | CLASSIFY | 8 | screened-out |
| K6-B11-018 | Winding number of the tour about hole centres (exact tour-level invariant) | topology | CLASSIFY, DECOMP | 17 | profiled |
| K6-B11-019 | Distance-to-measure (DTM) filtration: robust persistence for outliers / explicit matrices | topology | CLASSIFY, DECOMP | 11 | profiled |
| K6-B11-020 | Persistence-diagram vectorisations (landscapes, bottleneck) as features / MERGE comparator | topology | MERGE, CLASSIFY | 13 | profiled |
| K6-B11-021 | Cubical/periodic cubical persistence on a rasterised field (cheap hole engine) | signal/IP + topology | CLASSIFY, DECOMP | 9 | profiled |
