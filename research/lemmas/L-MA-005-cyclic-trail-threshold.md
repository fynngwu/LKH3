# L-MA-005 — Connected alternating trails and the first coupled single-trail failure

- **ID:** L-MA-005
- **Type:** Lemma
- **Route:** M-A
- **Owner:** MA Round 3
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED] (alternating splicing and a double-bridge-type wiring, derived directly here; no priority claim)
- **Review:** reviewed-by-AUD-V-002 (PASS)
- **Dependencies:** [D-MA-001](../definitions/D-MA-001-alternating-cycle-decomposition.md), [D-MA-002](../definitions/D-MA-002-cycle-exchange-neighborhood.md), [T-MA-001](../theorems/T-MA-001-neighbour-cone-overlay.md), [L-MA-004](L-MA-004-padding-locality.md)

## Statement

For distinct tours `T,S`, one cyclic alternating closed trail covers `D=T△S` **iff** its non-isolated support is connected. The unrestricted one-trail family is the whole non-base tour set for `n≤7`. At `n=8` it first omits targets *and* first fails to certify optimality, even for strict metrics. Two vertex-disjoint alternating 4-circuits can both improve cost but produce proper subtours individually; their joint exchange is a cheaper Hamiltonian cycle omitted by the one-trail family. Failure persists for every `n≥8`.

## Assumptions

Undirected finite complete graphs; each coloured edge is used at most once. Colours must alternate also between the last and first edges. A cyclic trail may revisit vertices; a simple cycle may not. A legal exchange must give a Hamiltonian cycle. Local ties permitted. The threshold is about unrestricted support-based one-trail tests, not LK/LKH search or Euclidean costs.

## Motivation

This resolves the connected-support interpretation of the old superposition question. The threshold follows from a splicing invariant and an explicit two-piece obstruction, not from enumerating alternating orders or basing small-`n` exactness on the claimed number of decompositions.

## Derivation

1. The active difference has equal numbers of red and blue incident edges at each vertex: remove the common edges from two degree-2 tours. Choose opposite-colour pairs at every active vertex; following the pairs partitions the edges into cyclic alternating closed trails. For a formal view, take the edges of `D` as auxiliary vertices and join the two edges in each paired incidence. Each auxiliary vertex has two links, one from each of its ends. Each auxiliary cycle therefore walks closed in `D` through distinct edges with opposite colours at all turns.
2. If two distinct trails meet at `v`, each uses an opposite-colour pair there. Replace the pairs `(r₁,b₁),(r₂,b₂)` by `(r₁,b₂),(r₂,b₁)`. Cutting each auxiliary cycle at its corresponding link gives two paths; reconnecting across them creates one auxiliary cycle, reducing the number of trails by one. In connected active support, if more than one trail remains, at least two meet (otherwise their active vertex sets disconnect the support). Repeated switches finish with one. Conversely a single closed trail has connected support.
3. In a simple graph, any nonempty component contains an alternating closed trail with at least four edges: both colour counts match and a 2-edge closed trail would reuse an edge. More specifically a component cannot have fewer than four vertices: up to two vertices no nonzero balanced degree is possible; on three vertices the only nonzero possibility would be a degree-2 triangle, which cannot alternate cyclically. Disconnected support therefore requires at least eight vertices. This is a count of **connected components**, not of the trails in a partition.
4. On `K_8`, use `T=(0,1,2,3,4,5,6,7)` and `S=(0,5,6,3,4,1,2,7)`. Let the two alternating circuits be `P=(01,14,45,05)` and `Q=(23,36,67,27)` in cyclic edge order; the first edge of each is red. The support components are vertex-disjoint. Flipping `P` alone gives the cycles `1234` and `5670`; flipping `Q` alone gives `3456` and `7012` (each written in cyclic order). Flipping both gives `S`. A tour agreeing on `F=T∩S={12,34,56,07}` and using no extras must choose all or none on each circuit: choosing an edge forces the opposite one at its two endpoints by colour balance. Hence only `T,S` are compatible Hamiltonian cycles. Neither is a one-trail neighbour of `T` (the first is the base; the second has two components).
5. Give `F` cost 11, `T\S` cost 16, `S\T` cost 15, and all extra edges cost 21. These are strictly positive with strict triangle inequalities (`21<2·11`). `c(T)=108`, `c(S)=104`, both individual exchange gains are `−2`, and any other tour loses a common edge or takes an extra edge. Relative to the constant 16 per edge, either violation costs 5 relative to `T`; at most four blue edges can offer a total discount 4. Hence every other tour costs at least 109. This proves locality and uniqueness of the cheaper optimum without a search. It also proves cone separation since there are no compatible neighbours. The same argument makes `T` at-most-3-local, but not at-most-4-local (`k(T,S)=4`). Pad on `12` or another common edge using L-MA-004.

**Sequential convention.** A single order `r₁,b₁,…,r_k,b_k` that alternates through incident edges, closes, and uses each changed edge once is exactly a cyclic alternating closed trail; adding pairwise distinct vertices before closure gives a simple cycle. If an improving such tour is available and the only extra test is positive cumulative savings after each add, with the start unconstrained and raw costs, take the savings `s_i=c(r_i)−c(b_i)` and rotate after the last minimum among the partial sums through index `k−1` (including 0). Before wrap the sums are positive because this is the last minimum and the total is positive; after wrap they are the positive total plus a nonnegative difference of two partial sums. This does not show feasibility of Hamiltonian prefix closures, availability of candidate edges, or applicability to a fixed start or to a complete LK/LKH routine. Nor does a cone certificate imply a sequence of executable 2-opt moves with these gains.

## Evidence

[Exact instrument](../../tsp/routes/ma_graph/exactlp.py) enumerates all 2,520 undirected `K_8` tours for this **one** metric, verifies both proper 2-factors and all one-trail neighbour costs, and cross-checks the all-trail membership counts for `4≤n≤7`; [summary](../../tsp/routes/ma_graph/exactlp.json). Rerun L-MA-003's `--all` command. Definitions of extra implemented tests may be checked, for example, in [official LKH search code](../../vendor/lkh3-official/SRC/BestKOptMove.c#L75-L113); no equivalence to those tests is claimed.

## Counterexamples

The `n=8` witness refutes one-trail-local ⇒ optimal in general. K6 [X-MA-002](../counterexamples/X-MA-002-neighbour-cone-distinguishers.md) separates simple cycle, bounded trail and unrestricted trail: a single cyclic trail can be repeated-vertex and require four deletions, with one subtour piece of negative gain.

## Status

`proved` (2026-12-02): [AUD-V-002](../audits/AUD-V-002-round-3-exchange-and-forcing.md) independently accepted the argument with its stated cyclic-trail convention. Replaces the unqualified two-piece/single-trail assertions in DR-MA-001 and O-MA-001.

## Dependencies

Degree/colour balance (D-MA-001); move conventions (D-MA-002); cone interpretation (T-MA-001); forced shared-edge padding (L-MA-004).

## Implications

One-trail exactness and 4-opt exactness are different statements: at `n=8` the exhibited 4-edge deletion is not one trail. A decomposition of connected `D` into several trails does not by itself block the one-trail move.

## Open Questions

Classify the disconnected `D` at `n=8` admitting any compatible Hamiltonian intermediate. Compare the cones with and without a radius limit, before making algorithmic claims.

## Review Notes

[AUD-V-002](../audits/AUD-V-002-round-3-exchange-and-forcing.md) passes the switching proof, the strict-metric eight-vertex example, and the stated raw rotation criterion. It does not apply them to operational LKH reachability.
