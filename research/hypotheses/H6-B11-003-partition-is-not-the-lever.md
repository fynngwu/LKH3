# H6-B11-003 — The partition used for coarse moves is NOT the lever; the *number* of moves inside it is. (A hypothesis about the programme's own negative result.)

- **Type:** transfer hypothesis (with an embedded negative-result reinterpretation)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** proposed; **supported in part by the route probe** (see §"Probe result")
- **Derived from:** K6-B11-001 (0-dim persistence), K6-B11-006 (linkage criteria), K6-B11-012 (granulometry), K6-B11-019 (DTM)
- **Target module(s):** DECOMP, PERTURB, LOCAL
- **Regime:** clustered / grid-clustered instances, n = 100–5 000; move class = block reorder (E5-A5-001's coarse class, on slots); incumbent = deterministic "NN descent" (a tour that is *not* converged)
- **Priority:** gain=2 + match=3 + maturity=4 + cheap=5 + novelty=4 − overhead=1 − difficulty=1 = **+16**

## Statement

Given a deterministic descent `d(·)`, and a partition `π` with `g` groups, define `teeth(π) = c(T) − min_{6 block reorders} d(reorder)`. Then across partitions drawn from **any** of {k-means (k = 2..20), random Voronoi, single-linkage/UPGMA/NJ cut, persistence cut}, `teeth(π)` is **not** ordered by which partition is "better" (total linkage, cluster tree, persistence gap); its variation is dominated by a property of the move class (how many runs the incumbent makes through the groups, `r`), and `corr(teeth, r) > corr(teeth, any partition quality scalar)` on clustered instances. Concretely: a partition that *looks* worse (random Voronoi) will have teeth at least as large as the partition the geometry recommends, on ≥ 2 of 3 instances.

## Mechanism

The block-reorder move class replaces each group's *slot* sequence while preserving internal order. Its power is the number of distinct permutations of the slot sequence, which grows with the number of runs `r` — and `r` is a property of the *tour*, not of the partition. A good partition of a well-clustered instance puts each group into **few** runs (ideally one), and induces the **kernel-permutation trap**: with one run per group, every block reorder is a topological kernel of the cycle and the tour cannot change. So an "accurate" partition is *worse* for the move than an inaccurate one. That is a mechanism-level explanation of E5-A5-001: at n ≤ 10 the clusters ARE contiguous, `r = g`, and the coarse move is provably inert — E5-A5-001 measured exactly that (17/17 optima, best coarse gain 0). The n ≤ 10 result is therefore not about clusters being wrong; it is about clusters being *right*.

## Prediction (pre-registered)

- For each partition in the sweep, record `(g, r, teeth, kernel_trap = (r == g))`.
- Direction: `teeth > 0` only where `r > g`; among non-trap partitions, the spread of teeth across partition *quality* levels is smaller than the spread across `r` levels.
- Magnitude: ≥ 60 % of variance of `teeth` across the sweep explained by `r` alone (a simple linear model); partition-quality scalars explain < 20 %.
- Unit: per instance; 3 instances (`c1k`, `eil101`, grid-clustered constructed instance); 6 reorders per partition, fixed seeds.
- Falsified if: a partition-quality scalar (e.g. k-means inertia ratio or persistence gap) predicts teeth with `R² ≥ r`'s.

## Probe result (eil101, measured this session)

Same artefact as H6-B11-002 and K6-B11-001: `tsp/routes/r6_b11/data/raw/probe_persistence_drivable.json`.

- `T` = NN + first-improvement 2-opt + Or-opt, cost 651.
- k-means at `k̂ = 20` chosen by the local kNN loss (the loss decreases monotonically in `k`, so the estimator always picks the largest `k`): `r = 40` runs, teeth = **2**.
- k-means oracle over `k = 2..20`: best teeth = **19** (at `k = 16`).
- random Voronoi, κ = 2/3/4/6/8: teeth = 4/4/−2/**16**/9; runs 8/10/15/20/26.
- Kernel trap never triggered (runs > groups in every case), consistent with the prediction that the trap *requires* a good partition.

Reading: the discriminator in this single instance is **runs**, not cluster quality — `r = 20` (random, κ=6) gives teeth 16 while `k̂ = 20` (k-means, `r = 40`) gives 2, so `r` alone does not explain it either (k-means has more runs and fewer teeth). The honest summary is: **partition quality as measured by the local loss does not track teeth** (k-means's own choice was the worst of the sweep, 2 vs oracle 19), and the mechanism proposed above is *not* yet confirmed — it predicts a monotone relation in `r`, which the data does not show. Status: **partially supported** (the negative half — quality does not track teeth — is supported; the positive mechanism is not).

## Falsification condition

A partition-quality scalar predicting teeth with `R² ≥ R²(r)` on ≥ 2/3 instances, or teeth ≈ 0 regardless of the partition (making the whole question moot — the move class is inert at 2-opt convergence and the live regime is only non-converged incumbents).

## Known blockers from Rounds 1–5

- `E5-A5-001` ("coarse reordering never improves a 2-opt optimum", 17/17): **this hypothesis explains it** via the kernel trap rather than contradicting it, and restricts the live regime to non-converged incumbents — which is exactly where LKH spends most of its time. That is a reinterpretation, not a re-proposal: the move is unchanged, the claimed regime and the claim about *which partition* changed.
- `X5-A5-003`: spectral energy worse than edge count. Not applicable: no spectral quantity is used; the comparison is between partitions, and the baseline is a random partition control, not "nothing".
- `X5-A3-002`: local loss estimators blind to joint lock cost — this hypothesis *uses* that record (the local-loss estimator is shown to be a bad selector) and extends it from "blind" to "can be anti-correlated".
- `T5-AUX-001`: the grid-chain product where the optimum set is known exactly — the natural testbed for the kernel-trap claim, since on grid-chains "good partition = contiguous blocks" holds by construction.

## Minimal experiment

| item | value |
|---|---|
| instances | `eil101`, `c1k`, one constructed grid-clustered instance at n = 1 000 (product structure à la `T5-AUX-001`) |
| control | the random-Voronoi partition at matched `g` (per instance and per κ); the k-means chosen by local loss |
| budget | ≤ 30 CPU-minutes (n = 1 000: 20 partitions × 7 descents ≈ 3 min at the eil101-probe rate scaled by n²) |
| seeds | reorder RNG seed 7 (as in the existing probe), k-means restarts 0..19 |
| success threshold | the negative half: k-means-by-local-loss teeth ≤ median over random partitions on ≥ 2/3 instances; the positive half: `R²(r) ≥ 0.6` and `> R²(quality)` |
| cost estimate | 30 CPU-min, ≤ 8 MB per matrix |
| artifact path | `tsp/routes/r6_b11/data/raw/probe_persistence_drivable.json` (already holds eil101; extend) |

## Expected payoff if true

It would tell S2/S3 that the entire "which partition" family of hypotheses (H6-B1-003 intercluster mass selector, H6-B5-001 witness-gated partition, H6-B6-001 loop-count negotiation) is mis-aimed: what matters is `(r, descent status)`, and the cheap lever is **making the incumbent non-contiguous before reordering** (e.g. one Or-opt pass first), not choosing clusters better. That is a cheap, testable, and dispatch-relevant insight — and it is a *negative* result about a whole family of sibling nominations, which is the most valuable thing this route can hand S2.

## Kill criteria

1. Teeth ≈ 0 for every partition even on non-converged incumbents (i.e. after one Or-opt pass every group is contiguous) ⇒ the move class is dead at all `n` and the sibling hypotheses should be dropped.
2. The positive mechanism (r) fails to explain teeth while no quality scalar does either ⇒ teeth is noise at the resolution of 6 reorders; increase reorders once, then abandon.
3. The grid-chained product shows `r = g` always ⇒ the trap is the whole story and the live regime is empty.

## Dependencies and links

Directly informs H6-B1-003, H6-B5-001, H6-B6-001 and any S2 row scored on "partition quality". Needs S1 to generate the grid-clustered instance. Composes with H6-B11-002 (the alignment blocks are the non-contiguous, non-trapped version of the same idea).
