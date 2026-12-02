# F4-RK-013 — local-eccentricity

- **Type:** Feature
- **Route:** RK
- **Owner:** rk
- **Date:** 2026-12-02
- **Generation:** 1
- **Status:** measured (dev, offline label study)
- **Review:** unreviewed

## name

`max radius / mean radius of the endpoint's 10-NN cloud, summed over the two endpoints`

## expression

`one k-d tree query per node`

## computation

k-NN list. Implemented in `tsp/routes/r4_rk/src/rkfeatures.py` (`FeatBank.compute`).

## meaning

Local eccentricity: whether the endpoint sits at the border of its neighbourhood. A near-null feature (AUC 0.496); kept as a generation-1 control.

## conditions

Euclidean. No reference tour and no model are needed: the feature is a function of
the point set only, so it is legal inside a solver (`AGENTS.md` §4).

## complexity

O(k) per node. Per-edge cost is asymptotically dominated by a k-d-tree query; a
C implementation for the deployment path has not been written (see HANDOFF).

## data source

coordinates. Rows: `tsp/routes/r4_rk/data/ds_g0_*.npz` (dev, 9 instances, 19,716 rows;
positives = edges of the reference tour, TSPLIB tour where available and an
`lkh-near-optimal` run otherwise; negatives rank-stratified).

## predictive contribution

Single-feature pooled AUC on dev: **0.4960** (rank-stratified negative
sampling, so absolute values are not comparable across feature banks). Pooled
AUC is handled as *intermediate* evidence only; see `X4-RK-001` for why ranking
metrics over tour-edge labels are saturated once a node's both tour edges are in
the list.

## real solver contribution

none measured. Under `E4-RK-001` the admission metric has no headroom at k >= 5, so no
end-to-end contribution can be claimed for this feature as an admission score.
