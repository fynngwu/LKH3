# F4-RK-001 — d-over-nn

- **Type:** Feature
- **Route:** RK
- **Owner:** rk
- **Date:** 2026-12-02
- **Generation:** 0
- **Status:** measured (dev, offline label study)
- **Review:** unreviewed

## name

`d_ij / ((nn_i + nn_j)/2)`

## expression

`distance to the nearest neighbour of i plus that of j, halved`

## computation

Euclidean k-d tree (scipy), one pass. Implemented in `tsp/routes/r4_rk/src/rkfeatures.py` (`FeatBank.compute`).

## meaning

Length of the edge in units of the local point density at its endpoints. An edge that is long compared with how tightly its endpoints are packed is a bridge and rarely on a tour.

## conditions

EUC-style coordinates; scale-free by construction. No reference tour and no model are needed: the feature is a function of
the point set only, so it is legal inside a solver (`AGENTS.md` §4).

## complexity

O(log n) per edge after one O(n log n) build. Per-edge cost is asymptotically dominated by a k-d-tree query; a
C implementation for the deployment path has not been written (see HANDOFF).

## data source

coordinates. Rows: `tsp/routes/r4_rk/data/ds_g0_*.npz` (dev, 9 instances, 19,716 rows;
positives = edges of the reference tour, TSPLIB tour where available and an
`lkh-near-optimal` run otherwise; negatives rank-stratified).

## predictive contribution

Single-feature pooled AUC on dev: **0.1463** (rank-stratified negative
sampling, so absolute values are not comparable across feature banks). Pooled
AUC is handled as *intermediate* evidence only; see `X4-RK-001` for why ranking
metrics over tour-edge labels are saturated once a node's both tour edges are in
the list.

## real solver contribution

none measured (E4-RK-001: no admission headroom). Under `E4-RK-001` the admission metric has no headroom at k >= 5, so no
end-to-end contribution can be claimed for this feature as an admission score.
