# F6-S1-013 — Density contrast and dominant blob

- **Type:** Feature family
- **Route:** S1 (instance structure)
- **Owner:** s1-features
- **Date:** 2026-12-04
- **Generation:** 6
- **Status:** measured (descriptive; no predictive model, no reference optima)
- **Review:** unreviewed
- **Cost class:** `A/B` · **needs coordinates:** `yes`
- **Code:** `tsp/features/extract.py` (registry `FEATURES`, names `hier_gini_knn, hier_dominant_blob`)

## Definition

Local-versus-global density contrast. `hier_gini_knn` asks how uneven the local density is; `hier_dominant_blob` asks what share of the instance the densest connected blob holds.

Members: `hier_gini_knn`, `hier_dominant_blob`.

## Expression

`hier_gini_knn` = Gini coefficient of the 8-NN radius; `hier_dominant_blob` = size of the largest 8-NN connected component among the 32 densest seeds, divided by n.

## Computation

8-NN query (shared) for both; `hier_dominant_blob` additionally builds the 8-NN graph and calls `connected_components` (refused above n = 5000).

All geometric inputs are on coordinates normalised by the point-set diameter
(`tsp/features/extract.py: Ctx`), so the values are scale-free.  `k`-nearest
neighbour queries go through `scipy.spatial.cKDTree.query(..., workers=1)` in
`CHUNK = 20000`-row blocks; no `n x n` object is built (n = 50 000 extraction
peaks at 348 MB RSS, `[MEASURED]`).

## Meaning

`[MEASURED]` **`hier_dominant_blob` = 0.500 for `two_far`** (exactly half: the two blobs are two components) versus **1.000 for every other family**, including `corridor` (the bridge joins them), `clustered` 0.19-0.58 and `hierarchical` 1.000. This is the missing cheap separator for C6 and the reason C6/C7 can be told apart. `hier_gini_knn` = 0.047-0.63 with grid at 0.056 (lowest) and clustered 0.20-0.22.

## Conditions

`hier_dominant_blob` is 1.000 for anything whose 8-NN graph is a single component, which includes almost all dense instances; it is a *blob* detector, not a clustering detector. The earlier version of this feature used a fixed-radius ball and returned ~1/40 for every family; fixed on 2026-12-04 and now fixture-tested.

## Measured distribution (all 179 rows: 111 TSPLIB + 23 harness + 45 synthetic)

| feature | cost | non-null | null | min | p25 | median | p75 | max |
|---|---|---|---|---|---|---|---|---|
| `hier_gini_knn` | A | 162 | 17 | 0.04715 | 0.1098 | 0.1539 | 0.2488 | 0.6264 |
| `hier_dominant_blob` | B | 141 | 38 | 0.07965 | 1 | 1 | 1 | 1 |

`[MEASURED]` on `research/routes/S1/data/features.json` via
`OMP_NUM_THREADS=1 .venv/bin/python research/routes/S1/measure.py --all` (≈ 33 s, single process).  "null" is the count of rows where the feature is
undefined or refused (no coordinates, or n > 5000 for the guarded families); the
reason is in each row's `_meta.reasons`.

## Complexity

8-NN query O(n log n) plus one components call O(n). Class B (the Gini part is A).

## Negatives / limits

**`hierarchical` is not separable from `clustered`** by either member (both 1.000 / 0.20-0.22): a two-level hierarchy looks like one blob at 8-NN resolution. This is a documented gap in the feature set, not a bug.

## Related

`TAXONOMY_ROUND6` §2 C6, C7, C9; `__selftest__` `two_blob`/`four_blob` fixtures.

## Expected solver modules (design only, `[HYP]`)

`DECOMP`, `MERGE`: `hier_dominant_blob = 0.5` is a signal that a 2-way decomposition is exactly right. Falsified if a balanced 2-way split does not beat flat LKH on `two_far` at equal budget.

No LKH run was made for this record. Falsification conditions follow the
taxonomy's §6 protocol.
