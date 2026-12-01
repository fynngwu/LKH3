# D-MA-001 — Alternating-cycle decomposition of the symmetric difference of two tours

- **Type:** Definition
- **Route:** M-A
- **Owner:** math-graph
- **Date:** 2026-12-01
- **Status:** proved
- **Strength:** proved
- **Provenance:** [ORIGINAL] (standard object in the k-opt literature; the packaged form and gain bookkeeping here are ours; literature check pending)
- **Review:** unreviewed
- **Dependencies:** none (external: elementary graph theory)

## Statement

Let K_n be the complete graph on V, n>=2, with symmetric edge costs c: E(K_n)->R; a
tour is a Hamiltonian cycle identified with its edge set. For two tours T,T' define the
symmetric difference D := T△T' (set of edges in exactly one of T,T').

(i) In D every vertex has even degree (0 or 2); when the degree is 2, exactly one incident
edge of D lies in T and one in T'.
(ii) Therefore D is a disjoint union of vertex-disjoint even cycles of length >= 4 whose
edges alternate between T and T' (an **alternating cycle**); this decomposition is unique.
A 2-cycle cannot occur because K_n is simple.
(iii) For a component C write j(C) := |C∩T| = |C∩T'| = |C|/2 >= 2 (its **exchange size**)
and define its **gain** g(C) := sum_{e in C∩T'} c_e - sum_{e in C∩T} c_e.
The total exchange size is |T\T'| = sum over components of j(C) (= the k-opt distance).

The decomposition T△T' = C_1 ⊔ ... ⊔ C_c (c>=1 iff T != T') with gains g(C_i) is the
**alternating-cycle structure** of the pair (T,T').

## Assumptions

Symmetric costs on K_n (no triangle inequality, no metric, no genericity/ties assumptions);
tours undirected (T = reverse(T)). n arbitrary. Costs real.

## Motivation

All local-search move sets on tours are described by this decomposition: a 2-opt move is
exactly a single connected 4-cycle; a k-opt move is a subset of the components; the
"genuinely 4-opt" double bridge is a single 8-cycle. It is the natural coordinate system
for comparing optima with local optima (T* vs T) and for defining cycle-exchange
neighbourhoods (D-MA-002) and exactness thresholds (L-MA-002).

## Derivation

(i) Every vertex has degree 2 in T and 2 in T'. In the edge set T△T' an edge is counted if
it belongs to exactly one tour, so deg_D(v) = deg_T(v)+deg_T'(v)-2*|common incident edges|
= 4 - 2m, m in {0,1,2}, hence even (0 if the two incident tour-edges are the same in both
tours, 2 otherwise). If deg_D(v)=2, one of the two incident edges in T is absent from T'
and vice versa (the same edge cannot be "in exactly one" twice), so one incident D-edge is
in T and the other in T'.
(ii) A finite simple graph with all degrees in {0,2} is a disjoint union of cycles; cycles
of length 2 are impossible in a simple graph; length 1 impossible; so lengths >= 3, and (i)
forces alternation, hence even length >= 4. Vertex-disjointness is clear; uniqueness because
the component of a vertex is determined by edges of D.
(iii) A cycle alternating T/T' has equally many edges of each kind, so |C∩T| = |C∩T'| =
|C|/2; distinct components are edge-disjoint, and |T\T'| counts all T-edges of D, each
component contributing |C∩T|. (Gain formula is a definition.)

## Evidence

Pure definition/proof; no computation required. Complete elementary proof above. The
consequence on gains (sum_i g(C_i) = c(T')-c(T)) is L-MA-001.

## Counterexamples

Not applicable (definition). Note the non-obvious point that a single alternating cycle of
length 2j does **not** always yield a tour when exchanged: see D-MA-002 (connected- vs
disconnected-type). Demonstrated by the 4-cycle example in L-MA-001.

## Status

proved (2026-12-01).

## Dependencies

None. Used by D-MA-002, L-MA-001, L-MA-002, DR-MA-001.

## Implications

Supplies the exact coordinate system for "how far" a local optimum is from the optimum in
terms of exchange size and cycle lengths. Implies for instance that a tour differing from
another by a single cycle is a k-opt move with k = |C|/2; and that any non-optimality of a
local optimum is a *multi-cycle* phenomenon or a long *single-cycle* phenomenon (L-MA-002).

## Open Questions

- Which cycle-length multisets are realizable between 2-opt local optima and the optimum?
  (Conjectural structural restrictions; requires exact enumeration, not yet run.)
- Is the number c of alternating cycles between two tours related to their cost difference
  beyond the additive gain identity? (No known relation.)

## Review Notes

(empty — not yet reviewed)
