# F4-RK-004 — knn-rank-max

- **Type:** Feature
- **Route:** RK
- **Owner:** rk
- **Date:** 2026-12-02
- **Generation:** 0
- **Status:** measured (dev, offline label study)
- **Review:** unreviewed

## name

`max(rank_i(j), rank_j(i))`

## expression

`as F4-RK-003`

## computation

as F4-RK-003. Implemented in `tsp/routes/r4_rk/src/rkfeatures.py` (`FeatBank.compute`).

## meaning

The larger directed rank: high values flag the 'bridge' edges that E-MC-001 found concentrated on clustered instances.

## conditions

as F4-RK-003. No reference tour and no model are needed: the feature is a function of
the point set only, so it is legal inside a solver (`AGENTS.md` §4).

## complexity

as F4-RK-003. Per-edge cost is asymptotically dominated by a k-d-tree query; a
C implementation for the deployment path has not been written (see HANDOFF).

## data source

coordinates. Rows: `tsp/routes/r4_rk/data/ds_g0_*.npz` (dev, 9 instances, 19,716 rows;
positives = edges of the reference tour, TSPLIB tour where available and an
`lkh-near-optimal` run otherwise; negatives rank-stratified).

## predictive contribution

Single-feature pooled AUC on dev: **0.1333** (rank-stratified negative
sampling, so absolute values are not comparable across feature banks). Pooled
AUC is handled as *intermediate* evidence only; see `X4-RK-001` for why ranking
metrics over tour-edge labels are saturated once a node's both tour edges are in
the list.

## real solver contribution

none measured. Under `E4-RK-001` the admission metric has no headroom at k >= 5, so no
end-to-end contribution can be claimed for this feature as an admission score.
