# D-MA-001 — Transition systems, cyclic trails, and support partitions

- **ID:** D-MA-001 (retained)
- **Type:** Definition
- **Route:** M-A
- **Owner:** MA Round 3; originally math-graph
- **Date:** 2026-12-02
- **Status:** proof-attempt
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] (standard balanced-colour transition construction, no priority claim)
- **Review:** unreviewed
- **Dependencies:** elementary graph theory; [L-MA-005](../lemmas/L-MA-005-cyclic-trail-threshold.md) for the connected-support criterion

## Statement

For undirected tours `T,S`, set `D=T△S`, coloured red on `T\S` and blue on `S\T`. If `m(v)` of the two edges at `v` agree, `deg_D(v)=4−2m(v)∈{0,2,4}`, with equal red and blue degrees. Let `z(D)` count degree-4 vertices. A **transition system** pairs opposite-colour incident edges at every vertex. A **cyclic alternating closed trail** is an edge-distinct cyclic walk alternating at every turn, including closure, considered up to rotation and reversal; vertices may repeat. A **cyclic decomposition** is an unordered collection of such walks partitioning the edges. A **support partition** instead retains only each piece's edge set. A connected component always means an actual connected component of the non-isolated support, not a trail piece.

There are `2^z` transition systems, exactly `2^z` cyclic decompositions, and at most `2^z` support partitions (possibly fewer). The empty difference has the empty decomposition. Every trail has equal red/blue counts and length at least 4. Thus if `T≠S` and `k=|T\S|=|D|/2≤3`, every decomposition consists of one trail. A trail's red edges need not be a matching. The existence of an all-edge trail is equivalent to connectivity of the active support (L-MA-005), not to a partition being unique.

## Assumptions

Finite simple complete undirected graph, `n≥3`; no cost assumption. Two tours that are reversals or rotations of one another are the same tour. The walk equivalence is rotation/reversal, not reordering excursions at a repeated vertex.

## Motivation

Pairings, cyclic walks and support partitions are different if a vertex repeats. Exchange legality and its cost depend on the support; an ordered sequential convention depends on a walk. Confusing these objects led to incorrect counting and gain claims.

## Derivation

The two tours each have degree 2; deleting `m(v)` common incidences from each gives the stated balance and degree. At degree 2 there is one red/blue pairing and at degree 4 there are two; choices are independent. Walking each pairing partitions the edges into alternating closed trails (auxiliary degree-2 graph proof in L-MA-005). Conversely a family of cyclic trails recovers all pairings by taking each pair of successive edges at its common vertex; rotation/reversal cannot change the unordered pairs. These are inverse maps, so no two different transition systems give the same collection of cyclic walks. Forgetting the walk order is a surjection onto the support partitions, not an injection.

A cyclic alternating trail has even length; length 2 would reuse an undirected edge. Hence it has at least two red edges. Summing these numbers over a decomposition gives `k` because the trails partition `D`, proving the small-distance claim. Red edges can touch in a trail visiting a degree-4 vertex twice: in X-MA-001 they include `12,23`. Only for a simple alternating cycle are the red (and blue) edges matchings.

## Evidence

[X-MA-001](../counterexamples/X-MA-001-n5-metric-2opt-local-nonoptimal.md): `T=01234`, `S=01342`, `z=1`. Canonical cyclic trails of the difference are `0-2-1-3-2-4-0` and `0-2-3-1-2-4-0`; these are different cyclic trails, not reversals, but yield **one** partition into edge sets. With `z=1` the number of support partitions is not universally one: at `n=7`, `T=0123456`, `S=0132465`, one system gives a single trail and the other gives `0-5-4-6-0` and `1-2-4-3-1`. The two share vertex 4, and each colour alternates; their union is the full difference. At `n=6`, `T=012345`, `S=013542` gives four systems and two support partitions (three cyclic full trails and one partition into two 4-circuits), checked in [X-MA-002](../counterexamples/X-MA-002-neighbour-cone-distinguishers.md) and the [route tool](../../tsp/routes/ma_graph/altstruct.py).

Reproduce via `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 8 .venv/bin/python tsp/routes/ma_graph/altstruct.py --selftest` (exact small cases, no sampling premise in proof).

## Counterexamples

X-MA-001 refutes degree-2-only, matching and reversal assertions; the explicit K7 pair refutes the universal `z=1` partition claim; the K6 pair refutes conflating graph components with pieces of a decomposition.

## Status

`proof-attempt` (2026-12-02): corrected, with an elementary inverse-map proof, pending V.

## Dependencies

Definitions here are used by [D-MA-002](D-MA-002-cycle-exchange-neighborhood.md) and [L-MA-001](../lemmas/L-MA-001-alternating-cycle-gain-identity.md); L-MA-005 extends the transition argument to single-trail existence.

## Implications

Name the object being counted. For applying an exchange, the support determines the resulting spanning graph but its connectedness **as an exchange** and Hamiltonicity **after flipping** are different predicates (X-MA-002 and L-MA-005).

## Correction history

The original and intermediate formulations said (quoted from the retained ID's prior versions):

> (ii) Therefore D is a disjoint union of vertex-disjoint even cycles of length >= 4 whose
> edges alternate between T and T' (an **alternating cycle**); this decomposition is unique.

> Each `C_i` matches its `T`-edges
> (they are a matching in `T`) into `T'`-edges

> `z(D) = 1` gives 1 (the two pairings at the single
> degree-4 vertex yield the same trail read in the two directions)

> components of
> `D` (connected components of the graph `(V, D)`) are *not* vertex-disjoint

The first and fourth phrases confused component and trail counts; the second is false for repeated vertices. The third confused a cyclic walk with its edge set; explicit replacements are above, in [X-MA-002](../counterexamples/X-MA-002-neighbour-cone-distinguishers.md) and in [L-MA-005](../lemmas/L-MA-005-cyclic-trail-threshold.md). The tools use rotation **and** reversal for cyclic walks; support-partition deduplication additionally forgets adjacency/order information. The Lead and previous handoff's explanation by failed reversal canonicalization must not be used.

## Open Questions

Determine the possible number of support partitions for a given pattern of degree-4 vertices, or a useful decomposition-independent invariant that bounds the number of *legal* piece flips.

## Review Notes

V: check the inverse map and the two explicit `z=1` examples under both conventions.
