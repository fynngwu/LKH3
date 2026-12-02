# T-ME-003 — Joint fixed-price forcing is supermodular

- **Type:** Theorem
- **Route:** M-E
- **Owner:** dual-lab
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED] elementary rank-layer derivation for weighted rooted 1-trees; not a novelty claim. See [source note](../notes/me-round3-sources.md).
- **Review:** reviewed-by-AUD-V-002 (PASS, fixed root, price, and edge universe)
- **Dependencies:** [D-ME-002](../definitions/D-ME-002-joint-rooted-forcing.md); elementary graph connectivity and linear algebra.

## Statement

Fix one root and one price as in D-ME-002. For `X⊆E` let

`r(X)=|W|−components(W,X∩E₀)+min(2,|X∩Eᵥ|)`.

Let `a₁<⋯<a_q` be the distinct transformed weights, `A_j={e:w_e≤a_j}`,
`d_j=a_{j+1}−a_j` for `j<q`. For every admissible force set `F`,

```
Δ(F) = Σ_{j<q} d_j [r(A_j) − r(A_j∪F) + |F\A_j|].
```

`Δ` is monotone, nonnegative and supermodular: `Δ(A)+Δ(B) ≤
Δ(A∪B)+Δ(A∩B)` when `A∪B` is admissible. Non-admissible values may be set to
`+∞` in this **additive** inequality; never subtract infinities. In particular
`L(F)≥L(∅)+Σ_{e∈F}Δ({e})`. The sum can be strictly weaker even when each edge
separately occurs in an optimum and `F` is tour-extendable.

## Assumptions

Complete simple undirected graph; `n≥3`; common root, common finite prices,
finite signed weights, exact arithmetic. Same edge universe for every query.
No assumption on ties or metricity. This is a set function of forced *present*
edges, not excluded edges or a changing candidate graph.

## Derivation

**Layer counts.** A rooted 1-tree has `n` edges. For any such `B`, expand each
edge weight into `a_q` minus the spacings of layers containing that edge:

`w(B)=n a_q−Σ_{j<q} d_j |B∩A_j|`.

For fixed admissible `F`, start with all of `F` already taken. Consider other
edges in increasing weight, adding an interior edge iff it joins different
forest components and a root edge iff a slot remains. At the end of layer
`A_j`, the interior forest has exactly the same components as
`(W,(F∪A_j)∩E₀)`: any rejected interior edge had its endpoints joined already,
and no forest edge is later removed. The root count is exactly
`min(2,|(F∪A_j)∩Eᵥ|)`. Thus the number selected at that point is `r(A_j∪F)`.
The full scan has rank `n` and is a rooted 1-tree completing `F`. The final
number of chosen edges in `A_j` is `r(A_j∪F)−|F\A_j|`; the subtracted forced
edges above threshold were already in the scan. No other completion has more
edges in `A_j`: its edges in `A_j` together with `F` form a forest plus at
most two root edges, with size at most `r(A_j∪F)`. This simultaneously
maximizes all the layer counts, hence minimizes weight by the expansion.
Subtracting the `F=∅` value cancels `n a_q−P` and gives the formula. With one
weight level the sum is empty (zero forcing gain wherever admissible).

**Signs and interaction.** The interior rank is the dimension of the span of
oriented incidence vectors: in each connected component their differences
span precisely the zero-sum subspace (a path telescopes any endpoint
difference). For two edge sets the sum of spans is the union span, and the
intersection span contains the span of the set intersection. The dimension
identity gives submodularity of the interior rank. The root rank is
submodular by its nonincreasing single-edge increments `1,1,0,…`. Their sum
is submodular. For each `j` the function `r(A_j∪F)` is also submodular, since
union and intersection commute with adjoining `A_j`. Subtracting it and
adding the modular `|F\A_j|` gives a supermodular summand; all `d_j>0` even
if *every* edge weight is negative. Monotonicity and nonnegativity also
follow by shrinking the feasible family. A non-admissible set has only
non-admissible supersets; if `A∪B` is non-admissible the right side of the
extended inequality is infinity. If the union is admissible, every set in
the inequality is finite. Supermodularity and `Δ(∅)=0` give the singleton-sum
inequality by adding disjoint singletons one at a time.

For a finite query, the exact excess over the singleton sum is

```
Σ_{j<q} d_j [ Σ_{e∈F}(r(A_j∪{e})−r(A_j)) − (r(A_j∪F)−r(A_j)) ].
```

Each bracket counts individual rank increases that cannot be realized
jointly. In the graph part this means cycles after identifying the
low-layer components among the additional links (loops contribute neither
increase); at the root it means competition for remaining slots. Thus
additivity holds exactly when every bracket vanishes. Equivalently, for
`F+e` admissible its marginal is `w_e−τ`, with `τ` the first threshold `a_j`
where `r(A_j∪F∪{e})=r(A_j∪F)`. Indeed below `w_e` each marginal bracket is
one iff that equality holds, and above `w_e` it is zero. Once the equality
holds it persists by submodularity; at `w_e` the edge is already in the
threshold set. The same marginal is implemented by the exchange in
[L-ME-002](../lemmas/L-ME-002-rollback-forced-one-tree.md).

## Evidence

[E-ME-002](../empirical-findings/E-ME-002-exact-joint-forcing-controls.md):
165,644 bounded integer queries, 328,896 finite second differences (39,049
positive, none negative), with independent full basis and tour enumeration.
[X-ME-002](../counterexamples/X-ME-002-joint-forcing-boundary-witnesses.md)
exhibits a metric `K4` with base 10, singleton-sum bound 11 and true joint
bound 12 at incumbent 11. Thus submodularity and modularity fail in general.

## Counterexamples

[X-AUX-001](../counterexamples/X-AUX-001-reoptimised-forcing-not-modular.md)
exhibits a different strict metric `K4` on which the per-query reoptimized
value is neither submodular nor supermodular. Taking a finite bank maximum
or changing/optimizing the root by query is not covered either. Whole-query
maxima at any prices/roots remain valid lower bounds, but one cannot mix
or separately maximize singleton gains and add them to a base. A new price
requires recomputing the ordinary rooted basis; prior exchange weights
cannot be silently reused. The `+∞` success convention asserts no rooted
1-tree, not an equality between tour and relaxation feasibility.

## Status

`proved` (2026-12-02): [AUD-V-002](../audits/AUD-V-002-round-3-exchange-and-forcing.md)
independently accepted the rank-layer proof, extended-value inequality and
scoped pruning semantics. The bounded empirical counts are not a proof.

## Dependencies

[D-ME-002](../definitions/D-ME-002-joint-rooted-forcing.md) defines `L`, the
base, offset and admissibility. No appeal to LKH α, optimized π or external
matroid-rank theorem is needed.

## Implications

Prune a branch at `L(F)>U` only if every final completion there must retain
`F`, and `U` is the cost of a known complete tour (or otherwise verified).
Equality does not prove absence from all optimal tours. A strict-improvement
search that retains an incumbent may stop at `L(F)≥U`. A lower bound built
on a heuristic candidate graph can prune only that restricted problem, not
the full universe absent an independent preservation proof. Neither an
inadmissible transient force set nor a high temporary bound constrains future
tours after deletions. The separately proved basis sparsifier in
[L-ME-002](../lemmas/L-ME-002-rollback-forced-one-tree.md) is not a candidate cap.

## Open Questions

Find the largest observed same-price interaction in bounded genuinely
committed branch states and check it against an independently contracted
MST; compare work per state to recomputation, not solver quality.

## Review Notes

[AUD-V-002](../audits/AUD-V-002-round-3-exchange-and-forcing.md) independently passes the simultaneous layer count, rank and extended-value inequality, and scoped pruning quantifiers.
