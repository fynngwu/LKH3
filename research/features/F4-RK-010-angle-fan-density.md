# F4-RK-010 — angle-fan-density

- **Type:** Feature
- **Route:** RK
- **Owner:** rk
- **Date:** 2026-12-02
- **Generation:** 0
- **Status:** measured (dev, offline label study)
- **Review:** unreviewed

## name

`#neighbours of i within +-18 deg of the direction to j (in the k-NN fan)`

## expression

`angle test over i's k-NN list`

## computation

k-NN list + dot products. Implemented in `tsp/routes/r4_rk/src/rkfeatures.py` (`FeatBank.compute`).

## meaning

Angular adjacency in the neighbour fan; small values mean the direction to j is a 'gap' in i's neighbour directions.

## conditions

Euclidean. No reference tour and no model are needed: the feature is a function of
the point set only, so it is legal inside a solver (`AGENTS.md` §4).

## complexity

O(k) per edge. Per-edge cost is asymptotically dominated by a k-d-tree query; a
C implementation for the deployment path has not been written (see HANDOFF).

## data source

coordinates. Rows: `tsp/routes/r4_rk/data/ds_g0_*.npz` (dev, 9 instances, 19,716 rows;
positives = edges of the reference tour, TSPLIB tour where available and an
`lkh-near-optimal` run otherwise; negatives rank-stratified).

## predictive contribution

Single-feature pooled AUC on dev: **0.4961** (rank-stratified negative
sampling, so absolute values are not comparable across feature banks). Pooled
AUC is handled as *intermediate* evidence only; see `X4-RK-001` for why ranking
metrics over tour-edge labels are saturated once a node's both tour edges are in
the list.

## real solver contribution

none measured. Under `E4-RK-001` the admission metric has no headroom at k >= 5, so no
end-to-end contribution can be claimed for this feature as an admission score.
