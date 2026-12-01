# E-MC-007 — (A)-support under-sampling by LKH seeds: how much of OPT(I) a seed set never touches

- **Type:** Empirical Finding
- **Route:** M-C
- **Owner:** struct-stats (route-mc)
- **Date:** 2026-12-02
- **Status:** numerically-supported — (A) exact, (B) measured for one
  configuration/budget; **scope strictly limited (see §Scope)**
- **Strength:** exact (A) + numerical (B)
- **Provenance:** [ORIGINAL] measurement
- **Review:** addresses a Lead request (own record rather than a paragraph in
  E-MC-005); supersedes and **corrects** the att532 figures there
- **Dependencies:** D-MC-001 ((A)/(B)/(D)); E-MC-003; E-MC-005; E-MC-006 (the
  collinear-family bug that produced the original "96 %" figure)

## The statement

Let **k** independent LKH runs draw tours T₁…T_k ~ (B), and let

  **coverage(k) := E[ #distinct OPT(I) tours hit by k runs ] / m.**

The claim to test: (B) concentrates on a small part of OPT(I), so a
membership-probability score computed from k runs ("appeared in x of k runs")
**systematically understates p_e** for edges that live only in the unsampled
part of OPT(I).

## What was WRONG in the first version (must be read first)

The originally reported figure — "20 seeds reach only 19/512 optima, i.e. up to
**96 % of the (A)-support is never sampled**" — is **VOID**. It was measured on
a family that turned out to be **collinear** (`family_coords("att532", n, ·)`
truncated a 38×14 lattice with `P[:n]`, leaving only the first column; see
E-MC-006 §Correction history). For n collinear points the optimum set is
degenerate and huge (m = 2^(n−3)), which manufactured both the large m and the
tiny coverage. **The 96 % number does not describe a lattice, and must not be
cited.** Raw file quarantined at
`research/routes/MC/artifacts/void/E-MC-005-avsb.COLLINEAR-BUG.json`.

## What survives, measured on correct 2-D instances

Protocol: exact OPT(I) by enumeration; k = 20 independent LKH-3 processes,
`SEED = 1..20`, same EXPLICIT FULL_MATRIX, `MAX_CANDIDATES = 10`,
`TIME_LIMIT = 3 s`, `TRACE_LEVEL = 0`.

| instance | n | m | distinct optima hit in 20 runs | coverage | edges with p_e>0 but q_e=0 | mean \|q_e−p_e\| |
|---|---|---|---|---|---|---|
| 3×3 square lattice | 9 | 8 | 8 | **8/8 = 100 %** | 0 | 0.0347 |
| 4×4 square lattice | 16 | 6 | 5 | **5/6 = 83 %** | 0 | 0.0200 |
| clustered (several) | 6–12 | 1–4 | all m | 100 % | 0 | 0.000–0.030 |
| uniform / convex / circle | 6–12 | 1 | 1 | 100 % | 0 | 0.0000 |

**Result: coverage is high wherever it can be measured at n ≤ 16.** On the
correct instances LKH found 5–8 of 6–8 optima, i.e. 83–100 %, and in no case
produced an edge with q_e = 0 but p_e > 0. Even where one optimum is missed
(4×4, m = 6), no edge of the missed optimum violates q_e > 0: the missed tour's
edges are covered by the other five.

## The one effect that IS real and measured

LKH is **deterministic given the seed** in this regime, and the number of
*distinct* tours equals the number of *distinct optima it can reach* — one tour
per seed, and the same 5 (or 8) tours for every instance seed. So (B) is a
point mass per seed and (D) has exactly min(k, |support of B|) atoms. If
|support of (B)| < m, no number of runs closes the gap; it plateaus. On the
4×4 lattice that plateau is visible: 20 runs, 5 atoms, every instance seed
(D is not "sampling" OPT(I); it is repeatedly hitting a 5-element set).

## Why the original conclusion is nonetheless plausible at large n

The mechanism is real even though my small-n numbers do not show it:

- E-MC-002 (independent, not affected by this bug): at u5k, 8 seeds give
  273/5000 mean symmetric difference — (D) has genuine spread at n = 5000.
- (B) determinism at n ≤ 16 (one tour per seed, identical across instance
  seeds) is itself a **sample of the mechanism**: (D) = support of (B), and if
  that support is small relative to m, coverage plateaus.

So the *shape* of the claim (coverage saturates at |supp(B)|/m < 1) is
supported; the *magnitude* (96 %) is not, and at n ≤ 16 coverage was in fact
83–100 %.

## Scope (explicit limits)

1. **n ≤ 16 only.** No extrapolation to n ≥ 1000 is licensed by these numbers.
2. **One configuration.** MAX_CANDIDATES = 10, TIME_LIMIT = 3 s, LKH-3.0.6
   official binary, one machine. Coverage depends on all of these.
3. **Tie-rich synthetic instances only.** Instances are hand-built lattices with
   exact degeneracies; generic Euclidean instances have m = 1 (E-MC-003), where
   the question is vacuous.
4. **m ≤ 8 measured.** The regime where under-sampling matters is m ≫ k; that
   could not be constructed in 2-D at enumerable n (a 5×5 lattice exceeds
   enumeration reach). So the finding is **"not demonstrated at m ≫ k"**, which
   is weaker than "disproved".
5. **(B) is not shown uniform on its support**; with one tour per seed there is
   no way to test it here.

## Consequence for F2 (membership-probability scoring)

- Using `p̂_e = (#runs containing e)/k` as a membership score is a (D)
  estimator. Its bias has two distinct sources and only the second is
  quantifiable here:
  - *finite-k noise*: O(k^{-1/2}) per edge; at k = 20 and m = 8 the observed
    mean |q−p| was 0.035;
  - *support truncation*: if (B) cannot reach some T ∈ OPT(I), then p̂_e → 0 for
    edges unique to T even as k → ∞. **Directly measured: not at n ≤ 16; the
    plateau phenomenon is present (D has few atoms).**
- Recommendation for F2: report p̂_e with its k, and treat p̂_e = 0 as
  "unobserved", not "impossible" — the distinction is exactly (D) vs (A).

## Evidence

- Raw: `research/routes/MC/artifacts/E-MC-005-avsb.json` (uniform, clustered,
  grid, tie_rich rows, corrected family), `artifacts/E-MC-006-m3.json`.
- Void: `artifacts/void/E-MC-005-avsb.COLLINEAR-BUG.json`.
- Code: `tsp/analysis/struct/mc_avsb.py`; family fix in `mc_ensemble.family_coords`.

## Correction history

- **2026-12-02 (a).** This record supersedes the "up to 96 % of the (A)-support
  is never sampled" paragraph in E-MC-005. That figure came from a **collinear**
  point set (generator bug, E-MC-006 §Correction history) and is withdrawn. The
  measured value on correct 2-D instances is **83–100 % coverage with 20 seeds**,
  i.e. the opposite of the original headline, at the only sizes where m is
  enumerable. E-MC-005 carries a pointer to this record.

## Review Notes

(vacant — for V)
