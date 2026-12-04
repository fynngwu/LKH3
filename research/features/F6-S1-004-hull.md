# F6-S1-004 — Convexity and depth

- **Type:** Feature family
- **Route:** S1 (instance structure)
- **Owner:** s1-features
- **Date:** 2026-12-04
- **Generation:** 6
- **Status:** measured (descriptive; no predictive model, no reference optima)
- **Review:** unreviewed
- **Cost class:** `A/B` · **needs coordinates:** `yes`
- **Code:** `tsp/features/extract.py` (registry `FEATURES`, names `hull_frac, hull_area_ratio, hull_depth_mean`)

## Definition

Convex-hull and depth statistics: what fraction of the points form the boundary, how much of the bounding box the hull covers, and how deep the interior is measured in local length units. These separate 'frame' instances (points on an outline) from 'bulk' instances.

Members: `hull_frac`, `hull_area_ratio`, `hull_depth_mean`.

## Expression

`hull_frac = |hull vertices| / n`; `hull_area_ratio = hull area / bounding-box area`; `hull_depth_mean = mean(dist to hull polygon / nn_i)`.

## Computation

`scipy.spatial.ConvexHull`; `hull_depth_mean` computes point-to-polygon distances in 4096-row blocks against 256-edge blocks of the hull, O(hull size * n) but with small constants. Class A for the first two, B for the depth.

All geometric inputs are on coordinates normalised by the point-set diameter
(`tsp/features/extract.py: Ctx`), so the values are scale-free.  `k`-nearest
neighbour queries go through `scipy.spatial.cKDTree.query(..., workers=1)` in
`CHUNK = 20000`-row blocks; no `n x n` object is built (n = 50 000 extraction
peaks at 348 MB RSS, `[MEASURED]`).

## Meaning

`[MEASURED]` `hull_frac` median 0.017, packed distribution 0.0001-0.44; `hull_area_ratio` median 0.68. `[MEASURED]` a perfectly square point set has `hull_area_ratio = 1` and `strip` has 0.062, so the ratio detects a rotated or elongated outline directly. The `[LIT-UNVERIFIED]` Poisson expectation E[hull size] ~ c n^(1/3) is used only as the selftest band, never as a feature.

## Conditions

`hull_frac` is n-dependent for curved boundaries (a circle of n points has all n on the hull; a filled disk has O(n^(1/3))) so it must be compared at matched n. Qhull drops one point of each collinear boundary triple and the choice is a tie-break, so lattice fixtures are tested as bands.

## Measured distribution (all 179 rows: 111 TSPLIB + 23 harness + 45 synthetic)

| feature | cost | non-null | null | min | p25 | median | p75 | max |
|---|---|---|---|---|---|---|---|---|
| `hull_frac` | A | 162 | 17 | 0.0001281 | 0.005162 | 0.0171 | 0.0399 | 0.4375 |
| `hull_area_ratio` | A | 162 | 17 | 0.06157 | 0.4773 | 0.6824 | 0.8932 | 1 |
| `hull_depth_mean` | B | 162 | 17 | 1.091 | 5.621 | 14.25 | 33.42 | 145.5 |

`[MEASURED]` on `research/routes/S1/data/features.json` via
`OMP_NUM_THREADS=1 .venv/bin/python research/routes/S1/measure.py --all` (≈ 33 s, single process).  "null" is the count of rows where the feature is
undefined or refused (no coordinates, or n > 5000 for the guarded families); the
reason is in each row's `_meta.reasons`.

## Complexity

ConvexHull is O(n log n) for the hull; the depth term is O(n * hull_size) with hull_size typically << n. Class A / B.

## Negatives / limits

`hull_depth_mean` is the slowest class-B feature in the set at large n (0.09 s at n = 50000) and can be omitted from a lite profile. The Qhull tie-break makes `hull_frac` differ by up to 1/n between scipy versions; do not compare absolute values across versions.

## Related

`Table_ROUND6` §4 class C8 (boundary / lattice-aligned) uses this family as its rationale; `align_axis_purity` remains the operational separator.

## Expected solver modules (design only, `[HYP]`)

`INIT`, `LOCAL`: instances with a dominant outline are where a boundary-following construction is competitive. Falsified if a boundary-following start tour is no better than nearest-neighbour on `boundary_rich` at equal budget.

No LKH run was made for this record. Falsification conditions follow the
taxonomy's §6 protocol.
