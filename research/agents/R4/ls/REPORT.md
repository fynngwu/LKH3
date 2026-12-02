# R4-LS lab report — search landscape, dynamics, state features

Route LS. Opened 2026-12-02 17:4x Asia/Shanghai. Charter: `research/RESEARCH_PROMPT_ROUND4.md`.
Method family: MF-06 (landscape/long-run control).

## Question

Is there a **computable state descriptor** of an LKH / near-optimal local search, at
1–30 s on n = 300…5000, that predicts something a solver can act on
— will the next trial improve, has the run found its final best, is the current
best a good basin, how far is best from the achievable plateau — **beyond simple
time-based predictors**? And does acting on it improve real performance under a
*frozen* control?

## Inherited negatives (not to be repeated)

* stall-detection + restart at 60 s, n≈1k: no gain (M-F, MF-00e).
* trial-budget scheduling: no gain (R1, MF-00a).
* improvement stops by T/2 in every measured run (M-b/M-c refuted, M-a record
  process survived).

## Plan

1. Instrument LKH (copy-patch build under `vendor/builds/r4-src-ls`, defaults
   off) to emit per-trial records: trial index, wall time, cost after trial,
   kick type/strength if visible. Real dev instances, primary budgets from
   `suites.json` (2 s, 10 s — then 5 s / 30 s), several seeds.
2. State features: elapsed fraction (control), time, trial index, improvement
   rate windows, log-log slope of best-vs-time, plateau distance (LKH long-run
   estimate, offline), distinct-outcome count, kick-loss distribution, Δbest
   autocorrelation, repeat detection. Classifier "will any future trial beat the
   current best?" with leave-one-instance-out CV, AUC vs **elapsed-time-only
   baseline**. Then regression of remaining improvement.
3. Control only if step 2 beats time baseline; pre-register with the Lead, give
   a manifest.
4. Distribution of the last-improvement time fraction (takes on the M-F claim).

## Pre-registered experiments

(none yet — see below when planning; every experiment gets one prediction, a
direction, a regime, and a ≥100 ppm relevance bar for solver claims)

## Log

* 17:40 reading charter, method registry, evaluation README/suites.

## Log (continued)

* 17:41 Built `vendor/builds/r4-src-ls` (copy of `vendor/lkh3-official` + `r4ls_trace.patch.sh`).
  New parameter **`R4_TRACE_FILE`**: one TSV record per trial
  (`run, trial, seconds_since_run_entry, trial_cost, prev_better, improved, rand_state`).
  `trial_cost` = local-optimum cost from `LinKernighan()` **before** the merge with
  the best tour (the actual new sample); `prev_better` is `BetterCost` at trial start.
  Defaults inert: without `R4_TRACE_FILE` the binary's tour on pr1002 s1 is
  bit-identical to the reference (verified via `read_tour`). Load at build: n/a (no
  timing dependency).
* 17:44–17:52 **Three structural facts that decide the whole route** (all from source
  + own traces):
  1. `MaxTrials` defaults to `n` (`ReadProblem.c:504-505`) and LKH breaks out of the
     trial loop on the run-deadline clock **including preprocessing**
     (`ReadProblem.c:755` `StartTime = LastTime + 0.2*(TimeLimit - Total/1000)`,
     `FindTour.c:71`). So wall budgets at n≤1500 buy **Tick/rans** trials, or zero
     — pr1002 finishes all 1002 trials in 0.7 s and is at the **optimum** (259045,
     Reference tour exists, offline check only), pr2392 at 378032–378054 vs real 378054²
     (0.6 s wall, 23.8 s — see Design decision (P) below).
  2. The LKH run is therefore a **finite-up-to-n tournament**; with exchangeable
     per-trial outcomes the expected number of improvements is H_n
     + [L-MF-00?] (n≈1000 ⇒ ≈7). Observed 1–4.
     The **last-improvement fraction** is therefore a bounded-size extreme
     statistic (KV-T3 below), not a "stall".
  3. The kick is **off** for symmetric TSP (`LinKernighan.c:84`, `OnlyOptimalTourMerge`),
     so each trial's only trial-level randomness is the start node draw
     `Random() % n` (`FindTour.c:73-80`). That is the object of KV-T3.
* **Design decision (P) — primary regime.** Wall budgets at n ∈ [300,1500] do not
  reach 1–30 s at all; the real budget spenders at 2–10 s are n≈2k–2.4k. The
  immune and residential freedom (TESTING) are *not* in the dev split and reference
  optima are forbidden to a solver, so the study runs at n=1002…2392 with
  **MAX_TRIALS censoring** (`wall_max_trials`) where LKH's default n trials would
  exceed the budget. Personal incidence below (**X4-LS-001** after the run).

### Pre-registration — E1 (trace + feature study; written before the main run)

*Cells*: dev instances pr1002, pr2392, d1291, fl1400, u1817, nrw1379; seeds 1–4;
budgets 2 s and 10 s; `MAX_TRIALS = min(n, trials that fit)`. Command:
`.venv/bin/python tsp/routes/r4_ls/collect.py --plan tsp/routes/r4_ls/data/plan_main.json`.
*Labelled rows*: for each (run, trial index t) with t < T, the label is
`Y_t = 1{min cost of trials t+1..T < best cost of trials 1..t}` ("will any future
trial beat the current best?").
*Features*: control = elapsed fraction t/T (plus the raw trial index t); state =
improvement rate over trailing windows, log-log slope of best-vs-trial, distinct-cost
count, repeat rate, Δbest autocorrelation, current-best rank statistic, etc.
*CV*: leave-one-instance-out.
*Prediction*: if the state descriptor has power **beyond time**, LOO-CV AUC must beat
the elapsed-time-only model by ≥ 0.03 absolute on the pooled T>t rows; if the trial
process is an exchangeable tournament (**KV-T3**), no state feature can beat
`1 - p_t = best_rank/…`-based predictors except through the *gaps*, and AUC(state) −
AUC(time) ≈ 0. REFUTED otherwise.
*Relevance*: AUC/AUC-CI are intermediate evidence only (never solver evidence).

### Deterministic finding F1 (17:56) — the wall budget does not buy trials at these n

Trace of the feasibility runs (`data/raw/feas/`, tag `feas`, 4 instances × {0.5 s, ∞}):

| instance | n | Budget 0.5 s | Budget ∞ | preprocessing (A) |
|---|---|---|---|---|
| pr1002 | 1002 | **0 trials**, no tour at all | 1002 trials / 0.94 s = optimum 259045 | 0.77 s |
| pr2392 | 2392 | 0 trials | 2392 trials / 23.8 s | **2.0 s** |
| u1817 | 1817 | 0 trials | 1817 trials / 31.2 s | 2.0 s |
| fl1400 | 1400 | 0 trials | 1400 trials / 123.8 s | 1.1 s |

Mechanism (source): the run deadline is `StartTime + 0.2*(T-0.2) + T` with
`StartTime` minimax-enhanced at *almost zero* cost (spacing 1e-3) on RANS
parameter points, and it is checked before every trial with `>`, not `>=`.
Hence **the only wall budgets that yield a trial count in (0, n) are the sliver
(0.2·0.8·T, 0.2·0.8·T + trial_time)**. A 0.01 s budget succeeds, 0.5 s does not.
* This refutes any "elapsed fraction" state variable below ≈1.2 s on n≤1500 (90%
  of the wall budget is preprocessing); it also explains the (unexplained in earlier
  notes) "pr1002 stops at exactly n trials at 1.8 s with budget 20": the old build
  and the frozen trial budget at n. (My "pr2392 improved later at B=100" is hence
  *not* a counterexample to the M-F M-b/c "improvement stops by T/2" finding:
  same body of code, but with 800-trial censoring.)
* Real budget spenders at 2–10 s on dev are n≈2.4k–2.4k only: the suite's primary
  budgets are effectively "no trials" for the dev split — a finding for EV.
* Consequence for the control design: an LKH-side trial control must be gated on
  `(time > A + f·(0.8 T − A))` for a small f; any f reaching the level −∞ at the
  end of the run. This is exactly the policy hypothesised to be inert in the last
  rows of the main traces (decoys are weak: M0 null below).
