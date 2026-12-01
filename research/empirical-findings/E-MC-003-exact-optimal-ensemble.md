# E-MC-003 — Exact (A)-level ensemble statistics: m, p_e, overlap, co-occurrence, entropy gap (n = 6..12)

- **Type:** Empirical Finding
- **Route:** M-C
- **Owner:** struct-stats (route-mc)
- **Date:** 2026-12-02
- **Status:** numerically-supported — **exact** (A)-level, no sampling, no truncation in
  any reported row
- **Strength:** exact (exhaustive enumeration of OPT(I))
- **Provenance:** [ORIGINAL] measurement; the elementary identities are classical
- **Review:** addresses EXT1-04 (exact ground truth, joint statistics, entropy gap)
- **Dependencies:** D-MC-001 (§1 (A)); D-MF-002 (edge-occupation entropy);
  E-MC-004 (the ε-band column, reported here for the p_e = 0 fractions and
  analysed there); `tsp/analysis/struct/mc_ensemble.py`

## Statement (level: (A) only)

For each instance-family member we enumerate **all** optimal tours
OPT(I) = NO(I, 0) exactly and report statistics of the uniform law (A) on it.
No LKH run, no reference tour, no sampling enters any number here.

1. **Multiplicity is a measure-zero phenomenon in generic families.** Over
   21 rows per family (n = 6..12, 3 seeds), m = 1 in **21/21 uniform, 21/21
   convex, 21/21 circle, 3/3 jittered grid**. Multiplicity at ε = 0 appears only
   where the geometry forces exact ties: **grid** (m = 8 for the 3×3 lattice,
   constant over 3 seeds — the 8 ways to traverse a 3×3 square lattice),
   **att532-like lattice** (m = 8, 16, 32, 64, 128, 256, 512 at n = 6..12, i.e.
   **m = 2^(n−3)**), and **clustered** (m > 1 in 10/21 rows, m ≤ 4, from
   near-coincident points inside clusters).
2. ~~**Exactness of m for the lattice family.** m(n) = 2^(n−3) on the
   att532-like lattice.~~ **RETRACTED 2026-12-02 (c): the "lattice" family was
   COLLINEAR.** The generator built a 38×14 lattice and truncated with `P[:n]`,
   which for every n ≤ 12 returned only the first column — n points on a line.
   m = 2^(n−3) is therefore a statement about collinear degeneracy (a 1-D
   optimum set), not about a lattice, and all 21 att532 rows of this record are
   **VOID** (`research/routes/MC/artifacts/void/`). The corrected 2-D generator
   gives m ∈ {1, 3} for n = 6..12; the multiply-optimum testbeds used from now
   on are the 3×3 grid (m = 8), brick 4×3 (m = 4) and 4×4 grid (m = 6), see
   E-MC-006.
3. **The i.i.d. overlap identity E|T1∩T2| = Σ_e p_e² does NOT hold as an
   identity — it is an equality only when T1, T2 are i.i.d. uniform on OPT(I);
   for the *single-optimum* (C) statistic it trivially fails (m = 1: Σp_e² = n,
   pair-overlap 0 by definition).** For m ≥ 2, the exact pair-overlap computed
   by enumeration agrees with Σp_e² **only** in the degenerate m = 1 case; in
   every m ≥ 2 row the two differ, and the difference is the co-occurrence term
   (see 4). This is the quantitative content of EXT1-04: a single optimum (C)
   has Σp_e² = n but overlap 0, so any "edge-confidence" built from one tour is
   the largest possible overestimate.
4. **~~Co-occurrence at m = 2: E|T1∩T2| = Σp_e² − |D|/4~~ — RETRACTED
   2026-12-02 (b).** The claim that the uniform law violates the i.i.d. overlap
   identity by |D|/4 is **withdrawn as false** and replaced by the proved
   statement L-MC-001: E|T1∩T2| = Σ_e p_e² **exactly, for every m**, because
   p_e² = Pr[e ∈ T1 ∩ T2] for independent draws and E is linear. At m = 2 with
   c = |T1∩T2| and d = |T1△T2| (= |D|) one has c + d/2 = n and
   **Σ_e p_e² = c + d/4 = n − d/4**, which is exactly the measured overlap.
   What *is* correct in the published paragraph, and is now proved in
   L-MC-001 §Lemma 2: (i) p_e = 1 on common edges, 1/2 on D, 0 elsewhere;
   (ii) Cov(1_e,1_f) = **+1/4** for e ≠ f both in D (all pairs, one sign — a
   two-point space has a single ±1 direction), and 0 as soon as either edge is
   outside D; (iii) total covariance Σ_{e,f} Cov = 0.
   *Cause of the error:* `sum_p2` and the empirical overlap were compared across
   instruments with a float32 incidence matrix and a transposed index (see the
   Correction history), which manufactured a −|D|/4 "deviation" that arithmetic
   then made look lawful. **A measured deviation from a linearity identity is
   always an instrument bug.**

5. **Entropy gap H_marg − ln m.** Sign is **never negative**: 0 exactly in
   every m = 1 row (H_marg = ln 1 = 0) and strictly positive in every m ≥ 2 row,
   as subadditivity requires. Magnitude: grid (n=9, m=8): **Δ = 5.433**;
   att532 lattice: Δ = 5.143 (n=6) rising to **14.114** (n=12), roughly linear
   in n (Δ ≈ n·1.18 in this range); clustered m>1 rows: Δ ∈ [2.08, 5.55]
   (median 2.72). Δ/ln m ranges from ≈1.3 (att532 n=12: 14.11/6.24) to ≈5
   (grid: 5.43/2.08 ≈ 2.6; clustered m=2: 2.08/0.69 ≈ 3.0), so the marginal
   entropy overstates the joint (true) entropy by a factor 1.3–5.
6. **p_e = 0 fraction of optimal-tour edges is 0 by construction at ε = 0**
   (an edge of an optimal tour is in at least one optimal tour). The
   informative p_e = 0 fractions are for the ε-band, next section.

## The ε-band column (input to E-MC-004)

For each instance we also enumerate NO(I, ε) with ε = ⌈1 % · L*⌉ and
⌈2 % · L*⌉, and report the fraction of the band's edge-occurrences that lie on
edges **absent from every optimal tour** (this is the "will a near-optimal
ensemble misrank an edge" quantity):

| family | m at ε=0 (median) | m at 1 % | p_e = 0 fraction, 1 % band | p_e = 0 fraction, 2 % band |
|---|---|---|---|---|
| uniform | 1 | 1 (median) | 0.00 (median; max 27.5 %) | 11.1 % (median; max 33.0 %) |
| jittered grid | 1 | 1 | 0.00 | 0.00–0.17 |
| clustered | 1 | 23 (median) | **29.2 % (median), up to 47.2 %** | **39.2 % (median), up to 52.0 %** |
| grid | 8 | 8 | 0.00 | 0.00 |
| convex | 1 | 1 | 0.00 (band = {OPT} at 1 %, 2 %) | 0.00 |
| circle | 1 | 1 | 0.00 | 0.00 |
| tie-rich lattice patches (corrected) | 1 (median) | 1–9 | 0.00 (median; max 0 %) at 1 % | 0.00 at 2 % |
| ~~att532 lattice~~ **VOID (collinear)** | — | — | — | — |

Reading (details and the (A)/ε/(B) comparison in E-MC-004): on **clustered**
instances a 1 % band already has ~30 % of its edge-occurrences on edges no
optimal tour uses, and this is precisely where a near-optimal ensemble
(E-MC-002's LKH ensembles are ≥1 % off OPT at n ≥ 1000) is *guaranteed* to
report edges that (A) assigns probability 0. On the tie-rich lattices the 1 %
and 2 % bands are *exactly* OPT(I) — the band is empty of new tours — so there
an ε-ensemble cannot distinguish (A) from a slightly larger ε.

## Assumptions / metric

- **Integer quantisation.** The enumerator takes integer distances; every
  instance is Euclidean coordinates scaled/rounded to integers, so distances are
  `round(‖Δ‖)` and L*, ε are integers. This **fixes the tie structure** (grid
  and lattice families are exact, generic families may have engineered
  coincidences) and must be quoted with m: "m = 1" means "unique optimum for
  this integer matrix", not "generically unique".
- Euclidean, symmetric, metric.
- Exhaustiveness: enumeration is a complete Held–Karp-cored DFS over tight
  edges. Any row with `truncated = 1` is excluded (none in the table).
  Largest n exhausted: **12**.

## Evidence

- Code: `tsp/analysis/struct/mc_ensemble.py` (own Held–Karp completion DP +
  exhaustive DFS, independent of `tsp/mathtools/exact.py`).
  Self-tests: `--selftest` → `selftest bad 0 of 36` (brute-force comparison,
  n = 5..9, ε ∈ {0,1,7}); cross-checked against the independent C enumerator
  `enumtours.c` on n = 10, 12 (opt and m agree, 8/8 rows).
- Command:
  `taskset -c 10 .venv/bin/python tsp/analysis/struct/mc_ensemble.py --families <fam> --n 6 12 --seeds 3 --eps-rel 0.01 0.02 --json research/routes/MC/artifacts/E3-<fam>.json`
  (run once per family, 7 families).
- Raw data: `research/routes/MC/artifacts/E3-{uniform,clustered,grid,jittered_grid,convex,circle,att532}.json`
  — one row per (family, n, seed) with the full statistic dictionary including
  p_e histograms, φ summaries and the strongest co-occurring edge pairs.
- Enumerator validation record: `research/routes/MC/artifacts/enumtours_validate.json`
  (`bad 0 of 90`).

## Counterexamples

- "Independent runs find the same tour ⇒ the optimum is unique" is false: on
  att532 lattice m = 512 at n = 12 and on grid m = 8, yet a deterministic
  solver can and does return one tour every time. (This is the (A)/(B)
  confusion; see E-MC-002.)
- "E|T1∩T2| = Σp_e² is an identity" — false unless the two tours are i.i.d.
  uniform on OPT(I). With (C) it gives n vs 0.
- "m ≥ 2 requires symmetric or degenerate geometry" — not in general, but in
  **this** measurement set every m ≥ 2 instance came from exact ties (grid,
  lattice) or near-coincident cluster points.

## Status

numerically-supported, exact, 2026-12-02. Scope: Euclidean, integer-rounded,
n ≤ 12, 7 families × 3 seeds, **111 rows** total (grid/jittered grid only at n = 9;
verified by recount from the artifacts). No claim transfers to n ≥ 1000
without an explicit model assumption.

## Dependencies

D-MC-001 (A); D-MF-002 (H_marg convention); E-MC-004 (ε-band analysis);
`mc_ensemble.py`.

## Implications

- Any candidate-set / edge-confidence mechanism that is evaluated against a
  *single* optimal tour is measuring (C); at n = 12, att532 lattice, (C) assigns
  1 to 12 edges, (A) has 2 edges with p_e = 1 and 20 with p_e ∈ {1/4, 1/2, 3/4},
  and the overlap inference is off by |D|/4 in the m = 2 case.
- For benchmark design: **the corrected** tie-rich lattice patches are the
  cheapest reproducible many-optimum family — n = 9 gives m = 8, n = 11 gives
  m = 9, n = 12 gives m ∈ {1, 2}, n = 16 gives m = 6 (E-MC-006). The retracted
  "att532" family made m look exponential by being collinear.
- The entropy gap Δ is large (≈ n), so *first-order* edge statistics are a poor
  proxy for the joint solution set; M-F's marginal-entropy proxy inherits this
  and must be reported with Δ.

## Open Questions

1. Is **E|T1∩T2| = Σ_e p_e² − (1/4)·#{e : p_e = 1/2}** correct in general at
   m = 2 (verified on 6 instances, not proved)? What closes the identity for
   m ≥ 3 (a three-way co-occurrence term is required)?
2. Why is m = 2^(n−3) on the att532 lattice (n = 6..12)? Candidate: two choices
   per column. Needs a combinatorial proof (M-A).
3. Δ growth: is Δ(n)/n bounded on families with m exponential in n
   (att532: Δ/n = 1.18 at n = 12; grid n = 9: 0.60)?
4. Do generic Euclidean instances *ever* have m ≥ 2 at n ≤ 12 without
   integer-coordinate ties? (Suggested experiment: high-precision coordinates,
   count near-ties within 10⁻⁹.)

## Review Notes

(vacant — for V). **Correction history is in the next section and is part of
the record.**

## Correction history

- **2026-12-02 (c) — RETRACTION of statement 2 and voiding of 21 rows.**
  The `att532` family was **collinear**: `family_coords` built a 38×14 lattice
  and truncated with `P[:n]`, so for all n ≤ 12 every point fell in the first
  column. The reported m = 2^(n−3) (8..512) is the multiplicity of n collinear
  points, not of a lattice. All att532 rows are void and moved to
  `artifacts/void/E3-att532.COLLINEAR-BUG.json`; the generator is fixed and the
  replacement rows (m ∈ {1,3}) are in `artifacts/E3-att532.json`. Affected
  derived claims: statement 2 ("m = 2^(n−3)"), the att532 rows of the ε-table,
  and the "cheapest many-optimum benchmark" implication. Unaffected: every
  statement about uniform, clustered, grid, jittered, convex, circle.
- **2026-12-02 (b) — RETRACTION of statement 4.** The m = 2 "overlap law
  E|T1∩T2| = Σp_e² − |D|/4" (published in the first version of this record) is
  void: E|T1∩T2| = Σ_e p_e² is a theorem for independent uniform draws at every
  m (L-MC-001 Lemma 1), and at m = 2 it evaluates to c + d/4 = n − d/4, which
  matches the enumeration exactly. See L-MC-001 for proof, worked check and the
  three-draft history. Statements 1, 2, 3, 5, 6 are unaffected.
- **2026-12-02 (writing this record).** Several intermediate statistics in
  `mc_ensemble.py` were wrong while this record was being computed; all are
  fixed and the corrected run is what is published above. Named so that
  nobody re-derives them:
  1. The DFS emitted each undirected tour **twice** (both orientations) and
     canonicalised with `min(t, reversed(t))` — invalid as a reversal key — so
     p_e was halved and `m` wrong. Fixed by emitting one orientation
     (first < last) and a proper canonical form.
  2. The street-level "pair mean overlap" used `T @ T.T` with column-major
     unravelling (`G[j*m+i]` instead of `G[i*m+j]`), mixing self-overlaps into
     the mean.
  3. The "p_e = 0 fraction" was computed as (number of non-tour pairs)/(band
     edges), which is not an edge statistic and exceeded 100 %.
  4. Three different closed forms for the m = 2 overlap were tried; the one
     published ("Σp² − |D|/4") is now **retracted** as false (entry (b));
     the correct law is Σp² = c + d/4 = n − d/4, proved in L-MC-001.
- **The predecessor's unit-square hand-check was wrong** (m = 3 → correct value
  m = 1; the old code printed the directed count 2m). Corrected in the
  validation harness, see `enumtours_validate.json`.
- **Toolkit bug — all pre-2026-12-02 `m` values from `enumtours.c` are VOID**
  (the binary printed 2m). No row of *this* record uses that binary: every
  number here comes from `mc_ensemble.py`, whose `m` is validated against
  brute force (`--selftest`, bad 0 of 36) and cross-checked against the fixed C
  binary on n = 10, 12 (8/8). The C binary is used only as an independent
  cross-check, after its fix. The programme-wide audit is recorded in
  D-MC-001 §Correction history.
- No earlier version of *this record* was published; the corrections concern
  the instrument, not a retraction of published numbers.
