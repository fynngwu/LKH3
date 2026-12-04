# F6-S1-014 — Matrix-only features (explicit instances)

- **Type:** Feature family
- **Route:** S1 (instance structure)
- **Owner:** s1-features
- **Date:** 2026-12-04
- **Generation:** 6
- **Status:** measured (descriptive; no predictive model, no reference optima)
- **Review:** unreviewed
- **Cost class:** `B/C` · **needs coordinates:** `no`
- **Code:** `tsp/features/extract.py` (registry `FEATURES`, names `xray_metric_frac, xray_mst_cv_matrix`)

## Definition

Features for the 17 TSPLIB files that carry only a distance matrix (`EDGE_WEIGHT_TYPE: EXPLICIT`). They have no coordinates, so every geometric feature is null for them; this family is the only structural information available and exists so that those 17 rows are not silently empty.

Members: `xray_metric_frac`, `xray_mst_cv_matrix`.

## Expression

`xray_metric_frac` = fraction of the sampled triangle inequalities satisfied; `xray_mst_cv_matrix` = CV of MST edge lengths taken from the matrix itself.

## Computation

`xray_metric_frac` checks a 400 x 400 leading submatrix (all C(400,2) triples); `xray_mst_cv_matrix` runs `minimum_spanning_tree` on the full n x n matrix and is therefore **refused above n = 5000**.

All geometric inputs are on coordinates normalised by the point-set diameter
(`tsp/features/extract.py: Ctx`), so the values are scale-free.  `k`-nearest
neighbour queries go through `scipy.spatial.cKDTree.query(..., workers=1)` in
`CHUNK = 20000`-row blocks; no `n x n` object is built (n = 50 000 extraction
peaks at 348 MB RSS, `[MEASURED]`).

## Meaning

`[MEASURED]` `xray_metric_frac` = 0.32-1.00 (median 0.76): **several EXPLICIT TSPLIB instances are not metric**, which is relevant because LKH's candidate construction assumes near-metric structure. `xray_mst_cv_matrix` 0.15-0.83.

## Conditions

The triangle check is on a leading submatrix, not the full instance, so a violation late in the file is missed. `xray_mst_cv_matrix` needs the n x n matrix in memory.

## Measured distribution (all 179 rows: 111 TSPLIB + 23 harness + 45 synthetic)

| feature | cost | non-null | null | min | p25 | median | p75 | max |
|---|---|---|---|---|---|---|---|---|
| `xray_metric_frac` | C | 17 | 162 | 0.3214 | 0.5807 | 0.7619 | 1 | 1 |
| `xray_mst_cv_matrix` | B | 17 | 162 | 0.1531 | 0.2394 | 0.3991 | 0.5281 | 0.8251 |

`[MEASURED]` on `research/routes/S1/data/features.json` via
`OMP_NUM_THREADS=1 .venv/bin/python research/routes/S1/measure.py --all` (≈ 33 s, single process).  "null" is the count of rows where the feature is
undefined or refused (no coordinates, or n > 5000 for the guarded families); the
reason is in each row's `_meta.reasons`.

## Complexity

n x n matrix operations: O(n^2) memory, O(n^2 log n) time. Class C for the metric check, B on a 400 x 400 submatrix.

## Negatives / limits

These features are **not comparable** with the geometric features: `xray_mst_cv_matrix` is in matrix units, `mst_cv` is in NN-distance units. Do not merge columns.

## Related

`TABLE_ROUND6` §4 'EXPLICIT' rows; `TAXONOMY_ROUND6` §5.

## Expected solver modules (design only, `[HYP]`)

`CAND`: on non-metric explicit instances the α-nearness and candidate assumptions degrade. Falsified if LKH gains >= 1 % by adding a metricity check and falling back to a safer candidate rule on the non-metric EXPLICIT dev instances.

No LKH run was made for this record. Falsification conditions follow the
taxonomy's §6 protocol.
