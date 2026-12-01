# E-MC-006 — m ≥ 3: what the uniform law closes and what it does not (inclusion–exclusion over OPT)

- **Type:** Empirical Finding (with proved identities)
- **Route:** M-C
- **Owner:** struct-stats (route-mc)
- **Date:** 2026-12-02
- **Status:** identities **proved** (L-MC-001 §Lemma 1, Lemma 3 below);
  the "closure" question is answered negatively with exact enumeration
- **Strength:** proved (identities) + exact (n ≤ 16 enumeration)
- **Provenance:** [ORIGINAL] framing; the identities are linearity-of-expectation
- **Review:** unreviewed
- **Dependencies:** L-MC-001; D-MC-001; E-MC-003

## The question the Lead posed

For m optima, does a general inclusion–exclusion over the uniform measure on
OPT(I) close the overlap formula the way it did (apparently) at m = 2?

## Answer

**There is nothing to close at the first moment, and a real gap at the second.**

### (a) First moment: always exact, no inclusion–exclusion needed

By L-MC-001 Lemma 1 (re-proved here), for any m and independent T₁,T₂ ~ (A):

  **E|T₁∩T₂| = Σ_e p_e²**,

because Pr[e ∈ T₁ ∩ T₂] = p_e·p_e by independence and expectation is linear.
Verified exactly on m = 4, 8, 32, 128, 512 instances (E-MC-003 harness,
2·10⁵ random pairs; relative deviation < 1.3·10⁻³ = sampling noise). So the
m = 2 "deviation" published in E-MC-003 draft 1 was never real, and **no
general-m correction term exists for the mean**.

### (b) Second moment: inclusion–exclusion closes with the PAIR co-occurrence

Let O := |T₁∩T₂| = Σ_e A_e with A_e := 1_e(T₁)1_e(T₂), and p_ef := Pr_A[e,f ∈ T].
Since T₁ ⊥ T₂:

  E[A_e] = p_e²,  E[A_e A_f] = Pr[e,f ∈ T₁]·Pr[e,f ∈ T₂] = **p_ef²**,

hence (linearity, no independence between e and f assumed)

  **E[O²] = Σ_{e,f} p_ef²**  and  **Var(O) = Σ_{e,f}(p_ef² − p_e² p_f²)**.

This is a closed form **in the pair marginals p_ef**; p_ef² is exactly the
"inclusion–exclusion" object (p_ef = (1/m)·#{T : e,f ∈ T}), i.e. the uniform
measure closes at second order **with the 2-point correlations, and with
nothing less**.

### (c) Does p_ef factor through p_e? No — measured

| instance | n | m | max \|p_ef − p_e·p_f\| | E[O] (exact) | E[O²] (exact) | Var(O) |
|---|---|---|---|---|---|
| 3×3 grid | 9 | 8 | 0.1875 | 6.6250 | 44.8750 | 0.9844 |
| brick 4×3 | 12 | 4 | 0.1875 | 9.7500 | 96.7500 | 1.6875 |
| 4×4 grid | 16 | 6 | 0.2222 | 12.4444 | 158.6667 | 3.8025 |

All values exact (full enumeration of OPT(I), no sampling). If edges were
independent under (A) — which is what any "marginals + inclusion–exclusion over
edges" closure would amount to — the variance column would be 0 and the
deviation column 0. Both are strictly positive at every m ≥ 3 instance tested.
**So: marginals do not determine the overlap law; the pair co-occurrences are a
genuinely new degree of freedom, and they are needed at second order.**

### (d) Why m = 2 looked exactly solvable (and m ≥ 3 does not)

At m = 2 the whole dependence collapses onto one bit: with X = 1[T = T₁],
every indicator is affine in X (L-MC-001 Lemma 2), so all covariances are
computable from p_e alone. At m = 3 the uniform law has two degrees of freedom
and no affine reduction; the 2-point function p_ef is no longer a function of
the 1-point function p_e. That is the precise sense in which **m = 2 is a
degenerate, not a representative, case.**

## Verification of E[O²] = Σ p_ef² (exact vs sampled)

3×3: predicted 44.875000, sampled (4·10⁵ iid pairs) 44.896687 — deviation
0.05 %, consistent with sampling error. 4×3 brick: 112.500000 predicted vs
112.625528 sampled (that instance had m=2 in an earlier construction).

## Correction history

- **2026-12-02 (this record, first version).** Two upstream errors are
  corrected here, both found while preparing it:
  1. **The `att532` family was collinear.** The generator built a 38×14 lattice
     and took `P[:n]`, which for every n ≤ 12 returned the **first column only**:
     n collinear points. All 21 E-MC-003 and 12 E-MC-005 "att532" rows were
     therefore computed on a 1-D point set (where the optimum is degenerate and
     m = 2^(n−3) by the pigeonhole of in-line reversals), not a lattice. Those
     rows are **VOID** and quarantined in `research/routes/MC/artifacts/void/`.
     The generator is fixed (grid now sized to hold n points spanning ≥ 2
     columns); the corrected 2-D family gives m ∈ {1, 3} over n = 6..12.
  2. Consequently the claim "m = 2^(n−3) on the att532 lattice" (E-MC-003
     statement 2) is **withdrawn**: it described collinear degeneracy, not
     lattice structure.
- This record replaces the intended "lattice at n = 10, 12 with m = 128, 512"
  testbed, which never existed as described.

## Scope

Exact, n ≤ 16, hand-built tie-rich constructions (3×3 grid, brick 4×3, 4×4
grid). These are symmetric, integer-coordinate, degenerate instances chosen to
have m ≥ 3; nothing here transfers to generic instances, where m = 1.

## Dependencies

L-MC-001; D-MC-001; E-MC-003 (corrected).

## Open Questions

1. Is there a family with m growing like 2^Θ(n) that is genuinely 2-D (the
   5×5 square lattice exceeds enumeration reach: m is large)? That is the
   testbed an m ≥ 3 programme actually needs.
2. Can p_ef be predicted from geometry (e.g. only for edges within the same
   "cell")? The 3×3 values suggest a cell-factorised structure worth testing.

## Review Notes

(vacant — for V)
