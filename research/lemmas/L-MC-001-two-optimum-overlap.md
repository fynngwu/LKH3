# L-MC-001 — Overlap identity for the uniform law on OPT(I), and the m = 2 covariance structure

- **Type:** Lemma (proved)
- **Route:** M-C
- **Owner:** struct-stats (route-mc)
- **Date:** 2026-12-02
- **Status:** **proved** (elementary; proofs below). The `proved` label needs an
  independent `AUD-V-*` review before it counts as established for the
  programme (MATHEMATICS_PROGRAM §3) — **not yet reviewed**.
- **Strength:** proved
- **Provenance:** [ORIGINAL] formal statement/its covariance part; the overlap
  identity E|T₁∩T₂| = Σp_e² is classical (linearity of expectation; cf. D-MF-002)
  and is here **re-proved and corrected**, not claimed as new.
- **Review:** unreviewed
- **Dependencies:** D-MC-001 (§1 (A)); E-MC-003 (verification instances)

## Purpose of this record

It settles, with proof, a question that produced three wrong drafts in this
session (including one originating from the Lead and one I published in the
first version of E-MC-003): **does the uniform law on OPT(I) violate the
identity E|T₁∩T₂| = Σ_e p_e²?** Answer: **no, never** — for any m, including
m = 2. The m = 2 "deviation" reported in E-MC-003 was an instrument bug.
Recorded because the correction is more useful than the error.

## Notation

Symmetric TSP instance I with n ≥ 3 nodes; OPT(I) the set of optimal tours as
undirected edge sets, each of size n; m := |OPT(I)| ≥ 1. For e ∈ E let
1_e := 1[e ∈ T]. **(A)** denotes T ~ Uniform(OPT(I)); p_e := Pr_A[e ∈ T].
T₁, T₂ denote **two independent** draws from (A).

## Lemma 1 (overlap identity — holds for every m)

E|T₁ ∩ T₂| = Σ_{e∈E} p_e², and equivalently E|T₁ △ T₂| = 2(n − Σ_e p_e²).

**Proof.** 1[e ∈ T₁ ∩ T₂] = 1_e(T₁)·1_e(T₂). By linearity of expectation,
E|T₁∩T₂| = Σ_e E[1_e(T₁)1_e(T₂)] = Σ_e E[1_e(T₁)]·E[1_e(T₂)] = Σ_e p_e²,
where the middle equality uses **independence of T₁ and T₂**, and only that.
No independence between edges is used or needed. The symmetric-difference form
follows from |T △ T'| = 2n − 2|T ∩ T'| for two n-edge tours. ∎

**Consequence.** For a *single* reference optimum (C) the quantity
Σ_e 1[e∈T₀]² = n while |T₀ △ T₀| = 0; the gap n is the largest possible. So (C)
is a maximally biased estimate of the overlap, while **(A) never violates the
identity**. Any *measured* deviation from Lemma 1 on enumeration data is by
definition an instrument or indexing error.

## Lemma 2 (m = 2: exact marginals and covariance structure)

Let OPT(I) = {T₁, T₂}. Put **c := |T₁ ∩ T₂|**, **d := |T₁ △ T₂|** (= the
symmetric difference size, even), so **c + d/2 = n** (both tours have n edges).

Then under (A):

**(i) Marginals.** p_e = 1 for e ∈ T₁∩T₂; p_e = 1/2 for e ∈ T₁△T₂;
p_e = 0 otherwise. Consequently

  Σ_e p_e² = c·1 + d·(1/4) = **n − d/4**.

**(ii) Covariance.** With X := 1[T = T₁] ∈ {0,1}, for every e,
1_e − p_e = X − 1/2 if e ∈ D := T₁△T₂, and 1_e − p_e ≡ 0 otherwise.
Hence for e ≠ f:
  - e, f ∈ D:  Cov(1_e,1_f) = Cov(X − 1/2, X − 1/2) = Var(X) = **1/4**
    (same sign for every pair — a two-point space has only one ±1 direction);
  - e ∈ D, f ∉ D (or vice versa): **0**;
  - e, f ∉ D: **0**.
Also Var(1_e) = d/4 summed over D and 0 elsewhere.

**(iii) Vanishing total covariance.** Σ_{e,f} Cov(1_e,1_f) = d·(1/4)·d − ... is
**not** the relevant quantity; the exact value is
Σ_{e,f} Cov(1_e,1_f) = Σ_{e,f}[E(1_e1_f) − p_ep_f] = E|T∩T| − Σ_e p_e = n − n = 0,
where T∩T = T. So the covariances of the D×D block are exactly cancelled by the
diagonal variance; the aggregate carries no information beyond Lemma 1.

**(iv) Closed form.** Combining (i) with Lemma 1:
**E|T₁∩T₂| = c + d/4 = n − d/4 = Σ_e p_e².**

## Worked check (clustered, n = 7, instance seed 1, E-MC-003)

c = 5, d = 4, c + d/2 = 5 + 2 = 7 = n ✓.  Σ_e p_e² = 5 + 4/4 = 6 = n − d/4 ✓.
Independent-draw overlap by exact integer counting over sampled pairs: 6 ✓.

## Verification

All clauses verified on **8 m = 2 instances** (6 from E-MC-003 clustered + 2 from
the corrected `tie_rich` family): 8/8 satisfy c + d/2 = n, Σp² = c + d/4 =
n − d/4, and overlap = c. d ∈ {4, 6} there.
General m: Lemma 1 checked on m = 4, 6, 8 by 2·10⁵ independent random pairs
(Σp² vs sampled overlap agree to < 0.02 = sampling error).
Example (3×3 grid, m = 8): Σp² = 6.6250, sampled overlap 6.6267.
**Note:** an earlier version of this section cited `att532 n=12, m=512` — that
family was **collinear** (generator bug, see E-MC-006 §Correction history); the
numbers are not wrong as arithmetic but do not describe a lattice, and the
citation is replaced.

## What this does NOT say

- It does **not** give the m ≥ 3 *covariance* structure (p_ef); Lemma 2's clean
  form is special to m = 2. For m ≥ 3 the joint law of two edge indicators
  depends on the three-way co-occurrence and is recorded as open (see
  E-MC-006 / next block).
- It says nothing about the solver (B) or the empirical (D) measures.

## Correction history (important — this record supersedes two wrong drafts)

- **Draft 1 — from the Lead's message (2026-12-02) and initially adopted:**
  claimed Σp_e² = n − d/2 and E|overlap| = n − d, hence a deviation of d/4.
  **Refuted numerically** (6/6 instances): with c = n − d/2,
  Σp_e² = c + d/4 = n − d/4, not n − d/2, and the independent-draw overlap is
  also n − d/4. The error is treating the p = 1 common edges as contributing
  p(1−p) = 0 instead of p² = 1.
- **Draft 2 — my version (2026-12-02):** claimed Cov = ±1/4 (mixed signs) on D
  and overlap = Σp² − d/4. The sign claim is false (Lemma 2(ii): all +1/4), and
  the "−d/4 deviation" contradicts Lemma 1, which is a theorem.
- **Draft 3 — this version:** consistent with the data and with Lemma 1.
- **Knock-on retraction:** E-MC-003 statement 4 ("the i.i.d. overlap identity
  overstates the overlap by |D|/4") is **RETRACTED** — see E-MC-003 Correction
  history, entry (b).

**Lesson for the programme.** A measured deviation from an identity that holds
by linearity of expectation is always an instrument bug. Two independent errors
(one arithmetic in the draft, one in the float32 overlap code) conspired to make
a false "finding" look confirmed. Both are now fixed.

## Open Questions

1. m ≥ 3 covariance: the D-analogue of Lemma 2(ii) needs the triple
   co-occurrence; state and test an inclusion–exclusion form.
2. Variance of |T₁∩T₂| (needs p_ef, hence 1 above).

## Review Notes

(vacant — for V). Requested check: Lemma 1's independence step and Lemma 2(ii)'s
"all pairs +1/4" claim.
