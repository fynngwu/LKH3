# F6-S1-011 — Best-pair and candidate-edge statistics

- **Type:** Feature family
- **Route:** S1 (instance structure)
- **Owner:** s1-features
- **Date:** 2026-12-04
- **Generation:** 6
- **Status:** measured (descriptive; no predictive model, no reference optima)
- **Review:** unreviewed
- **Cost class:** `C` · **needs coordinates:** `yes`
- **Code:** `tsp/features/extract.py` (registry `FEATURES`, names `cand_bp_ratio, cand_frac_knn, cand_overlap10`)

## Definition

Cheap statistics of the *candidate-edge* structure that an LKH-style solver would build: how often a node's best pair (nearest point in a different direction) is much closer than its nearest neighbour, what fraction of the 10-NN edges are Gabriel edges, and how isotropic the local NN ball is.

Members: `cand_bp_ratio`, `cand_frac_knn`, `cand_overlap10`.

## Expression

`cand_bp_ratio` = fraction of nodes with `best_pair < 1.25 nn_i`; `cand_frac_knn` = fraction of 10-NN edges that are Gabriel (empty lune) tested inside the 32-NN ball; `cand_overlap10` = fraction of the 10-NN inside a ball of 2.5 radii.

## Computation

Chunked 32-NN queries, 4096 rows at a time; per-node loops over K = 32 in numpy. k ~ 32 as the brief specifies. Class C.

All geometric inputs are on coordinates normalised by the point-set diameter
(`tsp/features/extract.py: Ctx`), so the values are scale-free.  `k`-nearest
neighbour queries go through `scipy.spatial.cKDTree.query(..., workers=1)` in
`CHUNK = 20000`-row blocks; no `n x n` object is built (n = 50 000 extraction
peaks at 348 MB RSS, `[MEASURED]`).

## Meaning

`[MEASURED]` `cand_bp_ratio` = 0.771 on `g1k` (lattice: the best pair is almost always a near neighbour at a different angle) vs 0.26-0.29 on `u1k`/`c1k`/`m5k`; median 0.285 over the table. `cand_overlap10` 0.21-1.00.

## Conditions

The Gabriel test is restricted to the 32-NN ball, so a point just outside it is invisible and `cand_frac_knn` is an over-estimate in dense patches. The threshold 1.25 and the 30-degree direction cone are conventions, not derived.

## Measured distribution (all 179 rows: 111 TSPLIB + 23 harness + 45 synthetic)

| feature | cost | non-null | null | min | p25 | median | p75 | max |
|---|---|---|---|---|---|---|---|---|
| `cand_bp_ratio` | C | 162 | 17 | 0.0303 | 0.2588 | 0.2849 | 0.4034 | 1 |
| `cand_frac_knn` | C | 162 | 17 | 0.1187 | 0.2005 | 0.2113 | 0.2459 | 0.652 |
| `cand_overlap10` | C | 162 | 17 | 0.2143 | 0.4151 | 0.4483 | 0.6154 | 0.9977 |

`[MEASURED]` on `research/routes/S1/data/features.json` via
`OMP_NUM_THREADS=1 .venv/bin/python research/routes/S1/measure.py --all` (≈ 33 s, single process).  "null" is the count of rows where the feature is
undefined or refused (no coordinates, or n > 5000 for the guarded families); the
reason is in each row's `_meta.reasons`.

## Complexity

32-NN query plus an O(n K^2) loop in numpy: 0.24 s at n = 50000. Class C.

## Negatives / limits

`cand_frac_knn` is the slowest of the three and the least discriminating (0.12-0.65 range with almost all mass 0.20-0.25). `cand_bp_ratio`'s threshold is arbitrary; a different threshold changes the value without changing the ordering.

## Related

`TAXONOMY_ROUND6` §6 (`CAND` module hypotheses). The best-pair notion is `[LIT-UNVERIFIED]` Goldreich-Ron-style; no source was fetched.

## Expected solver modules (design only, `[HYP]`)

`CAND`: `cand_bp_ratio` close to 1 means every node has a 'second option' of similar length, which is where candidate sets need more than 8 edges. Falsified if a candidate set of size 8 differs from one of size 32 in final quality by < 0.1 % on `g*` instances.

No LKH run was made for this record. Falsification conditions follow the
taxonomy's §6 protocol.
