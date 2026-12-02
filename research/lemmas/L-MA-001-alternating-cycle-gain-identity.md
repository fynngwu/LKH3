# L-MA-001 — Alternating-trail gains add over any partition

- **ID:** L-MA-001 (retained)
- **Type:** Lemma
- **Route:** M-A
- **Owner:** MA Round 3; originally math-graph
- **Date:** 2026-12-02
- **Status:** proof-attempt
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] (elementary additivity of edge costs; no priority claim)
- **Review:** unreviewed
- **Dependencies:** [D-MA-001](../definitions/D-MA-001-alternating-cycle-decomposition.md)

## Statement

Let `D=T△S` for distinct tours. For **any** cyclic alternating-trail decomposition, equivalently for any of its support partitions `D=C₁⊔…⊔C_t`, let `g(C_i)=Σ_{e∈C_i∩S} c_e−Σ_{e∈C_i∩T}c_e`. Each piece has the same number of edges of each colour, at least two; `Σ_i |C_i|/2=|T\S|`; and `Σ_i g(C_i)=c(S)−c(T)`. In **every** partition of a strictly improving target, at least one piece has negative gain. That piece need not be a legal Hamiltonian exchange. The gains per piece, even the presence of a negative piece when the total is nonnegative, can depend on the partition.

## Assumptions

Symmetric real costs on undirected simple complete graphs, no metric or no-ties assumption. The gain sign is added minus deleted (negative is improvement).

## Motivation

It is legal to sum gains of disjoint supports but not of two alternative orders over the same support. Negativity of one part is not evidence that a tour can be executed along that part.

## Derivation

Cyclic alternation makes the length even with half the edges of each colour; two edges would repeat one undirected edge. Summing over disjoint pieces counts each edge of `T\S` once with a minus sign and each edge of `S\T` once with a plus sign. The common edges cancel in the tour difference. Hence a negative sum must have a negative summand. The support determines the degree-2 exchange but connectivity is additional. For dependence of per-piece signs, take the K6 supports `P,Q` in X-MA-002, put cost `−1` on `02` and `+2` on `13`, others zero. The two-piece partition has gains `−1,+2`; the one-piece partition has gain `+1`. A uniform shift by 5 gives a strict metric without changing any of those equal-colour gains. If the total is negative, by contrast, **every** partition has a negative piece.

## Evidence

[X-MA-001](../counterexamples/X-MA-001-n5-metric-2opt-local-nonoptimal.md) gives two different cyclic orders of the *same* one-piece support, hence only one gain. [X-MA-002](../counterexamples/X-MA-002-neighbour-cone-distinguishers.md) gives a two-piece support partition with one negative illegal piece for at-most-3 locality. [L-MA-005](L-MA-005-cyclic-trail-threshold.md) gives two negative individually infeasible pieces for unrestricted one-trail locality. Evidence and commands are linked in those records.

## Counterexamples

X-MA-002 and L-MA-005 refute “negative piece ⇒ legal move.” No counterexample is possible to the negative-sum implication for a genuine partition.

## Status

`proof-attempt` (2026-12-02): proof and corrected sign scope written out, awaiting V.

## Dependencies

D-MA-001 for precise cyclic versus support decomposition. Hamiltonicity and the exact locality interpretation are treated in X-MA-002 and L-MA-005.

## Implications

Locality can hide cost improvement in infeasible subtours. The missing-sign inference concerns feasibility, not arithmetic. Fractional overlays at a base tour instead add gains of legal moves (T-MA-001).

## Correction history

> Let T△T' = C_1 ⊔ ... ⊔ C_c be the alternating-cycle decomposition (D-MA-001) and let ...

> `c(T') < c(T)` does not imply some `g(C_i) < 0`

> **At `z(D) = 1` the partition of `D` is forced**

The unique simple-cycle decomposition premise and the two subsequent assertions are withdrawn. Use [D-MA-001](../definitions/D-MA-001-alternating-cycle-decomposition.md) for the actual partition count, [X-MA-002](../counterexamples/X-MA-002-neighbour-cone-distinguishers.md) and [L-MA-005](L-MA-005-cyclic-trail-threshold.md) for gain versus move feasibility, and [T-MA-001](../theorems/T-MA-001-neighbour-cone-overlay.md) for cone forcing.

## Open Questions

For a fixed size bound, characterize the sign patterns of non-executable pieces when the base is local, using all compatible legal exchange inequalities, not just one decomposition.

## Review Notes

V: check especially that gain signs are not reversed between this convention and improvement maximization in L-MA-003.
