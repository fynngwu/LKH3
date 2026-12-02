# T4-AT-001 — Variance of the three Shapley estimators on a coalition-linear game, and why attribution cost is set by interaction *heterogeneity*

- **Type:** Theorem
- **Route:** AT
- **Owner:** at
- **Date:** 2026-12-02
- **Status:** proved; verified to ≤ 1 % by Monte Carlo (`variance_check.py`) and exactly by enumeration
- **Provenance:** [ORIGINAL] — the standard finite-population algebra specialised to the Shapley estimators; the dominance corollary is the part the programme uses
- **Review:** unreviewed
- **Dependencies:** D4-AT-001, L4-AT-001

## Setting

Coalition-linear ("pairwise") game with `m` components, `N = m − 1`:

    v(S) = Σ_{i∈S} w_i + Σ_{i<j} c_ij · 1{i,j ∈ S},
    Δ_i(S) = w_i + Σ_{j∈S} c_ij.

Write for a fixed `i`: `c = (c_ij)_{j≠i}` as a vector of length `N`,
`S2 = Σ_j c_ij²`, `Σc = Σ_j c_ij`, `c̄ = Σc/N`, `S2dev = Σ_j (c_ij − c̄)² = S2 − N c̄²`.
The marginal Δ_i(S) is a linear statistic on a random subset, so all variances are
elementary. Literature facts used: for a uniform `k`-subset of `N` items,
`Var(Σ_{j∈S} c_j) = (k(N−k)/(N(N−1))) S2dev`; for `k` uniform on `{0..N}`,
`Var(k) = N(N+2)/12`; `Σ_{k=0}^{N} k(N−k) = N(N+1)(N−1)/6`.

## Statement

For each component `i`, the one-draw variance of the marginal estimator is

1. **Coalition sampler** (each `j ≠ i` included independently with probability ½):
   `Var_coal = S2/4`.
2. **Permutation sampler**:
   `Var_perm = S2/6 + (Σc)²/12 = S2dev/6 + c̄²·N(N+2)/12`.
3. **Size-stratified sampler** (one draw in each size class `k = 0..m−1`, averaged):
   `Var_strat = S2dev/(6m)`.

Consequently, at equal *number of draws*, `Var_strat ≤ Var_perm ≤ Var_coal`
(the first inequality because `S2dev ≤ S2 + …` after expanding; both are equalities
iff all `c_ij` are equal, in which case `Var_strat = 0`).

## Proof

(1) The `X_j = 1{j∈S}` are independent Bernoulli(½), so
`Var(Σ c_j X_j) = Σ c_j² Var(X_j) = S2/4`. ∎

(2) Condition on the position `k` of `i` in a uniform permutation: the
predecessors are a uniform `k`-subset, so by the finite-population formula
`Var(Δ_i | k) = (k(N−k)/(N(N−1))) S2dev` and `E[Δ_i | k] = w_i + k c̄`. Hence

    Var_perm = E_k[Var(Δ_i|k)] + Var_k(E[Δ_i|k])
             = [Σ_k k(N−k)/(N(N−1))]/m · S2dev + c̄² Var(k)
             = [(N(N+1)(N−1)/6)/(N(N−1))]/m · S2dev + c̄²N(N+2)/12
             = ((N+1)/(6m)) S2dev + c̄²N(N+2)/12,      and m = N+1,
             = S2dev/6 + c̄²N(N+2)/12.

Substituting `S2dev = S2 − N c̄²` and `c̄ = Σc/N`:
`S2dev/6 + c̄²N(N+2)/12 = S2/6 + c̄²(−N/6 + N(N+2)/12) = S2/6 + c̄²N²/12 = S2/6 + (Σc)²/12`. ∎

(3) With `|S|` balanced, the between-stratum term vanishes:
`Var_strat = (1/m²) Σ_{k=0}^{m−1} Var(Δ_i | k)
           = (1/m²) · [Σ_k k(N−k)/(N(N−1))] · S2dev
           = (1/m²) · [(N+1)/6] · S2dev = S2dev/(6m)`. ∎

(The `1/m²` is the variance of an average of `m` independent draws, one per
stratum; with `q` draws per stratum the variance is `Var_strat/q`.)

## Corollaries

**Cor. 1 (evaluation-normalised ranking).** One coalition draw costs 2 evaluations,
one permutation draw costs `(m−1)/m` evaluations (all `m` marginals are read off one
permutation, sharing `v(∅)` and `v(N)`). So

    eval-variance: coal 2·S2/4 = S2/2,  perm (m−1)/m·(S2/6+(Σc)²/12),  strat S2dev/(3m).

The size-stratified design is never worse than the other two and is better by the
factor `9·S2/S2dev` (coal) and `~3m·S2/S2dev` (perm) for `m = 6`.

**Cor. 2 (what attribution costs).** The stratified variance depends on `c` only
through `S2dev`, the *dispersion* of the interaction coefficients around their
mean. A game in which every pair interacts by the same amount has
`S2dev = 0` and is attributed **exactly** by `m` draws; a game with heterogeneous
interactions of the same total magnitude is expensive. Attribution cost is thus a
property of interaction *structure*, not of interaction *strength* — and it cannot
be reduced by changing the sampling design, only by measuring fewer components or
accepting a larger error.

**Cor. 3 (budget formula).** With `Q` game evaluations, the standard error of `φ_i`
is `√(2·Var_strat,i/Q)` for the stratified design and
`√(((m−1)/m)·Var_perm,i/Q)` for permutation sampling. This is what the route uses
to price an attribution run before spending it.

## Numerical verification

* Exact enumeration over all `2^N` subsets, `m = 6`, random `c` of both sign
  structures: formulas (1)–(3) agree with enumeration to 4 decimals for every
  component (`variance_check.py`, `data/variance_formulas.json`; empirical/predicted
  ratios 0.996–1.014).
* Monte Carlo (3000 one-draw repetitions): ratios empirical/predicted
  1.014 (coal), 0.998 (perm), 1.000 (strat) on mixed-sign `c`, and
  0.996 / 1.003 / 1.000 on all-positive `c`.

## Why this changes the experiment

The variance formula is used in two places: (a) to choose the 10 s design
(permutation vs stratified) from the measured interaction structure of the 2 s
game rather than by habit, and (b) to price the standard error of the published
attributions instead of reporting a bare point estimate.
