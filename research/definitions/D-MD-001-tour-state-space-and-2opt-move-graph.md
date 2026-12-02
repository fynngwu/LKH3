# D-MD-001 — Tour state space X_n and the 2-opt move graph G_n

- **Type:** Definition
- **Route:** M-D
- **Owner:** route-md
- **Date:** 2026-12-02 (Round 3 correction)
- **Status:** proof-attempt (elementary counts and connectivity pending V)
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] classical undirected 2-opt tour graph, with fixed M-D orientation/order convention. No novelty claim.
- **Review:** unreviewed
- **Dependencies:** none

## Statement

`X_n` consists of undirected Hamiltonian cycles on labels `0,…,n−1`. The canonical representative `(0,p₁,…,p_{n−1})` anchors the cycle at 0 and chooses the direction with `p₁<p_{n−1}`. Thus `|X_n|=(n−1)!/2`, namely 60/360/2520/20,160/181,440 for `n=6…10`.

A 2-opt move `(i,j)` with `0≤i<j≤n−1`, `j≥i+2`, excluding `(0,n−1)`, cuts edges at those positions (second endpoint indices modulo `n`) and reverses positions `i+1,…,j`. Visit pairs in lexicographic order by **position**. The simple graph `G_n` is undirected and regular of degree `C(n,2)−n` (9/14/20/27/35). Moves and counts are unoriented; do not count reversing a retained segment as changing its internal edges.

## Assumptions

Distinct city labels, `n≥5`, symmetric costs if a weight is applied. The graph itself does not depend on geometry or weights.

## Motivation

Fix the domain and neighbourhood of the basin, kick and minimax definitions; candidate-restricted neighbourhoods are not silently substituted.

## Derivation

Anchoring and orienting gives the state count. Of the `C(n,2)` edge pairs, there are `n−1` linearly consecutive pairs and one wraparound pair; all are excluded. Of the two nonidentity pairings of distinct cut endpoints, exactly one preserves a single Hamiltonian cycle; each result is uniquely identified by its two deleted edges. Every move is reversible. Connectivity follows from length-two segment reversals generating all permutations after the anchor, [L-MD-001](../lemmas/L-MD-001-deterministic-descent-basins.md).

## Evidence

[Legacy engine](../../tsp/routes/md_dyn/descent.py#L89-L145) enumerates states and ordered moves. The exact verifier in [X-MD-002](../counterexamples/X-MD-002-equal-kick-cost-different-destination.md) independently checks reversal moves against all tours differing by exactly two removed edges at each visited state (`n=9`).

## Counterexamples

None for the stated conventions. Counting oriented tours or directed-edge changes yields different quantities.

## Status

Round 3 corrected notes and complete elementary counting argument, proof-attempt / proof-sketch pending V.

## Dependencies

No external theorem required. See [D-MD-002](D-MD-002-descent-maps-basins.md) for deterministic selectors.

## Implications

Despite quadratic degree, density is `M/(|X_n|−1)` and decays with `n`. The full graph is connected regardless of costs; the weak/strong connectivity of kick proposals is a separate question.

## Open Questions

If a candidate restriction is adopted, recalculate degree and connectivity for the actual restriction before comparing metrics.

## Correction history

- 2026-12-02 Round 3: replace “two of them are `j = i+1`, the remaining `n-2` are the wrap-around pairs” with `n−1` linear plus one wrap. Replace “the move graph is dense” and “Is `G_n` connected for every `n >= 6`?” with [L-MD-001](../lemmas/L-MD-001-deterministic-descent-basins.md).

## Review Notes

Awaiting V.
