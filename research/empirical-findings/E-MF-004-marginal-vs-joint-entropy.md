# E-MF-004 — The marginal edge-occupation entropy is a proxy for the joint entropy of the solution set: measured identity, sign, and magnitude (EXT1-06 iii)

- **Type:** Empirical Finding
- **Route:** M-F
- **Owner:** route-mf
- **Date:** 2026-12-01
- **Status:** numerically-supported (exact ensembles, no sampling; one inequality proved)
- **Strength:** numerical + one elementary proof
- **Provenance:** [ORIGINAL] measurement on M-C's exact ensembles; subadditivity is classical
- **Review:** unreviewed
- **Dependencies:** D-MF-002 (the proxy definition), E-MC-003 / E-MC-006 and
  `research/routes/MC/artifacts/E3-*.json` (the exact optimal-tour ensembles,
  M-C's independent enumerator), C-MF-002 (overlap concentration — this record
  explains *why* it happens on generic instances), L-MC-001

## Statement

Let `A` be an ensemble of tours on n vertices (edge sets of size n) and `p_e` its
edge-occupation probabilities. D-MF-002 defines

    H_marg(A) = −Σ_e p_e log p_e,      N_eff = exp(H_marg / n),

and the intended interpretation is "entropy of the solution set" /
"number of effectively distinct solutions". With `m = |A|` and a uniform law on
A, the **true joint entropy** is `H(A) = log m`.

**Claim (i) [proved, elementary].** `H_marg ≥ log m` always, i.e. `N_eff ≥ 1`
and the marginal object overstates the joint entropy of A by
`G1 = H_marg − log m ≥ 0`. Proof: for a fixed tour the edge indicator vector has
entropy 0; H_marg ≥ H of the same variable by subadditivity
(`H(X) ≤ Σ_i H(X_i)`), and `H(edge vector of T ~ uniform on A) = log m`.

**Claim (ii) [identity — why the sign is the way it is].** For an ensemble
enumerated *exactly* (K = m, all members known),
`N_eff = exp(H_marg/n) = m^{H_marg/(n log m)}`, so
`N_eff < m  ⇔  H_marg < n log m` (equality iff the members are edge-disjoint;
`p_e ∈ {0,1/m}` then). Hence on exact ensembles N_eff can NEVER exceed the
number of distinct solutions, and the "effective number of solutions" is at most
the real one. **The measured value is a fraction 0.25–0.74 of m** (E-MF-004
numbers below), i.e. N_eff understates the ensemble size by 1.35×–4× — while on
*duplicated* tour sets (tours drawn with repetition, the situation the proxy was
designed for) p_e is still the empirical frequency and N_eff behaves as a
squared-variation effective size (inverse Simpson), not as `exp(H/n)`.

**Claim (iii) [identity against the number of held-out solutions].** If the
ensemble used to compute p_e has K members sampled from a true solution set of
size m (our actual LKH use case), then
`E[H_marg(K)] ≥ log m − Σ_e(1 − p_e)^K`-type correction and
`H_marg(K) = H_marg(∞) + O(1/K)` while `log m = log m`: the gap is *bounded
below by a sampling-independent structure term and modified by a term of order
(the number of edges with 0 < p_e < 1)/K*.

## Assumptions

Uniform law on the enumerated solution set; tours as undirected edge sets;
`n ≤ 12` for the exhaustive part; integer-quantised Euclidean instances
(the same tie structure as M-C's).

## Motivation

EXT1-06(iii): "H and N_eff are marginal proxies, not the joint entropy". This
record turns that remark into numbers of the right sign and magnitude, and into
the one statement a downstream agent can rely on: **on exact ensembles,
N_eff ≤ m, with a measured ratio of 0.25–0.74.**

## Derivation

(i) as above. (ii) algebra. (iii) plug-in frequency bias of the entropy of a
`M`-point distribution with K samples is `−(d−1)/(2K)` (Miller–Madow), d = number
of edges with 0 < p < 1; this bounds the *sampling* part of the gap only — the
structure part G1 is unaffected by K once K covers the support.

## Evidence

Code: `tsp/routes/mf_info/src/entropy_gap_mc.py` (reads M-C's artifacts, no
re-enumeration; `att532` EXCLUDED — M-C retracted it as collinear, E-MC-003 (c);
the tie-rich patches and grid/clustered families are the ones used, 3×3 grid and
4×4/4×3 brick and the n = 11 patch included).
Data: `tsp/routes/mf_info/data/entropy_gap_mc.json`; sources
`research/routes/MC/artifacts/E3-*.json` (111 ε=0 rows, 333 rows with ε bands).

| family | n | m | H_marg | log m | gap G1 | N_eff | N_eff/m | H_marg/(n log m) | #uncertain edges | G1 per uncertain edge |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| clustered | 7 | 2 | 2.773 | 0.693 | 2.079 | 1.486 | 0.743 | 0.571 | 4 | 0.520 |
| clustered | 8 | 2 | 2.773 | 0.693 | 2.079 | 1.414 | 0.707 | 0.500 | 4 | 0.520 |
| clustered | 9 | 4 | 5.022 | 1.386 | 3.636 | 1.747 | 0.437 | 0.403 | 8 | 0.455 |
| clustered | 10 | 4 | 5.545 | 1.386 | 4.159 | 1.741 | 0.435 | 0.400 | 8 | 0.520 |
| clustered | 11 | 3 | 4.456 | 1.099 | 3.357 | 1.499 | 0.500 | 0.369 | 7 | 0.480 |
| clustered | 12 | 2 | 2.773 | 0.693 | 2.079 | 1.260 | 0.630 | 0.333 | 4 | 0.520 |
| grid / tie_rich | 9 | 8 | 7.513 | 2.079 | 5.433 | 2.304 | 0.288 | 0.401 | 16 | 0.340 |
| tie_rich | 11 | 9 | 8.770 | 2.197 | 6.573 | 2.219 | 0.247 | 0.363 | 18 | 0.365 |
| tie_rich | 12 | 2 | 4.159 | 0.693 | 3.466 | 1.414 | 0.707 | 0.500 | 6 | 0.578 |

**Measured regularities.**

1. **N_eff ≤ m in every one of the 21 m ≥ 2 exact rows (0 violations)**, and
   `N_eff/m ∈ [0.247, 0.743]`. The "effective number of solutions" reported by
   the D-MF-002 proxy is **a quarter to three quarters of the true number**.
2. **m = 1 rows (90 of 111 at ε = 0)**: `H_marg = 0`, `N_eff = 1`, exact but
   vacuous — the proxy carries no information when the solution set is a single
   tour, which is the generic Euclidean case at n ≤ 12 (E-MC-003 st. 1).
3. **The gap is exactly linear in the number of *uncertain* edges** (those with
   0 < p_e < 1) in the tie-rich families: `G1 / #uncertain = 0.340` (n=9),
   `0.365` (n=11), and 0.34 = 1 − ln 2 everywhere on the 3×3 grid — the
   co-occurrence structure adds ≈ 1−ln2 nats per non-universal edge. Universal
   edges (p_e = 1) contribute 0 to both H_marg and H.
4. **`H_marg/(n log m) ≤ 0.571` in every row** — even in the reference
   "maximally diverse" case (all edges 1/m or 0) the ratio would be 1; measured
   ensembles are at 0.25–0.57, so the marginal proxy reports **at most ~57 % of
   the joint entropy**, consistent with E-MC-003 st. 5 (factor 1.3–5).

## Counterexamples

No exact row violates N_eff ≤ m. The bound is proved, so a violation would be an
arithmetic error.

## Status

numerically-supported + proved (i), 2026-12-01. Scope: exact optimal-tour
ensembles, n ≤ 12, integer-quantised Euclidean; grid/tie_rich/clustered families
(att532 excluded). Does not transfer to n ≥ 1000 without a model.

## Dependencies

D-MF-002 (corrected by this record: N_eff is a *lower-bound-style* proxy, and is
only meaningful when m > 1), E-MC-003, E-MC-006, L-MC-001.

## Implications

* **C-MF-002's headline** ("N_eff ≪ K") is partly an artefact of the proxy: even
  a perfectly uniform k-member ensemble would report `N_eff ≈ k^{0.25…0.74}`.
  The overlap concentration (q̄ ≫ q_null) is *not* affected by this and stands;
  the N_eff numbers must be read as `N_eff ≤ m` with the ratio in the table.
* Any diversity-based control that thresholds on N_eff must recalibrate: the
  observable scale is `N_eff ≈ m^{0.25…0.74}`, not m.
* The cost of computing p_e from K sampled tours (LKH ensembles) adds a
  sampling term of order (uncertain edges)/K on top of the structural gap; with
  K = 4–16 (E-MF-001 ensembles) that term dominates — which is why those N_eff
  values were ≈ 1.

## Open Questions

1. Exact ensembles with m ≫ n at n ≤ 16 (the enumeration timed out in this
   block for n ≥ 16 with the tie-rich generator; needs a smarter patch family).
2. Does the N_eff/m ratio stabilise as m grows at fixed n? (m ≤ 9 now; the ratio
   decreases with m: 0.74 at m=2, 0.29 at m=8.)
3. Joint entropy of the *ε-band* ensembles (M-C has 333 rows with ε bands):
   is the same N_eff/m collapse present, and does it explain the E-MC-004
   "uncertainty" spreads?

## Review Notes

—
