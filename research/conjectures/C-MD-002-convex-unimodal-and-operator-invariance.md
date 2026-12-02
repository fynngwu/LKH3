# C-MD-002 — Convex unimodality and operator invariance (historical statement)

- **Type:** Conjecture
- **Route:** M-D
- **Owner:** route-md
- **Date:** 2026-12-02 (Round 3 correction)
- **Status:** refuted (Part A as stated at fixed positive tolerance); Part B superseded by L-MD-001 (proof-attempt pending V)
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] strict Euclidean uncrossing and common fixed-point predicate; no novelty claim.
- **Review:** unreviewed
- **Dependencies:** [D-MD-001](../definitions/D-MD-001-tour-state-space-and-2opt-move-graph.md), [D-MD-002](../definitions/D-MD-002-descent-maps-basins.md), [L-MD-001](../lemmas/L-MD-001-deterministic-descent-basins.md), [L-MD-003](../lemmas/L-MD-003-geometric-controls-for-attractor-count.md)

## Statement

A. Strict hull-vertex geometry with exact real Euclidean costs and `ε=0` implies unique perimeter attraction. At any fixed positive tolerance, unit-scale strict convexity alone does not force `K=1`. B. Best/first share the full fixed-point set under the same move adjacency and tolerance; basin membership and dynamics can differ.

## Assumptions

Part A's corrected exact result requires strictly convex position and real distances; Part B needs only the identical eligibility predicate, not geometry.

## Motivation

Separate geometric gain strictness from instrument scale and deterministic fixed-point invariance.

## Derivation

A: non-perimeter tours on strict hull vertices contain properly crossing edges; the legal uncrossing strictly reduces raw Euclidean length. The thin parabola in [L-MD-003](../lemmas/L-MD-003-geometric-controls-for-attractor-count.md) gives a positive-tolerance counterexample. B: a fixed point for either operator has no eligible move; full proof in [L-MD-001](../lemmas/L-MD-001-deterministic-descent-basins.md).

## Evidence

Circle and circle_jitter supplied `K=1` in the 20 cells of [E-MD-001](../empirical-findings/E-MD-001-exact-2opt-landscape-statistics.md), not proof for arbitrary positive tolerance. In 150/150 cached pairs `K` agrees; this is a definition check ([E-MD-003](../empirical-findings/E-MD-003-round3-cached-reconciliation.md)).

## Counterexamples

Thin five-vertex strict convex family in L-MD-003, with `K≥4` at positive tolerance and unique exact optimum. Equal `K` does not constrain the global mass of optimal basins for the two operators.

## Status

Part A as stated is refuted by positive tolerance; repaired scopes and Part B are pending V in L-MD-003 and L-MD-001 respectively (2026-12-02).

## Dependencies

D-MD-001/002 define the operators; L-MD-001/003 replace the historical statements.

## Implications

Use a strictly convex control only with zero tolerance or a checked improvement margin. Report basin membership, size, path and destination probabilities as selector-dependent.

## Open Questions

Weakly convex boundary with collinear subsets and exact costs: see L-MD-003, not an `n=11` request for the already resolved scope.

## Correction history

- 2026-12-02 Round 3: “In the degenerate regular-polygon case exact ties appear and the uncrossing step may be cost-neutral rather than strictly improving” is false for proper crossings: [L-MD-003](../lemmas/L-MD-003-geometric-controls-for-attractor-count.md) repairs the geometry and gives the actual issue at positive tolerance. “only basin *masses* depend on the operator” was too narrow; see [L-MD-001](../lemmas/L-MD-001-deterministic-descent-basins.md). “no exception in 240 rows” had the wrong denominator; see [E-MD-003](../empirical-findings/E-MD-003-round3-cached-reconciliation.md).

## Review Notes

Awaiting V.
