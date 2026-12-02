# RK route notebook — learning-to-rank candidates + automatic feature evolution

Owner: rk. Route: R4/RK (formally under RK, lab dir written here).
Opened: 2026-12-02 17:39 Asia/Shanghai.

## 0. Goal

Run the arXiv:2611.41572 loop end-to-end for TSP candidate edges:

    features (mathematical) → XGBoost / HistGB ranker → TreeSHAP
    contributions + interactions → LLM writes the next mathematical feature
    generation → retrain → distil to an explicit ≤50 ns formula → patched-LKH
    candidate-ORDERING experiment (same multiset) at equal budget.

Charter obligations taken as binding: RESEARCH_PROMPT_ROUND4.md §1 (loop), §5
(suites, learning-cost accounting), §6 (one change per experiment, report
appended as we go), §7 (success = measured equal-budget solver gain, not AUC).
METHOD_REGISTRY MF-01 is my family.

## 1. Plan and pre-registration (written before any run)

### 1.1 Data (P-RK-0)

- Splits: `research/solver-discovery/evaluation/suites.json`. Train = TSPLIB
  dev instances with a *real* reference tour (only a280, ali535, att532, d1291,
  pa561, pr1002 in the 22-tour corpus and in dev∪val∪test; note ali535/pr1002/
  d1291 are dev, att532/pa561 are val → I will use them as extra *training*
  instances only where the suite allows: dev instances always; val instances
  NEVER for fitting or tuning; test instances never touched).
- Where no real tour exists for a dev instance, run LKH for a long budget offline
  and label the resulting tour "near-optimal reference (LKH long run)", never
  "optimum" (charter §5.1, INSTRUMENTS §3).
- Labels: edge in reference tour = 1; sampled non-tour edges = 0.
- **Sampling control (the whole point):** stratified by the *rank* of one
  endpoint at the other (rank bucket 0,1,2,3,4,5-7,8-11,12-19,20-29,≥30) and
  within bucket by whether min/max rank agree, so a trivial "rank predicts
  everything" model can exist but cannot dominate. Positives are additionally
  split by rank bucket so that precision/recall at fixed k can be evaluated
  *inside* a rank stratum (this is the metric that matters for candidate sets).
- Grouping: group = instance (+ seed for stochastic negatives). Splits by
  instance. Negatives are sampled with instance-level seeds.

### 1.2 Features (generation 0, F4-RK-001..)

mathematical group A — pure geometry:
  001 distance d_e
  002 normalised edge length d_e / R (R = circumradius of the point set)
  003 rank_min = min(#NN of i nearer than d_ij, symmetric tie-break by id)
  004 rank_max
  005 rank_sum, 006 rank_diff |min-max|
  007 min/max of d / (d_i1 + d_j1)  (LKH "nearest-neighbour scale" ratio)
  008 endpoint degree-threshold flags (§gen 1: how many points lie inside the
      disk of radius t·d_ij on *each side* — the α-nearness "half-count" as a
      continuous quantity)
  009 directional spread: the angle of the edge relative to the endpoint's k-NN
      fan (are the two endpoints on top of each other in the neighbour order?)
  010 in-circle / Delaunay-lens residual (max over third points of the
      circumcircle emptiness test, signed)

generation ≥ 1 features are written only after generation 0 SHAP is read.

### 1.3 Loop protocol

- Ranker: XGBoost `rank:ndcg` (groups = instance) and sklearn
  `HistGradientBoostingClassifier` as the cheap reference. Both reported.
- Metrics per generation, on dev (train instances) and val (untouched until a
  pattern is stable): NDCG@10, NDCG@50, precision@10/50 *within rank buckets*
  (the decision-relevant one), and "tour-edge recall inside candidate set"
  at k = 10, 20, 40.
- SHAP: TreeSHAP contributions on a dev sample; interaction values on a
  subsample (shap.TreeExplainer interaction_values, capped).

### 1.4 Distillation

- Logistic / small decision-list fit on the top interpretable features to
  reproduce the ranker's *ordering* (Spearman/Kendall on within-bucket pairs).
- Cost measured in ns per edge (C-equivalent: count ops, then time a numpy-free
  Python and a C implementation).

### 1.5 Solver experiment (submitted to Lead, not run by me)

- Pre-registered: reorder each node's candidate array by distilled score
  (same multiset), LKH-3.0.6 + patch toggle `R4_RK_ORDER`, default off.
- Prediction: ≥ 100 ppm mean gap improvement on dev cells at 2 s / 10 s; if the
  effect is < 100 ppm it is noise and will be recorded as FALSIFIED.

## 2. Log (append-only)

### 2026-12-02 17:40 — reading done

Read charter, METHOD_REGISTRY, evaluation README+suites, INSTRUMENTS,
registry.md, AGENTS.md, E-MC-001, X-MC-001 (+ its 2026-12-02 correction history:
the *existence* claim was demoted to LITERATURE/reproduction; no number
retracted). Consequence for me: "optimal ⊆ Delaunay" is NOT a usable hard
filter but Delaunay/in-circle residual is a legitimate *feature*; and the
rank-stratified metrics are mandatory because E-MC-001 shows rank alone is a
strong signal (minrank ≤ 0 covers 56–59 % of tour edges).

### 2026-12-02 17:52 — data layer built (P-RK-0)

- `tsp/routes/r4_rk/src/rkdata.py` — loads **suites.json** (not
  `harness.suite_instances`, which serves the *older* Round-1 suite: dev there is
  eil101/pr1002/pr2392/pcb3038/fnl4461/u1k/u5k/c1k/c5k/g1k ≠ suites.json dev
  pr1002/d1291/nrw1379/fl1400/d1655/pr2392 + 3 generated. **Flag to Lead/EV:
  the harness's built-in suite is stale; suites.json is authoritative here.**)
- Reference tours: real TSPLIB tours where present (pr1002, d1291 among dev;
  att532, pa561 among val), else one LKH run at n·60 ms, **labelled
  `lkh-near-optimal`**, never "optimum". Stored under data/ref/.
- `tsp/routes/r4_rk/src/rkfeatures.py` — FeatBank (13 features, gen 0+1),
  vectorised per instance. `rkbuild.py` — rank-stratified sampling (10 buckets:
  ranks 0..9 individually then [10,60)), all tour edges as positives with a
  positive cap at 45 % of rows per instance.
- Smoke test: pr1002 rows=1602 (1002 pos), fl1400 rows=2000 (1400 pos, LKH ref
  60 s). Strata: positives are concentrated in buckets 0–2 as E-MC-001 predicts
  (589/239/104 of 1002 at pr1002), and 18 positives sit at rank ≥5 — exactly the
  bucket where a candidate set has to *decide*, i.e. where a ranker can win.

### 2026-12-02 17:58 — sizing fact that fixes the target metric

`vendor/lkh3-official/SRC/ReadParameters.c:515` → **`MaxCandidates = 5`** by
default (and `suites.json` baseline runs default parameters). LKH then keeps
the 5 lowest-α candidates per node (`GenerateCandidates.c:130-150`). Consequence
for this route: the decision-relevant quantity is **tour-edge recall at k = 5**
and, for the ordering experiment, the *ordering* of those 5 (plus the α-sorted
tail if `MaxCandidates` were raised). NDCG@10/50 are reported as diagnostics,
but precision/recall@5 is the metric the solver can actually use. Pre-registered
metric headline for the loop: *positive rate inside each rank stratum at k=5*.

### 2026-12-02 18:05 — INTEGRITY ALARM: `np.argsort` returns unsorted garbage in this .venv

**Reproduction (30 s, no training):**

```
.venv/bin/python -c "
import numpy as np, json
v = np.array([0., 0., -4., -1., 2.5])
print('argsort(v) :', json.dumps(np.argsort(v).tolist()))   # expect [2,3,0,1,4]
print('unique     :', json.dumps(np.unique(np.array([3,1,1,2])).tolist()))  # expect [1,2,3]
print('lexsort    :', json.dumps(np.lexsort((np.array([5,3,9,1]), np.array([10,10,4,10]))).tolist()))"
```

Measured: `np.argsort([0,0,-4,-1,2.5])` → `[650, 648, ...]`-style garbage from a
larger array and wrong permutations on small ones; `np.unique([3,1,1,2])` → `[1 2 3]`
but `np.unique(['pr1002', ...])` returns values whose `int()` fails; `np.lexsort`
ignores its primary key. `np.sort`, `np.arange`, `np.where`, `np.flatnonzero`,
fancy/scatter assignment and elementwise arithmetic are **correct**. Verified:
`numpy/_core/_methods.py`, `_core/fromnumeric.py`, `__init__.py` match the
wheel `RECORD` sha256 (files not tampered on disk). ⇒ corruption is at the
compiled-kernel level (`argsort`/`unique`/`lexsort` live in `_multiarray_umath`).
Host: `/usr/bin/python3` 3.12.3, numpy 2.5.5, joblib forced serial
(`/dev/shm` permission denial).

**Secondary trap, which cost me the most time:** `print(-4.0)` renders as `4.0`
for some values (the sign is dropped in stdout formatting) while `str()`, `.hex()`,
`json.dumps()` and comparison are all correct. **Never diagnose numerics from
printed floats; use `json.dumps(x.tolist())`.** Several "bugs" I chased were
printf artefacts, not real.

**Consequence for this route:** all ordering must go through `np.sort` +
`np.searchsorted` (or Python `sorted` on lists), never `argsort/unique/lexsort`.
`rktrain._selftest_numpy()` now asserts each primitive against a hand-computed
expectation; every result recorded in this report from before 18:05 that
depended on `argsort`/`np.where`/scatter is **VOID and regenerated**.
Quantities affected: NN ranks (feature `rank_min/max`), the negative sampling
strata, NDCG/precision, and the `recall@5_cand` metric. Nothing had been
published from them.

### 2026-12-02 18:12 — pipeline validated against an independent record

After the ordering rewrite, the rank statistics of the labels reproduce
**E-MC-001** (a record produced by another route, from a different tour corpus):
fraction of tour edges with minrank = 0 → 0.575 (g), 0.588 (pr1002), 0.582
(pr2392), 0.595 (nrw1379), 0.592 (c), 0.601 (u) vs E-MC-001's band 0.564–0.591;
frac(minrank ≤ 1) 0.817–0.876 vs 0.819–0.877. Two families depart and both are
*predicted* by the source record: **d1291 (0.823) and d1655 (0.762)** are the
`EUC_2D-circle` instances — points on a ring, where `min(rank_i, rank_j)` is
inflated by the two ring directions; E-MC-001 found no circle instance, so
this is a *new* extent of the law, [EMPIRICAL, scope extension]. fl1400
(clustered, 0.502) is below the band, consistent with E-MC-001's remark that
clustered instances have tail bridges.
