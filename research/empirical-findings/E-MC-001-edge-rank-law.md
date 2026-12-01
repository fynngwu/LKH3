# E-MC-001 — Edge-rank law of near-optimal tours

- **Type:** Empirical Finding
- **Route:** M-C
- **Owner:** struct-stats
- **Date:** 2026-12-01
- **Status:** numerically-supported
- **Strength:** numerical
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** D-MC-001 (edge rank definition)

## Statement

For the verified best tour of each of 10 dev instances (n = 101 … 5000; uniform,
clustered, jittered-grid and real TSPLIB families), with integer TSPLIB
distances and deterministic lexicographic tie-breaking, the fractions of tour
edges with

  minrank ≤ 0 : **0.564–0.591** (all 10 instances),
  minrank ≤ 1 : 0.819–0.877,
  minrank ≤ 2 : 0.913–1.000,
  maxrank ≤ 5 : 0.897–1.000,
  maxrank ≤ 10: 0.956–1.000,

where minrank/maxrank are the smaller/larger of the two directed NN ranks of an
edge. The fraction with minrank ≤ 0 is essentially instance-independent
(uniform, clustered, grid, TSPLIB all in a 0.027-wide band). Rare high-rank
"bridge" edges exist exactly on clustered/real instances (maxrank up to 268 at
c1k, 89 at c5k, 71 at pr1002), so 5-NN candidate sets structurally miss 4–14% of
tour edges there, while on the jittered grid g1k the 5-NN set contains every
tour edge (maxrank ≤ 5 = 1.000).

## Assumptions

Euclidean TSPLIB instances (EUC_2D shown; types ATT/CEIL_2D not analysed);
distances rounded to integers (ties exist: 21–68% of edges have a tied distance
on eil101/pr1002/pr2392/pcb3038/fnl4461); tours are *near-optimal* (converged
LKH best of 8–10 seeds), not proven optimal except eil101 (629) and pr1002
(259045), which match published optima; rank ties broken by node id.

## Motivation

Quantifies which edges a near-optimal tour can use, i.e. the support of any
candidate/pruning mechanism; explains why fixed-k NN candidate sets are lossy on
clustered data and why edge-rank is a usable pruning feature.

## Derivation

Definition-driven statistics; no model. `minrank` is a local-geometry statistic
computable in O(n log n) with a kd-tree; reported via `graphs.knn_ranks`.

## Evidence

Artifact `/tmp/r3/edge_rank_summary.json` (produced from `/tmp/r3/tours/<inst>/
seed*.tour`, all tours re-verified with `tspio.tour_length`).
Code: `tsp/analysis/struct/graphs.py: knn_ranks`, driver snippet in
`research/notes/mc-prob.md` §0. Table reproduced in that notebook.

## Counterexamples

The jittered grid g1k shows the low-rank structure is not universal across all
families in the *maxrank* statistic (maxrank ≤ 5 = 1.000 there vs 0.897 on c5k):
any claim "maxrank ≤ 5" is refuted by real instances. The minrank ≤ 0 band
survived all 10 instances (counterexample search on additional families is an
open item).

## Status

numerically-supported, 2026-12-01; scope = 10 dev instances, near-optimal tours.

## Dependencies

D-MC-001 (rank/edge definitions); `graphs.py`.

## Implications

- A 5-NN candidate set cannot represent 10–14% of near-optimal tour edges on
  clustered TSPLIB-like instances → candidate augmentation (Delaunay/elite edges)
  is justified structurally, but on the *jittered* grid no such gap exists (the
  programme's grid instances are jittered, so the "grid degeneracy breaks LKH
  candidates" hypothesis was not confirmed on g1k).
- Edge rank + p_e (D-MC-001) is a natural joint predictor for pruning scores.

## Open Questions

1. Is the minrank≤0 fraction ≈0.58 constant across n→∞ and across metric
   variants (CEIL_2D/ATT)?
2. Optimal (not near-optimal) tours: same band? Needs exhaustive/near-exact
   cases only.
3. Rank distribution conditioned on p_e > 0 (needs D-MC-001 ground truth).

## Review Notes

(vacant — for V)
