# T-MG2-002 — Degree-two models, exact duals, and certification of all tied optima

- **Type:** Theorem
- **Route:** M-G
- **Owner:** math-open (Round 3, agent-12)
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED] elementary degree-constrained polytopes and classical LP duality; specific sources for the vertex description to locate. No novelty claim.
- **Review:** reviewed-by-AUD-V-003 (PASS, mathematical statement)
- **Dependencies:** finite-dimensional LP strong duality with attainment; replaces the LP assertions of [T-MG2-001](../theorems/T-MG2-001-segment-lp-first-order-optimality.md), [C-MG2-001](../conjectures/C-MG2-001-certification-by-tight-audit-field.md), and [C-MG2-001b](../conjectures/C-MG2-001b-once-tight-full-audit-field.md).

## Statement

Let `E` be the unordered edges of `K_n`, `A` the unsigned vertex-edge incidence matrix, and `D` the cut-edge incidence matrix (`D_{S,e}=1` iff `e∈δ(S)`, for each nonempty proper `S⊊V`; one representative per complementary pair suffices). Minimize `c·x` on the following sets, with values `U,C,I,S,T` respectively:

| Value | Feasible set |
|---|---|
| `U` | `P_U = {Ax=2·1, x≥0}` (uncapped; `x_e=2` possible) |
| `C` | `P_C = {Ax=2·1, 0≤x≤1}` (capped) |
| `I` | `P_C ∩ {0,1}^E` (simple spanning 2-factors) |
| `S` | `P_S = {x∈P_C : Dx≥2·1}` (subtour-elimination LP, SEC) |
| `T` | Hamiltonian tour indicators, exactly `P_S ∩ {0,1}^E` |

1. `U≤C≤I≤T` and `U≤C≤S≤T`; `I,S` have no general order (even on integer metrics). Any of `U,C,S` equals `T` iff its optimal face contains **a tour**. This does not imply all its optimal points are tours or integral. `I=T` iff some cheapest simple 2-factor is a tour; `C=I` iff some capped optimum is binary. A simple integral optimum can be disconnected.
2. The vertices of `P_U` are doubled isolated edges and unit odd cycles, in disjoint unions spanning `V` (all integer, not necessarily binary). The vertices of `P_C` have `1/2` on disjoint odd cycles and `0,1` elsewhere, with degree equations as stated; the fractional cycles, if present, number at least two. Thus `C=S=I=T` for `3≤n≤5`; for `U` the first possible strict gap to `T` is already at `n=4`. The first possible gap `C<I` is at `n=6`.
3. **Exact uncapped dual.** Maximize `2 Σ_v y_v` with `y` free and `q=c−A^Ty≥0`. For any feasible pair the gap is `Σ_e q_e x_e`; the pair is optimal iff `q_e x_e=0` for every edge. Unrestricted (possibly infeasible) `y` is not an uncapped dual certificate.
4. **Exact capped and SEC duals.** Maximize `B=2 Σ_v y_v+2 Σ_S λ_S−Σ_e z_e` with `y` free, `λ,z,q≥0`, and `c=A^Ty+D^Tλ−z+q`; omit `λ` for `P_C`. Put `r=c−A^Ty−D^Tλ`. For fixed `y,λ`, the best choice is `z=(-r)_+` and `q=r_+`, so the projected objective is
   `B(y,λ)=2 Σ_v y_v+2 Σ_S λ_S+Σ_e min(r_e,0)`.
   Its maximum is `C` or `S` as appropriate and is attained. Every feasible primal-dual pair is optimal **iff** `q_e x_e=0`, `z_e(1−x_e)=0`, and `λ_S(x(δ(S))−2)=0` for all applicable rows. With the projected choice this fixes `x_e=0` at `r_e>0`, `x_e=1` at `r_e<0`, and enforces equality on every positively priced cut. An edge of zero residual can still be fixed by other constraints.
5. **Tightness and ties.** With no cuts, write `B(y)=B(y,0)`. For every `y`, `B(y)≤C≤T`. The set of tours achieving `B(y)` is empty if `B(y)<T`, and equals the entire TSP optimum set if `B(y)=T`. A tight `y` is necessarily a vertex-price component of an optimal **capped dual**. Among tight `y`, `r≥0` iff `y` is also optimal for the **uncapped** dual; tightness need not imply `r≥0`. Replacing `B(y)` by any valid `B(y,λ)` gives the same all-or-none statement about tours; its attainment includes the priced-cut equalities.

## Assumptions

Undirected, simple, loopless complete graph on `n≥3`; finite real symmetric costs, each undirected edge counted once. Neither positivity, triangle inequality, Euclidean geometry nor uniqueness is needed. `T` is the tour value, not a set of tours. No rooted 1-tree or tour/assignment cost normalization is used.

## Motivation

Doubling cheap edges is legal in the historical uncapped instrument. Putting bounds on coordinates, taking binary points, adding cuts, and imposing a single circuit are different operations. Their dual certificates must not be interchanged.

## Derivation

**Sets and equality.** Every tour is feasible in every listed model. A binary degree-two graph is a disjoint union of simple cycles. If there is more than one component its vertex set gives a cut of value 0; conversely, a single tour crosses each proper cut an even positive number of times. This identifies the binary SEC set. Inclusions give the bound chains. For any inclusion of the listed nonempty feasible sets, their minimum values agree exactly when a point attaining the smaller set's minimum is also optimal on the larger set. The minima exist: the sets are closed and bounded (`0≤x_e≤2` even in `P_U`), and all contain a tour. Applying the equality criterion yields item 1. In particular, the partition minimum over blocks of size at least three, using the minimum cycle cost on each block, computes `I`, not either LP in general.

**Vertex structure.** In `P_U`, consider the columns of `A` on positive edges; in `P_C` consider columns on strictly fractional edges. At a vertex these columns must be independent: a nonzero kernel vector would allow sufficiently small opposite perturbations with all active bounds unchanged. Conversely independence implies extremality, since a midpoint representation by two feasible points can differ only on those columns. For an uncapped point, a leaf in the positive support has its sole edge of weight 2, which exhausts the neighbor's degree; it is a component on two vertices. Every other support component of a vertex has minimum degree at least two, hence at least as many edges as vertices. Independence gives the reverse inequality componentwise, so it is a cycle. Even cycles have an alternating-sign kernel and odd cycles have independent columns (a kernel vector must alternate around the cycle and hence vanish). The degree equations on odd cycles give all weights 1. Single-edge components also have independent columns. For the capped case subtract the edges already at 1 from the degree equations. Residual degrees are integers, and a vertex of the graph of strictly fractional edges cannot have graph degree one, as its sole edge would equal an integer. The same count and alternating argument shows this graph is a disjoint union of odd cycles. Since two weights in `(0,1)` sum to an integer, the residual degree there is 1 and the weights are `1/2`. The sum of residual degrees over all vertices is `2n−2·#{e:x_e=1}`, an even integer; it equals the number of fractional vertices. Hence any fractional vertex has at least two odd cycles. This proves the classification and integrality of the capped vertices for `n≤5`. Every binary 2-factor on `n≤5` is connected (two simple cycles need at least six vertices); hence the capped value equals `I=T` there, and `S` lies between. For `n=3`, solving the three uncapped degree equations forces the triangle. The lower endpoints `n=4` and `n=6` are attained by [X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md).

**Duality, signs, and iff.** For uncapped lower bounds, `c−A^Ty=q≥0` is the ordinary dual constraint of a nonnegative variable. Substituting yields `c·x−2Σy=q·x`. For capped/SEC add nonnegative prices `z` on `−x≥−1` and `λ` on `Dx≥2`; the remaining slack in the componentwise dual inequality is `q≥0`. The full identity is

```
c·x − (2Σy + 2Σλ − Σz)
    = Σ_e q_e x_e + Σ_e z_e(1−x_e) + Σ_S λ_S(x(δ(S))−2).
```

All terms are nonnegative on a feasible pair. They vanish iff the listed products vanish, and equality of feasible values certifies optimality of both. Conversely strong duality gives equality for any optimum of each side, including when primal or dual optima tie. Strong duality applies because the primal LPs are feasible with finite optima and use finitely many constraints. Since `q=r+z≥0`, each `z_e` must be at least `max(−r_e,0)`; increasing `z_e` strictly decreases the objective, which gives the projected choice and its exact maximum. Negative `r_e` makes the Lagrangian minimum on **the uncapped edge domain** `x_e≥0` equal to `−∞`, not `min(r_e,0)`. Equivalently, when degrees hold the term for an omitted negative edge in the capped gap is a **penalty** `−r_e`, not a credit.

**Ties and tightness.** Any tour costs at least each feasible bound. If the bound equals `T`, every tour of value `T` attains it and no other tour does. No uniqueness or choice of primal witness is needed. Since `B(y)≤C≤T`, equality at `T` means `(y,(-r)_+,r_+)` is capped-dual optimal. Under tightness and `r≥0`, the uncapped dual is feasible with value `2Σy=B(y)=T` and `U≤T`, so it too is optimal; the reverse follows from uncapped dual feasibility. Without tightness, `r≥0` asserts only uncapped dual feasibility, not optimality or equality to the tour value.

## Evidence

Five deterministic integer metrics with exact rational primal/dual checks and independent binary enumeration through `n=10`: [X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md), [checker](../../tsp/routes/mg_open/round3_exact_faces.py), [compact output](../../tsp/routes/mg_open/data/round3-exact-faces.json). This is structural evidence, not a performance benchmark.

## Counterexamples

[X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md) gives fractional optimal points at equality (`uniform4`), strict uncapped gaps and tight negative residuals (`matching4`), a disconnected binary capped optimum with `I<S` (`bridged_triangles6`), `S<I` (`prism6`), and `S<T` despite a connected optimum support (`petersen10`).

## Status

`proved` (2026-12-02), scoped by [AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md). All five model scopes, hierarchy, vertex classes, dual signs and tied tours.

## Dependencies

Standard LP strong duality/attainment. The boundary-sharpness and incomparability examples are elementary constructions in [X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md), whose value proofs do not depend on these dual formulas. No dependency on historical M0, 1-tree, or rounded-Euclidean results.

## Implications

Exact face recovery is given in [T-MG2-003](T-MG2-003-optimal-face-recovery.md). Applying just edge signs outside the optimum face, or to optimal tours when the relaxation is not tight, is not sound as an unrestricted pruning rule. A computed tour plus a matching feasible dual bound suffices for certification; no reference optimum need be supplied.

## Open Questions

Have V re-derive the vertex-support characterization and every dual sign, then independently test the `n=4,6,10` sharpness examples. A next operational test is exact primal/dual extraction from an LP solver on the fixtures, without assuming its reported floating-point zeroes.

## Review Notes

[AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md) independently accepted: All five model scopes, hierarchy, vertex classes, dual signs and tied tours.
