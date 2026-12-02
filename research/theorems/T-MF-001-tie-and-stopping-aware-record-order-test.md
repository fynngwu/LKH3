# T-MF-001 — Exact conditional record-order test with ties and a replayable stop

- **Type:** Theorem
- **Route:** M-F
- **Owner:** MF (Round 3)
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED] Conditional permutation principle and order statistics; application and stop example derived here, novelty not checked.
- **Review:** reviewed-by-AUD-V-003 (PASS, mathematical statement)
- **Dependencies:** L-MF-002 (strict-record clock, not needed for validity); E-MF-007 (trace gate for any LKH application); C-MC-001 (motivation).

## Statement

Under the iid cost null, at a fixed horizon `t` or an independent externally chosen horizon conditioned to be `t`, the observed order conditional on its unordered multiset `M` is uniform over distinct arrangements of `M`, allowing arbitrary ties and unknown cost distribution. For a *known* bounded prefix stopping rule based solely on retained ordered observations (and fixed/exogenous configuration), additionally condition on the terminal length `t` and optionally the stop reason `r`. The conditional order is uniform on **only those arrangements which replay to precisely that terminal event**. Thus for any pre-specified statistic `S`, the conditional fraction of compatible arrangements with `S≥S_obs` is a conservative finite-sample p-value. The direction may be reversed if chosen in advance. Independent runs can be combined by conditioning within each run; no pooled common cost law across instances is needed.

At a fixed horizon define `L` as the first site of the minimum value in `M`. This is the time of the last strict record, including the first trial. If the minimum occurs `k` times,

```
P(L>a | M,t) = binom(t−a,k)/binom(t,k)     (0 ≤ a ≤ t),
P(L≥a | M,t) = binom(t−a+1,k)/binom(t,k)   (1 ≤ a ≤ t),
```

with `binom(j,k)=0` for `j<k`. For independent runs, the count `C_a` of runs with `L≤a` has the exact Poisson-binomial null conditional on their multisets. This uses the observed tie multiplicities, not the harmonic record approximation. Both designs test conditional order exchangeability; only a rejection against that null can exclude iid costs at the stated error level, not identify the cause.

## Assumptions

Complete ordered observations, including nonrecords. For replay, the rule stops immediately on the retained data, all decisions through stop are reconstructible from each candidate prefix and known configuration, and all stratification/selection variables with order dependence are replayed. Can use iid **marked** trials and permute whole marks if all censoring inputs are retained and the marks are jointly iid; not valid merely on cost values when time or other unrecorded inputs govern stop. For independent-run calibration, assume independent random seeds and no shared run-selection randomness unless conditioned on it. No assumption of atomless costs, metric distances, or known optimum.

## Motivation

Earlier claims interpreted subharmonic strict-record counts, short transients, or silent tails as evidence against iid costs. Finite support, ties, or stopping can produce these without any dependence (L-MF-002). Quantify what ordering information remains once those nuisances are held fixed.

## Derivation

Exchangeability gives uniform order at a deterministic horizon: for each fixed `t`, the conditional distribution of the ordered prefix given its multiset is invariant under every permutation, so all distinct arrangements have equal mass. This holds also for a nonatomic law by taking the finite average of any test function over the permutation orbit (same expectation against every function of the multiset), or by noting each distinct arrangement has the same multiplicity among labeled permutations. An independent horizon multiplies every order weight by the same factor. To handle a bounded prefix rule, first consider the latent first `t` iid draws whether or not the rule would have stopped earlier. The event of stopping at `t` with reason `r` is a deterministic indicator on those prefixes. Conditioning the uniform measure on the event keeps uniform mass on compatible arrangements. Across independent runs these conditional laws factor. A statistic using the observed multiset or frozen training data is allowed if it is computed identically on each arrangement. Ordering the finite statistic values from largest to smallest shows that the set of arrangements whose inclusive tail fraction is at most `α` has mass at most `α` (ties handled as full groups). Hence the p-value bound holds conditionally and then by averaging. For bounded Monte Carlo instead of full enumeration, use the rank of the observed statistic among itself and independent **uniform compatible** draws (include the observed count in numerator and denominator); exchangeability of that collection gives the same conservative bound.

Every placement of the `k` minima is equally likely by permutation symmetry; exactly `binom(t−a,k)` placements avoid the first `a`. This proves the closed form. For independent runs `C_a` has probability generating function `∏_r(1−p_r+p_r z)`, `p_r=1−binom(t_r−a,k_r)/binom(t_r,k_r)` with `a` restricted to the common horizon range. Summing coefficients through the observed count gives the lower tail. Fixed-horizon formulas need not hold under replayable selection.

## Evidence

[round3_exact.py](<../../tsp/routes/mf_info/src/round3_exact.py>) independently checks every bag and cutoff on tied words of length `1,…,7` and enumerates all 32 latent binary paths in the stop counterexample below. [round3_exact.json](<../../tsp/routes/mf_info/data/round3_exact.json>), command: `taskset -c 12 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B tsp/routes/mf_info/src/round3_exact.py`. Exploratory only: on the 16 fixed 2,392-trial `pr2392` archives, none hit its *observed sample minimum* by trial 32; conditioning on each run's minimum multiplicity gives a lower tail `≈1.55309e−18` under independent exchangeable runs (the early-window choice and archives are development, not confirmatory). Integer/rational coefficient arithmetic, displayed as a float, in [round3_trace_audit.py](<../../tsp/routes/mf_info/src/round3_trace_audit.py>) and [round3_trace_audit.json](<../../tsp/routes/mf_info/data/round3_trace_audit.json>); E-MF-008 clarifies archive conditions. A last record can be early on the budget clock but still much *later* than a tied early-hit null predicts.

## Counterexamples

**Unreplayed stop is not innocuous.** Costs 0/1 iid, `P(0)=1/3`, stop at the first 0 or at trial 5. On threshold hits at length `t≥2`, `L=t` with exactly one 0. The wrong all-permutations upper tail is `1/t≤1/2`; the right replay tail for this statistic is 1. At nominal `1/2` the wrong procedure rejects with probability `Σ_{t=2}^5 (2/3)^(t−1)/3=130/243>1/2`; the replay test using `L` does not reject. If the stopped multiset is `{0,1,2}`, the compatible orders `(1,2,0),(2,1,0)` still distinguish record counts 2 and 3, even though `L` is fixed (upper tail for 3 is `1/2`).

**Identification limit.** Dependence can be exchangeable (e.g. draw one latent success probability per run, then iid conditional on it) and will not be detected by rejecting orders. All costs tied implies `L=1` and a degenerate null, not evidence of independence. Nonstationary independent marginals can also violate exchangeability. Censoring by wall time on historical logs is not a cost-only replay rule; passing a count check or keeping only apparently complete runs is insufficient if budget selection is informative.

## Status

`proved` (2026-12-02), scoped by [AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md). Mathematical conditional test, including tie counts and replay; the exploratory archived pr2392 application was not reviewed.

## Dependencies

Finite permutation invariance/conditioning and elementary combinatorial counting, formalized above. L-MF-002 distinguishes the strict record hazard from its timing; E-MF-007 qualifies the required raw observations.

## Implications

This is an instrument diagnostic, not an algorithm or performance benchmark. It can separate nonexchangeable order from effects of iid ties and known replayable prefix stopping, not infer a particular mechanism. Demonstrate a threshold stop by postprocessing an already observed trace, not by passing a reference optimum to the solver.

## Open Questions

Concrete next split (not run): development = existing three archives; freeze the late-than-ties alternative, `C_32`, trial horizon 256, one family-stratified test with the same statistic across all holdout runs, and a trace gate before opening new data. Validation instances: generated n=512 uniform and two-cluster with instance seeds 3101/3102 and 12 independent run seeds each; then frozen test: corresponding new instances with seeds 4101/4102 and 16 fresh run seeds each (pre-generate independent LKH seeds and write them into the plan before running). `RUNS=1`, `STOP_AT_OPTIMUM=NO`, no binding wall time, no reference inputs; report every trace failure with a pre-specified abort/inconclusive rule, not complete-case deletion. Validate the measurement gate and p-value calibration on iid three-level tied and replay-stopped controls first. Reject only at the predeclared `α=0.05`; a non-rejection or mostly tied nulls is inconclusive. Treat family-by-family and post-burn-in (condition on fixed first trial, permute only the suffix) as exploratory unless specified in advance. Do not reuse the older seed split for confirmation.

## Review Notes

[AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md) independently accepted: Mathematical conditional test, including tie counts and replay; the exploratory archived pr2392 application was not reviewed.
