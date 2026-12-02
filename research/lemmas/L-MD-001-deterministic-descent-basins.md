# L-MD-001 — Deterministic descent gives connected sublevel basins and a common fixed-point set

- **Type:** Lemma
- **Route:** M-D
- **Owner:** route-md (Round 3)
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED] elementary finite-graph consequences of deterministic neighbour descent; no novelty claim.
- **Review:** reviewed-by-AUD-V-003 (PASS, mathematical statement)
- **Dependencies:** [D-MD-001](../definitions/D-MD-001-tour-state-space-and-2opt-move-graph.md), [D-MD-002](../definitions/D-MD-002-descent-maps-basins.md)

## Statement

1. Let `f` be a deterministic, memoryless descent on a finite undirected graph: each non-fixed step follows an edge and strictly decreases cost. If `R_f(x)` is the terminal root and `B_f(a)={x:R_f(x)=a}`, every nonempty sublevel slice `B_f(a) ∩ {c≤q}` is connected in the graph induced on that slice. The fixed root `a` minimizes cost in its basin uniquely. In particular the whole basin is connected.
2. If two such selectors both take a move whenever at least one neighbour has `c(x)−c(y)>ε`, with the **same** neighbourhood and fixed `ε≥0`, their fixed-point sets are identical. This includes best and first improvement, independently of tie-breaks. Their basin memberships, not just sizes, and trajectories can differ.
3. The full undirected 2-opt tour graph `G_n` of D-MD-001 is connected; for `n≥5` its degree is `C(n,2)−n`, not evidence of high density.

## Assumptions

No metric or geometric assumptions are used in (1)–(2). Movement must follow the graph on which connectivity is asserted. Exact arithmetic, or a common stored-cost predicate with matching descent checks; plateau exploration, history-dependent/random choice of terminal root, and different move/eligibility sets are not covered. In (3) tours are modulo rotation and reversal, with labels distinct.

## Motivation

Replaces the conjectural interpretation of C-MD-001 and Part B of C-MD-002. Separates graph/selector identities from instance-dependent basin masses, move depths and kick-destination probabilities.

## Derivation

A strictly descending orbit in a finite graph terminates. The orbit from `f^j(x)` is a suffix of the orbit from `x`, so all its vertices have terminal root `a`; all of their costs are at most `c(x)`. For `x∈B_f(a)` other than `a`, at least one step is taken, so `c(x)>c(a)`. Thus, in a nonempty slice, the path from each member to `a` stays in the slice. Concatenating with the reverse of another orbit yields connectivity (indeed a path of height `max(c(x),c(y))` exists for all pairs in a basin). The fixed-point predicate for both selectors is literally `∀y∈N(x): c(x)−c(y)≤ε`.

For (3), anchor city 0 and use any oriented representatives. An adjacent transposition among positions `1,…,n−1` is the reversal of a length-two segment and hence an allowed 2-opt move. Such transpositions sort the remaining permutation. Project the resulting walk to unoriented tours; canonicalization changes no edges. There are `n−1` consecutive pairs of cut positions in linear order and one via wraparound. Distinct legal cut pairs give distinct neighbours since the two removed undirected edges can be recovered from the difference; cutting a pair has one nonidentity tour-preserving reconnection. Consequently the edge density is `(C(n,2)−n)/(|X_n|−1)`, tending to zero.

## Evidence

Complete elementary argument above, pending V. Cached census in [E-MD-003](../empirical-findings/E-MD-003-round3-cached-reconciliation.md) reports 0 disconnected among 1,420 basins (300 cells); 150/150 equal `K` but 49/150 different optimal-basin masses. These are checks, not inferential evidence for (1)–(2).

## Counterexamples

Not claimed for a basin defined by a hidden-state or randomized terminal map on the projected tour space, nor for measuring connectivity in a graph that omits the descent edges. Sharing a fixed-point set does not force sharing root assignments.

## Status

`proved` (2026-12-02), scoped by [AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md). Induced basin/sublevel connectivity, fixed points and the full 2-opt graph; no audit of cached aggregates.

## Dependencies

D-MD-001 defines the full graph; D-MD-002 gives the selectors, eligibility and root conventions. No external theorem beyond elementary permutation sorting is required.

## Implications

No `n=11` experiment is needed for these statements. Along any fixed selector, orbit closure or one-component sublevel slices are stronger instrument checks than table agreement. This gives no guarantee that an arbitrary kick stays in a basin or never revisits it.

## Open Questions

For a precise memory-augmented selector, compare connectivity in the augmented move graph to that of disjoint projected classes on tours; construct a smallest instance where projection changes inferability of roots.

## Review Notes

[AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md) independently accepted: Induced basin/sublevel connectivity, fixed points and the full 2-opt graph; no audit of cached aggregates.
