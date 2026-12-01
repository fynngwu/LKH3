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
