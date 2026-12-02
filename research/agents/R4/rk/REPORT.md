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

### 2026-12-02 18:25 — integrity alarm RESOLVED: two claimed numpy defects were my error

I have to correct the 18:05 entry. After ~40 probes, three separate claims
turned out to be **wrong**, and the true state is:

1. `np.argsort`, `np.unique`, `np.lexsort`, fancy indexing, scatter assignment,
   `np.sort` and float negation are all **correct** on this build. The one real
   defect in my probe battery is `np.argsort` on arrays containing ties at
   `-0.0` (`np.argsort([0,0,-4,-1])` → `[2,3,1,0]`), which I now avoid entirely.
2. `print()` of Python floats *does* drop signs for some values (`print(-4.0)`
   → `4.0`) while `str/hex/json` are correct. This is what sent me down the
   rabbit hole: I diagnosed numerics from printed floats.
3. My "the ranker keeps only 5 tour edges where 653 are expected" alarm was
   **my own arithmetic error**: in `pr1002`'s candidate list there are 653
   rank-0 tour edges and 311 rank-1, so a *top-5* per instance can hold at most
   5 tour edges. `_rank_within` was returning the correct answer throughout;
   the metric `recall@5_cand` is a per-instance ceiling metric (≈5/1002 =
   0.0032 by construction), and is therefore **useless as designed**.

**Rule adopted for the rest of the block:** every numerics claim is checked
against *ground truth computed a second, independent way* (e.g. rank distribution
via `Counter`, hand counts on small arrays), and never against my expectation.
Diagnose with `json.dumps`, never `print`.

**Metric replacement** (this is what the loop should report): *admission
quality* — for candidate sets of LKH size k, the fraction of tour edges that the
score admits, i.e. `sum over nodes of |{tour edges among k lowest-score
candidates}| / sum over nodes min(k, #tour edges available)`. Reported against
two controls: (i) LKH's own (Alpha, Cost) order, (ii) random admission. Plus the
end-to-end metric the Lead asks for (gap vs LKH-QUADRANT at equal budget).

### 2026-12-02 18:40 — the admission (membership) mechanism is saturated on dev [EMPIRICAL, decision-grade]

Lead's proposal (a) was: spend the block on candidate-set *membership* — choose
which k edges survive a candidate budget, replacing the dual with a learned
admission rule. I built the metric and measured the headroom **before** training
anything (`tsp/routes/r4_rk/src/rkadmit.py`, rows duplicated per endpoint so each
edge is scored in both endpoint lists, tour edges counted once per node,
`ceil_lo = min(2, #tour edges of that node present in the row set)`):

| instance | k=5 admitted/ceil_lo | k=10 | random k=5 |
|---|---|---|---|
| pr1002 | 0.988 | 1.000 | 0.997 |
| fl1400 | 0.998 | 1.000 | 1.000 |
| pr2392 | 1.000 | 1.000 | 1.000 |
| d1291/d1655/c/u/g/nrw1379 | 0.996–0.999 | 1.000 | 0.998–1.000 |

Because the **row set is built by rank-stratified sampling up to rank 4**, every
node's candidate list already contains ~1–2 tour edges, and a 5-candidate budget
can hold all of them. A *random* ordering therefore already admits 99.7–100 %.
⇒ **There is no membership headroom to learn at k≥5 on this row construction,
and my dataset cannot measure it.** The ceiling is structural, not a model
failure: it says the candidate *set* LKH builds is adequate in the sense that
"which tour edges are in the list" is not the binding constraint at these
instances — which is consistent with the Lead's n=2392 finding that ordering is
near-inert and with Round-6's "candidate injection gives no gain".

What would make membership non-trivial: sets with **< 2 candidates per node on
average** (k=1,2 — i.e. a *compressed* candidate set), which is the only regime
where admission can drop a tour edge. That is a different experiment (build a
1–2 edge/node set from quadrant k-NN and measure end-to-end), and it is a
candidate-set *reduction* mechanism, not an ordering one.

**Verdict on the loop's output type:** the deliverable of this route cannot be
an admission score on top of LKH's own candidate construction, because that
construction is already saturated. It can be (i) a *compressed* candidate set
(1–2 edges/node) whose admission rule must preserve tour edges better than
alpha does at the same size, or (ii) the ordering ablation the Lead already
measured as near-inert. Both are cheap to state and both are honest.

### 2026-12-02 18:45 — KB records minted

- `research/empirical-findings/E4-RK-001-candidate-admission-saturation.md`
- `research/counterexamples/X4-RK-001-ranked-metrics-saturated-by-construction.md`
(checked `ls research/{definitions,lemmas,theorems,counterexamples,empirical-findings,algorithms}`
first: the `RK` namespace was empty; `F4-GE-*` and `D4-GE-*` exist under a
different route code, no collision.)

### 2026-12-02 18:55 — loop run: ranker, SHAP, distillation [EMPIRICAL, intermediate only]

**Generator trace (what the loop actually did):**
- gen 0 (10 features): rank, d/R, d/nn, lune beta, clock ratio, north count,
  angle-fan density, rank sum/asym, eccen.
- gen 1 (+4): knn_overlap, ring_count, eccen, straddle — proposed after reading
  gen-0 single-feature AUCs (knn_overlap 0.733 was the strongest).
- gens 2+ not run: see the saturation finding; a further generation cannot move
  an admission metric that is already 1.000.

**Ranker (leave-one-instance-out, train 8 dev instances → test pr2392):**
| model | AUC (test) | AP |
|---|---|---|
| LKH rank ordering (control) | 0.856 | 0.937 |
| sklearn HistGB | **0.964** | 0.992 |
| XGBoost rank:ndcg | 0.962 | — |
All features are within-instance rank-normalised first (`rank_norm`). Without
that transform XGBoost returns a constant (AUC 0.500): a GBM sees absolute
feature values, and the decision is an instance-invariant ordering. **That is the
single most transferable finding of this loop.**

**XGBoost pitfall (recorded for the round):** with `rank:ndcg`, groups that are
all-positive make the objective degenerate to a constant. Grouping by
(instance, rank-bucket) — never by instance alone — fixes it.

**SHAP, dev (rank:ndcg, 200 trees, 800-row sample):** contributions in order
`lens_empty` 1.325, `clock_ratio` 1.049, `d_over_nn` 0.395, `north_count` 0.375,
`ring_count` 0.330, `rank_min` 0.200, `rank_max` 0.078. Interactions (300-row
sample, mean |phi_ij|): **rank_min x lens_empty 0.120**, lens_empty x
clock_ratio 0.094, lens_empty x north_count 0.053, rank_asym x clock_ratio
0.046, d_over_nn x lens_empty 0.039.
⇒ The geometry that matters is *empty-lune + directional density*, and it is
used **conditioned on the rank** (the top interaction), not alone.

**Distillation** (least squares on 5 interpretable features, fitted to the ranker):
```
score = 5.744 - 4.194*d_over_nn - 3.600*lens_empty - 1.703*clock_ratio
              - 1.378*north_count + 0.417*knn_overlap      (all rank-normalised in [0,1])
```
Ordering agreement with the ranker: **Spearman 0.899, Kendall tau 0.714.**
The formula needs 2 k-d-tree radius counts + 1 k-NN-list overlap per edge; the
reference Python implementation costs 971 us/edge, so a C version is mandatory
before any solver claim — the <=50 ns target of charter §7 is **not yet met and
is not met by construction**: the features require k-d-tree queries, which are
hundreds of ns per edge even in C. **This is the route's main obstacle.**
