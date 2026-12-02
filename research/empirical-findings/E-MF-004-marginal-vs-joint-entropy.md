# E-MF-004 — Joint, Bernoulli-marginal and occupation entropy on exact archives

- **Type:** Empirical Finding
- **Route:** M-F
- **Owner:** route-mf; Round 3 correction by MF
- **Date:** 2026-12-01; corrected 2026-12-02
- **Status:** numerically-supported (recomputed convention; original interpretation withdrawn)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] Recount of stored M-C optima; no general empirical growth law claimed.
- **Review:** unreviewed
- **Dependencies:** D-MF-002, L-MF-001 (bound/definitions), D-MC-001, E-MC-003 (archive provenance), E-MC-006 (related co-occurrence data).

## Statement

At ε=0, recompute the **joint entropy** `H_J=log m` of the uniform law on `m` archived distinct optimal tour edge sets, the **Bernoulli marginal sum** `H_B=Σ h_b(p_e)` used in M-C artifacts, and the **occupation sum** `H_O=−Σ p_e log p_e` used by `N_O=exp(H_O/n)` in M-F. Across 21 multi-tour rows `N_O/m` ranges from **0.1666457070 to 0.6095068271**. Plugging `H_B` into the exponent instead gives **0.2466063913 to 0.7429971446**, which identifies the convention of the old ratio but is **not** the M-F proxy and need not respect the support cap in general. The remaining 90 of 111 rows are point masses with both marginals and joint entropy zero; `N_O=1` there and `H_O/(n log m)` is undefined, not zero. For the 21 nontrivial rows `H_O/(n log m)` ranges from `1/6` to `2/7`; this is relative to a theoretical `n log m` normalization, not to the true joint entropy.

## Assumptions

Same-instance simple undirected tours, D-MC-001 law (A) for the listed digests, integer-rounded Euclidean n=6…12, no truncation flags, `m≤9` in the 111 exact ε=0 rows. No claim about arbitrary optimum sets, distributions of LKH samples, arbitrary cost bands, or n≥1000. Some rows repeat geometric structures, so extrema are descriptive limits on these files, not CIs.

## Motivation

Clarify why a small normalized single-edge information proxy need not mean low joint entropy or a singleton solver law.

## Derivation

Rebuild edge occurrence counts from each tour digest (one representative per undirected cycle), then compute the three sums directly. For exact theory and expected plug-in bias bounds under IID sampling, see [L-MF-001](<../lemmas/L-MF-001-occupation-entropy-and-overlap.md>). The archive is not a Monte Carlo estimator of the optimum sets in this arithmetic recount. `N_O≤m` follows from `H_O/n=I(T;U)≤H_J≤log m`, not subadditivity; it holds on any finite law with `m` positive-mass support tours and can attain equality on disjoint support.

## Evidence

Seven tracked [M-C artifacts](<../routes/MC/artifacts>) `E3-{circle,clustered,convex,grid,jittered_grid,tie_rich,uniform}.json` (not the void `att532` family). [`round3_exact.py`](<../../tsp/routes/mf_info/src/round3_exact.py>) → [summary](<../../tsp/routes/mf_info/data/round3_exact.json>). Command from root:

```
taskset -c 12 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B tsp/routes/mf_info/src/round3_exact.py
```

All 111 digest-based binary sums and iid overlap sums match the stored M-C fields; pair means match the **off-diagonal**, not iid, mean. One independent brute-force check: the generated 3×3 grid `(100i,100j)`, all 20,160 undirected cycles, integer nearest distances, minimum 941 and `m=8`. It gives `(H_J,H_O,H_B)=(2.079442,3.707308,7.512842)`, with iid overlap `53/8` and off-diagonal overlap `44/7`. There is no wholesale independent re-enumeration of the other archive rows here. The old [`entropy_gap_mc.py`](<../../tsp/routes/mf_info/src/entropy_gap_mc.py>) and its [`entropy_gap_mc.json`](<../../tsp/routes/mf_info/data/entropy_gap_mc.json>) are forensic artifacts: they directly reuse the binary field and must not be used as occupation results.

## Counterexamples

Two edge-disjoint 5-cycles attain `N_O=m`, while the normalized Bernoulli substitution exceeds `m` (L-MF-001). Any common-edge structure, a nonuniform law or many unseen tours can alter interpretation; no universal ratio or exponent asserted. Additivity of the Bernoulli sum over uncertain edges is definitional, not evidence for linear scaling of its gap to joint entropy.

## Status

2026-12-02 — numerically-supported arithmetic for the corrected archived ensembles; theory unreviewed in the replacement L-MF-001.

## Dependencies

D-MF-002 and [L-MF-001](<../lemmas/L-MF-001-occupation-entropy-and-overlap.md>); D-MC-001 lines on the law and binary entropy conventions; seven E3 artifacts as listed.

## Implications

Quote nats, law and convention. Avoid reading the proxy count as literal effective support; do not swap marginals in formulas or transfer the ratio across populations.

## Open Questions

For independently enumerated tie-rich n≤12 examples, test the pre-specified marginal-vs-joint comparison on a new metric family; then test prospective information at matched index and incumbent in a nondegenerate search sample, not against these chosen rows.

## Correction history

- 2026-12-02: Withdrew “`H_marg ≥ log m` always” **as a consequence of subadditivity for the occupation sum**; it is the binary sum to which that proof applies. Also withdrew “`N_eff` behaves as a squared-variation effective size (inverse Simpson)” and “`E[H_marg(K)] ≥ log m − Σ_e(1 − p_e)^K`-type correction” (no such generic bound) and the sample-wise “`H_marg(K) = H_marg(∞) + O(1/K)`”; [L-MF-001](<../lemmas/L-MF-001-occupation-entropy-and-overlap.md>) gives the correct information identity and finite-sample bounds on *expected bias*, not random error or missing support.
- 2026-12-02: Withdrew “**The gap is exactly linear in the number of *uncertain* edges**,” “**0.25–0.74 of m**” for occupation count, and “**at most ~57 % of the joint entropy**.” The imported field includes `−(1−p)log(1−p)` and the denominator was `n log m`. The new digest results and [L-MF-001](<../lemmas/L-MF-001-occupation-entropy-and-overlap.md>) replace those claims. The 3×3 gap/edge is a row statistic, not `1−ln 2` or a slope.

## Review Notes

V: independently verify the convention, digest reconstruction and the equality examples. No proof status granted here.
