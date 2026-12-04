# K6-B3-014 — Cost-based arc filtering through close-node neighbourhoods (OR-tools routing insertion-LNS)

- **Domain:** operations research / CP routing (Google OR-tools)
- **Route:** B3
- **Owner:** b3-or2
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production
- **Modules:** CAND, MEMORY
- **Scores:** gain=2 match=3 scope=3 overhead=1 difficulty=2 maturity=5 novelty=3 cheap=3 → priority=13
  (2+3+5+3+3−1−2 = 13)
- **Sources:**
  - `https://raw.githubusercontent.com/google/or-tools/stable/ortools/constraint_solver/routing_insertion_lns.cc`
    — read: `FilteredHeuristicLocalSearchOperator::MakeChangesAndInsertNodes`,
    `FilteredHeuristicCloseNodesLNSOperator::{Initialize, IncrementPosition, RemoveNode,
    RemoveNodeAndActiveSibling, SetupNextAccessorForNeighbor}` (lines 302-420): the
    close-node neighbourhood is built per node by `nth_element` over summed arc costs of
    *all* other nodes across cost classes (excluding the always-zero class), the operator
    removes a node plus a neighbour and calls a heuristic to rebuild.
  - `https://raw.githubusercontent.com/google/or-tools/stable/ortools/constraint_solver/routing_filters.h`
    — read: `BasePathFilter::Accept(delta, deltadelta, objective_min, objective_max)`
    (line 974), `PathEnergyCostChecker::AcceptedCost`, `PathState` incremental state.
  - `https://raw.githubusercontent.com/google/or-tools/stable/ortools/constraint_solver/routing_filters.cc`
    — read: `BasePathFilter::Accept` body (726-790): only *touched* paths are re-validated,
    with precomputed `ranks_`; an LNS change is detected when a Next var is unbounded; the
    final acceptance delegates to `FinalizeAcceptPath(objective_min, objective_max)`.
  - `https://raw.githubusercontent.com/google/or-tools/stable/ortools/constraint_solver/routing.cc`
    — read: cost-class indexing, `RoutingModel` search-parameter plumbing, operator
    registration (`local_search_operators_[RELOCATE]`, …).
  - `https://raw.githubusercontent.com/google/or-tools/stable/LICENSE` — Apache License 2.0
    (read).
  - `https://raw.githubusercontent.com/google/or-tools/stable/ortools/constraint_solver/routing_constraints.cc`
    — read: path/dimension constraints (`PathSpansAndTotalSlacks`), not the circuit
    propagator (see K6-B3-010).

> **Evidence tag key (applies to this file).** `[DOMAIN]` = read from the fetched origin
> source tree / fetched repository (named inline); `[LIT]` = a fetched page supports it;
> `[HYP]` = our conjecture with a falsification condition; `[MEASURED]` = our run, with
> command and artefact; `[LIT-UNVERIFIED]` = standard knowledge quoted from memory, no
> numbers. Sections 1–15 are the charter's 15 mandatory fields.

## 1. Origin problem and history

Vehicle routing / scheduling in OR-tools mixes LNS operators with constraint filters; the
practical lesson of more than a decade of deployments is that the *incremental validation
of a large neighbourhood* is where the speed comes from, and that neighbourhoods defined by
*close nodes under cost* (not under geometry) are robust across cost functions and side
constraints.

## 2. Core mechanism and data structure

[DOMAIN]
1. **Neighbourhood generation by cost, not by geometry.** `Initialize()` loops over all
   nodes and builds, per node, the `n` closest nodes by the *sum of arc costs over cost
   classes* (the always-zero class is excluded because it carries no information), via
   `std::nth_element` — O(size²) once per operator lifetime, then reused.
2. **Remove, then rebuild by a heuristic.** `RemoveNode(node)` unlinks the node and updates
   `changed_nexts_`/`changed_prevs_`; `RemoveNodeAndActiveSibling` removes a neighbouring
   node too (so the neighbourhood contains a 2-edge subpath); `MakeChangesAndInsertNodes`
   then calls `heuristic_->BuildSolutionFromRoutes(next_accessor)` on the *partial*
   solution, so insertion is cost-greedy into the hole, not a fixed insertion rule.
3. **Incremental validation.** `BasePathFilter::Accept` walks only the paths touched by the
   delta, using `ranks_` computed once, and accepts via `objective_min/objective_max`
   bounds. `PathEnergyCostChecker` keeps `accepted_total_cost_` incrementally.

## 3. Why it wins

The filter cost is proportional to the touched part, not the solution: a relocate of one
node costs O(1) path validation instead of O(n). The neighbourhood is *learned from cost
classes* so the same operator works for homogeneous and heterogeneous fleets — the analogue
of our distance-type heterogeneity (EUC_2D vs ATT vs CEIL, two- and three-dimensional).
The "remove a node and an active sibling" rule guarantees that the insertion has a genuine
choice (two holes, not one).

## 4. Complexity

[DOMAIN] Neighbourhood build O(n²) once; per move O(1) touched-path validation + the
heuristic's insertion cost (greedy over holes: O(h·k) for h holes and k neighbours).
Memory O(n·k).

## 5. Preconditions and known limitations

- The operator needs a *side-constraint-aware* solution builder; ours (TSP) has none, so the
  rebuild reduces to cheapest insertion — the thing LKH already does better with LK.
- The acceptance filter is a *feasibility* filter (objective bounds, dimensions) — on TSP it
  degenerates to an exact cost recompute.
- The programme has already measured that destroy-and-repair on mature tours yields 0 ppm
  (`research/notes/r2-block-lns.md`); this operator is a more efficient version of the same
  line, so the *yield* is closed, only the *cost* is new.

## 6. TSP sub-problem match

`CAND` — the "cost-class aggregate closeness" idea is worth borrowing for candidate
construction when distance types are heterogeneous (e.g. an EXPLICIT matrix mixed with
geometric coordinates in a neighbour test). `MEMORY` — the incremental filter is the
mechanism, and our closest analogue is LKH's best-tour mask (lead-round6 note).

## 7. TSP sub-module match, precisely

What it would compute on our side: a per-node *weighted closeness* combining several cost
scales — the same kind of score the programme has measured as seed-noise for candidate
admission (`E4-RK-001`). The genuinely new part is the **incremental touched-path
validation**, which LKH does not need (it has no side constraints).

## 8. Transfer

`mechanism` for the incremental filter; `analogy-only` for the LNS yield.

## 9. Target families

Heterogeneous distance types; instances in the harness suite are homogeneous per instance,
so the direct target is thin.

## 10. Integration

The closeness aggregate could be a candidate score; measured closed by `E4-RK-001`, so not
proposed. The filter has no interface (LKH has no constraint layer).

## 11. Expected gain

[HYP] 0 % for TSP tour cost; the only plausible gain is in the *engineering* of a
re-implementation, not in search quality.

## 12. Expected cost

O(n²) neighbourhood build once per run; cheap.

## 13. Minimal falsifiable experiment

Not worth an LKH run: the candidate-scoring half is closed by `E4-RK-001`; the filter half
has no counterpart. A paper experiment: build the cost-class aggregate closeness on `m5k`
(mixed distance scales if any) and compare its candidate recall against Euclidean nearest —
cheap (minutes) but on a different question (recall, not performance); if recall is not
better, drop.

## 14. Prior TSP attempts

`E4-RK-001`, `E4-AUX-001` (candidate admission/ranking closed); `research/notes/r2-block-lns.md`
(recombination 0 ppm). This record's value is that it documents the OR-tools mechanism most
close to our modules, so a successor need not re-read it.

## 15. Risks and kill criteria

1. Computation of "cost class" when only one class exists → degenerate to distance rank.
2. LNS yield measured zero. 3. Incremental filter has no analogue in a constraint-free
   solver.
Kill: any proposal to use this as a *search* operator (yield closed); retain only as a
candidate-closeness reference.
