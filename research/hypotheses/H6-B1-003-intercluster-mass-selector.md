# H6-B1-003 — Travel-cost mass between clusters predicts a Delaunay candidate set's recall deficit

- **Type:** transfer hypothesis
- **Route:** B1
- **Owner:** b1-geometry
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B1-004 (candidate-graph recall spectrum, measured), K6-B1-007
  (α-shape filtration as an S1 feature), K6-B1-005 (Θ-graphs, measured inferior)
- **Target module(s):** CLASSIFY, SELECT, CAND
- **Regime:** EUC_2D, n = 1k–20k, clustered / mixed / uniform; any budget (the feature is static)
- **Priority:** 2+4+4+5+3−1−2 = +15 (gain 2, match 4, maturity 4, cheap 5, novelty 3; overhead 1, difficulty 2)

## Statement
The fraction of the optimal tour's length that lies *between* point clusters (rather than
inside them) is estimable from geometry alone, without the optimum, with rank correlation
≥ 0.7 against the same quantity measured from a good tour; and using that estimate to
choose the candidate provider (`DELAUNAY` when the between-cluster fraction is high,
`ALPHA` when it is low) changes tour length at fixed budget by ≥ 0.1 % on at least one of
{c1k, c5k} compared with using either provider alone.

## Mechanism
The probe measured a large family effect with a simple reading ([MEASURED], K6-B1-004 §9):
per-node candidate graphs (KNN-5, Yao-5) keep ≥ 94 % of tour *cost* on uniform data but only
82–84 % on clustered data, while Delaunay keeps 96–98 % everywhere. The mass a per-node list
loses is exactly the **between-cluster** long edges: a point's k nearest neighbours are all
inside its own cluster, so no per-node list can contain an edge to another cluster. Delaunay
is not per-node — it is a global empty-circle condition — which is why it does not lose that
mass. Therefore the loss should be a *function of the between-cluster tour mass*, and that
mass is geometrically estimable: run a cheap MST-like or α-complex connectivity sweep
(K6-B1-007), find the radius at which clusters merge, and count the MST length carried by
the merging edges (each such edge is a between-cluster connection that any tour must make at
least twice).

Invariant used: a tour restricted to a cluster is a path, so every cluster has at least two
tour edges leaving it; the total length of *all* leaving edges is at least the length of the
cluster-separating cut in the MST-like structure, and at most 2×(tour inter-cluster mass).
So the MST inter-cluster mass is a lower bound that moves with the quantity of interest.

## Prediction (pre-registered)
Primary metric: Spearman ρ between the geometric estimate and the measured between-cluster
tour mass (measured on a 60-s LKH incumbent, used only for *interpretation* — never as a
solver input, per charter §2.5). Predicted ρ ≥ 0.7 across the 6 dev instances
{u1k, u5k, c1k, c5k, g1k} plus one S1-chosen mixed dev instance. Secondary: provider switch changes final tour length by
0.1–0.5 % on the instance where the estimate is extreme, and by < 0.05 % elsewhere.

## Falsification condition
Refuted if ρ < 0.5 on the 6 dev instances, or if the estimated quantity is almost constant
across families (coefficient of variation < 0.1), or if switching providers at the predicted
threshold changes tour length by < 0.02 % on every instance.

## Known blockers from Rounds 1–5
- `E4-RK-001`, `E4-AUX-001`: candidate admission and ordering are closed. This hypothesis does
  **not** rerank or admit candidates; it *selects a provider* from a fixed two-element menu
  whose members LKH already ships. If the menu itself turns out to be saturated (i.e. the
  two providers give identical dual bounds at 5k, as `PRIOR_COVERAGE.md` reports for
  DELAUNAY vs α at ≤ 0.001 %), then the secondary prediction is likely false and the
  hypothesis degrades to a *feature* deliverable for S1 rather than a solver change.
- `X5-A3-002` (local estimators blind) and `E5-A5-001` (coarse structure does not predict)
  are warnings: alpha-complex connectivity is a coarse/spectral-adjacent quantity. The
  mechanism-level difference claimed here is that the prediction target is a *mass* (a
  length), not a repair cost or an ordering — the earlier negatives are about predicting
  *where* repair is needed, not about predicting *how much* inter-cluster length exists.
- `data/analysis/candidate_coverage.json` already records candidate purity ≈ 40 % at k = 5;
  this hypothesis is about *recall of mass*, a different two-number summary.

## Minimal experiment
| item | value |
|---|---|
| instances | u1k, c1k, g1k (measured already), plus u5k, c5k at 5k |
| control | provider `ALPHA` (LKH default) vs `DELAUNAY`, same budget/seeds |
| budget | 60 s per run; feature computation < 1 s |
| seeds | 3 |
| success threshold | ρ ≥ 0.7 and provider-switch effect ≥ 0.1 % on the extreme instance |
| cost estimate | feature computation ≈ 1 CPU-min; provider-switch arm ≈ 24 CPU-min (4 × 2 × 3 × 60 s), run only if the feature correlation ρ ≥ 0.7 holds |
| artifact path | `tsp/routes/r6_b1/exp_provider_select/`, feature table `data/feature_recall.json` |

Reproduce the already-measured n = 1k half with:

```
OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b1/probe_recall.py \
  --instances u1k,c1k,g1k     # → tsp/routes/r6_b1/data/recall.json, SUMMARY.md
```

## Expected payoff if true
Two things. First, a **measured ceiling on provider choice**: if the provider effect is
< 0.02 % even in the extreme case, then the "candidate provider" dimension of the S2
transfer matrix is empty for B1 and block 2 should spend its CPU elsewhere — a negative
that saves a whole axis. Second, an S1 taxonomy feature (inter-cluster MST mass) that is
cheap, geometric, and interpretable, which S1 currently lacks for clustered instances.

## Kill criteria
1. ρ < 0.5 — the estimate does not track the mass, so the geometric story is wrong.
2. Provider-effect < 0.02 % on every instance — provider choice is not a lever in this
   stack (as the dual-bound equality at 5k already hints).
3. The estimate turns out to be a monotone function of a cliche feature (mean NN distance),
   i.e. it carries no new information about clustering.

## Dependencies and links
Depends on S1's cluster labels (or its absence — the α-complex sweep supplies them);
competes with B10's algorithm-selection line (it is one concrete instance of it);
populates S2 rows CAND×B1, SELECT×B1, CLASSIFY×B1; the feature is a candidate for
`research/features/` as `F6-*`.
