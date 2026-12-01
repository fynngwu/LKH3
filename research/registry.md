# Research registry (mathematics programme)

Read `research/MATHEMATICS_PROGRAM.md` first. Status: `planning` · `active` ·
`stalled` · `merged` · `done` · `dead` (auxiliary routes: `aux`).

## Mathematical routes

| route | mathematical basis | current object of study | status | owner | write scope |
|---|---|---|---|---|---|
| M-A | graph theory / combinatorics | **round 2: D-MA-001 degree error under repair** — correct object is the alternating *Eulerian* subgraph (deg_D∈{0,2,4}, trail decomposition non-unique); minimal failing scale re-computed by LP (2-opt fails at n=5 with a metric witness; 3-opt at n=6); then coloured Eulerian graphs / circuit partitions / coexistence of negative-gain exchanges | active (correction + new math) | math-graph |
| M-B | computational geometry | **launched round 2**: uncrossing, sharp lens/β condition, convex position, order-k Delaunay containment, valid candidate filters, geometric barriers | active | math-geom |
| M-C | probability / statistics | **round 2: four distributions separated** (true optimal ensemble / LKH-induced / single reference optimum / multi-run empirical); exact small-n joint + conditional statistics, entropy-proxy vs true joint entropy, dependence modules | active | struct-stats |
| M-D | dynamical systems / topology | **round 2 block 3 DONE: measured + published.** Exhaustive n=6..10 (all of X_n), 5 families: uniform mean K = 1.13/1.29/1.75/1.58/2.04 (no exponential growth), optimal-basin mass >= 0.83; convex position => K=1 at the optimum; collinear K = 2^(n-3) exactly. **Basins are connected in G_n: 0/300 disconnected.** K is operator-invariant (150/150). Barrier height D-MD-005 measured: kick-graph distance is CONSTANT (mean 1.0-1.3) and carries no barrier information (rho undefined for 59/60 instances). C-draft-1 and C-draft-2-decay REFUTED (X-MD-001). Next: exhaustive n=11 for growth laws. | active (block 3 complete) | math-dyn |
| M-E | mathematical programming / duality | **round 2: real LKH α must replace the MST proxy**; T-ME-001 inequality repaired; subtour-LP/2-matching, per-edge forced duals, joint constraints, exclusions vs realistic gap | active | dual-lab |
| M-F | information theory / statistical physics | **round 2 DONE for EXT1-06**: instrument fixed (E-MF-002, block-1 hazard numbers void); age is NOT a state variable (C-MF-003 refuted, E-MF-003); N_eff ≤ m proved + measured 0.25–0.74 (E-MF-004); record-process gain scaling survives, defect saturation and perturbation information refuted, improvable window = first 3–17 % of budget (E-MF-005); elites information-singular (E-MF-006). Next: cost-state variable, α(n) law, tour-hash instrumentation | active | route-mf (M-F owner) |
| M-G | open-ended mathematics | **round 2: Sobolev line RETRACTED (X-MG-001); current object = tour-polytope algebra under the canonical inner product (M0 energies, entry potentials, rank families) + the degree-2/segment LP.** Collision-free IDs are the **MG2** namespace: D-MG2-001, L-MG2-001, T-MG2-001, C-MG2-001, C-MG2-001b, C-MG2-002, DR-MG2-001. The retracted line keeps MG IDs. **T-MG2-001(4): LB(y)=2Σy+Σmin(r_e,0) valid for every y. C-MG2-002 REFUTED: degree-2 LP integral in 700/700 but equals OPT in 14/700 — the gap is the subtour gap, not fractionality.** | active (block 1 complete) | math-open |
| TOOL | engineering support | **round 2: build underway** — tourio/exact/local/enumerate/altstruct/lpmatrix/dual/geometry/stats/basin/refdiff + selftest; contract in `tsp/mathtools/README.md` | active | toolsmith |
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

## Round-2 history (2026-12-02)

- External review round 1 received (M-A degree error, M-E LKH-α baseline,
  M-C distribution conflation, M-D unmeasured, M-F controls, M-B/M-G unlaunched,
  R2 window count). Intake and assignments:
  `research/audits/EXT-2026-12-02-external-review-1.md` (items EXT1-01…EXT1-10).
- **Lead independent verification, same day:** the 5-point metric counterexample
  is real (`research/audits/artifacts-v2/ext1-five-point.py`; T cost 60, all
  five 2-opt neighbours ≥ 60, 3-opt neighbour at 50, deg_D = (2,2,4,2,2), two
  distinct alternating-trail decompositions, and at n=5 N_cyc = N_2 so the tour is
  also CE-local and non-optimal). LP decision procedure per (n,k) implemented in
  `artifacts-v2/ext1-lp-thresholds.py`: 2-opt-local non-optimal exists at n=5
  (even metric), 3-opt at n=6 (even metric), CE at n=5. L-MA-002's n≤5/n≤7
  clauses and DR-MA-001's n≥8 obstruction are therefore void.
- **R2 window accounting corrected** (EXT1-08): 7,403 uniform + 2,168 weak =
  9,571 evaluated windows in `cells/main60s_s1`, plus 2,525 in the separate
  `weak14` experiment; the table reports only the 7,403. Files corrected.

## ID namespaces in use (Lead, 2026-12-02)

The base rule is `<TYPE>-<ROUTE>-<NNN>`. Two collisions occurred in practice and
are resolved as follows; **do not renumber records after the fact** (IDs are
permanent), disambiguate with the namespace:

| namespace | used by | status |
|---|---|---|
| `MG` | the retracted Sobolev/arrival-position line (D-MG-001-sobolev-tour-form, X-MG-001-defect-negative-tree-metric, C-MG-001-sobolev-energy-predicts-quality, C-MG-002-squared-cost-nearest-neighbour, T-MG-002, T-MG-004) | all `refuted`, kept for history |
| `MG2` | the current M-G line (tour-polytope algebra + degree-2 LP): D-MG2-001, L-MG2-001, T-MG2-001, C-MG2-001, C-MG2-001b, C-MG2-002, DR-MG2-001 | active |
| `MA` | M-A; X-MA-001 has two file slugs (`n5-metric-...` and the earlier `cm08`) — cite by ID + slug | active |
| `MC` | M-C; X-MC-001 `n8-...`/`5616` likewise | active |
| `MD` | M-D; D-MD-004 WITHDRAWN (was kick-graph distance, not a barrier); D-MD-005 is barrier height | active |

**Cause (Lead's responsibility):** the M-G and M-C routes were re-launched in
parallel with a still-running predecessor generation. Rule going forward: a
route has exactly ONE live agent at a time, and a successor must `ls research/`
for its route's IDs before minting any.
