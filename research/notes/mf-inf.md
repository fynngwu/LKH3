# M-F — information theory & statistical physics of TSP search (lab notebook, append-only)
Owner: math-inf (sched-lab). Scope: tsp/routes/mf_info/**, KB records *-MF-*, this file.
Route report/handoff: research/routes/MF/{REPORT,HANDOFF}.md.

## 2026-12-01 first block (cut short by session handoff)

### Instrument
LKH-3 (`vendor/lkh3-official/LKH`), one process per core, ≤2 concurrent, pinned
`taskset -c 13`/`-c 14`. Per-run params: `CANDIDATE_SET_TYPE=DELAUNAY`,
`INITIAL_PERIOD=100`, `MAX_CANDIDATES=5`, `RUNS=1`, `TRACE_LEVEL=2`,
`TIME_LIMIT=B`, `SEED=seed`. DELAUNAY+IP100 gives ≤0.7 s preprocessing at n=5000
(see R1 notebook DURABLE FACTS), so nearly all budget is trials; TRACE_LEVEL=2
prints EVERY trial (`* t: ...` improving, `  t: ...` non-improving) with
FindTour-relative times → the raw material for hazard estimation.

### Generated data (complete cells)
`tsp/routes/mf_info/data/logs/`:
| cell | instance | n | B s | seeds | runs done |
|---|---|---|---|---|---|
| haz_u1k | u1k | 1000 | 20 | 1–8 | 8 |
| haz_pr1002 | pr1002 | 1002 | 20 | 1–8 | 8 (anomalous, see below) |
| haz_pcb3038 | pcb3038 | 3038 | 30 | 1–8 | 6 (seeds 1–6) |
| haz_u5k | u5k | 5000 | 60 | 1–8 | 0 (killed at handoff) |
| ens_u5k_b5 | u5k | 5000 | 5 | 1–16 | 0 (killed at handoff) |
Commands:
```
.venv/bin/python tsp/routes/mf_info/src/gen_traces.py tsp/routes/mf_info/plan_traces.json
.venv/bin/python tsp/routes/mf_info/src/hazard_quick.py   # -> data/analysis_quick.json
```
(gen_traces.py writes traces.csv/runs.csv only at the end — if interrupted,
parse logs directly as hazard_quick.py does.)

### Findings
1. Trial-index hazard is strongly non-stationary and decreasing: u1k bins
   [2×-log from t=1]: 0.90, 0.50, 0.17, 0.088, 0.17, 0.054, 0.019, 0.0019,
   0.0010, 0.0005 (~3 orders of magnitude over 500 trials); pcb3038 similar
   (0.90 … 0.0029). → **C-MF-001(a) supported**.
2. Held-out predictive test (u1k, train seeds 1–4, validate 5–8): per-trial
   log-loss constant-hazard 0.0342 vs trial-index-binned 0.0167 nats (−51%).
   → **C-MF-001(b) supported**, no bootstrap CI yet (4000 val trials, 18 events).
3. Replica overlap: pcb3038 K=4 final tours q̄=0.9698 (sd 0.0150) vs random-tour
   null 6.6e-4 (≈1470×); N_eff=exp(H/n)=1.034; u1k/pr1002 all final tours
   identical (N_eff=1, degenerate). → **C-MF-002 supported but degenerate**;
   decisive u5k ensemble missing.
4. FAILED/INVALID: first-pass "gap hazard" was a-causal (all improvements land in
   gap bin 0 by construction) — the reported held-out log-loss −4.4 is an
   artifact and is not claimed. Need causal wait-time estimator (w = t − τ_last
   before trial t, event at w, right-censoring). pr1002 anomaly: every run stops
   at exactly n=1002 trials with cost = optimum 259045 at wall≈1.8 s (B=20) —
   undiagnosed (possible STOP_AT_OPTIMUM / parsing artifact); excluded from
   claims.

### Records published
D-MF-001 (improvement process/hazards + estimators), D-MF-002 (ensemble entropy,
N_eff, replica overlap + random-tour null), C-MF-001 (non-stationary hazard with
held-out predictive value; (a)(b) supported, (c) gap-memorylessness untested),
C-MF-002 (overlap concentration; supported, degenerate regime), E-MF-001
(numbers above, controls, invalid parts).

### Next (see HANDOFF)
(1) fix causal hazard estimator, test memorylessness given trial index;
(2) finish u5k 8×B60 + 16×B5 ensemble, diversity→future-improvement predictive
test with held-out seeds; (3) P(q) vs budget and cost-overlap correlation with
random-tour/shuffled controls. Then possibly a parametric hazard law h(t)∝t^-α
and a link to heavy-tail exponents.

## 2026-12-01 21:15–21:30 — 2nd generation (math-inf2), STOPPED by Lead mid-block

### What was done (all commands below were executed on core 12, 1 process)
1. Re-read programme §2, EXT1-06, block-1 records; re-parsed ALL raw logs
   (u1k 8×1000, pcb3038 6 runs, pr1002 8×1002) instead of trusting
   analysis_quick.json.
2. **Instrument diagnosis (new, verified).**
   * `MAX_TRIALS` is not set in any run.par; LKH's default is `MAX_TRIALS = n`
     (log header "MAX_TRIALS = 1000"). u1k: every seed T=1000 exactly (5.09 s
     total). So the *trial budget* was 1000 trials, and TIME_LIMIT was inert
     whenever 1000 trials cost < B seconds.
   * pcb3038: T = 83, 131, 581, 655, 1005, 1023; the short runs end because
     `Time.total > 30 s` (wall TIME_LIMIT) ⇒ **randomly censored**, unusable as a
     fixed-T cell. E-MF-001's hazard bins pooled these with different T, so the
     "3 orders of magnitude over 500 trials" is an artifact of the pooling; must
     be redone.
   * pr1002 T=1002 = MAX_TRIALS = n ⇒ the "stops at exactly n trials" is the
     default trial limit, not an early stop. The pr1002 "anomaly" is closed in the
     weak sense (no corruption); but a 20 s budget is inert at 1002 trials, so the
     cell must be regenerated with MAX_TRIALS ≫ n before any claim.
   * t=1 improves in **every** run (initial WALK tour is always improvable): the
     first trial bin is degenerate, exclude/handle it explicitly.
   * u1k ≈ 45 improvements / 1000 trials (16 trials per event) ⇒ 10 free
     t-bins (the block-1 model) overfits. Fix: harmonic over exp2 bins + shrinkage.
3. **Mechanism hypothesis H1 (render-time, not tested).** LKH tries a random walk
   until a render-time limit, so the *observed* number of trials per unit render
   time varies along the run; with iid trial costs the y-th record of the render-
   time cost process is at ArrivalTime_X(y). For a hierarchical domain
   ArrivalTime_X(y) ≈ y^{1+δ}, δ ≳ ½, hence the per-trial hazard should scale like
   y^{-(1+δ)} — far below 1/t. If true, "1/t decay" is not the decay law and the
   age variable w is (nearly) a proxy for accumulated render time. I simulated a
   lognormal-render process (generator in hazard_causal.py `_simulate(kind="render")`):
   at fixed t, the age variable predicts *harder* (w−t ≈ −5e-3 nats), i.e. a real
   age→render-time proxy. This is a simulation, not a measurement.
4. **Code.** Wrote `tsp/routes/mf_info/src/hazard_causal.py`:
   w_t = t − τ_last before trial t, event at w, censoring = stop at T, paired
   run bootstrap over held-out seeds, models const/t/w/t,w/decay(logit=h0+a1 log t)/
   logist/t,decay and contrasts w−decay, w−t. `--selftest`: PASS on the causal age
   array (hand case [1,1,1,2]), the Beta-Binomial MLE, and seed-disjointness;
   **RED** on the simulated-process checks because the generators are
   mis-specified (aging generator put the effect into nxt, i.e. into trial index →
   indistinguishable from a time decay; the render check asserted the wrong
   direction). Not used for any number.
5. **New data.** `haz_c1k` (c1k clustered n=1000 seed 13), 8 seeds, MAX_TRIALS=1000,
   TRACE_LEVEL=2, DELAUNAY/IP100/MAX_CANDIDATES=5, core 12, 1 proc, 74.7 s total:
   improvements/seed 7,3,2,3,6,2,5,9; final cost 1123516 on all 8 seeds.
   Plan: `tsp/routes/mf_info/plan_c1k.json`; command used:
   ```
   taskset -c 12 .venv/bin/python tsp/routes/mf_info/src/gen_traces.py tsp/routes/mf_info/plan_c1k.json
   ```
   (that script pins cores 13/14; I ran a sed copy pinned to [12] from /tmp and
   had to fix its `ROOT` (it uses parents[4] and was run from /tmp) — the script
   itself should get a `--core` flag next block. `data/runs.csv` now contains the
   c1k rows only; `data/traces.csv` the 8000 c1k rows.)

### Dead ends
* Block-1 `hazard_quick.py` max-trial logic (`T=max(ev)`) silently treats a
  wall-censored run as ended-at-T: it cannot be distinguished from a clean stop
  inside the estimator. Fixed-T cells or explicit censoring flags are needed.
* Writing a fake "aging" generator from a rate that is a function of the trial
  INDEX reproduces a time decay by construction — the generator must be defined
  as a hazard on the AGE at risk.

### Records published
None (no new KB record met §2 this block). Corrections recorded in REPORT.md and
HANDOFF.md; they should become an E-MF update/correction note when E-MF-002 is written.

## 2026-12-01 block 3 (owner route-mf, permanent M-F owner) — session start

### F1 (instrument, resolved first — 40 min spent here)
**The trial traces of blocks 1–2 are not trial traces.** Controlled runs
`MAX_TRIALS ∈ {1,2,5,12,40}` on u1k, TRACE_LEVEL=2, `/tmp/ctrl/o*.log`:
number of *ordinal-carrying* lines == `Trials.min` exactly; improvement lines
== count of `* ` prefixes. LKH prints for a NON-improving trial a line
WITHOUT the two-space prefix, so the predecessor regexes
(`^\*\s+(\d+):` / `^\s{2,}(\d+):`) matched *only ordinal lines*:
`traces.csv` has 4 rows for u1k seed1's 1000 trials, all `impr=1`.
=> E-MF-001 items 1–2, C-MF-001(a),(b) and handoff "facts" 1–3 are
**unsupported**; raw logs are intact. New decoder
`src/decode_lkh_trace.py` (acceptance test `T == Trials.min`), record
E-MF-002.
Also: binary (`LKH`, 11-29) is newer than `SRC/*.c` (11-27) and never prints a
trial-1 line (checked at TRACE_LEVEL=3). `MAX_TRIALS` default = DIMENSION
(`ReadProblem.c:505`) — explains every "ends at exactly n trials" cell.
`pcb3038` cell is TRIAL-COUNT censored by TIME_LIMIT (655 vs 656 trials) →
invalid as a fixed-T cell.

### Instrument decisions for block 3
* fixed-T cells: `MAX_TRIALS` explicit, `STOP_AT_OPTIMUM=NO`, TIME_LIMIT
  generous (a 2x overshoot guard kills, flagged `censored`), one process,
  `taskset -c 12`, `src/haz2_run.py` (streams per-trial CSV, resume-safe).
* second instance family: **pr2392** (TSPLIB, non-uniform distances) at n=2392
  with `MAX_TRIALS=2392`. Measurements on the *predecessor* config showed it
  produces real, spread-out improvement times (9 events up to t=175 out of
  2383 trials) while u1k/g1k/c1k saturate at their known value within the
  first trials of the 2000-trial budget.

### F2: hazard estimator — five estimator bugs found by simulation before any claim
1-based age array (events at w=1) -> 1-based gap is not the hazard clock;
`np.power(B, -0.0)` returned 1.0 where the scalar expression gave B (signed-zero
branch) -> `_powx` with explicit alpha==0 branch; p-floor 1e-5 interacted with
the defensive mixture -> floor 2e-6; 1-start Newton on the power-law fit
converged to a boundary (slope=2) on real traces -> profile likelihood with a
global 11-point slope grid + golden refinement; `exp` timing wired to the wrong
parameter (`tau` vs `b0`). Selftest now: memoryless -> w adds ~nothing;
power-law aging -> w beats t. **Known limitation:** selftest cannot calibrate
the *ratio* Δ(w)/Δ(plaw-W) because its generator is itself a power law in age.

### F3: held-out hazard results (E-MF-003, C-MF-003) — see the records
Age is not a state variable; p ∝ t^-1.46; exponential worse than constant.

### F4: parser audit across routes (Lead request) -> research/routes/MF/PARSER-AUDIT.md
9 consumers. DEFECT=yes: R1 `run_lkh.py` (publishes numbers: u5k P3 cells' `n_trials`
26/20/41/18/52 are really 1385/414/1000/818/923 trials; the CSV value = improving
trials + 1 = the `Run 1:` line), `tsp/harness.py:_parse_anytime_lkh` (latent, repo-wide),
R6 `common.py:parse_lkh_log` events (A/B_n_events, seq_same). No defect: everything that
uses only `Cost.min`/tour/dump files (r6 exp_budget, me_lkhalpha, most of R6; all of
tsp/analysis/struct, tsplib, blocklns) and TRACE_LEVEL=0 consumers.
Confirmed at TRACE_LEVEL=1 LKH prints the ordinal ONLY on improving trials.

### F5: marginal vs joint entropy (E-MF-004) on M-C's exact ensembles
Excluded att532 (M-C retraction); used E3-{grid,tie_rich,clustered,uniform,convex,circle}
= 111 eps=0 rows, 21 with m>=2. Results: N_eff <= m in 21/21; N_eff/m in [0.247,0.743];
H_marg <= 0.571 n log m everywhere; the gap is linear in the number of uncertain edges
(0.34-0.58 nats/edge). m=1 rows: H_marg=0, N_eff=1 (vacuous). Corrected D-MF-002 and
C-MF-002(c). Script: src/entropy_gap_mc.py (reads M-C artifacts; no re-enumeration).
n>=16 exact enumeration with the tie-rich generator was too slow (killed after 10 min) —
left as an open question.

### F6: mechanism tests (E-MF-005), pre-registered then run
M-a (gain scale ∝1/t): slope of log r on log t = **-0.91 [-1.24,-0.61]** on pr2392
(185 events, 16 runs) -> record/extreme-value scaling SUPPORTED there; c1k/u1k
inconclusive. M-b (defect saturation): premise refuted — **every run's last
improvement is in the first 12-17 % of the budget** (mean 0.07/0.03/0.10 of T), so
there is no late-event variation and the defect statistic is empty; the decay is a
threshold/exhaustion, not a slope. M-c (perturbation information const in t predicts
flat hazard): REFUTED (alpha 1.46-1.55, CI excludes 0.2). Premise check: gap_k ~ k^0.18
[0.13,0.23] vs record prediction 0.68 -> count process slower than Pareto.
Deviation from pre-registration: M-b statistic replaced by the last-event quantile
(recorded in E-MF-005).

### F7: information distance vs cost distance (E-MF-006)
Optimal sets are information clusters at 34-46 % of the random-tour null (3x3 patch
m=8: 2.71 vs 7.22). LKH elites: u1k 9/9 and c1k 24/24 deleted tours are EDGE-IDENTICAL
(d_inf=0); pr2392 17 tours cluster at d_inf<=40 (mean 27.5, 1.2 % of null). Cost vs
information distance over best local optima of exhaustive n<=9 landscapes: Spearman
median +0.50, 5/7 positive, range -0.14..+1.0 -> weak coupling, cost distance blind
inside a tie class. Script: src/info_distance.py.

## 2026-12-02 Asia/Shanghai — Round 3, independent MF audit (bounded block)

- Base `eea38e6eabcbac2f37303d8b8da8bf82fc76e787`; pre-round IDs: D-MF-001/002/004, C-MF-001–003, E-MF-001–006; no L/T/X/DR MF IDs at base. Own route only, CPU 12, both thread env vars 1, no reference inputs, solver-quality comparisons, or tracked raw files. Older notebook/handoff prose remains historical, not authority.
- **Entropy / overlap:** [L-MF-001](<../lemmas/L-MF-001-occupation-entropy-and-overlap.md>) derives `H_O/n=I(T;one random edge)`, `1≤N_O≤e^{H_J}≤m`, equality at disjoint support; `H_B≥H_J` is a separate binary-sum inequality. IID plug-in bias ≤ `(s−n)/K` for occupation sum; empirical point mass does not identify true support. Independent-replica `Σp²` versus off-diagonal `(KΣp̂²−n)/(K−1)`, null `q₀=2/(n−1)`. M-C's artifact uses `H_B`, not `H_O`; all 111 ε=0 digests recounted, 90 singletons and 21 multi, occupation `N_O/m=.1666457070… .6095068271` vs binary substitution `.2466063913… .7429971446`. Independently exhausted 20,160 rounded 3×3 cycles (8 optima, iid overlap 53/8, distinct 44/7). First check failed because jittered-grid's 3 singleton rows were omitted; corrected allowlist, no silent trimming. No universal uncertain-edge gap slope. Same-side/opposite-side m=2 covariances are ±1/4, not all positive (flagged for MC/V).
- **Instrument / scoring:** [E-MF-007](<../empirical-findings/E-MF-007-lkh-trace-contract-reaudit.md>) independently checks trial order, strict records, actual `MAX_TRIALS` and final minimum, not merely `Trials.min`. u1k/1: `* 1:` present; 996 two-space flat, 4 star lines; old `gen` matches both, old `haz2_run` misses all stars. Capped pcb3038/1 has 655 complete vs summary 656 (cap checked before next trial). Generated n=64, seed 1729/solver 1, max 12, format only: 1 vs 12 numbered lines at trace levels 1 vs 2. [E-MF-008](<../empirical-findings/E-MF-008-heldout-score-and-gain-reaudit.md>) independently re-scores frozen parameters: true NLL `w−plaw-P` = −.01583772/−.00375079/−.01355823 (pr2392/c1k/u1k), lower/upper rather than parity splits. `w−t` positive all three, no valid nested information or functional-law test. Records including trial 1 = 201/62/41; late-half runs 0/16,0/16,1/8 (t=561). Recomputed causal gain slopes −.675374/−.531584/−.561113 descriptively, no new CIs. No per-trial backbone data; non-uniform kick entropy and tie-incorrect Spearman not tested. End-tour files (pooled tags) 1/9, 1/24, 16/17 distinct by instance (last is pr2392); not solution-support claims.
- **Exact records:** [L-MF-002](<../lemmas/L-MF-002-iid-strict-records-and-gains.md>) proves continuous independent Bernoulli(1/t) records, infinite *unconditional* wait, `log τ_k/k→1` in probability, tied finite mixtures/geometric asymptotic, and conditional gain law controlled by lower-tail exponent β, not universally 1/t. [T-MF-001](<../theorems/T-MF-001-tie-and-stopping-aware-record-order-test.md>) conditions on each bag and replays known stop rules; first-minimum null `P(L>a)=C(t−a,k)/C(t,k)`. Exact bounded iid stopped example ignores replay and rejects at nominal 1/2 with probability 130/243; corrected L-based test rejects with probability 0. No claim distinguishing exchangeable dependence or handling unobserved stop drivers. pr2392 initially hits its sample minimum **later** than the tied-order null, despite early absolute trial times (exploratory archived C32=0/16, lower tail 1.55309e−18; not a confirmatory p-value). Proofs written through, all proof-attempt/proof-sketch pending V.

Rerun from root (both summaries are compact):

```
taskset -c 12 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B tsp/routes/mf_info/src/round3_exact.py
taskset -c 12 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B tsp/routes/mf_info/src/round3_trace_audit.py --archive --probe vendor/lkh3-official/LKH
```

[Exact summary](<../../tsp/routes/mf_info/data/round3_exact.json>) and [trace summary](<../../tsp/routes/mf_info/data/round3_trace_audit.json>). `--archive` requires locally retained ignored logs/tours; omit it for portable sign checks; `--probe` needs the local binary, not an archived run. No running jobs. Next: V rederive proofs and reproduce parser/sign; MC reconcile its pair/covariance and atomless-clock claims; MD verify kick/backbone assumptions before mechanism work; Lead correct shared index/registry/consumers as needed. Development is the already-seen archive, validation n=512 generated instance seeds 3101/3102, frozen test 4101/4102, independent run seeds and fixed horizon 256, as specified in T-MF-001; no confirmatory run performed.
