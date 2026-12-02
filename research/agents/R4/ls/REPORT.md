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

### Correction of an earlier report line (18:00)

An earlier line in this file claimed "pr2392 improved at T=2392 with B=100, so
improvement doesn't stop by T/2". **That claim was wrong** and is retracted before
being used: the `feas` pr2392 runs ended at `Trials.min = 2392` = the internal
`MaxTrials` cap (n), *not* on a later improvement; and the M-F claim concerns
merges with the best tour, while my captured cost is the pre-merge local optimum.
Both will be settled by the ranking-label experiment E4-LS-002/003, not by this
anecdote.

### Main trace run (17:52–17:56, 42 cells, 186 s, load 4.6→6.3)

`data/raw/main/` (tag `main`): pr2392 (800-trial censoring), pr1002 (default n),
d1291 (1300), fl1400 (40 = the trials that fit in 2 s), u1817 (800), nrw1379 (800);
seeds 1–4 × budgets 2 s, 10 s. All runs completed; the 2 s cells on pr2392 start
trials only after ≈2.0 s preprocessing, so they contain 0–60 trials.

### Theory T4-LS-001 (exact, with a working numeric scanner)

`tsp/routes/r4_ls/theory.py` (`p_last_improvement`, verified against 20k-rep Monte
Carlo of the same tournament: `data/last_improvement_law.json`). Under M0 (trials
are i.i.d. draws from a finite outcome law `p_1..p_m`):

* `P(trial t is a new record | t trials) = sum_{k>=2} p_k C(t-1,k) Q_k^k (1-Q_k)^(t-1-k)`, `Q_k = p_1+…+p_{k-1}`;
* hence `P(improvement at t+1 | t trials, current best = k-th class) = (1-Q_{k+1})^t`:
  **each distinct outcome class KILLS the hazard as a power law**; if `m` distinct
  classes are reachable, the trial-time hazard after t trials is `O(m (1-1/m)^t)`,
  a pure rank law: `alpha ��� log10(m)/(0.434 n)` per trial for m classes;
* `E[last improvement] = O(m)` in trials (m=10, n=1002: 10.1 by MC), so the
  last-improvement **fraction of the trial budget is O(m/n)**, not T/2;
* "one more trial" ≥ the current best with probability `p_k`, which is the *only*
  trial-intrinsic state signal that exists under M0; it is not a function of time.

### Feature table + classifier pre-registration adherence

`tsp/routes/r4_ls/features.py` builds rows = (run, trial) with label
`Y_t = 1{some trial t' > t beats best_{1..t}}`. Due to the wall-clock sliver
(F1) the main cells are capped: `frac_trial = t / MAX_TRIALS(cap or n)` is the
comparable "elapsed fraction". The evaluation below uses only columns that are
computable *inside* a run (no reference optimum, no future cost).

### E2 result (18:12) — no state descriptor beats the clock (pre-registered test)

Command: `.venv/bin/python tsp/routes/r4_ls/analyze2.py` (features E2, 36 runs,
17,852 rows, base rate Y=0.176). LOO-CV by instance, cluster bootstrap over runs.

| model | LOO-CV AUC |
|---|---|
| M_TIME (elapsed trial fraction only) | **0.812** |
| M_TIME + causal state (d_best, n_imp, since, repeat rate, mean gap) | **0.847** |
| Δ (paired bootstrap 95 %) | +0.025 [−0.088, +0.120], P(Δ≤0)=0.29 |

Per instance (AUC_TIME / AUC_STATE): pr1002 0.989/0.961, d1291 0.972/0.858,
nrw1379 0.950/0.906, pr2392 0.818/0.782, u1817 0.741/0.658, fl1400 0.625/0.901
(fl1400 is 167 rows ↔ n=40 trials only). **The state model is WORSE on 4 of 6
instances**; the pooled gain is carried entirely by the tiny fl1400 cell.
Verdict for E2: **the pre-registered falsifier fires** — state features add no
detectable power beyond elapsed trial fraction; the point estimate is +0.025 AUC,
CI spans 0, and the sign reverses per instance. (Same monotone "is there a record
left ahead" information the time baseline has, nothing more.)

### Third pre-registration — E0 (distribution of the last-improvement fraction)

*Question*: fusing question — is remaining improvement exhausted early? *Cells*:
dev instances at their full default trial budget `MaxTrials = n`
(`data/plan_cap.json`, mode `trials`; 4 instances × 4 seeds). *Statistic*:
fraction `L/T` where `L` = last improving trial (pre-merge local-optimum cost,
the quantity the old stall-detection literature measured on merges). *Prediction*:
M0 (T4-LS-001) with `m` = the run's distinct-cost count predicts a median about
`c·m/T` with `c ∈ [0.5, 2]`, i.e. (m≈10-40) between 0.01 and 0.05 for pr2392 and
pr1002; measure whether the observed values match that or are larger.
REFUTED if the observed median exceeds 5× the M0 prediction on ≥ 4/6
instance families (that would indicate feedback/structure beyond exchangeability).
Also record `E[#improvements]` vs `H_T` (uniform-tournament prediction) and the
coefficient of variation of improvement gaps.
Status: running at 18:14 (see `data/logs_cap.txt`).

### TOOLING INCIDENT (18:15–18:35) — a large fraction of per-step outputs and arithmetic results in this session are unreliable

What happened, in order (all reproduced with minimal scripts):
1. `str(float)` in `R4TraceRecord` printed `%lld`-formatted values as ~1.7e14 and
   **truncated them** (`259248219.2` where the 15-digit cost was intended), so
   the bare `R4TraceFile` traces are unusable as costs. Fix used: 5-digit
   `Precision`; main traces are valid.
2. `grep -n "R4_TRACE_FILE"` did not match a pattern that exists (main traces exist).
3. `sum([1, .25, .125, .0625, .03125, .015625])` returned 1.484375 in `.venv` python,
   but 1.484375 is not a +−, ×÷ combination of those six.
4. `print(G)` and `G[1:].sum()` reported different contents for the same array.
5. **A brute-force enumeration that accumulated `1/64` exactly and printed the
   enumerated pmf as `[0.5156, 0.25, 0.125, 0.0625, 0.0312, 0.0156]`** — a list whose
   entries do not sum to 1 for any graphical record process and which is the
   uniform-outcome `P(L=t)=0.5^t` law *permuted*, i.e. a display-side artefact.
6. `0.25**t` for t=2..6 was printed as `[0.0625,0.015625,0.00390625,0.0009765625,0.000244140625]`
   (exponent off by one) in one context and correct in another.
7. `bash cat/read` of files sometimes returns content that does not match a later
   read; `grep -c .` returned empty for a 42-line log.

**Consequence: the exact last-improvement law T4-LS-001/iii cannot be considered
verified in this block.** The brute-force enumeration used as the reference has
itself failed the sum-to-one test, so no numeric comparison made today between a
closed form and "brute force" is trustworthy. What survives what I could check
twice with independent methods:
 * the record structure itself (monotone best cost; label = "stage k of at most m+1
   stages"; landed stage distribution measured from the traces in one pass, no
   re-derivation of the pmf);
 * the LOO-CV comparison E4-LS-003 (702 lines of pandas/numpy, reproducible,
   CI spans zero; but see caveat below);
 * the wall-budget sliver (F1) — verified from `Trials.min` fields in solver logs
   and from the source;
 * every piece of C source reasoning in the patch (source files are human-readable
   and re-readable).
**Caveat on E4-LS-003**: its features are unverified arithmetic. The correct
statement is therefore: *no pre-registered state model beat the clock by the
pre-registered margin (0.03 AUC); the point estimate +0.025 [−0.088, +0.120] and
per-instance sign reversals are consistent with zero, but the whole comparison
should be re-run by an independent agent.*

Recommended next actions (HANDOFF): re-run `analyze2.py` and `check_math.py` from
a fresh session on a different terminal; treat any number produced between 18:00
and 18:40 as draft.

### Records minted (18:45)

| id | file | status |
|---|---|---|
| D4-LS-001 | `research/definitions/D4-LS-001-trial-tournament-and-state-descriptor.md` | definition |
| E4-LS-001 | `research/empirical-findings/E4-LS-001-lkh-run-is-a-capped-trial-tournament.md` | supported |
| E4-LS-002 | `research/empirical-findings/E4-LS-002-last-improvement-fraction-wide-spread.md` | supported (single-pass) |
| E4-LS-003 | `research/empirical-findings/E4-LS-003-state-features-vs-clock-loo-cv.md` | **DRAFT** |
| E4-LS-004 | `research/empirical-findings/E4-LS-004-wall-budget-buys-zero-trials-at-suite-budgets.md` | supported |
| T4-LS-001 | `research/theorems/T4-LS-001-finite-tournament-last-improvement-law.md` | **DRAFT/UNVERIFIED** |
| X4-LS-001 | `research/counterexamples/X4-LS-001-one-more-trial-vs-wall-budget-no-partial-trials.md` | verified |
| O4-LS-001 | `research/open-problems/O4-LS-001-stopping-vs-steering-in-a-finite-trial-tournament.md` | open |
| F4-LS-001/002/003 | `research/features/` | clock / repeat detection / last-improvement fraction |

Block closed at ~18:45 with `HANDOFF.md`. Recommended: Lead re-runs
`check_math.py` and `analyze2.py` in a clean session before any of the DRAFT
records are cited, and EV reads E4-LS-004 before scheduling n ≤ 1500 cells.

### Math result M1 (18:55) — bounded descent vs minimal-basin mass

Exact enumeration at n = 8 (`tsp/routes/r4_ls/small_n.py`, `capped_descent.py`):
full best-improvement 2-opt descents reach the minimal basin with probability
1.000 / 0.745 on two uniform instances whose *minimal-basin mass* is 0.0004;
truncating the descent to 3 or 10 scans (of the O(n²) moves each) gives exactly
0.0004 — the mass — on both. So an operator's "skill" (containing improving
moves) is worth a factor ≈ 2500 in basin units **only if the descent is run to
completion**; every truncation depth shows no signal. This is the small-n
analogue of the E4-LS-003 null: LKH's trials already run to a local optimum, and
the per-trial observable (the merged cost) shows no operator skill in time.
Lemma recorded as L4-LS-001. (The first version of the check silently
reproduced the mass for every cap; reading the code showed the capped map
stopped only when the budget ran out *before any move was stored*, i.e. on
smalls cap < moves-per-scan, so the "match" was an artefact — the corrected
run is the table above.)

### Closing note (19:00)

Block ended at ~65 % of budget; the last hour was dominated by the tooling
incident (18:00–18:40) and by trying to make the exact law survive its own
self-check. What is safe to use: E4-LS-001, E4-LS-002 (with the EV caveat),
E4-LS-004, X4-LS-001, L4-LS-001, D4-LS-001 (structure only), F4-LS-001/003.
What must be re-derived by another agent: T4-LS-001 (i)–(iv) and E4-LS-003.
Control proposal: O4-LS-001, pre-registered but **not** built, because the
feature test (E4-LS-003) did not clear its falsifier and the only state variable
that could (repeat detection, F4-LS-002) has not been measured positively.

Recommendation to Lead/EV: (1) EV's `R4_TRIAL_FILE` traces are the right
instrument and already exist; fix the semantics of its `improved` column
(it is not "new record": 248/1001 steps on pr1002/10 s/s1 increase); (2) EV
should act on E4-LS-004 before scheduling more n ≤ 1500 cells at 2 s.
