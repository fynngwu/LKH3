# L4-DU-001 — α is a leaf of a weight-preserving tree, not a function of edge length

- **Type:** Lemma
- **Route:** R4-DU
- **Owner:** du lab
- **Date:** 2026-12-02
- **Status:** proof-attempt (complete proof submitted; V review pending)
- **Strength:** proof (elementary; every step is an inequality on integers/reals)
- **Provenance:** [REDISCOVERED] the decomposition "α = r^π − tree path max" is
  stated in Helsgaun §4 and in [L-ME-003](../../lemmas/L-ME-003-dense-lkh-chosen-root-alpha.md);
  what is new here is the *ordering* corollary (2) and the statement that it
  holds for **any** prices, not only optimal ones.
- **Review:** unreviewed
- **Dependencies:** [D-ME-001](../../definitions/D-ME-001.md) (rooted 1-tree and
  prices), [L-ME-003](../../lemmas/L-ME-003-dense-lkh-chosen-root-alpha.md)
  (identification of the dense LKH α with the singleton forcing gain off the
  star).

## Statement

Let `K_n` be complete, undirected, with costs `c`, prices `π` (any reals), and
`r^π_{ij} = c_ij + π_i + π_j`.  Let `S` be a spanning tree under `r^π`.  Define

    b^π(i,j) = max_{f ∈ P_S(i,j)} r^π_f        (P_S = tree path between i and j)

and the holding-forest α  `α^π_S(i,j) = r^π_{ij} − b^π(i,j)`.

1. **(Decomposition / weight preservation.)** `r^π_{ij} = α^π_S(i,j) + b^π(i,j)`
   for every pair `i ≠ j` whose path exists in `S`, with `b ≥ r_d` for the
   parent edge `d` of either endpoint (`b ∈ r(E(S))` whenever the path has an
   edge).  So α is the **leaf weight** that, added to a path edge already paid
   for, reproduces the edge's transformed weight.
2. **(Ordering corollary.)** For every pair collection `E'` and every threshold
   `θ`, the set `{e ∈ E' : α(e) ≤ θ}` is **not** determined by `c` alone once
   `π ≠ 0`; more sharply, `α` inherits **no** monotonicity in `c`: there exist
   three edges with `c_1 < c_2 < c_3` and `α(e_1) > α(e_3)`.  In particular the
   hypothesis "for any α obtained by adding an excess to an edge cost, the
   ordering of α is the ordering of c" is **false for every π ≠ 0** that is not
   a constant (additive constants do cancel: `π ≡ λ` gives `α(λ) = α(0) + λ`).
3. **(Gauge invariance.)** Replacing `π ← π + λ·1` leaves `α` **exactly**
   unchanged on every pair and leaves every rooted-1-tree bound `L_v(π)`
   unchanged.  Hence only the "shape" of π, not its level, can affect candidate
   ordering or the bound.
4. **(Star row is a degenerate case.)** At the dense LKH selected leaf `v`, the
   row `α(v,x)` equals `r^π_{vx} − q_v`; writing `α0(x) = r^π_{vx} − r^π_{v,p_v}`
   for the "pooled" value one gets `α(v,x) = α0(x) + (r^π_{v,p_v} − q_v)`, i.e.
   the star row is the pooled row plus a constant.  The constant can be negative,
   so **LKH's own star α takes negative values**; a negative α is a *moving*
   quantity (an edge that is cheaper to buy than to route through), not a
   fixing certificate.

## Assumptions

Complete undirected graph, finite real (here integer) costs and prices, exact
arithmetic.  No metric assumption, no optimality of π, no uniqueness of `S`.
Ties allowed; the statements hold for any tie-break because they compare fixed
numbers.

## Motivation

Route MF-03 (Round 4) proposes to *fit or derive* α from edge geometry and to
read "α ordering" as a distance-based ordering.  Before any such fit, one has to
know whether a distance-based monotone surrogate can in principle reproduce α's
ordering.  The lemma answers **no**, and says exactly what α does instead: it is
a tree leaf, i.e. a *relative* quantity defined by a chosen forest.

## Derivation

**(1)** `b^π(i,j)` is by definition a maximum of transformed weights along a
nonempty path, hence `b^π(i,j) = r^π_f` for some `f` on the path, so
`r^π_{ij} − b^π(i,j) = r^π_{ij} − r^π_f`; rearranging gives the identity.  If
`d` is the parent edge of `i` (or `j`) then `d` is on the path and
`b^π ≥ r_d ≥ 0` in the `π = 0` case; with arbitrary `π` the only universal
statement is `b^π ≥ r_d`, which is what is used below.

**(2)** Take any instance with `π ≠ λ·1`; choose indices `i, j, k` with
`π_j < π_k`.  Consider the three edges `{i,j}`, `{i,k}`, `{j,k}` with
arbitrary costs; `b^π` depends only on `S`, not on the edge being scored.  Pick a
tree `S` and an edge `{i,k}` whose path maximum `b^π(i,k)` satisfies
`b^π(i,k) ≥ c_{j,k} + π_j + π_k − c_{i,k} − π_i − π_k + b^π(i,j) + δ` for some
`δ > 0` (such a configuration exists: put a very heavy edge on the `i–k` path
and a light one on the `i–j` path, then set the costs of `{i,j}`,`{i,k}` in any
order.)  Then
`α(i,k) − α(i,j) = c_{ik} − c_{ij} + π_k − π_j − (b^π(i,k) − b^π(i,j)) < 0`
by the choice of the configuration, although `c_{ij}` can be taken strictly
smaller than `c_{ik}` — giving the inversion.  (An explicit integer witness with
a metric is in [X4-DU-001](../counterexamples/X4-DU-001-alpha-ordering-inversion.md).)
The statement about "any one-dimensional non-decreasing map of `c`" follows
because such a map is determined by the ordering of `c`, which the witness
reverses.

**(3)** If `π' = π + λ1`, then `r^{π'}_{ij} = r^π_{ij} + 2λ` for every pair, so
`b^{π'}(i,j) = b^π(i,j) + 2λ` (the maximum over a set of weights all shifted by
the same constant), hence `α^{π'}(i,j) = r^{π'}_{ij} − b^{π'}(i,j) = α^π(i,j)`
exactly.  A 1-tree has `n` edges and `|V| = n` vertices, so
`L_v(π) = min_T Σ_T r^π − 2Σ_i π_i = min_T Σ_T r^π − 2nλ − 2Σ_i π_i` shifts by
`2nλ − 2nλ = 0`.  The same argument applies to the LKH special-node branch,
where both `d` and `NextCost` gain `2λ` and the `a = 0` case is a constant.
Hence the ascent's level is a gauge freedom, not information.

**(4)** From `GenerateCandidates.c:80-96`, the star branch computes
`a = d − FirstNode->NextCost` where `d = r^π_{v,x}` and `NextCost` is the extra
root edge's transformed cost, plus the special case `a = 0` for `x = Dad(v)`.
Hence for `x` in the tree, `α(v,x)` is a pooled value plus the constant
`r^π_{v,p_v} − q_v`; when the tree edge at `v` is much cheaper than the second
cheapest non-tree edge, that constant is negative.  This is verified against
LKH's own dumped table in [E4-DU-001](../empirical-findings/E4-DU-001-alpha-ordering-uninformative.md).

## Evidence

[X4-DU-001](../counterexamples/X4-DU-001-alpha-ordering-inversion.md) is an
explicit metric counterexample for (2).  [E4-DU-001](../empirical-findings/E4-DU-001-alpha-ordering-uninformative.md)
reports the measured ordering statistics on dev instances: Spearman ρ(α, c) =
0.06 (eil51), 0.39 (pr1002) at LKH's own prices, versus 1.00 for a distance
surrogate — and yet the distance surrogate *recovers* LKH's candidate set with
recall ≈ 0.89, because LKH keeps the k nearest pairs regardless of their α.

## Counterexamples

[X4-DU-001](../counterexamples/X4-DU-001-alpha-ordering-inversion.md): integer
metric, `n = 5`, `π ≠ 0`, two edges with `α` inverted relative to `c`.

## Status

proof-attempt, complete as written modulo the gauge correction in (3), 2026-12-02.

## Dependencies

Elementary.

## Implications

1. No function of `(c_e, local geometry)` alone can reproduce α's ordering for
   nonzero π.  Fitting α from distance-based features (MF-01) can only fit *the
   candidate set LKH ends up with*, and that set is dominated by the k nearest
   pairs (measured recall ≈ 0.80–0.89 for the distance rule).
2. What α adds over distance is a *relative* statement with respect to a forest:
   "is this pair a leaf that can be swapped in cheaply", which by (1) is the
   same as "is this pair expensive relative to the path it would replace".
3. Consequence for the Lead's cost question: any cheap proxy must keep a tree
   (O(n) or O(n log n) state) to be α-*shaped*; pure distances cannot be.

## Open Questions

Characterise exactly which orderings of `c` are realisable by α at *optimal* π
(i.e. is the set of α-orderings a strict subset of orderings realisable at
arbitrary π).

## Correction history

- 2026-12-02: the first draft of statement (3) said "α stays the same up to the
  constant λ" and "`L_v` shifts by `−2nλ`"; both are wrong. `α` is **exactly**
  invariant (both endpoints gain `2λ`, the path maximum also gains `2λ`) and
  `L_v` is **exactly** invariant (`2nλ` from the edges cancels `2nλ` from the
  price sum).  Statements (1), (2), (4) are unchanged.
