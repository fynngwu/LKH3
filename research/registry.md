# Research registry (mathematics programme)

Read the [programme charter](MATHEMATICS_PROGRAM.md) first, then the
[Round 3 index](INDEX-ROUND3.md), the [dependency graph](registry/graph.md)
and the newest dated section of the relevant HANDOFF. [Formal audits](audits/README.md)
control review status; a report or registry summary cannot promote a claim.
Status: `planning` · `active` · `stalled` · `merged` · `done` · `dead`
(auxiliary routes: `aux`).

## Mathematical routes

| route | mathematical basis | current object of study | status | owner | write scope |
|---|---|---|---|---|---|
| M-A | graph theory / combinatorics | [Neighbour cones](theorems/T-MA-001-neighbour-cone-overlay.md), exact small thresholds, integer vs fractional exchanges, and connected-tour feasibility | active | MA lab | [MA handoff](routes/MA/HANDOFF.md) |
| M-B | computational geometry | [Admissible uncrossing](theorems/T-MB-005-exact-uncrossing-and-contacts.md), rounded compatibility margins, and what two-edge restrictions can safely certify | active | MB lab | [MB handoff](routes/MB/HANDOFF.md) |
| M-C | probability / statistics | [Low-order identifiability](theorems/T-MC-001-low-order-ensemble-identifiability.md) for genuine additive sublevel/Gibbs laws vs general band-supported and observed laws; signed replica dependence | active | MC lab | [MC handoff](routes/MC/HANDOFF.md) |
| M-D | dynamics / topology | Deterministic basin connectivity, undirected minimax vs directed transitions, and different destinations from equal-cost kicks; recounted small fixtures instead of extrapolating | active | MD lab | [MD handoff](routes/MD/HANDOFF.md) |
| M-E | programming / duality | [Joint rooted forcing](theorems/T-ME-003-fixed-price-joint-supermodularity.md) and reversible updates at fixed prices. Compare against true singleton α and exact fixing; do not sum per-query-optimised gains | active | ME lab | [ME handoff](routes/ME/HANDOFF.md) |
| M-F | information / statistical physics | [Tie- and stop-aware nulls](theorems/T-MF-001-tie-and-stopping-aware-record-order-test.md), entropy conventions, trial parser and sign audit. The old law and age verdict are not established | active | MF lab | [MF handoff](routes/MF/HANDOFF.md) |
| M-G | open mathematics | [Degree-two model taxonomy](theorems/T-MG2-002-degree-two-models-and-duals.md) and [optimal-face recovery](theorems/T-MG2-003-optimal-face-recovery.md); even connected SEC supports can fail extraction | active | MG lab | [MG handoff](routes/MG/HANDOFF.md) |
| TOOL | research instrumentation | Verified offline tour differences, feasible trajectories and scoped bottleneck search; reference tour data is never solver input | active | TOOL lab | [TOOL handoff](routes/TOOL/HANDOFF.md) |
| V | independent review | Proof, counterexample, numerical/instrument and provenance reviews; claim-specific verdicts in [formal audits](audits/README.md) | active | V lab, independent of authors | [V handoff](routes/V/HANDOFF.md) |
| DATA | data curation | Reference library maintained offline, not an active Round 3 research route | aux | DATA lab | [DATA handoff](routes/DATA/HANDOFF.md) |
| FUSION | cross-route synthesis | Conditional joint-exchange completeness and certified branch bounds, geometry and probability only within their verified scopes | active | FUSION lab | [FUSION handoff](routes/FUSION/HANDOFF.md) |
| AUX | Lead controls | [Metric price-optimisation obstruction](counterexamples/X-AUX-001-reoptimised-forcing-not-modular.md) and [planar many-optimum testbed](theorems/T-AUX-001-grid-chain-product-ensemble.md) | aux | Lead | [Lead notebook](notes/lead-round3-forced-dual.md) |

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

Historical attribution only. The Lead's old two-partition count for the
five-point witness and one-LP-per-size shortcut were incorrect. Use the
[baseline re-derivation](audits/AUD-V-001-round-2-baseline.md) and the
[replacement locality record](lemmas/L-MA-003-exact-thresholds-delta-star.md).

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

The base rule is `<TYPE>-<ROUTE>-<NNN>`. Before allocating an ID, enumerate
filename IDs and check historical notes for claimed but unwritten slots.
**Do not renumber records after the fact.** The audited Round 3 inventory
uses filenames as durable keys, not inconsistent legacy headings.

| namespace | used by | status |
|---|---|---|
| `MG` | retracted Sobolev/arrival-position line; the two files with the basename prefix `X-MG-001` are a legacy collision and require full-slug citation | legacy, do not reuse |
| `MG2` | current M-G line: tour algebra, capped/uncapped/SEC models, exact face recovery | active |
| `MA`, `MB`, `MC`, `MD`, `ME`, `MF` | the six mathematical labs; old `cm08`/`5616` aliases are not extra files in the base. D-MD-004 remains withdrawn, D-MD-005 now points to the symmetric barrier correction | active |
| `TOOL`, `FUSION`, `AUX` | scoped research instrument proofs and witnesses, cross-route derivations, and Lead mathematical controls | active |
| `V` | claim-scoped independent `AUD-V-NNN` audits; infrastructure AUD-V-000 keeps its historical filename | active |

**Cause (Lead's responsibility):** the M-G and M-C routes were re-launched in
parallel with a still-running predecessor generation. Rule going forward: a
route has exactly ONE live agent at a time, and a successor must `ls research/`
for its route's IDs before minting any.

## Round-5 routes (Adaptive Combinatorial Coarsening, 2026-12-03)

The round reorganises the programme around **compression of degrees of freedom**
rather than around solver decision rules. Read `INDEX-ROUND5.md` §2 for the
canonical `FIX`/`CONTIG`/`ORDER` naming before citing any Round-5 space.

| route | mathematical basis | current object of study | status | write scope |
|---|---|---|---|---|
| A1 | set functions / pseudo-Boolean | compression error `R(F)`, interaction signs, sharable bounds | active | `research/routes/A1/`, `tsp/routes/r5_a1/` |
| A2 | algebra / min-plus | interface matrices, merge algebra, multi-port T-hull state | active | `research/routes/A2/`, `tsp/routes/r5_a2/` |
| A3 | progressive coarsening | collapse/split with exact loss accounting and predictiveness | active | `research/routes/A3/`, `tsp/routes/r5_a3/` |
| A4 | duality / sensitivity | lock and ban certificates; where refinement is worth paying for | closed (mature) | `research/routes/A4/`, `tsp/routes/r5_a4/` |
| A5 | multigrid / spectral | scale separation of the residual; exact nulls | **done (negative)** | `research/routes/A5/`, `tsp/routes/r5_a5/` |
| A6 | contraction / parameterised algorithms | joint exchange as a low-dimensional exact search; dependency census | done (negative at `n ≤ 12`) | `research/routes/A6/`, `tsp/routes/r5_a6/` |
| A7 | topology / plateau transport | zero-gain graph, barriers, migration protocol | active | `research/routes/A7/`, `tsp/routes/r5_a7/` |
| A8 | cross-domain transfer | QEM / progressive meshes / Schur / multilevel, as computed core cases | active | `research/routes/A8/` |
| A9 | algorithm construction | minimal ACC prototype with self-ablation | active | `research/routes/A9/`, `tsp/routes/r5_a9/` |
| A10 | independent verification | claim-by-claim audits of Round-5 records | active | `research/audits/`, `research/routes/A10/` |
| AUX | Lead controls + instruments | `tsp/mathtools/coarsen.py`, two-space definition, product testbed, advisor log | aux | `tsp/mathtools/`, `research/routes/AUX/` |

Instruments added this round: `tsp/mathtools/coarsen.py` (exact locked optimum to
16 objects, exact `R(F)`, exact Moebius coefficients, interface matrices,
ports DP) and `tsp/routes/r5_aux/{grid_chain_locks,alpha_bimodality,space_gap}.py`.
Integrity alarm H (`local.three_opt` incomplete) is open and recorded in
`research/notes/tool-mathtools.md`.

## Round-6 routes (Cross-domain algorithm mining and transfer, 2026-12-04)

Round 6 reorganises the programme around **which mature algorithm from another
field has a mechanism we have never tried**. Read `ROUND6_CHARTER.md` and
`domains/PRIOR_COVERAGE.md` before any Round-6 record. Domain routes mine and
profile; they run no solver comparisons this block.

| route | domain | current object of study | status | write scope |
|---|---|---|---|---|
| B1 | computational geometry | provable-recall candidate graphs, geometric separators, space-filling orders, bottleneck identification | active | `research/domains/B1-*`, `research/routes/B1/`, `tsp/routes/r6_b1/` |
| B2 | graph algorithms / network science | partition selection, resistance sparsification, community hierarchies, incremental tour maintenance | active | …/B2/ |
| B3 | operations research / exact | intermediate-maturity bounds and fixing, column generation pools, Concorde's architecture | active | …/B3/ |
| B4 | numerical / multiscale | error-indicator budget allocation, tour-derived restriction/prolongation, cheap distance approximation | active | …/B4/ |
| B5 | 3-D graphics | segmentation as partition generator, feature-preserving locks, BVH candidate index, tour registration | active | …/B5/ |
| B6 | EDA physical design | negotiated congestion and its history term, rip-up radius/order, congestion maps | active | …/B6/ |
| B7 | robotics / path planning | incremental trial cost (D* Lite/LPA*), anytime bounds, CBS subtour merge | active | …/B7/ |
| B8 | SAT / compilers | sound nogoods, dynamic activity, restart schedules, e-graph plateau representation | active | …/B8/ |
| B9 | statistical physics | population annealing, replica exchange, cross-entropy edge distributions, disconnectivity | active | …/B9/ |
| B10 | ML / algorithm selection | portfolio upper bound, cheap feature ladder, mid-run switching, ANN candidate recall | active | …/B10/ |
| B11 | signal/topology/bioinformatics | persistence-based clustering, 1-dim holes vs tour, tour alignment, sorting by reversals | active | …/B11/ |
| B12 | HPC / DB / scheduling / open | join ordering, k-server potentials, MCTS over move families, bit-parallel windows, layout | active | …/B12/ |
| S1 | instance structure | taxonomy, feature extractor, measured feature table | active | `research/features/`, `tsp/features/`, `research/routes/S1/` |
| S2 | synthesis | transfer matrix, distinct-mechanism count, top-50 screen, consolidated hypotheses, audit | active | `research/transfer/`, `research/routes/S2/` |
| S3+ | prototypes | ALG6/E6/X6 records for the funded hypotheses | active | `tsp/routes/r6_*`, `research/routes/S3/` |
| AUD | independent verification | `AUD-V-6-*` claim-scoped audits | active | `research/audits/`, `research/routes/AUD6/` |

New record namespaces: `K6-<route>-NNN` (technique profile),
`H6-<route>-NNN` (transfer hypothesis), plus `6`-infixed existing types
(`D6-`, `L6-`, `T6-`, `C6-`, `X6-`, `E6-`, `ALG6-`, `F6-`). Round-5 routes
remain valid for their scope and are not renumbered.

## Round-8 routes (strong-solver co-failure mechanisms, 2026-12-07)

Round 8 is the user brief titled "Round 7 — strong-solver co-failure
mechanisms"; the repository's committed Round 7 (AMSO) is closed and frozen.
Read [`INDEX-ROUND8.md`](INDEX-ROUND8.md) first.

| route | object | status | write scope |
|---|---|---|---|
| R8M1 | baseline update, provenance, independent validation | done | `research/routes/R8M1/`, `tsp/routes/r8_m1/` |
| R8M2 | Suffering-TSP exact optima, equal-budget classification | done (0.1/1/10 s all 200; 60 s subset) | `research/routes/R8M2/`, `tsp/routes/r8_m2/` |
| R8M3 | common-failure mechanism analysis (next) | planned | `research/routes/R8M3/`, `tsp/routes/r8_m3/` |

New record namespaces for this round: `D8-`, `L8-`, `T8-`, `C8-`, `X8-`,
`E8-`, `ALG8-`, `F8-`, `AUD-V-8-*`.  Do not reuse Round-7 `7`-infixed IDs.
