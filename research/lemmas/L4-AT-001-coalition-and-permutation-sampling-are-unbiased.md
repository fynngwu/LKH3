# L4-AT-001 — Random-coalition and permutation sampling are unbiased for the Shapley value

- **Type:** Lemma
- **Route:** AT
- **Owner:** at
- **Date:** 2026-12-02
- **Status:** proved (elementary); verified numerically (800 MC reps, max |bias|/SE ≤ 2.2)
- **Provenance:** [ORIGINAL] statement is classical (Shapley 1953; Castro et al. 2009); proof and the LKH application are new to the programme
- **Review:** unreviewed
- **Dependencies:** D4-AT-001

## Statement

Let `v : 2^N → R`, `m = |N|`, `i ∈ N`.

**(a) Coalition sampler.** Let `S ~ Uniform(2^{N∖i})` (equivalently: each `j ≠ i`
independently included with probability 1/2). Then

    E[ v(S ∪ i) − v(S) ] = φ_i(v).

**(b) Permutation sampler.** Let `π ~ Uniform(S_m)` and `S_π(i) = {j : π(j) < π(i)}`.
Then

    E[ v(S_π(i) ∪ i) − v(S_π(i)) ] = φ_i(v).

In both cases the *estimator that averages n i.i.d. draws* has bias 0 and standard
error `√(Var/n)` for the one-draw variance of T4-AT-001.

## Proof

(a) Under `S ~ Uniform(2^{N∖i})`, `|S|` is uniform on `{0,…,m−1}` and, conditional
on `|S| = k`, `S` is uniform among the `C(m−1,k)` subsets. Hence

    E[Δ_i(S)] = (1/m) Σ_{k=0}^{m−1} (1/C(m−1,k)) Σ_{|S|=k} Δ_i(S),

which is exactly Shapley's formula. ∎

(b) In a uniform random permutation the position of `i` is uniform on
`{1,…,m}`, and conditional on the position the set of predecessors is a uniform
subset of that size. So the law of `S_π(i)` is the same as in (a). ∎

## Remark (the usual mistake)

The frequently used "ablation estimate" `E_{S ~ Bernoulli(p)}[Δ_i(S)]` is **not**
`φ_i` unless `p = 1/2`: with inclusion probability `p` the estimate is
`Σ_{S} p^{|S|}(1−p)^{m−1−|S|} Δ_i(S)`, a *weighted* average over coalition sizes.
The claim "random ablation is biased for Shapley" is true only for that
p-weighted version, or when the sizes are not uniform; equal-probability
coalition sampling is unbiased. This distinction matters in practice because the
`p ≠ 1/2` variant appears whenever one fixes the number of components switched on.

## Numerical verification

`tsp/routes/r4_at/validate_estimators.py` — four simulated games (additive,
pairwise with mixed signs, pairwise with all-positive interactions, one with
3-way terms), `m = 6`, exact Shapley by enumeration, 800 repetitions: maximum
`|bias|/SE` over estimators and components ≤ 2.2 (a value consistent with 0 at
the 5 % level over 12 tests, and the mean absolute bias is ≤ 0.008 in game units
where effects are of size 1–5).
