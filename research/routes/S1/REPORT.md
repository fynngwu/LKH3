# S1 — REPORT (Round 6): instance structure

- **Route:** S1 (instance structure)
- **Owner:** s1-features
- **Date:** 2026-12-04
- **Scope:** taxonomy of structure classes, feature extractor, deterministic
  generators, measured 179-row feature table
- **Compute used:** ~35 s of single-core wall clock for the full table, plus
  ~5 min of development/selftest iterations. **No LKH run.** Budget was 30 CPU-min.
- **Records:** F6-S1-001 … F6-S1-014 (14 feature families)

## 0. What was produced

| deliverable | file | state |
|---|---|---|
| feature functions + `FEATURES` registry + CLI + selftest | `tsp/features/extract.py` | done, `--selftest` 95/95 |
| 11 deterministic generators + TSPLIB writer + `--manifest` | `tsp/features/synth.py` | done, `--selftest` 51/51 |
| measurement driver (the one regeneration command) | `research/routes/S1/measure.py` | done, 179 rows in ~35 s |
| taxonomy + separability answer | `research/features/TAXONOMY_ROUND6.md` | done |
| measured table | `research/features/TABLE_ROUND6.md` | done, 179 rows |
| feature-family records | `research/features/F6-S1-001…014-*.md` | done |

**Feature count by cost class** (44 registered): **27 class A** (O(n log n),
< 0.1 s at n = 10 000), **12 class B** (O(n log n) but seconds), **4 class C**
(O(n k), k ≈ 32), **1 class D** (optional, not run over the table: `spec_k_hi`).
Only `geo_n` and the two `xray_*` features do not need coordinates.

## 1. The answer the Lead asked for

> Do the harness's uniform / clustered / grid / mixed families separate on cheap
> (class A) features, and is there a structure class present in TSPLIB but absent
> from the suite?

**Separability `[MEASURED]`.** Yes, all four separate on class A, but only two
features do the work and the separation is ordinal:

* `align_axis_purity` isolates **grid** (4.39–4.71) from every other generated
  family (≤ 2.52);
* `occ_slot_ratio` orders **uniform** (0.993–1.001) > **mixed** (0.922–0.933) >
  **clustered** (0.355–0.688), with gaps that **depend on n** (clustered rises
  from 0.355 at n = 1000 to 0.688 at n = 20000).

A nearest-prototype rule on those three features (plus `dns_nn_cv`) classifies
all 13 generated harness instances correctly (confusion matrix in the taxonomy,
§3.2). **The 100 % is weak evidence** — two instances per family for `mixed`,
two for grid. The stronger evidence is the 45-row synthetic sweep, where the
ranges are disjoint for those four families but **`clustered` overlaps
`hierarchical`** and **`two_far` overlaps `corridor`** on every cheap feature
except `hier_dominant_blob` (0.500 vs 1.000).

**Classes TSPLIB has that the suite lacks `[MEASURED]`:**

1. **Lattice-aligned / boundary-rich** — 57 of the 94 coordinate-bearing TSPLIB
   files have `align_axis_purity > 10` (37 above 30). The suite's grid family
   sits at 4.4–4.7, i.e. in the *lowest band* of the real distribution. This is
   the biggest gap.
2. **Low-occupancy / clustered-looking** — 43 of the 50 files at n ≥ 300 have
   `occ_slot_ratio < 0.75`; the suite over-represents the dispersed end
   (5 uniform at ≈ 1.00).
3. **Entirely absent:** corridor, two-far clusters, hierarchical multi-scale,
   ring, grid-chain (product). Elongated strips are absent from both (largest
   real aspect 2.63 for n > 1000; `ulysses16/22` at 4.05 are n = 16/22).
   Note the reverse asymmetry too: **30 of 94 real TSPLIB files (32 %) have a
   disconnected 5-NN graph**, and among the harness instances only `c1k`/`c5k`
   do — the harness's *uniform*, *grid* and *mixed* families never produce the
   sparse patches that real data has.

## 2. What this means for the specialist-library plan

`[HYP]` The four harness families are separable, so a selector over them is
implementable. But the families are **nearly orthogonal to the structure classes
that offer a decomposition handle** (corridor, two-far, hierarchical, lattice
alignment), and three of those cannot even be labelled from the suite because
the suite contains no instance of them. A "specialist library + selector" tuned
on the harness's four families would be selecting on a partition that omits
every class where a *different* algorithm organisation (DECOMP, MERGE, COARSE)
could pay. The cheap, decisive experiment is in §6 of the taxonomy: measure
whether the best solver per harness family differs across families; if it does
not, the specialist plan has no headroom on this suite regardless of how clean
the classification is.

## 3. Prior work and what this adds

Rounds 1–5 produced feature records for *edge* admission (`F4-RK-*`, `F4-GE-*`)
on dev labels. This route adds **instance-level** structure features and,
critically, a measurement of **where the instances actually sit**, which those
records never had. Nothing here re-opens a closed line; it supplies the
classifier input that a `SELECT` module would need and shows that the current
suite is a biased sample of that input space.

## 4. Claims I could not verify

- `[LIT-UNVERIFIED]` the GridS/regex lattice classification (Bollobás–Brightwell–Janson), the
  Yao kNN-contains-MST result, and the Goldreich–Ron best-pair property. None
  was fetched this session; all are used only as motivation, never as evidence.
- **The taxonomy's solver-module expectations are `[HYP]` throughout** — no LKH
  run was made, by instruction.
- **No claim that any class predicts solver performance.** Nothing in this
  route measures a solver. The separability result is about *descriptions*, not
  about difficulty.
- `[MEASURED]` but **not diagnostically validated**: `uni_ripley_L*` values are
  dominated by `1/r` at these radii and `occ_hole_frac` never fires; both are
  documented as negatives rather than quietly dropped.
- The `hierarchical` class has **no class-A/A∪B separator** (it looks like
  `clustered`); the class-D `spec_k_hi` sweep that could find one was not run.

## 5. Constraints honoured (explicit)

1. **No predictive model is fitted on the frozen test instances**
   (`brd14051, u10k, c10k, g10k, m10k, u50k`). They appear in the table as
   *rows of measurement*, exactly like every other instance. No threshold, rule,
   or parameter in the taxonomy was tuned on them; the class-assignment rule has
   no fitted parameters at all.
2. **No reference optimum and no optimal tour is used** as a feature, label or
   input anywhere. `measure.py` calls `parse_tsplib(path)` without an `optimum`
   argument and never reads `tours/`. The only exact optimum cited anywhere is
   the *analytic* `OPT = 16·s·X` of the grid-chain generator (a property of the
   constructor, checked in `synth --selftest`), not a TSPLIB value.
3. **Memory:** no `n x n` object above n = 5000 (`MATRIX_N_MAX`, enforced in
   code); n = 50 000 extraction peaks at **348 MB** RSS (`/usr/bin/time -v`).
4. **Single process**, `OMP_NUM_THREADS=1`; cKDTree queries use `workers=1`.
5. **No LKH run.**
6. **Every number in `TABLE_ROUND6.md` is regenerable by one command:**
   `OMP_NUM_THREADS=1 .venv/bin/python research/routes/S1/measure.py --all`
   (raw JSON in `research/routes/S1/data/`, git-ignored).

## 6. Bugs found and fixed during the route (kept for the successor)

These are all recorded in `NOTES.md` with the symptom, because each cost real
time and each could recur:

1. `geo_density_std` divided by the diameter after normalisation → constant 0.
2. `a280` and `ali535` contain **coincident points** (1 and 29 duplicates); NaN
   NN vectors poisoned all angular statistics on those instances. Coincident
   rows are now dropped and counted (`dir_dup_frac`).
3. EXPLICIT instances had `geo_n = null`.
4. `hier_half_radius_frac` returned ~1/40 on every family (fixed-radius ball
   too small); replaced by `hier_dominant_blob` (8-NN component mass).
5. **Ripley's L was tested against the wrong expectation** (I expected ≈ 0 for
   Poisson; the estimator returns ≈ 1/r because r ≈ 1e-2 at these n). The code
   was right; the test was wrong.
6. My own **hand-computed fixtures were wrong** in several places (cKDTree
   tie-breaking, Qhull collinear ties), not the code. Fixtures whose true value
   is implementation-defined are now **bands** with a stated reason.
7. `gridchain` at `scale ≥ 2` makes neighbouring blocks overlap (degrees 1 and 2
   appear); the verified construction is `scale = 1` and is now asserted.

## 7. Where a successor should start

1. Run `spec_k_hi` (class D) on the clustered/hierarchical/mixed cells to test
   whether a hierarchy is separable; this is the one class with no separator.
2. Replace `occ_hole_frac` with a class-C α-shape hole count and re-measure.
3. Answer the **only** question that makes this taxonomy operational: do the
   classes predict solver behaviour? That needs LKH runs, so it belongs to a
   later block, and the protocol is in TAXONOMY §6.
