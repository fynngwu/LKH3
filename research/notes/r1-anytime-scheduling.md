# R1 — Budget-aware anytime scheduling for LKH-3 (lab notebook)

**STATUS: AUXILIARY (demoted by programme pivot 2026-12-01).** The programme's
primary objective changed to mathematics-driven TSP discovery; scheduling and
parameter tuning are auxiliary tooling. This notebook is frozen after
2026-12-01 (a few in-flight cells from `plan3_u5k.json` are included as they
landed; no further sweeps were started). Everything below is nonetheless
reproducible from `tsp/routes/r1_sched/plan*.json` and
`tsp/runs/r1sched/<tag>/...`. Durable facts for fair evaluation are collected in
the section **"DURABLE FACTS"** at the end; read that first.

Append-only. Owner: sched-lab. Write scope: `tsp/routes/r1_sched/**`,
`tsp/runs/r1sched/**`, this file, `research/findings/F1-*`.

## Protocol (fixed for every number below)

* One LKH process at a time, `taskset -c 4`; other programme agents were running
  2–4 single-threaded jobs on *other* cores (cores 15/20/21 etc.), total machine
  load ≈ 1–4 on 24 cores. Runs are not interleaved across configs by design;
  configs are ordered within a sweep and every sweep records wall clock.
* LKH-3.0.6 official binary `vendor/lkh3-official/LKH`, one process per cell,
  `RUNS=1`, fixed `SEED`, wall budget `B` = LKH `TIME_LIMIT`, external kill at
  `B + grace` with harness grace (`max(2, 0.3B)`) unless noted.
* **Timing convention relevant to the whole programme**: with `TRACE_LEVEL=1`
  LKH prints per-trial lines `* T: Cost = C, Time = t` where `t` is measured from
  the START OF `FindTour`, i.e. **it excludes preprocessing**. True wall time of
  a trial ≈ `preprocessing_time + t`. We therefore record two fields:
  `cost_at_budget_wall` (event counted only if `preproc_s + t <= B`; this is the
  honest anytime number and the one used in all tables) and
  `cost_at_budget_legacy` (event counted if `t <= B`, which is what
  `tsp/harness.py:_parse_anytime_lkh` currently does). For large n the legacy
  convention credits trials to wall times up to `preproc_s` seconds earlier than
  they actually happened — a systematic optimism of the LKH baseline that grows
  with n (≈0.7 s at n=1k, ≈3.8 s at n=2.4k, ≈24.6 s at n=5k default).
  → reported to Lead as a shared-harness issue.
* Driver: `tsp/routes/r1_sched/run_lkh.py` (writes par file, runs, parses; one
  row per cell into `results/*.csv`, full log+meta per cell under
  `tsp/runs/r1sched/<tag>/<instance>/<B>s/seed<S>/`). Plans: `plan*.json`.

## 2026-12-01 — P1: where does LKH-3 preprocessing time go? (n sweep)

`TIME_LIMIT=1`, default params, seed 1 (so the run stops right after
preprocessing; wall ≈ preprocessing time). `results/phase1_preproc.csv`.

| instance | n | preproc s | ascent s | trials in 1 s | note |
|---|---|---|---|---|---|
| eil101 | 101 | 0.01 | 0.01 | 2 | |
| pr1002 | 1002 | 0.87 | 0.87 | 5 | |
| u1k | 1000 | 0.71 | 0.69 | 3 | |
| c1k | 1000 | 0.65 | 0.63 | 6 | |
| g1k | 1000 | 0.70 | 0.69 | 8 | |
| pr2392 | 2392 | **3.81** | 3.75 | 0 | no trial fits in 1 s |
| pcb3038 | 3038 | **6.44** | 6.30 | 0 | |
| fnl4461 | 4461 | **17.22** | 16.66 | 0 | |
| u5k | 5000 | **24.63** | 23.48 | 0 | |
| c5k | 5000 | **26.67** | 25.53 | 0 | |

Decomposition at n=5000, `CANDIDATE_SET_TYPE=ALPHA` (default), `INITIAL_PERIOD`
varied (default `INITIAL_PERIOD = max(100, n/2) = 2500`):
ascent time 4.08 s (IP=0) → 6.51 (IP=100) → 6.82 (IP=250) → 14.66 (IP=1000) →
23.48 (IP=2500). So:
1. **O(n²) alpha-candidate generation** is a large fixed floor (≈4–5 s at
   n=5000; `GenerateCandidates` scans all node pairs — documented O(n²) in the
   source) and is untouched by INITIAL_PERIOD;
2. **subgradient ascent** cost grows ≈ linearly in `INITIAL_PERIOD` (each unit
   = one minimum-1-tree computation, ≈5–7 ms at n=5000). Default
   `INITIAL_PERIOD=n/2` is what turns 4 s into 25 s at n=5000.

Consequence: default LKH-3 cannot produce *any* tour at u5k/c5k for B=10 (needs
24.6/26.7 s preprocessing; harness kills at B+grace=13 s) and spends 17.2/60 s at
fnl4461 B=10. Reproduces the calibration evidence, and locates it: it is not
"LKH is slow", it is `INITIAL_PERIOD=n/2` + O(n²) alpha generation.

## 2026-12-01 — P2: candidate-set types and ascent depth (preprocessing price)

`TIME_LIMIT=1`, seed 1. `results/phase2_candset.csv` (preproc / ascent / lower
bound / trials within 1 s).

n=5000 (u5k):
| config | preproc s | ascent s | lower bound | trials≤1s |
|---|---|---|---|---|
| ALPHA default (IP=2500) | 24.63 | 23.48 | 5,041,835 | 0 |
| ALPHA IP=100 | 7.64 | 6.51 | 5,041,390 | 0 |
| ALPHA IP=0 | 5.24 | 4.08 | 4,601,756 | 0 |
| DELAUNAY default (IP=2500) | 13.09 | 13.06 | **5,041,792** | 0 |
| DELAUNAY IP=500 | — | — | — | (phase3) |
| DELAUNAY IP=100 | **0.71** | 0.67 | 5,039,453 | 2 |
| DELAUNAY IP=0 | **0.10** | 0.07 | 4,601,756 | 5 |
| POPMUSIC IP=100 | 2.98 | 2.96 | 5,039,541 | 0 |
| POPMUSIC IP=0 | 3.43 | 3.40 | 4,602,821 | 0 |
| NEAREST (no ascent) | 0.05 | — | — | 3 |
| QUADRANT (no ascent) | 0.06 | — | — | 6 |
| ALPHA IP=0, MAX_CANDIDATES=10 | 9.02* | 7.11* | 4,601,756 | 0 |
| ALPHA default, MAX_CANDIDATES=10 | 31.6 | 30.4 | 5,041,835 | 0 |

Same qualitative pattern at fnl4461 (17.2 s default → 0.48 s DELAUNAY IP=100,
LB 181,566 vs 181,490), pcb3038 (6.44 → 0.25), pr2392 (3.81 → 0.19), pr1002
(0.87 → 0.07). \*the two MAX_CANDIDATES=10/IP=0 cells look inconsistent with the
IP=0/MC=5 cells in both directions (u5k 9.02 vs 5.24; fnl4461 3.58 vs 6.00) —
treat as suspect until re-measured; not used for any decision.

Findings that drive the policy:
1. `CANDIDATE_SET_TYPE=DELAUNAY` **removes the O(n²) alpha-generation floor**
   (0.10 s vs 4.1 s at n=5000) and, with full ascent, reaches the same dual
   bound as ALPHA (5,041,792 vs 5,041,835). DELAUNAY+IP=100 costs 0.71 s total
   at n=5000 and reaches LB 5,039,453 (0.05% below full ascent).
2. Depth of ascent still buys dual quality (LB), but it is priced at ≈6.7 ms per
   unit of INITIAL_PERIOD at n=5000 (Delaunay sparse graph, same order as the
   50-candidate ascent graph). At n≥3000, any IP ≥ ~500 dominates the budget.
3. NEAREST/QUADRANT skip the ascent entirely (0.05 s) and get *some* tour
   immediately, but have no dual information.

## Open questions / next (P3)
* Quality vs wall-time frontier per config at fixed budgets 10/60/180 (u5k first,
  then c5k/pcb3038/fnl4461): does cutting preprocessing recover enough trials to
  beat default ALPHA search? (In progress: `plan3_u5k.json`.)
* Budget-aware policy: `INITIAL_PERIOD = f(n,B)`, candidate type switch at the
  budget horizon where default preprocessing would eat the budget; staged
  cheap-incumbent → refined-search with `INITIAL_TOUR_FILE`.
* Verify `INITIAL_TOUR_FILE` is accepted for TSP and whether a warm start
  helps (LKH only uses the initial-tour edges for trial 1 — `ChooseInitialTour`
  rule B is Trial==1 only, so expectations are low).

## 2026-12-01 — P3: quality at B=60, u5k (10 configs, complete)

`plan3_u5k.json` (STARTED before the pivot; all 10 cells landed). All cells in
this sweep share the same load regime (machine load ≈12 from other agents; do
**not** compare these timings with P1/P2, which ran at load 1–3.5). seed 1,
TIME_LIMIT=60, wall-honest anytime costs. `results/phase3_u5k_B60.csv`.

| config | preproc s | trials executed | improving trials | cost@60s |
|---|---|---|---|---|
| ALPHA IP=100 | 7.99 | 1385 | 26 | **5,077,322** |
| DELAUNAY IP=100, MAX_CANDIDATES=8 | 0.67 | 428 | 19 | **5,077,322** |
| DELAUNAY IP=250 | 2.12 | 794 | 25 | 5,077,500 |
| POPMUSIC IP=100 | 2.51 | 1280 | 28 | 5,077,500 |
| DELAUNAY IP=500 | 3.17 | 545 | 35 | 5,077,603 |
| DELAUNAY IP=100 | 0.71 | 818 | 18 | 5,077,851 |
| default (ALPHA, IP=2500) | 32.94 | 414 | 20 | 5,077,931 |
| QUADRANT (no ascent) | 0.07 | 1028 | 33 | 5,079,801 |
| DELAUNAY IP=0 | 0.11 | 1000 | 41 | 5,082,498 |
| NEAREST (no ascent) | 0.03 | 923 | 52 | 5,084,851 |

Observations (u5k, B=60):
1. Under this load default LKH wastes 55% of the wall budget in preprocessing and
   the DELAUNAY configs get 2–3× the trials, yet **all dual-informed configs land
   within 0.012% of each other** (5.0773–5.0779 M) and even the ascent-free
   NEAREST/QUADRANT configs are only 0.1–0.14% worse. Extra trials beyond ~400
   do not buy cost: 1385 trials (ALPHA IP=100) ties 428 trials (DELAUNAY mc8).
   ⇒ the naive "cut preprocessing ⇒ more trials ⇒ better anytime" premise is
   **not supported** in this regime; the B=60 window has hit a slow tail where
   per-trial improvement probability is tiny regardless of candidate set.
2. Trial throughput is not config-invariant (14–23 trials/s; NEAREST ~15/s,
   ALPHA IP=100 23/s) and `Trial` is not a unit of work: report wall time, not
   trial counts, in comparisons.
3. The place where preprocessing genuinely decides the outcome is the budget
   horizon at/below `T_first_trial`: at B=10 u5k default produces **no tour at
   all** (TIME_LIMIT=10 < T_prep≈25–33 s; LKH checks the limit before trial 1 and
   writes nothing), while a DELAUNAY run gets a tour after ≤0.7 s.
4. Caveat: single seed, single instance, load-affected; differences below ~0.1%
   are not resolvable here.

## DURABLE FACTS (for fair evaluation and context; measured 2026-12-01)

Load caveat for every timing below: single process pinned `taskset -c 4`, but
ambient programme load varied (load avg 1.1–3.5 during P1/P2, ≈12 during P3;
other agents' jobs on cores 8–15, 18–21). Same-config repeatability was not
better than ≈±20–35% (u5k default preprocessing 24.6 s at load ≈3 vs 32.9 s at
load ≈12). Use these as order-of-magnitude facts, not precise constants.

### F1. LKH-3 default time-to-first-trial (preprocessing) vs n

Default config = ALPHA candidate set, `INITIAL_PERIOD = max(100, n/2)`,
`MAX_CANDIDATES = 5`, `ASCENT_CANDIDATES = 50`, RUNS=1. Preprocessing is
deterministic (seed-independent) and is *entirely* paid before the first trial.
`TIME_LIMIT=1` runs (stop right after preprocessing), `results/phase1_preproc.csv`:

| instance | n | preprocessing s | of which ascent s |
|---|---|---|---|
| eil101 | 101 | 0.01 | 0.01 |
| u1k / c1k / g1k | 1000 | 0.65–0.71 | 0.63–0.69 |
| pr1002 | 1002 | 0.87 | 0.87 |
| pr2392 | 2392 | 3.81 | 3.75 |
| pcb3038 | 3038 | 6.44 | 6.30 |
| fnl4461 | 4461 | 17.22 | 16.66 |
| u5k | 5000 | 24.63 | 23.48 |
| c5k | 5000 | 26.67 | 25.53 |

Fitted law over n ∈ [1000, 5000] (dev): **T_first_trial_default(n) ≈ 2.4e-7 ·
n^2.16 s** (residual −17% … +23%; power-law fit on log-log; not a proof).
Extrapolations for context: n=10k ≈ 100 s, n=20k ≈ 460 s (consistent with the
large-n lab's observation that B=30 s on u20k yields nothing). Instances with
clustered structure (c5k) are somewhat slower than uniform at the same n.

**Rule:** with LKH's `TIME_LIMIT=B` semantics a default LKH run emits **zero**
trials (and writes no tour file) whenever `B < T_first_trial_default(n)`. That is
an unconditional DNF, independent of the external kill grace. On the programme
budget ladder this makes dev cells (u5k,10 s), (c5k,10 s), (fnl4461,10 s) DNF by
construction. At B≥60 s the wasted fraction is 41–55% (n=5k, load-dependent),
17–29% (n=4461), 6–11% (n=3038), 6% (n=2392), 1–2% (n≤1002).

### F2. Composition of preprocessing: O(n²) candidate generation + ascent depth

Two additive components (`results/phase1_preproc.csv`, `phase2_candset.csv`):
1. **O(n²) alpha-candidate generation floor** — LKH's `GenerateCandidates` is
   documented O(n²) and is independent of `INITIAL_PERIOD`. Measured with
   `INITIAL_PERIOD=0`: 4.08 s at u5k, 4.81 s at fnl4461, 0.87 s at pcb3038,
   0.02–0.03 s at n≤2400 (the floor is per-node-pair, so it dominates only at
   n≳3000; u5k's full ALPHA default = 5.24 s at IP=0, i.e. 4.08 s ascent + 1.16 s
   final candidate selection).
2. **Subgradient ascent**, ≈ linear in `INITIAL_PERIOD` (each unit = one
   minimum-1-tree computation). u5k (n=5000), preprocessing / ascent:
   IP=0 → 5.24/4.08 s; IP=10 → 5.73/4.61; IP=30 → 6.32/5.14; IP=100 → 7.64/6.51;
   IP=250 → 8.07/6.82; IP=1000 → 15.89/14.66; IP=2500 (default) → 24.63/23.48.
   ⇒ marginal cost ≈ 6–9 ms per unit of INITIAL_PERIOD at n=5000, ≈1–2 ms at
   n=3000, ≈0.35 ms at n=1000. The default `INITIAL_PERIOD = n/2` is what turns
   a ~5 s preprocessing floor into 25–33 s at n=5000.

### F3. Cheaper ways to construct candidates (removes the O(n²) floor)

| config (n=5000, u5k) | preprocessing s | dual lower bound | trials in 1 s |
|---|---|---|---|
| ALPHA default (IP=2500) | 24.63 | 5,041,835 | 0 |
| ALPHA IP=100 | 7.64 | 5,041,390 | 0 |
| ALPHA IP=0 | 5.24 | 4,601,756 | 0 |
| DELAUNAY default (IP=2500) | 13.09 | 5,041,792 | 0 |
| DELAUNAY IP=100 | 0.71 | 5,039,453 | 2 |
| DELAUNAY IP=0 | 0.10 | 4,601,756 | 5 |
| POPMUSIC IP=100 | 2.98 | 5,039,541 | 0 |
| NEAREST (no ascent) | 0.05 | — | 3 |
| QUADRANT (no ascent) | 0.06 | — | 6 |

`CANDIDATE_SET_TYPE=DELAUNAY` (O(n log n) construction) with full ascent
reproduces the ALPHA dual bound to within 0.001% on u5k/fnl4461/pcb3038/pr2392
(5,041,792 vs 5,041,835; 181,566=181,566; 136,582=136,582; 373,484 vs 373,488)
at roughly half the preprocessing time; with IP=100 it costs <1 s at n=5000.
Same pattern at n=1000–3038 (DELAUNAY IP=100 preprocessing 0.07/0.19/0.25 s vs
default 0.87/3.81/6.44 s). Caveat: dual-bound equality is evidence about
candidate quality, not about anytime quality (see P3: equal final cost at B=60).

### F4. Trials executed vs (n, B) — selected cells

From `Trials.avg` in LKH statistics (actual trials executed, not improvements):

| cell | preproc s | trials executed | improving | cost@B (wall-honest) |
|---|---|---|---|---|
| eil101 B=1 default | 0.01 | 101 | 2 | 629 (optimum) |
| u1k B=1 default | 0.71 | 38 | 3 | 2,282,108 |
| pr1002 B=1 default | 0.87 | 113 | 5 | 259,045 (optimum) |
| pcb3038 B=1 default | 6.44 | 0 | 0 | DNF (B<T_prep) |
| pr1002 B=1 DELAUNAY IP=0 | 0.01 | 269 | 20 | (incomplete) |
| pr1002 B=1 DELAUNAY IP=100 | 0.07 | 489 | 9 | (incomplete) |
| pcb3038 B=1 DELAUNAY IP=0 | 0.04 | 36 | 11 | (incomplete) |
| u5k B=1 DELAUNAY IP=0 | 0.10 | 7 | 5 | (incomplete) |
| u5k B=1 NEAREST | 0.05 | 3 | 3 | (incomplete) |
| u5k B=60 default | 32.94 | 414 | 20 | 5,077,931 |
| u5k B=60 DELAUNAY IP=100 | 0.71 | 818 | 18 | 5,077,851 |
| u5k B=60 DELAUNAY IP=250 | 2.12 | 794 | 25 | 5,077,500 |
| u5k B=60 DELAUNAY IP=500 | 3.17 | 545 | 35 | 5,077,603 |

(note: trial counts for B=1 cells are censored by the 1 s limit; they are only
evidence of achievable throughput, not of quality.)

### F5. Measurement trap in `tsp/harness.py` (shared harness; reported to Lead)

For LKH, `_parse_anytime_lkh` parses `* T: Cost = C, Time = t` where `t` is
measured from the start of `FindTour` and **excludes preprocessing**; the harness
then uses `t <= budget` to build `cost_at_budget`. For LKH the wall time of that
event is `preprocessing_time + t`, so the harness credits LKH with improvements
that happened up to `T_first_trial` seconds *after* the budget (0.7 s at n=1k,
3.8 s at n=2.4k, 24.6–32.9 s at n=5k). Measured cells record both conventions
(`cost_at_budget_wall` vs `cost_at_budget_legacy`). Suggested minimal fix (Lead
owns harness): offset parsed event times by the `Preprocessing time = …` line, or
parse wall-clock by streaming the solver log. **Any LKH-vs-X anytime comparison
at n≳3000 must state which convention it uses.**

### F6. What was NOT done (pivot) and what would have been next

No budget-aware policy/solver was built (task deliberately frozen). Evidence at
the moment of freezing: at B=60/n=5000 cutting preprocessing (DELAUNAY IP=100,
0.7 s) gives 2× trials and identical cost (5.0779 M vs default 5.0779 M), so the
"more trials per budget" premise does not by itself buy quality in this regime;
the defensible win is the DNF boundary B < T_first_trial(n) (large n, short
budget), which any cheap-preprocessing variant converts into a valid tour.
Next experiments, if R1 were revived: (a) interleaved default-vs-DELAUNAY at
B=10/60/180 with 3 seeds on u5k/c5k/fnl4461/pcb3038 under one load regime;
(b) DELAUNAY full-ascent at long budgets (same dual, 11.5 s less preprocessing at
n=5000); (c) two-stage warm start (`INITIAL_TOUR_FILE` only affects trial 1 in
LKH's `ChooseInitialTour`, so expected effect is small); (d) fast alpha-candidate
generation in numpy (vectorised O(n²)) to get ALPHA-quality candidates for ≪4 s —
the only path to genuinely more alpha-quality trials at n≥5000.
