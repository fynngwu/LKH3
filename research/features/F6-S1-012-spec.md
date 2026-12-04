# F6-S1-012 — Multi-scale cluster counts

- **Type:** Feature family
- **Route:** S1 (instance structure)
- **Owner:** s1-features
- **Date:** 2026-12-04
- **Generation:** 6
- **Status:** measured (descriptive; no predictive model, no reference optima)
- **Review:** unreviewed
- **Cost class:** `D` · **needs coordinates:** `yes`
- **Code:** `tsp/features/extract.py` (registry `FEATURES`, names `spec_k_hi`)

## Definition

Single-linkage cluster counts at fixed radii (a grid approximation of the merge tree). This is the class-D complement to the class-A occupancy statistic and the only feature here that can see a *hierarchy* of clusters.

Members: `spec_k_hi`.

## Expression

`spec_k_hi.comp_r{r}` = number of connected components of the r-neighbourhood graph, for r in {0.005, 0.01, 0.02, 0.04, 0.08, 0.16} of the diameter.

## Computation

`query_ball_point` at each radius (neighbour lists, truncated at 64), then a vectorised union-find over the (n, 64) neighbour table with pointer jumping. **Not run by default;** `--include-d` is required.

All geometric inputs are on coordinates normalised by the point-set diameter
(`tsp/features/extract.py: Ctx`), so the values are scale-free.  `k`-nearest
neighbour queries go through `scipy.spatial.cKDTree.query(..., workers=1)` in
`CHUNK = 20000`-row blocks; no `n x n` object is built (n = 50 000 extraction
peaks at 348 MB RSS, `[MEASURED]`).

## Meaning

**No measured distribution**: the family was deliberately not run over the table (cost D, and the brief says D must be optional). It was exercised only on small fixtures during development; the union-find was rewritten vectorised after a pure-Python version proved far too slow.

## Conditions

Truncation at 64 neighbours breaks the union-find above that density, so components are over-estimated at small r. Six `query_ball_point` passes are expensive at n = 50000.

## Measured distribution (all 179 rows: 111 TSPLIB + 23 harness + 45 synthetic)

| feature | cost | non-null | null | min | p25 | median | p75 | max |
|---|---|---|---|---|---|---|---|---|
| `spec_k_hi` | D | 0 | 179 | — | — | — | — | — |  *(class D, not run: see Negatives)*

`[MEASURED]` on `research/routes/S1/data/features.json` via
`OMP_NUM_THREADS=1 .venv/bin/python research/routes/S1/measure.py --all` (≈ 33 s, single process).  "null" is the count of rows where the feature is
undefined or refused (no coordinates, or n > 5000 for the guarded families); the
reason is in each row's `_meta.reasons`.

## Complexity

The most expensive family by far: six ball queries + union-find, class D.

## Negatives / limits

**Not measured.** No conclusion about the hierarchy of the suite can be drawn from this table. `F6-S1-013` provides the one multi-scale statistic that *was* measured (`hier_gini_knn`).

## Related

`TAXONOMY_ROUND6` §2 (C9 hierarchical) says explicitly that no class-A/A∪B separator was found for hierarchical; this family is the route to one, but it needs to be run before any such claim is made.

## Expected solver modules (design only, `[HYP]`)

`COARSE`, `SUBSOLVE`. A sweep over radii would locate the level at which a decomposition should cut. Falsification requires the family to be measured first.

No LKH run was made for this record. Falsification conditions follow the
taxonomy's §6 protocol.
