# D-MD-005 — Archived endpoint-normalised 2-opt minimax barrier

- **Type:** Definition
- **Route:** M-D
- **Owner:** route-md
- **Date:** 2026-12-02 (Round 3 correction)
- **Status:** proof-attempt (corrected interpretation; see L-MD-002 pending V)
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] finite-graph bottleneck cost, not a claim of novelty.
- **Review:** unreviewed
- **Dependencies:** [D-MD-001](D-MD-001-tour-state-space-and-2opt-move-graph.md), [D-MD-002](D-MD-002-descent-maps-basins.md), [L-MD-002](../lemmas/L-MD-002-minimax-and-activation-barriers.md); replaces the withdrawn [D-MD-004](D-MD-004-barrier-distance-withdrawn.md)

## Statement

For attractors `a,b`, over walks in the full undirected 2-opt graph put

`β(a,b) = min_{π: x∈Bas(a) → b} max_{v∈π} c(v) − max(c(a),c(b))`.

The version over walks `a→b` has the same value (and so does allowing starts and ends in both basins). It is symmetric and nonnegative. For a chosen globally cheapest root `o`, `φ_out=max_b β(o,b)` is a *maximum*, not the cheapest exit. A directed kick-round distance is a different object, computed on a different graph.

## Assumptions

Cost monotonicity of deterministic descent, inclusive endpoint costs, and the same undirected graph for the descent and the walk. The definitions use exact arithmetic. The old engine clips to zero and has float tolerances; `normalise=True` in that historical function divides by `max c`, not by the cost range. The archive used the default raw output.

## Motivation

Keep the legacy numeric object but remove an erroneous explanation of its sign and supposed asymmetry.

## Derivation

Prepend reverse descent from `a` to the chosen start to get the same height; every basin member is at least as expensive as its root. See [L-MD-002](../lemmas/L-MD-002-minimax-and-activation-barriers.md) for endpoint equivalence, symmetry, directional activation, signed excess over arbitrary budget, and the maximum/cheapest-exit distinction.

## Evidence

[Round 3 checker](../../tsp/routes/md_dyn/round3_checks.py) (`barrier`) independently checks one 360-state instance by threshold BFS; see [E-MD-003](../empirical-findings/E-MD-003-round3-cached-reconciliation.md). Older claims about the selftest are not proof of sign or asymmetry; the old code clamps to zero.

## Counterexamples

Two roots of equal cost need not connect within their cost level (abstract cost path `0,1,0`). The collinear plateau needs its own argument ([L-MD-003](../lemmas/L-MD-003-geometric-controls-for-attractor-count.md)).

## Status

Proof-attempt / proof-sketch, 2026-12-02; endpoint formula kept and mathematical derivation superseded by L-MD-002, awaiting V.

## Dependencies

D-MD-001/002 fix graph and costs; L-MD-002 supplies the identities. The move graph here is not the kick graph of D-MD-006/007.

## Implications

A negative number relative to an arbitrary supplied threshold is a signed slack, not this barrier; do not infer weak/strong reachability in kick rounds from its sign.

## Open Questions

Use one instance to check all height levels against an independent threshold connectivity tree if an implementation replacement is proposed.

## Correction history

- 2026-12-02 Round 3: retract “starts below both endpoints”, “`c(s) < c(a)` for `s` in `Bas(a) \ {a}`”, “a basin legitimately contains tours whose cost is below both attractors” and “the measured matrices are not symmetric in general”. Those explanations reverse the cost monotonicity (or confuse a separate implementation with the mathematical quantity). Replace with [L-MD-002](../lemmas/L-MD-002-minimax-and-activation-barriers.md); the old unverified negative report cannot come from the stated endpoint-inclusive object.
- Replace “the height of the lowest barrier separating the optimal basin from any other attractor” for `max_b β(o,b)`: this is the **largest** endpoint-normalised value in that source row; it equals the whole-matrix maximum in this normalisation, while the cheapest exit is a minimum of directional activations (L-MD-002).

## Review Notes

Awaiting V.
