# HANDOFF — R4/RK (learning-to-rank + feature evolution)

Date: 2026-12-02. Author: rk. Notebook: [REPORT.md](REPORT.md) (read §"log" in
order; the 18:05 entry is superseded by the 18:25 entry).

## Current question

Can a learned, ascent-free edge score replace the Held–Karp dual as a
*candidate-admission* rule inside LKH at equal candidate count and equal budget,
and does the explanation-guided feature loop produce that score?

**Answer reached this block: no room in the candidate-SET regime LKH actually
uses (E4-RK-001).** The mechanism the route was asked to deliver is saturated
before any model is involved.

## Confirmed facts (with grade)

1. [EMPIRICAL] **Admission is saturated.** With a rank-stratified candidate pool
   (tour edges + negatives up to endpoint rank 4), a k=5 admission keeps
   0.988–1.000 of every node's tour edges for *every* ordering, including random
   (0.997–1.000); at k=10 it is exactly 1.000 everywhere. Degree-2 argument:
   a node can hold at most 2 tour edges, so any k≥2 admission that contains both
   reaches the maximum. 9 dev instances, n=1002–2392. `E4-RK-001`,
   `X4-RK-001`, `tsp/routes/r4_rk/src/rkadmit.py`.
2. [EMPIRICAL] **Rank statistics validated against E-MC-001.** frac(minrank=0) of
   tour edges = 0.575–0.601 on uniform/clustered/grid/real families (E-MC-001:
   0.564–0.591); frac(≤1) 0.817–0.876 (E-MC-001: 0.819–0.877). **New extent:**
   the circle instances d1291 (0.823) and d1655 (0.762) leave the band — E-MC-001
   had no circle instance. fl1400 (0.498) sits below the band.
3. [EMPIRICAL, intermediate only] A ranker on 14 ascent-free features reaches
   AUC 0.964 / AP 0.992 **leave-one-instance-out** (train 8 dev instances, test
   pr2392); LKH's own rank order gives 0.856/0.937. Distilled 5-feature linear
   formula agrees with the ranker at Spearman 0.899 / Kendall τ 0.714.
4. [EMPIRICAL] Within-instance rank normalisation of features is mandatory for a
   GBM ranker (without it: AUC 0.500; with it: 0.964). XGBoost `rank:ndcg` also
   degenerates to a constant when groups are all-positive → group by
   (instance, rank bucket).
5. [EMPIRICAL] SHAP story: `lens_empty` (empty β-lune) and `clock_ratio`
   dominate; the top interaction is `rank_min × lens_empty` (0.120), i.e. the
   geometry is used conditioned on rank.
6. [SOLVER-DESIGN] LKH default `MaxCandidates = 5`
   (`vendor/lkh3-official/SRC/ReadParameters.c:515`); candidate order is
   re-sorted by (Alpha, Cost) every trial
   (`ResetCandidateSet.c:22-33`), so ordering must go through the Alpha field
   (matches INSTRUMENTS §7).

## Tried, with outcome

| attempt | outcome |
|---|---|
| `recall@5` over rank-stratified rows | **fails**: denominator is a 2-edge degree ceiling; metric ≈5/n by construction (X4-RK-001) |
| admission metric at k=5,10 | **saturated** at 0.988–1.000 vs random (E4-RK-001) |
| ordering mechanism | **not run**: Lead measured ≈1-seed noise on pr2392 (INSTRUMENTS §7) |
| XGBoost `rank:ndcg` per-instance groups | **degenerate** (constant output); fixed by (instance,bucket) grouping |
| distilled formula as a deployable score | **blocked**: needs 2 k-d-tree radius counts per edge; 971 µs/edge in Python, and even an optimal C k-d-tree query is ~10² ns — the ≤50 ns charter target is not reachable with geometric features |

## Falsified / corrected

- My own 18:05 "numpy is corrupted" claim: **retracted**; `np.argsort/unique/
  lexsort`, fancy indexing, scatter, `np.sort`, negation are all correct. One
  real defect remains: `np.argsort` mishandles ties at `-0.0`
  (`np.argsort([0,0,-4,-1]) → [2,3,1,0]`). `print()` of floats drops signs;
  diagnose with `json.dumps`. Recorded in REPORT.md 18:25.
- "Ranking metrics on tour-edge labels are informative for candidate work":
  falsified by X4-RK-001 on any list that already contains a node's two tour
  edges.

## Open difficulties

1. **The honest mechanism with headroom is a *compressed* candidate set**
   (1–2 edges per node), not 5–10. It is unmeasured. This is the single most
   decisive open experiment.
2. Cost: geometric features cannot reach ≤50 ns/edge. Any deployable score must
   be built from quantities already computed by LKH (distance, alpha, degree) or
   from a k-d tree *it already builds*.
3. My datasets are dev-only; val/test untouched. Dev rounds used: **4** full
   train/eval passes + 1 LOIO holdout. No val run was made, so nothing is
   confirmable yet.

## Next questions (smallest decisive first)

1. Offline, ~10 min: for k=1 and k=2 edges/node, compare an alpha order with the
   distilled score on *tour-edge retention per node*. If the learned score does
   not beat alpha there either, the RK route's solver mechanism is FALSIFIED
   outright and the route should switch to supplying features to GE/PR.
2. If (1) is positive: queue experiment — LKH-QUADRANT with `MAX_CANDIDATES=2`
   vs the same with the distilled admission, 3 seeds × 4 dev instances × {2 s,
   10 s}. Pre-registered effect: ≥100 ppm mean gap.
3. Only then: a C implementation of the admission rule inside
   `CreateDualInformation`/quadrant path.

## Repro commands

```bash
cd /home/wufy/projects/LKH3
.venv/bin/python tsp/routes/r4_rk/src/rkbuild.py --split dev --neg-per-bucket 60 --tag g0
.venv/bin/python tsp/routes/r4_rk/src/rkadmit.py                # E4-RK-001
.venv/bin/python tsp/routes/r4_rk/src/rktrain.py --tag g0 --gen g1 --rounds 200 --holdout pr2392 --shap
```
Data: `tsp/routes/r4_rk/data/` (`ds_g0_*.npz`, `manifest_g0.json`, `ref/`,
`res_*.json`). Sizes: 9 instances, 19,716 rows, 14,319 positives.
Code: `rkdata.py` (suite loading, reference tours), `rkfeatures.py` (FeatBank),
`rkbuild.py` (stratified sampling), `rktrain.py` (rankers, metrics, SHAP,
distillation), `rkadmit.py` (admission metric).

## Confidence

- E4-RK-001 / X4-RK-001 (saturation): **high** — counting argument + 9 instances.
- Rank-law extent to circle instances: **medium** (2 instances, one family).
- AUC/AP/SHAP numbers: **high as measurements, zero as solver evidence.**
- Distillation agreement 0.899: **high**; deployability: **low** (cost).
