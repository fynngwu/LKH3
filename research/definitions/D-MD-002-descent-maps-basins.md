# D-MD-002 — Descent maps, attractors, basins and basin-scale statistics

- **Type:** Definition
- **Route:** M-D
- **Owner:** route-md
- **Date:** 2026-12-02 (Round 3 correction)
- **Status:** proof-attempt (corrected implications pending V)
- **Strength:** proof-sketch
- **Provenance:** [LITERATURE: Lourenço, Martin & Stützle, *Iterated Local Search*, §2.1, https://arxiv.org/html/math/0102188v1#S2.SS1] for the terminal-state basin convention; M-D fixes the specific threshold and move order.
- **Review:** unreviewed
- **Dependencies:** [D-MD-001](D-MD-001-tour-state-space-and-2opt-move-graph.md)

## Statement

Let `N(x)` be all legal 2-opt neighbours in the fixed order and choose a threshold `ε≥0`. A neighbour is eligible iff its cost is lower by **more than** `ε` (not a tie-breaking band between eligible neighbours). The archive uses stored floating costs and `TIE_EPS=1e-12`. **Best** maximizes gain and resolves equal gains by the first move in the fixed order; **first** takes the first eligible move; both fix `x` if none are eligible.

Each map `f` has roots `a=f(a)`, terminal map `R_f(x)`, disjoint basins `B_f(a)=R_f^{-1}(a)` and common best/first root count `K` at identical eligibility. Define depth as the number of iterations to the root. For uniform starting tours the basin masses are `p_a=|B_f(a)|/|X_n|`; the Shannon entropy of this **root label** is `−Σ p_a ln p_a` in nats; report the ratio to `ln K` when `K>1` (archive reports zero for `K=1`). The optimal-basin mass sums over the roots attaining minimum tour cost (archive uses `1e-12` equality tolerance). `n_multi_component_basins` counts basins that would be disconnected in the induced move graph.

## Assumptions

Finite graph, deterministic memoryless motion along its edges when eligible; no neutral/plateau moves. Euclidean geometry only when separately stated. Exact arithmetic with `ε=0` is legitimate; finite precision with a threshold is a different specified dynamics, whose results can depend on scale.

## Motivation

Separate the invariant root predicate from a selector-dependent partition, transition proposal or hitting time.

## Derivation

Each nonfixed move strictly lowers cost, so the orbit terminates in the finite state space. The predicates agree for best and first. Basin connectivity is down to orbit closure, not a survey of instances ([L-MD-001](../lemmas/L-MD-001-deterministic-descent-basins.md)). Uniform basin mass is the distribution under a restart, not a local kick probability ([D-MD-007](D-MD-007-perturbation-destination-law.md)).

## Evidence

[Archive implementation](../../tsp/routes/md_dyn/descent.py#L158-L214) and [reaggregated evidence](../empirical-findings/E-MD-003-round3-cached-reconciliation.md): 300 cells, equality of `K` on 150 instance pairs; depth fields were populated by an incorrect recurrence order and are invalid. No fresh depth output here.

## Counterexamples

Fixing a detector threshold can hide genuinely improving moves, even at unit coordinate scale (thin convex class in [L-MD-003](../lemmas/L-MD-003-geometric-controls-for-attractor-count.md)); this is distinct from one-ulp artifacts of the old float `ε=0` run. Best vs first are not merely different tie-breaks and need not share basin memberships.

## Status

Definition and proof implications corrected, 2026-12-02, pending V.

## Dependencies

D-MD-001 defines neighbourhood and move ordering. See the [literature note](../routes/MD/LITERATURE-ROUND3.md) for the basin/ILS sources.

## Implications

Under current assumptions, nonzero `n_multi_component_basins` would be a consistency alarm, not a new landscape discovery. Preserve ε, move adjacency, direction and tie policy in all transition comparisons.

## Open Questions

Audit the depth implementation by direct orbit tracing on bounded instances before reusing its outputs.

## Correction history

- 2026-12-02 Round 3: replace “far below any genuine Euclidean improvement” and the unqualified “`eps = 0` is *wrong*” with the exact-vs-float convention and [L-MD-003](../lemmas/L-MD-003-geometric-controls-for-attractor-count.md). Replace “(90 rows = 45 instances × 2 operators)” with the reconciled 300 rows in [E-MD-003](../empirical-findings/E-MD-003-round3-cached-reconciliation.md). The same record marks old depth columns void.
- “which is what distinguishes `B` from `F`” for ties among equal improving moves conflates separate selectors. With the same eligibility, `F` can take a different, smaller improvement even without ties; use [L-MD-001](../lemmas/L-MD-001-deterministic-descent-basins.md).

## Review Notes

Awaiting V.
