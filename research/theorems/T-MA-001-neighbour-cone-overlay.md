# T-MA-001 — Neighbour cones are agreement-preserving fractional exchange covers

- **ID:** T-MA-001
- **Type:** Theorem
- **Route:** M-A
- **Owner:** MA Round 3
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED] (finite conic separation and a sign-compatible tour-incidence argument; no priority claim)
- **Review:** reviewed-by-AUD-V-002 (PASS)
- **Dependencies:** finite-dimensional Farkas lemma; undirected tour/difference conventions in [D-MA-001](../definitions/D-MA-001-alternating-cycle-decomposition.md) and [D-MA-002](../definitions/D-MA-002-cycle-exchange-neighborhood.md)

## Statement

Fix a tour `T`, any family `X` of other tours, and a target `S ≠ T`. Write `v_U` for the 0–1 edge incidence of `U` and `a_U = v_U − v_T` (added minus removed). Let `F = T ∩ S`, `R = T \ S`, `B = S \ T`, `D = R ∪ B` and `O = E(K_n) \ (T ∪ S)`. Call `U` *compatible* if `F ⊆ U ⊆ T ∪ S`. The following are equivalent:

1. Every `X`-local cost vector forces `c(S) ≥ c(T)`. This holds over all real symmetric costs iff it holds over nonnegative costs iff it holds over strictly positive metrics, even with strict triangles for distinct vertices.
2. `a_S ∈ cone{a_U : U ∈ X}`.
3. There is a **fractional exact cover** by compatible neighbours: nonnegative `λ_U` with `Σ_{U : e ∈ T △ U} λ_U = 1` for **every** `e ∈ D`. These cover columns are precisely the sets `P ⊆ D` for which `T △ P` belongs to `X`; balance of the two colours at every vertex gives a spanning 2-factor, but that factor must also be connected to be a tour.
4. There exist integers `q ≥ 1` and `p_U ≥ 0` (supported on compatible neighbours) giving the overlay on edge incidences

       Σ_U p_U v_U = (P − q) v_T + q v_S,       P = Σ_U p_U ≥ q.

Equivalently, the convex hull of the compatible neighbours meets the ray segment `(1−t)v_T + t v_S` at some `0 < t ≤ 1`; `t < 1` for a far target. A disjoint partition into legal exchanges is only the special overlay with `q = 1`.

## Assumptions

Finite complete, simple undirected graph `K_n`, `n ≥ 3`. All tours use `n` edges and have degree 2 at every vertex. Locality uses `c(U)−c(T) ≥ 0` including ties. `X` is fixed independently of the witnessing costs; no Euclidean or implemented-search assertion.

## Motivation

A decomposition into alternating pieces need not consist of legal moves. Even legal moves with overlapping supports can force a far tour to be non-improving. The right test is a cover **within** the agreement face, not a partition conjecture or a count of transition systems.

## Derivation

- With `A` having rows `a_U`, locality is `A c ≥ 0`. Finite conic Farkas/separation gives exactly `a_S = Aᵀλ`, `λ ≥ 0`, or a real `c` with `A c ≥ 0` and `a_S·c < 0`, but not both. Sufficiency is the dot product. For nonnegative costs the dual can be written `a_S=Aᵀλ+s`, `s ≥ 0`; because each tour vector difference sums to zero, `Σ_e s_e=0`, so `s=0`. Equivalently, with `d=v_T−v_S`, the certificate is `d + Aᵀλ ≤ 0` and is necessarily equality. A factor `v_T−v_U` in place of `a_U` would reverse the neighbour sign.
- A separator over real costs can be shifted by a common constant on all off-diagonal edges. Choose `H` greater than `0`, every `−c_e`, and every `c_ab−c_ax−c_bx` on distinct vertices. Then `c+H` is strictly positive and satisfies strict triangles, and all tour-cost differences are unchanged. This proves that restricting **existence** to metrics does not change the cone; it does not preserve a unit-sum gap.
- In the equality `a_S=Σλ_U a_U`, every `a_U(e)` is nonpositive if `e ∈ T` and nonnegative otherwise. At `F` and `O`, the left side vanishes, so no positive-weight tour can drop an edge of `F` or take an edge of `O`. On `R` multiply each equality by `−1`, and on `B` leave it alone. The result is the fractional exact cover with RHS all ones. Conversely, insert the signs and zeros to recover the vector equality. To see the balance criterion, flipping `P` changes a vertex degree by `#added−#removed`; a simple spanning graph of degree 2 is Hamiltonian exactly when connected.
- A feasible cover can be chosen rational: take a nonnegative solution with minimum positive support; if its columns are dependent, a dependence has both signs (all columns are nonzero 0–1). Subtract an appropriate multiple of the dependence until one positive coefficient reaches zero and none become negative, a contradiction. The remaining independent columns solve an integer system with a rational solution by elimination. Clear denominators to obtain `q,p_U`. Every covered coordinate is in a subset of the columns, hence `P ≥ q`; if `P=q`, each positive-weight tour must use the whole difference and is `S`. Conversely the overlay divided by `q` gives the cone equality. Divide by `P` for the segment statement; multiply a segment identity by `1/t` for its converse. With `q=1`, each used column has multiplicity one and no edge repeats across used columns.
- **Localised separator:** if a cover is infeasible, separate `1_D` from the cone of compatible 0–1 support columns to obtain real `w` with `w(D)<0` and `w(T △ U) ≥ 0` on compatible neighbours. Put costs `−w_e` on `R`, `w_e` on `B`, `−M` on `F` and `+M` on `O`, for `M>Σ_D |w_e|`. Each incompatible neighbour pays at least one agreement penalty and can gain at most `Σ|w_e|`; compatible moves have exactly the specified gains. Then uniformly shift to a metric if desired. In particular, a single **uncovered** coordinate in `D` is an explicit direction of separation (`w_e=−1` there and `0` elsewhere); mere absence of an integral partition is not a separator.

## Evidence

[X-MA-002](../counterexamples/X-MA-002-neighbour-cone-distinguishers.md): at `n=5` there is a fractional-only cover; at `n=6` a compatible move exists but leaves four coordinates uncovered. [L-MA-003](../lemmas/L-MA-003-exact-thresholds-delta-star.md) checks every far target of the at-most-3/4 families on K6. Reproduce with `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 8 .venv/bin/python tsp/routes/ma_graph/exactlp.py --all` and compare [the compact result](../../tsp/routes/ma_graph/exactlp.json).

## Counterexamples

[X-MA-002](../counterexamples/X-MA-002-neighbour-cone-distinguishers.md) refutes replacing the fractional test by either mere existence of a compatible neighbour or existence of a disjoint partition.

## Status

`proved` (2026-12-02): [AUD-V-002](../audits/AUD-V-002-round-3-exchange-and-forcing.md) independently accepted the complete argument; literature priority was not reviewed.

## Dependencies

Finite-dimensional conic Farkas (first step); tour-incidence sign and cardinality, balance and connectivity (local arguments). No experimental premise is needed for the theorem.

## Implications

Two global universal-locality implications can be compared by cone inclusion; missing generators give strict metric failures, not merely nonmetric failures. Fractional overlays certify inequalities at the **same** base tour, not a sequence of legal Hamiltonian moves. This is a finite exactness criterion, not an efficient enumeration bound.

## Open Questions

Does `N_{≤n−2}` force every target on `K_8`? Test all non-neighbours with this exact cover system, distinguishing integer covers, fractional-only covers and separating directions; the `n ≤ 7` results are in L-MA-003.

## Review Notes

[AUD-V-002](../audits/AUD-V-002-round-3-exchange-and-forcing.md) passes conic signs, slack collapse, the agreement face, rationalisation, and the metric separation construction. Its verdict does not address literature priority or LKH coverage.
