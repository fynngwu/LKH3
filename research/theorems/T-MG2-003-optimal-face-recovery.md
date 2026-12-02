# T-MG2-003 — Recover the capped/SEC optimal face and its exact edge fixings

- **Type:** Theorem
- **Route:** M-G
- **Owner:** math-open (Round 3, agent-12)
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED] LP face/strict-complementarity reasoning specialized to the degree-two models; not a novelty claim.
- **Review:** reviewed-by-AUD-V-003 (PASS, mathematical statement)
- **Dependencies:** [T-MG2-002](T-MG2-002-degree-two-models-and-duals.md) for duality and slack signs; [X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md) for sharpness of the connectivity limitation.

## Statement

Use the capped LP `P_C` or the subtour-elimination LP `P_S` of T-MG2-002. Let `a=min_P c·x`, `F={x∈P:c·x=a}`, and take **any** optimal dual `(y,q,z,λ)` (no `λ` for the capped model). Then:

1. `F` is exactly `P` after imposing `x_e=0` for every `q_e>0`, `x_e=1` for every `z_e>0`, and `x(δ(S))=2` for every `λ_S>0`. In the projected dual these edge tests are `r_e>0` and `r_e<0` respectively. The residual-zero edges may inherit fixings from the remaining constraints.
2. An edge is **forbidden** (`x_e=0` throughout `F`) iff some optimal dual has `q_e>0`. It is **mandatory** (`x_e=1` throughout `F`) iff some optimal dual has `z_e>0`. A cut is tight throughout `F` iff some optimal dual prices it strictly positively. A single optimal dual can simultaneously expose all these universally active inequalities. In the other direction one optimal primal point can witness positive slack on *every* remaining inequality.
3. **Operational recovery with any optimal dual:** form `F` as in 1. To classify the remaining edge bounds (and optionally specified cut rows), keep a list `J` of their nonnegative slack functions. Maximize `Σ_{j∈J} s_j(x)` on `F`. If the maximum is zero, every remaining listed bound is universal. Otherwise discard as nonuniversal every `j` with `s_j(x)>0` at this maximizer and repeat. This takes at most `2|E|+1` auxiliary exact LPs for the box fixings (or at most `|J_initial|+1` for any selected slack list). Residual signs alone need not give the exact lists.
4. The tours in `F` are all optimal tours if `a=T`, and none if `a<T`. A tour in `F` must respect the fixings and the full face equations. A disconnected allowed graph `(V,E\forbidden)` (or any cut with fewer than two allowed edges) rules out a tour in `F` for the capped model. A mandatory cycle on a proper subset also rules one out. Connectivity of the *exact* allowed graph does not suffice: an optimum SEC face can have connected allowed graph and still no tour.

## Assumptions

Undirected complete graph `K_n`, `n≥3`, finite real symmetric costs, exact arithmetic. All assertions concern LP-optimal points, not a chosen basic solution. Running-time bound is a count of auxiliary LP calls, not a numerical robustness or solver complexity claim. For SEC, each LP must genuinely enforce **all** SEC (or have exact separation); a finite sample of cuts does not suffice for the SEC claim.

## Motivation

One optimal LP solution only shows one possible support. One optimal dual can describe the entire face but still not explicitly label every edge that is forced or impossible. An exact recovery method lets a later solver distinguish proven LP fixings from unverified reduced-cost suggestions and keeps connectivity separate.

## Derivation

**Face from any optimal dual.** The gap identity in T-MG2-002 is a sum of nonnegative terms. At an optimal dual, exactly the feasible points with gap zero are primal optima, giving the equations in item 1. A strictly positive multiplier always makes its associated slack identically zero on `F`. This reasoning is simultaneous over all primal and dual optima, not tied to a matched pair or chosen basis.

**Converse and one exposing dual.** Write each inequality as `s_j(x)=h_j·x−β_j≥0`. In this notation an optimal dual has nonnegative multipliers `w_j` for these rows and free `y` for `Ax=2·1`, with `c=A^Ty+Σ_j w_j h_j`; its objective is `2Σy+Σ_j w_j β_j`. The lower edge bound, upper edge bound and cut correspond to `w_j=q_e,z_e,λ_S` respectively. Suppose `s_j=0` on `F`. Then for some `τ>0`, `min_P (c·x−τ s_j(x))=a`: choose `τ` smaller than all positive ratios `(c·v−a)/s_j(v)` at vertices `v` of `P` outside `F` with `s_j(v)>0` (any `τ>0` if there are none). Vertices on `F` retain value `a`; all other vertices remain above `a`. A linear function has its minimum at a vertex of the nonempty compact polytope. An optimal dual for cost `c−τ h_j` exists and has objective `a−τβ_j`. Adding `τ` to its `j`-th multiplier gives dual feasibility for `c` and objective `a`, exposing this row. Average such duals over all universal rows, a finite set, or use any optimum if there are none. Nonnegativity guarantees that every exposed multiplier stays positive in the average. Conversely none of the nonuniversal rows can have positive price. Averaging a primal slack witness from `F` for each nonuniversal row gives the claimed primal point, since all slacks are nonnegative and affine; use any point of `F` if there are no such rows.

**Primal recovery.** Every auxiliary maximum is attained (nonempty compact `F`). A positive value certifies at least one nonuniversal row, since all summands are nonnegative; a zero maximum certifies all remaining rows are universal. Each positive iteration removes at least one row. An exact dual with the recovered signs and a primal point with strictly positive slack on nonfixed rows are jointly checkable certificates of the recovered lists.

**Connectivity.** A tour is in both relaxations and belongs to `F` exactly when its original cost is `a`. A tour uses two or more edges across every proper cut; it cannot traverse a proper mandatory cycle because both available incidences at each vertex of that cycle are already used. Conversely even the full allowed graph of the SEC optimum in `petersen10` is the (connected, 3-edge-connected) Petersen graph, with no Hamiltonian cycle. For SEC, a Hamiltonian cycle using only allowed edges still has to obey the mandatory edges and priced-cut equalities of 1. In either model, if `a<T` the LP-forbidden set is not a safe deletion set for the TSP: e.g. every optimal tour in `bridged_triangles6` uses an edge forbidden in its capped LP.

## Evidence

[X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md) and [exact output](../../tsp/routes/mg_open/data/round3-exact-faces.json). In `bridged_triangles6`, `y=1/2` everywhere is capped-dual optimal and shows 8 forbidden and no mandatory edges. The exact face has 9 forbidden (including the zero-priced bridge) and 6 mandatory, and the stronger dual exposes them all. In `petersen10`, an exact primal `2/3` on each of the 15 cheap edges gives witness slack on both box bounds of each cheap edge, and the dual exposes all 30 other edges as forbidden even for SEC. Independent enumeration finds 120 optimum tours at cost 11 and none at SEC value 10. The [checker](../../tsp/routes/mg_open/round3_exact_faces.py) verifies explicit exposing duals and primal witness slacks; it does not implement the generic auxiliary LP loop or certify all universal cuts on these fixtures.

## Counterexamples

`bridged_triangles6` refutes completeness of edge signs from an arbitrary optimal dual. `petersen10` refutes sufficiency of connected exact support even after all SEC; both are in [X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md).

## Status

`proved` (2026-12-02), scoped by [AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md). Exact face recovery and connectivity limits; the generic auxiliary routine was not implemented or evaluated.

## Dependencies

T-MG2-002 for the optimal face identity and substitution of edge prices; X-MG2-001 only for the stated examples. No input from reference tour collections, no probabilistic uniqueness assumption.

## Implications

The face equations preserve every tie. Face recovery can be used for candidate filtering **at a certified closed bound**, or for proving absence of a tour at that bound, not for deleting edges of an optimal tour at an open gap. A matching independently obtained tour certifies closed bound; the method does not produce that tour for free.

## Open Questions

Have V reproduce the perturbation sign and the two connectivity witnesses. Then implement the auxiliary loop on the five exact fixtures and check whether it recovers the verified complete box flags, especially `bridged_triangles6` starting from the weaker dual. For SEC, a follow-up is identifying when fixing and contracting mandatory paths exposes a new obstruction without solving Hamiltonicity.

## Review Notes

[AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md) independently accepted: Exact face recovery and connectivity limits; the generic auxiliary routine was not implemented or evaluated.
