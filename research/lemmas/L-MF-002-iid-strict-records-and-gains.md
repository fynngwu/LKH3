# L-MF-002 — Strict iid record hazard, ties, waiting and extreme-value gains

- **Type:** Lemma
- **Route:** M-F
- **Owner:** MF (Round 3)
- **Date:** 2026-12-02
- **Status:** proof-attempt
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] Elementary record and lower extreme-value laws; classical, source to locate; no priority claim.
- **Review:** unreviewed (V requested)
- **Dependencies:** D-MF-001 (trial-index event, corrected); repairs D-MF-004(c) and E-MF-005; relates to C-MC-001.

## Statement

Let real costs `X_1,X_2,…` be iid with cdf `F`, `B_t=min_{i≤t} X_i`, `B₀=+∞`, `I_t=1[X_t<B_{t−1}]` (strict records), and `R_t=Σ_{i≤t}I_i`. For `t≥2`, the full cost-history hazard is `F(B_{t−1}−)`, whereas the marginal rate is `∫ (1−F(x))^(t−1) dF(x)`. The latter is at most `1/t`, with `t P(I_t=1)=P(the first t costs have a unique minimum)`.

* Atomless: `I_t` are independent Bernoulli(`1/t`); `E R_t=H_t`, `Var R_t=Σ(1/i)(1−1/i)`. The probability of no record in trials `a+1,…,b` is `a/b` for `1≤a≤b`. The unconditional forward wait from deterministic `a≥1` has **infinite mean**. If `τ_k` is the k-th record time, `log τ_k/k→1` in probability; not a `k`-power law.
* Finite support `x_1<…<x_d` with masses `p_j>0`: `P(I_t=1)=Σ_j p_j(1−F(x_j))^(t−1)` (`0^0=1`). If `0<p₁<1` this is asymptotic to `p₁(1−p₁)^(t−1)`; for a point mass it is zero at `t≥2`. `R_∞≤d`, `E R_∞=Σ_j p_j/F(x_j)`. A silent strict-record tail and subharmonic rate can therefore arise from iid sampling alone.
* Conditional on current incumbent `B_a`, no next strict record through trial `a+k` has probability `(1−F(B_a−))^k`. With positive hazard the conditional mean wait is `1/F(B_a−)`; at zero it is infinite. Mixing incumbents can give apparent aging even for iid costs.
* For atomless `F` with finite lower endpoint `x_*` and `F(x_*+y)~c y^β` as `y↓0` (`c,β>0`), the minimum excess has `t^(-1/β)` scale, not universally `1/t`. Conditional on `I_t=1`, the positive **absolute** gain `G_t=B_{t−1}−B_t` satisfies
  `(ct)^(1/β) G_t ⇒ (E₁+E₂)^(1/β)−E₁^(1/β)` with independent unit exponentials. If `x_*>0` the **relative** gain has the same scale with limit divided by `x_*`; at `x_*=0` its limit instead is `1−(E₁/(E₁+E₂))^(1/β)`.

## Assumptions

These are latent-trial laws for deterministic trial horizons or horizons independent of the observations. No assumptions about spatial TSP costs; iid here refers to successive **cost outputs** drawn from the same law, not a property of LKH. Endpoint and atomless assumptions are only for the claims that say so. No optimum is needed as an input to any solver.

## Motivation

Separate a decay in the index-average rate from a state-dependent hazard and from what lower-tail geometry predicts about the magnitude of nonzero gains.

## Derivation

Given the history, a record occurs iff the independent new draw is smaller than the incumbent. Alternatively, condition on `X_t=x` so all previous `t−1` draws must be strictly above `x`. Symmetry assigns the unique-minimum event equally to all indices. Summing the resulting geometric series proves the finite-support expectation by monotone convergence; the first atom hits eventually since its absence after `t` has probability `(1−p₁)^t`. The leading term dominates all other terms by a strictly larger geometric base (or the tail is entirely zero if `p₁=1`).

For the atomless case the first `b` relative order is uniform on permutations. Its successive insertion ranks are a bijective code (reconstruct the order by inserting index `i` at its rank among `1,…,i`); uniform over `b!` codes means independent uniforms on `{1,…,i}`. Rank one is the event. Means/variances follow by independence, and the product `∏_{i=a+1}^b(1−1/i)` telescopes. Summing `P(wait>k)=a/(a+k)` gives infinite mean. By Chebyshev, `R_t/log t→1` in probability since `Var R_t≤H_t~log t`; evaluating at `⌊exp((1±ε)k)⌋` and using `τ_k≤t iff R_t≥k` proves the assertion about `τ_k`.

While no strict record occurs the incumbent is unchanged. Independence of future draws proves the conditional geometric survival. Over a fixed starting cohort with unknown incumbent, put `s_k=E[(1−F(B_a−))^k]`. Cauchy–Schwarz gives `s_{k+1}²≤s_k s_{k+2}`; thus the survivor hazard `1−s_{k+1}/s_k` is nonincreasing where defined even under iid sampling. This does not assert a particular effect for pooled LKH age bins.

For the last claim, `(1−F(x_*+z/(ct)^(1/β)))^t→exp(−z^β)` for `z≥0`. With `U_i=F(X_i)` (uniform by continuity of `F`), the scaled two lowest order statistics satisfy, for `0≤a≤b`,

```
P(t U_(1)>a, t U_(2)>b) = (1−b/t)^t + (b−a)(1−b/t)^(t−1)  →  (1+b−a)e^(−b).
```

The two terms count zero uniforms below `b/t`, or exactly one in `(a/t,b/t]`; for `a>b` the probability equals `P(t U_(1)>a)`. The limit is the joint survivor of `(E₁,E₁+E₂)` by integrating the exponential density. The quantile has `F⁻¹(u)−x_* ~ (u/c)^(1/β)` by inverting upper/lower power bounds. The index labeling of order statistics is uniform and independent of the sorted values by exchangeability with no ties. On `I_t=1`, `B_t=X_(1)` and `B_{t−1}=X_(2)` in that sample. Scaling their difference and ratio gives the limits (for the ratio at `x_*=0`, the limiting second order statistic is strictly positive). These are distributional limits, not assertions about moments; unconditional expected gain has the extra `1/t` factor over the conditional expectation only when the relevant expectation exists.

## Evidence

[round3_exact.py](<../../tsp/routes/mf_info/src/round3_exact.py>) enumerates 5,040 distinct orders at `t=7`, testing the entire indicator-vector law; independently enumerates all ordered words at `t≤7` for costs `0,1,2` with weights `1/6,2/6,3/6`. It reproduces the strict rates `1,11/36,43/216,179/1296,787/7776,3611/46656,17083/279936`. No random seeds, solver, or external datasets; [round3_exact.json](<../../tsp/routes/mf_info/data/round3_exact.json>). Rerun: `taskset -c 12 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B tsp/routes/mf_info/src/round3_exact.py`.

## Counterexamples

A two-cost iid distribution with lower value of probability `p` gives `p(1−p)^(t−1)` for `t≥2`. An atomless `F(x_*+y)=y²` on `[0,1]` yields gain scale `t^(-1/2)` even though the index record probability is `1/t`. An atomless uniform `[0,1]` gives a nonshrinking conditional relative gain despite shrinking absolute gain. No geometric wait law arises from using the index-only hazard alone.

## Status

2026-12-02 — proof-attempt; proof written through, no unresolved step identified by the author, awaiting V and literature check. Distributional limits checked by derivation, not by empirical slope fitting.

## Dependencies

D-MF-001 for terminology, standard conditional independence, summation, Chebyshev and weak convergence of order statistics via their joint survivor (derived above). Neither E-MF-003 nor E-MF-005 is a premise.

## Implications

A finite fitted log-log slope on a window is not an asymptotic clock and not evidence for iid or dependence. For comparison, a nonhomogeneous **Poisson model** with intensity `θ/t` for `t≥a>0` has survival `(a/b)^θ` and mean forward wait `a/(θ−1)` only for `θ>1` (otherwise infinite); agreement of interval survival alone is not a justification of the Poisson independent-increments model. If the *marginal* rates really satisfy `p_t≤A t^(−α)` eventually for `α>1`, summability would give finite expected total and almost surely finitely many events, without assuming independent trials. Fitting an exponent on observed finite horizons does not establish that premise.

## Open Questions

Compare dependent search to the tied, fixed-horizon permutation null of T-MF-001, not just to `1/t`. For any gain claim validate the lower-tail shape on independent observations before interpreting a slope; finite support has no such atomless limit at fixed instance.

## Review Notes

V: rederive the finite-support and relative-gain cases; check conditioning on observation horizons against T-MF-001.
