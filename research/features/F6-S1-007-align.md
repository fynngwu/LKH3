# F6-S1-007 — Lattice alignment and spacing

- **Type:** Feature family
- **Route:** S1 (instance structure)
- **Owner:** s1-features
- **Date:** 2026-12-04
- **Generation:** 6
- **Status:** measured (descriptive; no predictive model, no reference optima)
- **Review:** unreviewed
- **Cost class:** `A` · **needs coordinates:** `yes`
- **Code:** `tsp/features/extract.py` (registry `FEATURES`, names `align_axis_purity, align_mode_frac, align_spacing_ratio, align_hit`)

## Definition

Whether the nearest-neighbour edges point along a small number of directions and whether their lengths cluster around one spacing. This is the cheap replacement for the regex-based GridS lattice test `[LIT-UNVERIFIED]` Bollobas-Brightwell-Janson, which is class D.

Members: `align_axis_purity`, `align_mode_frac`, `align_spacing_ratio`, `align_hit`.

## Expression

`align_axis_purity` = 72 * max mass of a 2.5-degree orientation histogram of the NN vectors (72 bins over [0,90)); = 1 for isotropic, = 72 for a perfect lattice; `align_mode_frac` = fraction of NN distances within 5 % of the modal spacing; `align_spacing_ratio` = modal/median NN distance; `align_hit` = occupied/Poisson-expected slots at the lattice-scaled resolution `d = 1/mean(nn)`.

## Computation

One kNN pass (shared with F6-S1-003), one 72-bin histogram over `atan2` modulo 90 degrees, and one 60-bin histogram of NN distances. O(n).

All geometric inputs are on coordinates normalised by the point-set diameter
(`tsp/features/extract.py: Ctx`), so the values are scale-free.  `k`-nearest
neighbour queries go through `scipy.spatial.cKDTree.query(..., workers=1)` in
`CHUNK = 20000`-row blocks; no `n x n` object is built (n = 50 000 extraction
peaks at 348 MB RSS, `[MEASURED]`).

## Meaning

`[MEASURED]` **`align_axis_purity` is the grid separator**: `g1k` 4.39, `g10k` 4.71, synth grid 3.69-4.50, `gridchain` 72.0, `boundary_rich` 29-31; every non-lattice family 1.09-2.6. Over the 50 TSPLIB instances at n >= 300 the median is 34.4 and **29 exceed 30**, while the suite's grids sit at 4.4-4.7. `align_mode_frac` 0.29-0.32 (grid) vs <= 0.08 (rest).

## Conditions

The orientation histogram is undefined for a point set where all NN vectors coincide (a perfect lattice of >= 3 points); the value is then 72 exactly, which is the correct limit. `align_spacing_ratio` is 1 by construction unless the distribution is bimodal.

## Measured distribution (all 179 rows: 111 TSPLIB + 23 harness + 45 synthetic)

| feature | cost | non-null | null | min | p25 | median | p75 | max |
|---|---|---|---|---|---|---|---|---|
| `align_axis_purity` | A | 162 | 17 | 1.087 | 2.088 | 6.149 | 40.24 | 72 |
| `align_mode_frac` | A | 162 | 17 | 0 | 0.06025 | 0.1106 | 0.3498 | 1 |
| `align_spacing_ratio` | A | 162 | 17 | 0.1354 | 0.6488 | 0.8961 | 1.025 | 1.269 |
| `align_hit` | A | 162 | 17 | 0.4928 | 0.8605 | 0.9196 | 1.007 | 1.582 |

`[MEASURED]` on `research/routes/S1/data/features.json` via
`OMP_NUM_THREADS=1 .venv/bin/python research/routes/S1/measure.py --all` (≈ 33 s, single process).  "null" is the count of rows where the feature is
undefined or refused (no coordinates, or n > 5000 for the guarded families); the
reason is in each row's `_meta.reasons`.

## Complexity

One kNN pass plus one histogram, O(n). Class A.

## Negatives / limits

The GridS *regex* test is not implemented; `align_axis_purity` + `align_hit` are the cheap surrogate and the two agree on the lattice families but **can disagree on boundary-rich sets** (purity 29-31 with occupancy 1.02). A high purity therefore means 'lattice-aligned NN edges', not 'a grid instance'.

## Related

`TAXONOMY_ROUND6` §3.3 (grid vs everything), §4 (the class TSPLIB has and the suite lacks).

## Expected solver modules (design only, `[HYP]`)

`CAND` (tie structure), `LOCAL`: on lattice-aligned instances many candidate edges have exactly equal length, so tie-breaking becomes a real decision. Falsified if tie-breaking by candidate index vs by length changes solution quality by > 0.1 % on `pcb*`/`d*` dev instances.

No LKH run was made for this record. Falsification conditions follow the
taxonomy's §6 protocol.
