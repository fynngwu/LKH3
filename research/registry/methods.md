# Mathematical method-family registry

Purpose: classify routes by the *mathematical mechanism* they use, so that
duplicated mechanisms are detected and under-explored families receive resources
(user protocol, section 2). Families are mechanism-first, not application-first.

| family | mathematical machinery | routes using it | duplication risk | coverage |
|---|---|---|---|---|
| F1 exact enumeration / combinatorial ground truth | brute force, Held–Karp DP, all-optimum enumeration, exhaustive solution-space enumeration | M-A (exact n≤12), M-C (all optimal tours), M-D (exhaustive n≤9), V (independent re-implementation), TOOL (planned) | HIGH: three independent exact solvers exist (struct-stats `/tmp/r3`, verifier `/tmp/v`, segment DP in `tsp/solvers/blocklns`) — consolidation into `tsp/mathtools/` is required, keep one independent copy for audit | strong but fragmented |
| F2 graph decomposition / exchange structure | symmetric difference, alternating cycles, k-opt move equivalence, invariants, cut and parity arguments | M-A | LOW (only route) | under-explored: only first block |
| F3 geometric necessary conditions | uncrossing, angle/lune lemmas, Delaunay/Gabriel/RNG/β-skeleton/Yao containments, convex position, cluster cuts | M-B (not started); M-C provides empirical rate of non-Delaunay optimal edges | LOW | not started |
| F4 probabilistic ensembles / estimators | edge-occurrence random variables, rank-frequency laws, multi-optimum dependence, hazard/survival functions, bootstrap/permutation inference | M-C (active), M-F (hazard part) | MEDIUM: M-C and M-F both estimate improvement hazards — M-C should own structural/edge statistics, M-F the search-process information measures | partially explored |
| F5 discrete dynamics / solution-space topology | descent maps, basins, attractor graphs, barriers, transition graphs, spectral gaps, metastability | M-D (definitions only) | LOW | barely started |
| F6 Lagrangian duality / mathematical programming | 1-tree Lagrangian dual, α-nearness, reduced costs, LP/2-matching/blossom relaxations, certified exclusion | M-E (active), AUX R6 (candidate injection instrument) | LOW | active; §1.4 budget model refuted, must be corrected |
| F7 information-theoretic functionals | structure entropy, mutual information, effective number of solutions, diversity, predictability | M-F (active) | MEDIUM with F4 (shared estimators) | partially explored |
| F8 spectral / matrix / transport embeddings | Laplacian/Fiedler, Birkhoff/doubly-stochastic, cyclic permutation matrices, Sinkhorn/optimal transport, BHH asymptotics | M-G (not started) | LOW | not started |
| F9 local-neighbourhood exact optimisation | fixed-endpoint segment Held–Karp DP, large-neighbourhood search | AUX R2 (closed) | — | **refuted as engineering**: 0 ppm on 9,571 evaluated windows (7,403 uniform + 2,168 weak; scoped, see EXT1-08) (kept as structural fact) |
| F10 anytime/budget scheduling | preprocessing-vs-search allocation, parameter policies | AUX R1 (closed) | — | **refuted** except at the DNF boundary; quality plateau 0.15% at B=60 s |
| F11 decomposition / geometric construction | k-d bisection, space-filling curve, boundary repair | AUX R4 (closed) | — | auxiliary; boundary-repair hypothesis refuted on 1 instance |

## Duplication decisions

* F1: consolidate into a single `tsp/mathtools` (next session) while retaining one
  *independent* implementation under `research/audits/` for cross-checks. Do not
  maintain three separate ad-hoc exact solvers.
* F4/F7: split by object — M-C owns edge/optimum-ensemble statistics, M-F owns
  search-process information measures; shared estimators should be a small
  `tsp/mathtools/stats.py` with bias notes.
* Auxiliary families F9/F10/F11 are closed as *research hypotheses* but their
  instruments (segment DP, candidate-file injection, decomposition code) remain
  available for testing math-derived mechanisms.

## Untouched families worth a future route

* Algebra / representation theory of tour permutation classes; tropical geometry;
  coding-theoretic constructions; topological invariants (persistent homology of
  tour filtrations); matroid/2-matching polytope structure beyond 1-tree duals.
