# B10 — Machine learning, information retrieval and algorithm selection

- **Route:** B10
- **Owner:** b10-mlselect
- **Date:** 2026-12-04
- **Technique profiles:** K6-B10-001 … K6-B10-016 (16)
- **Hypotheses:** H6-B10-001, H6-B10-002, H6-B10-003
- **Probes run:** (1) `OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b10.libsel_bound` —
  reads existing `tsp/runs/**/meta.json` only, **no LKH run**, ~1 s, artifact
  `tsp/routes/r6_b10/data/libsel_bound.json`. No other probe.

## 0. Scope and boundary

This report covers the `SELECT`/`CLASSIFY` half of the charter's module vocabulary: choosing *across*
a library of solvers/configurations, and the cost accounting of the selector itself. It deliberately
does **not** touch:

- candidate admission/ordering inside LKH → closed (`E4-RK-001`, `E4-AUX-001`);
- instance features and their computation → S1 (consumed only, `K6-B10-006` §5);
- spectral embeddings as graph methods → B2 (only their *selection* use is discussed, `K6-B10-009`);
- ANN as a geometric data structure → B1 (`K6-B10-002`/`-008` keep only the IR-systems and recall view);
- sampling/statistical physics → B9.

Out of reach in this block: no new solver runs were permitted, so the only library that can be
evaluated is the one already in `tsp/runs/`.

## 1. Why this field matters for the TSP

**The shared computational shape is "a discrete choice made under a wall-clock budget".** A portfolio
chooses the entry; the run then spends the budget. Selection theory is the only mature field that
treats *the choice itself* as a costed object. Claim: the headroom of a selector is computable from
existing run data alone, before any model is trained.

**The field's honest failure mode is the one we must avoid: a predictor that looks plausible offline
and costs more than it earns.** SATzilla's premise is that instances are cheap to describe relative to
the cost of solving them; at 60 s that ratio is much tighter than at SAT's minutes-to-hours. Claim:
there is a budget below which no selector is admissible (`K6-B10-006` break-even).

**IR's contribution is different: recall under compression.** ANN indexes exist because exact
retrieval at scale is too expensive. TSP candidate generation is an exact 2-D problem where we
already have exact structures; the measurable question is only whether an approximate index is
*faster* at the same recall. Claim: at d = 2 it is not (`K6-B10-002` §6).

**Configurers, not selectors, are the mature commodity for our regime.** SMAC/hyperopt exist to tune
one algorithm on one family with racing, and both are available under permissive licences. Claim:
configuring LKH's default is cheaper than training a selector whenever the per-instance LOIO gap is
≤ 200 ppm, which is what our data shows (`H6-B10-002`).

## 2. Technique inventory

| ID | technique | mechanism in one line | maturity | modules | priority | status |
|---|---|---|---|---|---|---|
| K6-B10-001 | Ideal-selector upper bound | per-cell best-of-library oracle vs best fixed entry, LOIO | textbook | SELECT, CLASSIFY | 17 | deep-dive |
| K6-B10-002 | HNSW candidate recall | multi-layer proximity graph k-NN; diversity heuristic | production | CAND | 14 | deep-dive |
| K6-B10-003 | Contextual bandit mid-run switching | window-based arm comparison with forgetting | frontier | SELECT, BUDGET, RESTART | 8 | deep-dive |
| K6-B10-004 | SMAC-style configuration | RF surrogate + aggressive racing + multi-fidelity | production | BUDGET, SELECT | 14 | deep-dive |
| K6-B10-005 | TPE sampler | gamma-split Parzen ratio, forgetting weights | production | BUDGET, SELECT | 14 | deep-dive |
| K6-B10-006 | Cheap-feature ladder + break-even | feature cost ≤ recovered fraction of budget | frontier | CLASSIFY, SELECT, BUDGET | 16 | deep-dive |
| K6-B10-007 | Conformal claims | split-conformal + calibrated abstention | frontier | SELECT, CLASSIFY | 13 | deep-dive |
| K6-B10-008 | LSH / PQ recall | compressed-code retrieval | production | CAND | 10 | profiled |
| K6-B10-009 | Instance embeddings | learned `z(instance)` for cross-family transfer | frontier | CLASSIFY | 4 | screened-out |
| K6-B10-010 | Small interpretable models | stump / depth-2 / rule list before any forest | production | SELECT, CLASSIFY | 15 | deep-dive |
| K6-B10-011 | Seed-noise floor of a selection | per-cell winner stability vs entry spread | textbook | SELECT, CLASSIFY, BUDGET | 17 | deep-dive |
| K6-B10-012 | Hyperband / successive halving | low-fidelity ranking + halving | production | BUDGET, RESTART | 13 | deep-dive |
| K6-B10-013 | Per-instance scheduling | time-sliced portfolio with incumbent hand-off | production | SELECT, BUDGET | 13 | profiled |
| K6-B10-014 | Mixture-of-experts gating | softmax gate over entries | frontier | SELECT | 4 | screened-out |
| K6-B10-015 | Survival analysis of runs | KM estimate of time-to-target, stopping rule | production | BUDGET, RESTART | 13 | profiled |
| K6-B10-016 | Active cell design | buy cells where leaders are predicted to tie | textbook | CLASSIFY, BUDGET | 15 | profiled |

## 3. Deep dives

### 3.1 The ideal-selector upper bound (`K6-B10-001`, `K6-B10-011`)

The quantity the user asked for. With cost matrix `C[i,a]`, oracle `C*(i) = min_a C[i,a]`, the
estimator is `G(s) = mean_i (C[i,s(i)]/C*(i) − 1)`, and the headroom of *any* selector is
`G(a*)` where `a*` is the single best fixed entry. Because `a*` chosen on the same cells is
optimistic, the honest version is leave-one-instance-out: pick on all but `i`, evaluate on `i`.

**What the existing data says** (`libsel_bound.json`, 132 verified cells, 7 families):

| slice | library | cells | single-best gap | LOIO gap | per-cell winners |
|---|---|---|---|---|---|
| A1 (1 s, seed 1) | p1_nn, p1_quadrant, p2_delau_ip0, p2_delau_ip100 | 2 (fnl4461, pcb3038) | 79.8 ppm | 520.5 ppm | flips (delau_ip100 / delau_ip0) |
| A2 (60 s, seed 1) | 10 `p3_*` tags | 1 (u5k) | 0 ppm | n/a (1 instance) | alpha/ mc8 |
| A3 (1 s) | 7 entries incl. default | 1 (pr1002) | 0 ppm | n/a | default |
| B1 (10 s, 2 seeds) | alpha, quad, kick, EAX-mixed, EAX-top1 | 8 | 195.9 ppm | 195.9 ppm | flips on 2/4 instances |

Two facts dominate. (i) The per-cell spread is carried by *kick* (up to 30 905 ppm) and by *NN
candidate sets* (`p1_nn` 1 988 ppm in A1, `p3_nn` 1 483 ppm at u5k/60 s), i.e. by clearly bad entries,
which no selector needs to predict — they are dominated everywhere. (ii) Among the *leading* entries
the differences are 8–471 ppm and the winner changes with the seed on half the instances. The
ideal-selector gap over the whole library is therefore ~200 ppm, and most of it is seed noise.

**Why the user-named {LKH default, LKH QUADRANT/DELAUNAY, EAX} library could not be computed**:
no cell in `tsp/runs/` contains both an EAX run and an LKH run of the same configuration; the only
EAX/LKH overlap is a single cell (`eax_lkh_overlap = 1`), and the LKH grid has EAX absent and seed 1
only. The per-cell pairing required by the estimator is exactly what is missing.

### 3.2 Seed noise is the binding constraint (`K6-B10-011`)

B1: winners flip on d1291 (alpha→quad) and fl1400 (EAX-mixed→quad) between seeds; the LKH-only
spread ranges 445–1 468 ppm. The floor is not a nuisance statistic — it *is* the resolution of any
selection claim. At `s = 2` on 4 instances the only defensible statement is "these three entries are
within ~1 000 ppm of each other". The field's answer (racing, intensification, `K6-B10-004`/`-012`)
is to avoid decisions on unresolved comparisons; ours must be the same rule.

### 3.3 Configuration vs selection (`K6-B10-004`, `-005`, `-012`)

LKH's parameter space is small, conditional, and already sampled by Round 1's 19-tag grid. SMAC3
(BSD-3-Clause) offers RF-surrogate BO with aggressive racing; hyperopt (BSD-3-Clause) offers TPE whose
density-ratio and forgetting mechanics we read in source. Both are adapters around the binary, not
patches to `SRC/`. The Round-1 data also exposes the trap: the 1 s `u5k` cells are invalid
(`n_trials = 0`, `tle = 1`, `preproc_s ≈ 15.89 s`), so any configurator run must use ≥ 10 s budgets
and ≥ 3 seeds.

### 3.4 The cheap-feature ladder (`K6-B10-006`)

Features are S1's. Our contribution is the accounting: a class-A feature vector (`O(n log n)`,
< 0.1 s at n = 10k per S1's taxonomy) is < 0.2 % of a 60 s budget but > 10 % of a 1 s budget.
Break-even: `c_f / T_B ≤ p·δ/β`, i.e. the feature budget may consume at most the fraction of the
wall clock the selector recovers. With `δ` ≈ 200 ppm and `p` ≤ 1, the selector is admissible only
where `β` (local log-slope of the anytime curve) is tiny — near saturation. On saturated instances
(fl1400 converges by 10 s) selection saves nothing at all; on unsaturated ones the 200 ppm is inside
the noise floor. Hence: **build no selector until a library with a ≥ 1 000 ppm LOIO gap exists.**

### 3.5 ANN indexes for candidate recall (`K6-B10-002`, `-008`)

HNSW gives logarithmic search in high dimensions (abstract; FAISS/hnswlib production). At d = 2 the
hierarchy buys nothing over a KD-tree, and PQ/IVF save no memory that matters at n = 50k (a 2-D KD-tree
is already sub-second with chunked queries). The one transferable mechanism is HNSW's
neighbour-diversity heuristic for candidate-set *construction* — a CAND idea, not a SELECT one, and
not where `K6-B10-001` locates the headroom.

### 3.6 Calibrated claims (`K6-B10-007`, `-010`)

Conformal prediction offers finite-sample, distribution-free coverage — but requires exchangeability,
which our deliberately heterogeneous dev suite violates across families (calibrate per family, or use
the distribution-shift variants). Small interpretable models are preferred for the same reason the
data forbids anything bigger: with 8 labelled cells, a stump is the largest model whose parameters are
identifiable.

## 4. Prior TSP work

- **Tried and failed (inside LKH):** learned candidate admission and ordering — `E4-RK-001`,
  `E4-AUX-001`; feature-guided scores at seed-noise level — `F4-RK-*` (14 features), `F4-LS-*`.
- **Tried and failed (predictors):** spectral energy as a repair-cost predictor — `E5-A5-001`.
- **Never tried (across solvers):** an oracle table, a selector, a configurator run, an ANN index at
  n = 50k, per-instance schedules. `PRIOR_COVERAGE` §B10 marks all of these OPEN; this route shows
  the first is now *partly* measured and the rest are gated by data, not by ideas.
- **Literature on TSP specifically:** the TSP side of this field is dominated by two facts that the
  programme already knew operationally: the LKH/EAX pair is the state of the art, and published
  large configuration sweeps exist for LKH's own parameters (`[LIT-UNVERIFIED]`, LKH documentation,
  not fetched). Searched `research/` for "selector", "portfolio", "oracle", "SATzilla": the only hits
  are the eval protocol's portfolio-oracle *requirement* — no measured implementation.

## 5. Cross-links to Rounds 1–5

- **`E4-RK-001`** — the degree-2 ceiling argument is reused one level up: there, the ceiling makes
  admission unlearnable; here, the *oracle gap* makes selection unlearnable. The mechanisms differ
  (tour degree vs run variance) and so do the consequences (there we could still change the candidate
  set; here we can only change the library).
- **`E4-AUX-001`** — seed noise as the resolution limit; `K6-B10-011` quantifies it for selections.
- **`E5-A5-001`** — a plausible predictor with no gain; the standing counter to `K6-B10-009`/`-014`.
- **Round-1 `r1sched`** — repurposed as a config grid for `K6-B10-004`/`-012`, with the caveat that
  its 1 s cells are invalid at `u5k`.
- **Contradiction:** `algorithm_eval_protocol.md` §B already asks for a best-of-{LKH,EAX} portfolio
  oracle as a *baseline*, which implies the programme believed selection had headroom. The B1
  measurement says that, for this library, it does not. That is a contradiction with the protocol's
  expectation and it should be resolved by extending the protocol's library at ≥ 3 seeds, not by
  weakening the protocol.

## 6. Top-3 nominations

1. **H6-B10-002 — configure LKH rather than select on it** (`K6-B10-004`/`-005`/`-012`). Cheapest
   decisive experiment in the route: ≤ 1.5 CPU-hours, an adapter only, no `SRC/` change; it also
   supplies the "best fixed config on dev, confirmed on val" baseline the eval protocol already
   demands and the repository lacks. Expected: ≥ 300 ppm over default on ≥ 3/4 dev instances.
2. **H6-B10-001 — the selection gap is below the seed-noise floor** (`K6-B10-001`/`-011`). This is a
   *negative* nomination: ≤ 25 CPU-minutes to settle whether SELECT deserves CPU at all, with the
   strongest evidence already in hand (196 ppm LOIO gap, winner flips on 2/4 instances). If supported,
   it saves the entire selector programme.
3. **H6-B10-003 — active cell design** (`K6-B10-016`). Makes every later selector question affordable
   (≤ 60 % of an exhaustive grid) and directly repairs the ragged library that made the user's
   requested upper bound uncomputable. It is the enabling experiment for both of the above.

## 7. Rejected candidates

| rejected | why |
|---|---|
| Mixture-of-experts gating (`K6-B10-014`) | capacity ≫ signal: 8 labelled cells, winners flip with seed |
| Instance embeddings (`K6-B10-009`) | N ≤ 23 in the suite; `E5-A5-001` precedent; WL kernel is the ceiling |
| LSH/PQ for candidates (`K6-B10-008`) | d = 2, exact KD-tree already faster than any approximate structure |
| Deep RL / GNN solvers | no fetched source, no data, and outside the SELECT object; would be a new solver, not a selector |
| Meta-learning "learn to learn" | requires a task distribution; TSPLIB is one distribution with 111 instances and no library labels |
| Mid-run bandit as a *first* experiment (`K6-B10-003`) | priority 8: restart cost and non-stationarity; depends on a library that does not exist |
| Learn-to-rank across the library | the ranking object is closed at candidate level (`E4-*`); at solver level it reduces to `K6-B10-010`'s stump |

## 8. Sources fetched

- `https://arxiv.org/abs/1603.09320` — HNSW abstract (layered graph, log scaling, diversity heuristic).
- `https://arxiv.org/abs/2107.07511` — conformal prediction abstract (distribution-free coverage).
- `https://arxiv.org/abs/2102.11107` — causal representation learning abstract (transfer framing only).
- `https://jmlr.org/papers/v23/21-0888.html` — SMAC3 abstract (BO + racing; BSD licence).
- `https://raw.githubusercontent.com/automl/SMAC3/main/README.md`, `.../main/LICENSE.txt` — racing,
  RF default surrogate from 2.4.0, BSD-3-Clause.
- `https://raw.githubusercontent.com/hyperopt/hyperopt/master/hyperopt/tpe.py`,
  `.../README.md`, `.../pyproject.toml`, `.../LICENSE.txt` — TPE mechanics (gamma split, forgetting
  weights), BSD-3-Clause.
- `https://raw.githubusercontent.com/optuna/optuna/master/README.md`, `.../LICENSE` — pruning,
  MIT.
- `https://raw.githubusercontent.com/nmslib/hnswlib/master/README.md`, `.../LICENSE` — HNSW parameters,
  Apache-2.0.
- `https://raw.githubusercontent.com/nmslib/nmslib/master/README.md` — NMSLIB, Apache-2.0.
- `https://raw.githubusercontent.com/facebookresearch/faiss/main/README.md`,
  `.../faiss/impl/HNSW.h`, `.../faiss/IndexHNSW.h`, `.../faiss/IndexIVFPQ.h`, `.../LICENSE` — HNSW
  defaults and stats, IVF-PQ, MIT.
- `https://raw.githubusercontent.com/scikit-learn/scikit-learn/main/COPYING` — BSD-3-Clause.
- `https://raw.githubusercontent.com/automl/auto-sklearn/master/README.md`, `.../LICENSE.txt` — BSD-3-Clause.
- `https://raw.githubusercontent.com/microsoft/LightGBM/master/LICENSE` — MIT.
- `https://raw.githubusercontent.com/scikit-learn-contrib/MAPIE/master/LICENSE` — BSD-3-Clause.
- `https://raw.githubusercontent.com/scikit-learn-contrib/hdbscan/master/README.rst`,
  `.../LICENSE` — BSD-3-Clause (density clustering; considered for family definition, not adopted — S1 owns it).
- `https://raw.githubusercontent.com/facebook/Ax/main/LICENSE` — MIT.
- `https://raw.githubusercontent.com/facebook/prophet/main/LICENSE` — MIT.
- `https://ml.informatik.uni-freiburg.de/focus-groups/hyperparameter-optimization/` — HPO research
  topics (multi-fidelity, learning-curve extrapolation) — used only to confirm the field's current
  framing.
- Failed fetches (recorded so a successor does not repeat them): SATzilla JAIR PDF (403),
  SMAC JMLR PDF (404), irace repo pages (404), `ml.informatik.uni-freiburg.de` SMAC PDF (404),
  MAPIE README (404), hnswlib README under `master` path variants (404 for some).

## 9. Unverified background

- `[LIT-UNVERIFIED]` Xu, Hutter, Hoos, Leyton-Brown, SATzilla (JAIR 2008) — the canonical
  feature-based selection system; the fetched PDF returned 403.
- `[LIT-UNVERIFIED]` Hutter, Hoos, Leyton-Brown, SMAC (JMLR 2011) and the SMAC3 JMLR 2022 paper body
  (only its abstract page was fetched).
- `[LIT-UNVERIFIED]` Bergstra, Yamins, Cox (ICML 2013) and Bergstra et al. (NeurIPS 2011, TPE) — cited
  by hyperopt's README, not fetched.
- `[LIT-UNVERIFIED]` Li et al. (Hyperband, JMLR 2018); Jamieson & Talwalkar (SHA 2016).
- `[LIT-UNVERIFIED]` Auer et al. (EXP3, UCB1); Thompson (1933); Slivkins' bandits survey.
- `[LIT-UNVERIFIED]` irace (López-Ibáñez et al.) and ParamILS (Hutter et al.) — no page or licence read.
- `[LIT-UNVERIFIED]` Rudin, "stop explaining black-box machine learning models" (Nature MI 2019).
- `[LIT-UNVERIFIED]` Kotthoff-style portfolio papers; Kadioglu et al. per-instance algorithm
  configuration.
- `[LIT-UNVERIFIED]` EAX (Nagata & Kobayashi) — EAX applicability at n ≤ ~11k is taken from the
  programme's own protocol, not from a fetched source.
