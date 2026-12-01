# D-MD-002 — Descent maps, attractors, basins, and basin-scale statistics

- **Type:** Definition
- **Route:** M-D
- **Owner:** route-md
- **Date:** 2026-12-02
- **Status:** n/a (definition; the objects are measured exactly in E-MD-001)
- **Strength:** proved
- **Provenance:** [REDISCOVERED] basins of attraction of local search on TSP landscapes
  are standard in the landscape/LO-network literature (Boese, Kahng & Muddu 1994;
  Ochoa, Tomassini, Vérel & Darabos 2008 — classical, source to locate). The
  exact tie-breaking convention, the tie tolerance, and the definition of
  `basin_connected_frac` are fixed here.
- **Review:** unreviewed
- **Dependencies:** D-MD-001

## Statement

Let `c : X_n -> R` be tour cost and `N(S)` the `M` neighbours of `S` in `G_n`
(D-MD-001), listed in the fixed move order. Fix a **tie tolerance** `eps = 1e-12`
(`TIE_EPS` in the engine).

* **Best-improvement map** `B(S) = S'` where `S'` is the first neighbour in the move
  order maximising `c(S) - c(S')`, provided that maximum exceeds `eps`; otherwise
  `B(S) = S`.
* **First-improvement map** `F(S) = S'` where `S'` is the first neighbour in the move
  order with `c(S) - c(S') > eps`; otherwise `F(S) = S`.

Both maps are *strictly cost-decreasing at every non-fixed point* (asserted in code,
with the same `eps`), so every orbit is finite and terminates.

* **Attractor** = fixed point of the map = 2-opt local optimum. `B` and `F` have the
  same fixed-point set (a tour is a fixed point of one iff no strictly improving
  neighbour exists iff it is a fixed point of the other).
* **Basin** `Bas(a) = {S in X_n : orbit of S ends at a}`. Basins partition `X_n`.
* **Attractor count** `K = #{a : a fixed point}`; **basin-size distribution**
  `p_a = |Bas(a)| / |X_n|`.
* **Basin entropy** `H = -sum_a p_a ln p_a`, reported both absolutely (nats) and as
  `H / ln K` (`basin_entropy_frac_of_max`; equals 1 iff all basins are equal).
* **Largest-basin fraction** `max_a p_a`.
* **Optimal-basin mass** = `sum_{a : c(a) = min c} p_a`. (The optimum is always a
  fixed point, so `n_opt_attractors >= 1`.)
* **Depth** of `S` = number of steps of its orbit to its attractor; `mean_depth`,
  `max_depth` are taken over all of `X_n`.
* **Basin connectedness in `G_n`** (`basin_connectivity`): the subgraph of `G_n`
  induced on `Bas(a)`. `n_multi_component_basins` counts attractors `a` for which this
  induced subgraph is disconnected; `basin_connected_frac = 1 - n_multi/K`.

## Assumptions

Symmetric costs; Euclidean for every geometric conclusion. `n <= 10` for exhaustive
computation. The `eps` tolerance is essential and not cosmetic: with exact-tie
geometry (regular polygon, collinear points) distinct tours can differ by one ulp
(measured `1.776e-15`), and a bare `gain > 0` test selects a move that does not
decrease cost. `eps = 1e-12` is far above that noise and far below any genuine
Euclidean improvement at these `n` and unit-scale coordinates.

## Motivation

`K` and the basin mass of the optimum are the standard measures of how "funnelled" a
landscape is; basin connectedness is the property that decides whether a
perturbation-and-local-search walk can move between states of the same basin without
leaving it. All three are exactly computable for `n <= 10`, so they are the honest
substrate for any claim about local-search dynamics on TSP.

## Derivation

Every orbit terminates because cost strictly decreases at each non-fixed step and
`X_n` is finite; the terminal state is a fixed point because a non-fixed state has an
improving neighbour by definition. Hence basins partition `X_n`, and `H`, `p_a`,
optimal-basin mass and depths are well defined. No step here is a proof obligation;
the definitions are total and the maps are deterministic.

## Evidence

`tsp/routes/md_dyn/descent.py`: `descent_map` (both operators, `TIE_EPS`),
`attractor_roots` (pointer doubling), `descent_depths`, `basin_connectivity`
(label propagation on same-basin edges). Cross-checked against an independent naive
pure-Python descent inside the same file (`--selftest`, `selftest` function): root
assignment and basin sizes agree exactly for both operators at n = 6, 7, 8.
Measurements: `data/descent_stats.csv` (90 rows = 45 instances × 2 operators).

## Counterexamples

None applicable (definition). The tie tolerance was added because of a real observed
failure (false non-improving steps at `circle_n6_s0`), recorded in
`research/notes/md-dyn.md`; that was an implementation defect, not a defect of the
definition.

## Status

Definition fixed 2026-12-02, implemented and cross-checked; the objects it defines are
measured exactly in E-MD-001.

## Dependencies

D-MD-001. External: basin-of-attraction / local-optima-network literature (classical,
source to locate).

## Implications

* Gives the exact quantities against which the barrier definition D-MD-005 and the
  kick operator D-MD-003 are compared.
* `basin_connected_frac` is the exact test of the basin-connectivity statement
  (E-MD-001 finding 3, and C-MD-002).

## Open Questions

* Is the basin partition invariant under the choice of tie-break among equal-cost
  *improving* moves (which is what distinguishes `B` from `F`)? E-MD-001 shows it is
  not, in general.
* **`K` does depend on `eps` on degenerate geometry — measured, so this is no longer
  open but a scoping constraint.** At n = 9, `eps` in {0, 1e-15, 1e-12, 1e-9} gives
  K = 32 / 64 / 64 / 64 on `collinear_n9_s0` and K = 1 / 2 / 2 / 2 on
  `uniform_n9_s2` (uniform: 1,1,2 unchanged across all `eps`; circle unchanged at 1).
  `eps = 0` is *wrong* (it admits one-ulp "improvements" and yields a landscape that
  depends on floating-point representation). All M-D numbers use `eps = 1e-12`; any
  comparison with a differently-tolerationed implementation must re-derive them.
  Exact-collinear instances are ties by construction, so their `K = 2^(n-3)` law
  (E-MD-001) must be read as the `eps > 0` convention.

## Review Notes

*(awaiting V review)*
