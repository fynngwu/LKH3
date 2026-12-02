# L-MF-001 — The entropy of one random tour edge and the two overlap estimands

- **Type:** Lemma
- **Route:** M-F
- **Owner:** MF (Round 3)
- **Date:** 2026-12-02
- **Status:** proof-attempt
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] Elementary Shannon and indicator identities; no priority claim.
- **Review:** unreviewed (V requested)
- **Dependencies:** D-MF-002 (replaces its incorrect scopes), E-MF-004 (corrects its convention), D-MC-001 (A/B/C/D laws); only the independent-copy part of L-MC-001.

## Statement

Let `T` have any law on `m≥1` distinct undirected Hamiltonian cycles on the same `n≥3` vertices, each with `n` edges. Use nats, `0 log 0=0`, `p_e=P(e∈T)`, and distinguish

* `H_J=H(T)=H((1[e∈T])_e)` (joint; `log m` only for the uniform law),
* `H_B=Σ_e h_b(p_e)` (sum of Bernoulli marginal entropies, M-C's `H_marg`),
* `H_O=−Σ_e p_e log p_e` (M-F occupation proxy), `N_O=exp(H_O/n)`.

If `U` is one uniformly drawn edge of `T`, `log N_O=I(T;U)`. Thus `1≤N_O≤exp(H_J)≤m`. `N_O=1` iff the law is a point mass; `N_O=exp(H_J)` iff the positive-mass tours are pairwise edge-disjoint. `H_B≥H_J`, strictly for a non-point mass. The latter subadditivity is **not** a proof about the sign of `H_O−H_J`.

For independent replicas `T,T'`, `E|T∩T'|=Σ p_e²`. For the off-diagonal mean of all pairs of **indices** in a size-`K≥2` empirical sample (possibly duplicate tours), it is instead `(K Σ p̂_e²−n)/(K−1)`. For uniform random tours of the complete simple graph, the independent-copy normalized mean is `q₀=2/(n−1)`, not a binomial law; `E[n−|T∩T'|]=n−2n/(n−1)`. Equality of a finite sample's edge sets says nothing by itself about all optima or the population support.

## Assumptions

Symmetric, undirected edge-set representation (no rotation/reversal multiplicities); no metric assumption. Independence of **draws**, not edges, for the replica formula and sampling bounds. The complete-graph null is independent uniform over all Hamiltonian cycles, not the optimal, solver-induced, or empirical law of D-MC-001.

## Motivation

A scalar used as a restart feature must have a defensible estimand. Separate point-mass detection, true support, single-edge information, and null comparisons.

## Derivation

`P(U=e)=p_e/n` since `Σ p_e=n`, so `H(U)=log n+H_O/n` and `H(U|T)=log n`. Hence `H_O/n=I(T;U)=H_J−H(T|U)`. Conditional entropy is zero exactly when every edge of positive probability identifies a unique support tour. `H_O=0` exactly when all `p_e` are 0 or 1; the edge vector then identifies the sole tour. `H_J≤log m` follows from Gibbs' inequality against the uniform law, with equality only for that law. For `H_B`, the chain rule gives subadditivity, with equality only for independent indicators. Their fixed sum has variance zero, so independence would make `Σ p_e(1−p_e)=0`, implying a point mass.

For any finite sample of `K` independent draws of this law let `s=#{e:p_e>0}` and `u=#{e:0<p_e<1}`. Pointwise Jensen bias is nonnegative and

```
0 ≤ H_O−E Ĥ_O ≤ (s−n)/K,
0 ≤ H_B−E Ĥ_B ≤ u/K,
0 ≤ H_J−E Ĥ_J ≤ (m−1)/K.
```

Indeed for `p>0`, `q=p̂`, `f(x)=−x log x`, the gap `f(p)−E f(q)` equals `E[q log(q/p)−q+p]`. The summand is between 0 and `(q−p)²/p` by `log x≤x−1` (including `q=0` by continuity). Hence the bound `(1−p)/K` per positive indicator. Apply also to `1−p` on uncertain edges for `H_B` and to the categorical tour weights for `H_J`. These bound bias, not sample-wise error or unseen true support, and do not transfer to non-IID runs.

The overlap sum follows by linearity applied to `1[e∈T]1[e∈T']`. Sampling indices with replacement has `K` diagonal overlap terms `n` among `K²` terms; deleting them proves the off-diagonal formula. For uniform on a distinct `m`-tour support it applies with `K=m`, and for `m=1` the conditional distinct-tour mean is undefined. For nonuniform weights the probability of identical replicas is `a=Σ_T P(T)²`; conditional distinct mean is `(Σ p_e²−na)/(1−a)` when `a<1`. Symmetry of the complete-graph uniform law gives `p_e=n/binom(n,2)=2/(n−1)`, which proves the null. For matched null conditioned on *different* uniform tours, set `a=2/(n−1)!` for `n≥4`.

For `m=2` uniform and `d=|T₁△T₂|`, overlap equals `n−d/4`, not the mean conditioned on distinct sections (`n−d/2`). If `Z=1[T=T₁]`, centered exclusive edge indicators are `+(Z−1/2)` on `T₁\T₂`, `−(Z−1/2)` on `T₂\T₁`. Covariances are `+1/4` on the same side incl. diagonal, `−1/4` across, zero outside the difference. Their double sum vanishes since `Σ_e 1_e=n`. This corrects the all-positive covariance clause of L-MC-001, not its independent-draw overlap proof.

## Evidence

[round3_exact.py](<../../tsp/routes/mf_info/src/round3_exact.py>) → [round3_exact.json](<../../tsp/routes/mf_info/data/round3_exact.json>), run from root: `taskset -c 12 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B tsp/routes/mf_info/src/round3_exact.py`. Recounts all 111 ε=0 undirected digests from the seven E3 family artifacts (no `att532`, none truncated; 90 singletons). Across 21 multi-tour rows, `N_O/m=0.1666457070…0.6095068271`; substituting the binary sum instead reproduces `0.2466063913…0.7429971446`, an algebraic ratio with no universal support-cap theorem for the binary surrogate. Independent exhaustive 3×3 (rounded Euclidean, n=9, 20,160 undirected tours): `m=8`, `(H_J,H_O,H_B)=(2.079442,3.707308,7.512842)`; iid overlap `53/8`, distinct pair `44/7`. No solver or reference inputs.

## Counterexamples

Two edge-disjoint 5-cycles (one the complement of the other) attain `N_O=m=2`. Using the Bernoulli sum on a uniform edge-disjoint ensemble with `m>1` gives `H_B>n log m` because there are nonzero complement terms; the binary substitution can yield `exp(H_B/n)>m`. For the same two tours `E|T∩T'|=5/2` but no distinct pair shares an edge. For `n=3` the complete-graph iid null is itself a point mass, `q₀=1`.

## Status

2026-12-02 — proof-attempt (elementary argument supplied in full; not V-reviewed). The archive numbers are finite arithmetic checks, not general statistical laws.

## Dependencies

D-MF-002 and E-MF-004 are the conventions being repaired; D-MC-001 supplies the labels for the four distinct laws. Standard entropy chain rule, Jensen/Gibbs inequalities, independence and linearity of expectation. No reliance on the incorrect portions of L-MC-001.

## Implications

State which entropy, which underlying law, and whether same-index pairs are included. Calling `N_O` an effective support is acceptable only as a one-edge information proxy, not as joint perplexity or evidence of solver consensus.

## Open Questions

On a new family of small exactly enumerated ties, report `H_J,H_O,H_B` and both pair means; check whether one-edge information gives any prospective gain above trial index and incumbent cost. A sample-identical ensemble is a no-variation cell, not evidence about unseen support.

## Review Notes

For V: verify equality conditions, finite IID bias and the off-diagonal convention independently.
