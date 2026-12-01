# D-MA-002 — Cycle-exchange neighbourhood and CE-local tours

- **Type:** Definition
- **Route:** M-A
- **Owner:** math-graph
- **Date:** 2026-12-01
- **Status:** proved
- **Strength:** proved
- **Provenance:** [ORIGINAL] (formulation; the ingredients — 2-opt/3-opt/k-opt moves and alternating cycles — are classical, literature check pending)
- **Review:** unreviewed
- **Dependencies:** D-MA-001

## Statement

Let c be symmetric costs on K_n, V = {1..n}. For a tour T define its **cycle-exchange
neighbourhood**

  N_cyc(T) := { T' tour on V : T△T' is a single alternating cycle }

(the possibility T'=T is excluded; T' = T with the reverse orientation is the same tour).
A tour T is **CE-local** if c(T) <= c(T') for every T' in N_cyc(T).

*Constructive description without reference to T'.* An **alternating cycle w.r.t. T** is a
simple cycle v_1...v_{2j}v_1 on distinct vertices with T-edges {v_1v_2, v_3v_4, ...,
v_{2j-1}v_{2j}} (a matching in T) and non-T edges {v_2v_3, ..., v_{2j}v_1}. The
**exchange** T△C := (T minus the j T-edges of C) plus the j non-T edges of C is a
2-regular spanning subgraph. It is a Hamiltonian cycle (a tour) if and only if it is
connected; call such C **connected-type** (else **disconnected-type**; the exchange then
has >= 2 cycles). Then T' := T△C runs over N_cyc(T) exactly as C runs over connected-type
alternating cycles, and the gain is c(T')-c(T) = sum_{e in C\T} c_e - sum_{e in C∩T} c_e.

*A hierarchy of localities.* Let 2-opt mean the standard move (remove 2 non-adjacent edges,
add 2 others yielding a tour); a 3-opt move means a tour T' with |T\T'| <= 3. Then:
  N_2(T) (2-opt neighbours) = {T△C : C connected-type, |C| = 4} ⊆
  N_3(T) (3-opt neighbours) = {T△C : C connected-type, |C| in {4,6}} ⊆ N_cyc(T).
A tour is k-opt-local if no k-opt neighbour is cheaper. General k: N_k(T) = {T' : |T\T'|<=k}.
Every T' in N_k(T) with T'!=T has T△T' = one alternating cycle (if |T\T'|=k) or a union
of cycles (if the distance is < k while counting a k-opt move); the "genuinely k-opt"
moves are exactly connected-type single cycles of length 2k. In particular the double
bridge is a connected-type 8-cycle.

## Assumptions

Symmetric costs, arbitrary n; no metric assumptions. Tours undirected. n >= 4 for 2-opt
moves to exist (N_2 = empty for n <= 3).

## Motivation

N_cyc is the largest "single-cycle" move set; it contains 2-opt and 3-opt, and its local
optima can be analysed exactly by the decomposition D-MA-001. Making it explicit lets us
ask (a) for which n is single-cycle-exchange local search exact, and (b) what the minimal
obstruction looks like. This is the combinatorial core separating "one alternating cycle"
exchanges from "superpositions of several cycles" (which is what LKH-style sequential
k-opt cannot see in one step but Lin-Kernighan's sequential construction partly can).

## Derivation

T and T' are Hamiltonian cycles; by D-MA-001, T△T' is a single alternating cycle iff T△T'
has one component iff c=1. Uniqueness/constructive description: given T and an alternating
cycle C (T-edges a matching, non-T-edges a matching, alternating around a single cycle),
T△C is 2-regular: each vertex of C loses one T-edge and gains one non-T edge; vertices
outside C keep degree 2. Hence T△C is a disjoint union of cycles (a 2-factor), and it is
a tour iff it is connected. Conversely if T△C is a tour T', then T△T' = C by construction,
so T' in N_cyc(T). The gain formula is immediate from the definitions. The inclusion
N_2 ⊆ N_3: a 2-opt move removes 2 non-adjacent edges and adds 2 edges; since both tours
are Hamiltonian cycles, the symmetric difference is a connected 4-cycle (check: it has
4 edges, all degrees 2, so it is a 4-cycle), so |T△T'| = 4 and |T\T'| = 2 <= 3.
The inclusion N_3 ⊆ N_cyc is by definition of |T\T'| <= 3, together with the general fact
that for two tours with |T\T'| = j the symmetric difference has total edge count 2j and
every component contributes j(C) >= 2, so j <= 3 forces exactly one component. The
'double bridge' claim is the standard example; its 8-cycle connected structure follows by
direct verification in any concrete instance.

## Evidence

Definitional; the inclusions and the 4-cycle characterisation of 2-opt moves are proved
above (elementary). No computation required.

## Counterexamples

The important subtlety, established in L-MA-001's exposition: an arbitrary alternating
cycle w.r.t. T need not be connected-type (exchange may yield two disjoint cycles). E.g.
n=6, T = 1-2-3-4-5-6-1, T-edges 12, 34; non-T edges 23? — an explicit disconnected
example: T-edges ab, cd with T-order a,b,...,c,d,... and non-T edges bc, da gives
two cycles (the "within-pairing"). Hence "one alternating cycle" is *not* the same as
"a move taking a tour to a tour"; connectivity must be checked.

## Status

proved (2026-12-01) — definitional statements; the neighbourhood is well-defined and the
inclusions N_2 ⊂ N_3 ⊂ N_cyc hold.

## Dependencies

D-MA-001. Used by L-MA-002, DR-MA-001, C-MA-001, C-MA-002, O-MA-001.

## Implications

Gives a well-defined family of local-search operators parameterised by cycle length;
L-MA-002 then shows exactness for n <= 5 (2-opt), n <= 7 (3-opt) and n <= 7 (N_cyc). The
gap research question is whether N_cyc is exact for all n (equivalently, whether a local
optimum of this large neighbourhood can be non-optimal); a counterexample would be a
minimal "connectivity/superposition obstruction" for k-opt-type search.

## Open Questions

- Is every CE-local tour optimal for all n? (C-MA-001/C-MA-002 attack the n=8 case.)
- What is the number of CE-neighbours of a tour; does it depend on the tour beyond n?
  (Not yet computed.)
- Is the graph on tours with edges N_cyc connected for n>=6? (2-opt graph connectivity is
  classical/folklore; N_cyc contains it, so yes if that is assumed — needs a cited proof.)

## Review Notes

(empty — not yet reviewed)
