# Research registry (mathematics programme)

Read `research/MATHEMATICS_PROGRAM.md` first. Status: `planning` · `active` ·
`stalled` · `merged` · `done` · `dead` (auxiliary routes: `aux`).

## Mathematical routes

| route | mathematical basis | current object of study | status | owner | write scope |
|---|---|---|---|---|---|
| M-A | graph theory / combinatorics | structure of optimal & 2-/3-opt-local tours; alternating-cycle decomposition + gain identity; CE-locality; small-n exactness thresholds (proved n≤5/n≤7); n=8 obstruction | active (handoff) | math-graph | `tsp/routes/ma_graph/**`, `research/{definitions,conjectures,lemmas,theorems,derivations,open-problems,counterexamples}/*ma*`, `research/notes/ma-*` |
| M-B | computational geometry | point geometry → tour edges: uncrossing/angle/lune lemmas, Delaunay/Gabriel/RNG/β-skeleton containment and counterexamples, convex-position and cluster-cut structure, geometric candidate filters (Euclidean-only claims separated) | planning (not launched) | math-geom | `tsp/routes/mb_geom/**`, KB files tagged mb, `research/notes/mb-*` |
| M-C | probability / statistics | optimal-tour ensemble + overlap identity; edge-rank law (0.56–0.59 minrank≤0 across 10 instances); ensemble disagreement; non-Delaunay counterexample (n=8) + violation rates; record-law hint | active (handoff, records published) | struct-stats | `tsp/analysis/struct/**`, KB files tagged mc, `research/notes/mc-*` |
| M-D | dynamical systems / topology | local search as discrete dynamical system: basin/attractor structure, exhaustive solution-space and local-optimum transition graphs for small n, perturbation-induced connectivity, metastability, spectral gaps | active | math-dyn | `tsp/routes/md_dyn/**`, KB tagged md, `research/notes/md-*` |
| M-E | mathematical programming / duality | **L-ME-001 α=MST forcing sensitivity (proved); T-ME-001 sound certified exclusion; T-ME-002 O(1) gain formulas; X-ME-001 naive rule unsound; E-ME-001 40–73% certifiable exclusions at 1% UB gap (AUC .980)**; LP/2-matching next | active (handoff, records published) | dual-lab | `tsp/routes/r6_dual/**`, KB tagged me, `research/notes/me-*` |
| M-F | information theory / statistical physics | **non-stationary improvement hazard (0.90→0.0005, held-out log-loss −51%); replica overlap 1470× null, N_eff≈1.03; estimator self-refuted**; causal estimator + u5k ensemble next | active (handoff, records published) | sched-lab | `tsp/routes/mf_info/**`, KB tagged mf, `research/notes/mf-*` |
| M-G | open-ended mathematics | spectral graph theory & Fiedler methods; matrix analysis (Birkhoff/doubly stochastic, cyclic permutation matrices); optimal transport/Sinkhorn; random processes; coding/complex networks; BHH asymptotics; report what explains/fails | planning (not launched) | math-open | `tsp/routes/mg_open/**`, KB tagged mg, `research/notes/mg-*` |
| TOOL | engineering support | **not built** (session closed before start); concrete 4-step plan in `research/routes/TOOL/HANDOFF.md`; exact segment-DP instrument exists in `tsp/solvers/blocklns/`; independent exact toolkit in `research/audits/tools-v1/` | paused | — | `tsp/mathtools/**` |
| V | independent review | proof checking, counterexample reproduction, statistics/leakage audit, literature-novelty check, math↔algorithm link audit | active | verifier | `research/audits/**` |
| DATA | data curation | TSPLIB instances + reference optimal tours + index (user request) | active | tsplib-cases | `data/raw/tsplib/**`, `tsp/analysis/tsplib/**` |
| FUSION | cross-route synthesis | joint objects/definitions combining ≥3 routes, leading to candidate theorems/scores/algorithms | planning | lead | `research/derivations/*fusion*`, `tsp/routes/fusion/**` |

## Auxiliary (demoted) routes — retained as instruments/measurement only

| route | what remains useful | status |
|---|---|---|
| R0 | LKH-3.0.6 and GA-EAX baselines, verified run-dir protocol (`tsp/harness.py`) | aux |
| R1 | budget-aware anytime scheduling measurements; useful as a performance-reference table, not a research target | aux (wrapping up) |
| R2 | exact block segment DP tool (instrument for local-optimality studies) | aux (wrapping up) |
| R4 | hierarchical decomposition solver code (possible large-n component; engineering, not a research target) | aux (wrapping up) |
| R6 | candidate-file injection machinery (instrument for testing M-A/M-B/M-E mechanisms inside LKH) | aux → instrument |

## Knowledge dependency graph (maintained by Lead)

Tracked in `research/registry/graph.md` (created/updated by the Lead from record
Dependencies fields). Edges: record → records/external results it needs.

## Route history

- 2026-12-01 16:42 programme starts as engineering/performance research
  (baselines, scheduling, LNS, decomposition).
- 2026-12-01 17:05 **user redirect**: primary objective becomes mathematical
  knowledge + math-derived algorithms. Engineering routes demoted to
  auxiliary/instruments; math routes M-A…M-G launched; knowledge base
  established at `research/{definitions,conjectures,lemmas,theorems,empirical-
  findings,counterexamples,open-problems,derivations,algorithms}`.
- 2026-12-01 17:45 **snapshot note**: M-B and M-G were never launched
  (agent-slot rotation); their status above is recorded as `planning (not
  launched)` rather than `active`. All other statuses are as of the handoff.
