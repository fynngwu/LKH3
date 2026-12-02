# D4-AT-001 — The attribution game: components, coalitions, and the cost of one evaluation

- **Type:** Definition
- **Route:** AT
- **Owner:** at
- **Date:** 2026-12-02
- **Status:** definition in use (this route, Round 4)
- **Provenance:** [ORIGINAL] — built to make component attribution a measurable object
- **Review:** unreviewed
- **Dependencies:** None

## 1. Components and coalitions

A *solver configuration space* is a finite set `N = {1..m}` of binary **components**.
Each component `i` is a pair `(off_i, on_i)` of parameter settings of one binary,
where `off_i` is the repository default and `on_i` a variant that changes an
executed code path (verified at file:line — for LKH3 see
`tsp/routes/r4_at/components.py`). A solver configuration is a set
`S ⊆ N`; the parameters of `S` are the union of `on_i` for `i ∈ S` over the
defaults.

A **cell** is a (instance, seed, wall budget) triple with a fixed set of cells `X`.
The **value function** of the game is

    v(S) = − (1/|X|) Σ_{x ∈ X} gap_ppm(x, S),      gap_ppm = 10^6 (c/opt − 1),

where `c` is the best verified tour cost reached within the budget (`cost_at_budget`
from the trial trace, not the post-budget final cost) and `opt` is used for
*reporting only* — the solver never reads it (charter §5.1). `v` is measured in
ppm of tour length: a component that removes 100 ppm of gap when switched on has a
positive Shapley value of +100.

## 2. Shapley value and interaction index

    φ_i(v) = Σ_{S ⊆ N∖i} [ |S|!(m−|S|−1)!/m! ] · (v(S ∪ i) − v(S))

    I_{ij}(v) = Σ_{S ⊆ N∖{i,j}} [ |S|!(m−|S|−2)!/(m−1)! ] · Δ_{ij}(S),
    Δ_{ij}(S) = v(S∪{i,j}) − v(S∪{i}) − v(S∪{j}) + v(S)      (Grabisch)

`φ` is the unique decomposition with efficiency `Σ_i φ_i = v(N) − v(∅)`, symmetry,
dummy and additivity. `I_{ij}` is the *only* part of the pair (i,j) that a
main-effects model cannot represent: `I_{ij} = 0` for all pairs iff `v` is
additive.

## 3. Estimators and their price

One evaluation = one game evaluation = |X| solver runs. Three unbiased designs
(see L4-AT-001, T4-AT-001):

| design | draws per component per evaluation | evaluations per component-draw |
|---|---|---|
| coalition (S uniform over `2^{N∖i}`) | 1/2 | 2 |
| permutation (π uniform on `S_m`) | (m−1)/m | 1 |
| size-stratified (balanced `|S|`) | 1/2 | 2 |

An **attribution budget** `Q` (in game evaluations) buys `n = Q/2` coal/draws per
component, or `n ≈ Q·m/(m−1)` permutation draws. The RMSE for component `i` is
`√(Var_i/n)` with the variances of T4-AT-001.

*Attribution cost is proportional to the heterogeneity of the pairwise
interactions, not to their size* (T4-AT-001 Cor. 2). That is the answer to
"cheaply" in the route's question: a coherently interacting solver is cheap to
attribute; a solver whose components interact with differing signs and magnitudes
is expensive, and no re-ordering of the design changes the order of magnitude.

## 4. What is *not* attributed

* A component that is unreachable in the default configuration (an `off_i` that
  disables the code path of `j`) is **inert**; its Shapley value in the full game
  is still defined, but for a nested design it must be reported as conditional.
  Patching in LKH3 is the example (`PATCHING_C = 0` by default).
* Time is inside the game only through `gap_ppm` at a *fixed* wall budget. A
  component that wins by finishing early (a DNF avoided) shows up as a gap
  difference, and that must be reported separately (charter §5, DNF column).
