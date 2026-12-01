# M-F route report — Information theory & statistical physics of TSP search
STATUS: first block, STOP-AND-HANDOFF 2026-12-01 17:35 (session closing; fresh Lead next session).
Owner: math-inf (sched-lab). Notebook: research/notes/mf-inf.md. Code/data: tsp/routes/mf_info/.

## Established objects (definitions with explicit estimators)
- **D-MF-001** trial-indexed improvement process + discrete hazards (gap/trial-index/joint), at-risk censored estimator, run-resampling bootstrap CI. Instrument-agnostic; instantiated with LKH-3 per-trial traces.
- **D-MF-002** tour-ensemble edge-occupation entropy H(A), effective number of solutions N_eff=exp(H/n), replica overlap q(Ta,Tb)=|Ta∩Tb|/n, null q_null≈2/n for uniform random tours.

## Measured results (LKH-3 instrument; DELAUNAY candidates, INITIAL_PERIOD=100, MAX_CANDIDATES=5, RUNS=1, TRACE_LEVEL=2; pinned taskset -c13/14, ≤2 procs)
Raw traces/logs: tsp/routes/mf_info/data/logs/**, tours/, analysis: tsp/routes/mf_info/data/analysis_quick.json (script src/hazard_quick.py).

1. **Trial-index hazard is strongly non-stationary (decreasing).** u1k (8 seeds, B=20, 8000 trials, 41 improving): binned h(t) over trial ranges [1,2),[2,4),[4,8),[8,16),[16,32),[32,64),[64,128),[128,256),[256,512),[512+):
   0.90, 0.50, 0.17, 0.088, 0.17, 0.054, 0.019, 0.0019, 0.0010, 0.0005
   (≈1700× decrease early→late; events/at-risk: 4/4,2/4,1/6,1/15,5/29,3/52,2/93,0/137,0/274,1/1943).
   pcb3038 (6 seeds, B=30, 3478 trials, 84 improving): 0.90, 0.90, 0.83, 0.50, 0.26, 0.10, 0.050, 0.025, 0.0088, 0.010, 0.0029 — same declining shape.
2. **Predictive value with held-out split (train seeds 1–4, validate seeds 5–8, u1k):** mean per-trial predictive log-loss of improvement indicator — constant-hazard (memoryless) 0.0342 nats vs trial-index-binned hazard 0.0167 nats (−51%). ⇒ C-MF-001 supported: the improvement hazard carries exploitable non-stationarity; a stationary/memoryless model is decisively worse on held-out seeds (no CI yet; 4000 validation trials, 18 validation improvements).
3. **Replica overlap / backbone concentration:** pcb3038 K=4 final tours (seeds 1–4): mean pairwise q=0.9698 (sd 0.0150, range 0.9539–0.9885) vs random-tour null q_null=2/n=6.6e-4 (factor ≈1470); N_eff=exp(H/n)=1.034 (4 tours collapse to ~1 effective); CV(q)=0.0154. u1k K=8: all 8 tours identical (q=1.0, N_eff=1.0); pr1002 K=8: identical optimum tours. ⇒ C-MF-002 supported (overlap ≫ null, unimodal/concentrated) but degenerate on small/medium instances.
4. **Controls/failures:** (a) The first-pass "gap hazard" estimator was a-causal (gap variable set to 0 on the improvement trial, so all events land in the g=0 bin); its held-out log-loss (−4.4) is an artifact and is NOT claimed. Correct causal wait-time estimator + censoring is the main open item. (b) pr1002 cells stopped at exactly n=1002 trials with cost = known optimum 259045 for all 8 seeds (wall≈1.8 s vs B=20 s); cause not diagnosed (suspected STOP_AT_OPTIMUM/parsing issue) — do not use pr1002 traces until checked. (c) u5k cells (8×B=60 + 16×B=5 ensemble) were killed at handoff, no data.
5. No claim about heavy-tail exponents or barrier heights was tested. No algorithms derived yet (per programme standard, requires knowledge first).

## Support/refute summary
- C-MF-001 "non-stationary, declining trial-index hazard with held-out predictive value": **supported** (log-loss, declining binned hazard, two instances).
- C-MF-001b "memoryless in causal waiting-time gap": **untested (estimator bug)** — not refuted.
- C-MF-002 "replica overlap concentrated far above random null; N_eff ≪ K": **supported** (pcb3038; degenerate/trivial on u1k/pr1002).
- Heavy-tail exponent / barrier / entropy-predicts-quality: **not tested** in this block.
