# A6 BRIEF — Joint exchange, graph contraction and parameterised exact search

**Question (Q4):** can contraction + interface state + joint dual bounds turn a
multi-structure exchange into a low-dimensional exact search?

**Mandatory next steps**
1. **Independent reproduction** of the DR-FUSION-001 K8 fixture *without reading
   its internals first* (derive from the description: lengths 11 shared, 16
   old-only, 15 new-only, 21 other; `T = 01234567` cost 108). Confirm: the two
   alternating 4-circuits `01,14,45,05` and `23,36,67,27` each leave two cycles
   when flipped alone; the joint flip `05634127` costs 104; no one-trail
   neighbour is below 115; every other tour costs ≥ 109 (give the proof
   yourself). Then reconcile with `research/derivations/DR-FUSION-001-*.md`.
2. **Contraction formulation:** given two tours (or a tour and a candidate
   support), contract every maximal common path segment to a supernode with two
   ports. Formalise the resulting small auxiliary graph and prove the exact
   correspondence between (a) tours of the contracted instance, (b) Hamiltonian
   reconnections on the auxiliary graph, and (c) tours of the original instance
   that agree with the common part. State precisely what is lost (the order
   inside a segment is fixed, so a reconnection that needs to break a common
   segment is outside the auxiliary model) and give the smallest witness where
   the optimum requires breaking a common segment.
3. **Parameterised complexity:** express the auxiliary search size in `k` = number
   of modified segments (active vertices of the alternating structure) and in
   `w` = treewidth of the dependency graph (vertices = alternating cycles,
   edges = shared tour segments). Derive an algorithm with complexity
   `f(k)·poly(n)` or `f(w)·poly(n)` and *state the honest constant*; verify it on
   the K8 fixture by exhaustive comparison with the full-support search.
4. **Dependency graph experiments:** on exact-optimum small instances (n=8..11)
   and on real LKH-vs-optimum differences where available, measure the
   components/cut vertices/treewidth of the alternating-cycle dependency graph.
   Are the components usually tiny (⇒ decompose and solve each exactly) or does
   one giant component dominate? This measurement decides the practical value.
5. **Novelty boundary (mandatory):** for each finding, state whether LKH's
   `PatchCycles`/`Gain23`/backtracking or EAX's multi-cycle assembly already
   achieves it, and which specific structure they do not reach.

**Deliverables:** `E5-A6-*` (reproduction + dependency-graph census),
`T5-A6-*` (contraction correspondence), `ALG5-A6-001` (parameterised search),
`X5-A6-*` (common-segment-break witness), code in `tsp/routes/r5_a6/`.
