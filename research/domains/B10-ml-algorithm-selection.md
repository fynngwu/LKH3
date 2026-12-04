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

**What the existing data says.** Two numbers have to be kept apart. `tsp/runs/` holds **195
`meta.json` files in 7 families** (58 `eax`, 91 `r1sched`, 40 `sd_dev_*`, 3 `lkh`, 3 unverified
`largen` runs); **132** of them are `status/verified = true` **with a cost field** (63 are not: time-limit
exits, crashes, `largen`) and those 132 rows fall into **56 (instance, budget, seed) cells**, of which
**21** hold ≥ 2 library entries. The library slices evaluated below are the 131 of those rows that
carry exactly one library entry each (one row carries two entries and is dropped rather than
double-counted). The per-cell "spread" numbers below are computed on the **dominated-excluded** set
(entries that are behind on every cell at which they are present: `p1_nn`, `p3_nn`,
`p2_alpha_ip0_mc10`, `p2_pop_ip0`, `sd_dev_kick`, and the EAX `pop*_off*` parameter variants).
Corrected in place after AUD-V-6-001; the original wording is quoted in `## Correction history`.

| slice | library | cells | single-best gap | LOIO gap | per-cell winners |
|---|---|---|---|---|---|
| A1 (1 s, seed 1) | p1_nn, p1_quadrant, p2_delau_ip0, p2_delau_ip100 | 2 (fnl4461, pcb3038) | 79.8 ppm | 520.5 ppm | flips (delau_ip100 / delau_ip0) |
| A2 (60 s, seed 1) | 10 `p3_*` tags | 1 (u5k) | 0 ppm | n/a (1 instance) | alpha / `delau_ip100_mc8` tie |
| A3 (1 s) | 7 entries incl. default | 1 (pr1002) | 0 ppm | n/a | default |
| B1 (10 s, 2 seeds) | alpha, quad, kick, EAX-mixed, EAX-top1 | 8 | 195.9 ppm | 195.9 ppm | flips on 2/4 instances |

Three facts dominate. (i) The large per-cell spreads are carried by *dominated* entries — `kick` up to
**30 905 ppm** at d1291, the EAX population-size variants up to **44 802 ppm** at u5000 — which no
selector needs to predict because they are behind everywhere they appear. (ii) Among the
*non-dominated* entries the per-cell spread is **160–4 608 ppm**, and among the two *leading* entries
it is **0–1 240 ppm**: on fl1400 at 10 s three entries produce the identical integer cost, on u5000 all
six EAX variants share one cost at 60 s. (iii) The best fixed entry is **196 ppm** from the per-cell
best and leave-one-instance-out picking gains **nothing** over it (LOIO = 195.9 ppm), because on three
of the four B1 instances the same entry (alpha) wins on both seeds.

**Plain statement: no cell in `tsp/runs/` contains all of {LKH default, LKH QUADRANT, EAX}** — the count
is **0** (`overlap_revised.cells_with_default_and_quadrant_and_eax`). The three entries are never even
*co-present pairwise in a multi-seed cell*: LKH default appears only in single-seed `r1sched` cells,
LKH QUADRANT only there and in `sd_dev_quad` (3 budgets × 1 seed), and EAX only in `eax/` cells whose
instance names partly do not even match the LKH trees (`u5000` vs `u5k`, `u1000` vs `u1k`). The real
EAX/LKH cell overlap, after fixing the library key (every EAX parameter variant had been collapsed
into one "eax" entry), is **3 (instance, budget, seed) cells on 2 instances (eil101 5 s, pr2392 120 s,
pr2392 60 s), all single-seed**; the previously reported `eax_lkh_overlap = 1` was the artefact of a
byte-exact instance-string join and is **withdrawn** (`overlap_revised.old_definition_string_join`).
The user-named library therefore does not exist in the data; what exists is a set of single-seed,
partly name-mismatched fragments.

### 3.2 Seed noise is the binding constraint (`K6-B10-011`)

Between-seed ranges of a single entry, over the 20 entry-cells with ≥ 2 seeds, are **0.00–1.14 %**
(d1291 alpha 0.266 %, d1291 quadrant 0.077 %; the largest is `kick`, a dominated entry). The honest
floor for a per-cell *leading-entry* choice is therefore ~**2 600 ppm** (d1291) — that is **13×** the
196 ppm the whole library offers as its ideal-selector gap. The floor is not a nuisance statistic — it
*is* the resolution of any selection claim. At `s = 2` on 4 instances the only defensible statement is
"the non-dominated entries are within ~1 000–4 600 ppm of each other", and with **one** seed (23 of
the 24 multi-entry cells) it is "the winner is not identified". The field's answer (racing,
intensification, `K6-B10-004`/`-012`) is to avoid decisions on unresolved comparisons; ours must be
the same rule.

**Ratio, restated.** Ideal-selector gap 195.9 ppm (LOIO, same as the fixed baseline) versus a
per-instance leading-entry seed floor of ~2 600–4 600 ppm ⇒ **gap/floor ≈ 0.04–0.08**, i.e. the
selectable signal is one order of magnitude *below* the noise. The conclusion is unchanged and
stronger than before the correction: **selection across this library is unlearnable at the
replication we have** (one seed in 23 of 24 multi-entry cells; two seeds on four instances where the
signal is 196 ppm and the floor ≥ 2 600 ppm).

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

## Correction history

Correction 2026-12-04, after AUD-V-6-001 / S2 synthesis. Status of the conclusion: **unchanged and
stronger** (gap 196 ppm versus a floor of 2 600–4 600 ppm, ratio 0.04–0.08). Sentences changed, quoted
verbatim as first written, each with what replaced it:

1. *"`libsel_bound.json`, 132 verified cells, 7 families"* → **wrong unit**. 132 is the number of
   verified `meta.json` **rows** (of 195 in the tree); the rows fall into **56 cells**, of which 21
   hold ≥ 2 entries; the slices use 131 rows (one row carries two entries). Both numbers are now
   stated, with the 195-row denominator.
2. *"the only EAX/LKH overlap is a single cell (`eax_lkh_overlap = 1`)"* → **withdrawn as an artefact
   of a byte-exact instance-string join** (the EAX tree names `u5000` where the LKH tree names `u5k`),
   compounded by collapsing all EAX parameter variants into one entry. Recomputed with a corrected
   library key: **3 cells, 2 instances,** all single-seed.
3. *"no cell in `tsp/runs/` contains both an EAX run and an LKH run of the same configuration"* and the
   surrounding implication that a comparable {default, quadrant, EAX} library exists → now stated
   plainly: **0 cells contain all three entries**, the library as named by the user does not exist in
   the data, and only fragments do.
4. *"the LKH-only spread (alpha/quad/kick) is 445–1 468 ppm"* / *"the LKH-only spread ranges
   445–1 468 ppm"* → wrong construction (it compared each cell's range against the per-cell best
   rather than one normaliser, and included the dominated `kick` entry). Corrected to
   **non-dominated per-cell spread 160–4 608 ppm** (B1-only cells: 371–4 350 ppm; d1291 quadrant's
   own seed range 784 ppm; leading-entry-pair floor up to 2 649 ppm at d1291); every affected record
   states the range it uses and its denominator.
5. *"the differences are 8–471 ppm"* (between leading entries) → corrected to **0–1 240 ppm**, computed
   per leading pair on the non-dominated set.

Consequence for readers: every number in §3.1–3.2 above is the corrected one; any earlier copy of
this report, of `K6-B10-001`/`K6-B10-011`/`H6-B10-001`, or of `research/routes/B10/REPORT.md` that
carries 445–1 468 ppm, `eax_lkh_overlap = 1`, or "132 cells" is superseded by this section.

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
