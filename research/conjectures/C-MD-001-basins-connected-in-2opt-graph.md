# C-MD-001 — Basins are connected induced subgraphs of the 2-opt move graph

- **Type:** Conjecture (historical ID)
- **Route:** M-D
- **Owner:** route-md
- **Date:** 2026-12-02 (Round 3 correction)
- **Status:** proof-attempt (superseded by L-MD-001, pending V)
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] deterministic orbit closure; no novelty claim.
- **Review:** unreviewed
- **Dependencies:** [D-MD-002](../definitions/D-MD-002-descent-maps-basins.md), [L-MD-001](../lemmas/L-MD-001-deterministic-descent-basins.md)

## Statement

The original connectivity statement holds for deterministic memoryless descent in the graph of its descent moves; the elementary argument and stronger sublevel-slice claim are in [L-MD-001](../lemmas/L-MD-001-deterministic-descent-basins.md). This is no longer an open empirical question about large instances.

## Assumptions

Same graph for descent and checking basin connectivity; finite state space, single root per state by deterministic strict descent. No geometry needed.

## Motivation

Distinguish a definition check from a hypothesized property of planar TSP.

## Derivation

Every suffix of a deterministic orbit has the same root, so each state has an in-basin path to that root. See L-MD-001 for full proof.

## Evidence

[E-MD-003](../empirical-findings/E-MD-003-round3-cached-reconciliation.md): 0 disconnected in 300 instance/operator cells (1,420 basins counted with operator multiplicity); not a sample-based argument for the lemma.

## Counterexamples

None within the hypotheses; a graph omitting descent edges or a projected, hidden-state-dependent partition is a different problem.

## Status

Superseded by L-MD-001, proof-attempt pending V (2026-12-02). Original ID retained.

## Dependencies

D-MD-002 gives the orbit definition; L-MD-001 gives connectivity.

## Implications

Do not rerun a sweep seeking a disconnected basin under these definitions. The argument also applies to a fixed restricted move graph **when measured in the same graph**. Internal connectivity does not mean an arbitrary upward perturbation is cost-free.

## Open Questions

For projected or stochastic basin models, specify the random or hidden state before asking about connectivity.

## Correction history

- 2026-12-02 Round 3: withdraw “The descent path from `S` to its attractor is *not* a path in `Bas(a)` in any direct sense” and “no proof exists”: direction does not remove edges from the undirected graph. Replace with [L-MD-001](../lemmas/L-MD-001-deterministic-descent-basins.md). “all 240 rows” was stale; use [E-MD-003](../empirical-findings/E-MD-003-round3-cached-reconciliation.md).

## Review Notes

Awaiting V.
