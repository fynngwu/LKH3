# M-F handoff — information theory & statistical physics of TSP search
Session 2026-12-01 (math-inf, closing). Fresh Lead: read this + REPORT.md + research/notes/mf-inf.md + IDs D-MF-001, D-MF-002, C-MF-001, C-MF-002, E-MF-001.

## Current math problem
Is the LKH-3 improvement process predictable in a way that (a) beats memoryless/stationary models out-of-sample, and (b) exposes a state variable (age, cost-gap, tour-ensemble diversity) that a search-control mechanism could use? Second: does the tour ensemble at fixed (instance,budget) concentrate (replica overlap/backbone) in a measurable way, and does ensemble diversity predict future improvement?

## Established (definitions/results)
- D-MF-001: improvement process, improvement indicator I_t, causal wait time, trial-index hazard h_t(b), gap hazard h_g, joint h(t,g); at-risk/censoring estimator; run-resampling bootstrap CI.
- D-MF-002: edge-occupation p_e, H(A), N_eff=exp(H/n), replica overlap q, random-tour null q_null≈2/n.
- E-MF-001 (numerical): u1k hazard declines ~3 orders of magnitude over 500 trials (0.9→5e-4); held-out (seeds1–4→5–8) per-trial log-loss constant 0.0342 vs trial-index-binned 0.0167 nats (−51%); pcb3038 K=4 tours mean q=0.970 (sd 0.015, null 6.6e-4), N_eff=1.034.
- C-MF-001 supported (non-stationarity/predictability); C-MF-002 supported but degenerate on u1k/pr1002 (all tours identical). Untested: memoryless causal-gap model (estimator bug), heavy tails, diversity→improvement predictive test.

## Refuted / failed / obstacles
- First-pass gap-hazard estimator a-causal (events forced to g=0); its log-loss invalid; must reimplement causal wait-time (w = t − τ_last before trial; event at w; censoring) — 30 min work, code src/hazard_quick.py.
- pr1002 runs stop at exactly n=1002 trials with optimal cost 259045: unexplained anomaly; do not use these traces until diagnosed.
- u5k trace cells killed at handoff (no data). Multi-process instrument + load: wall-clock time is unreliable; use trial index as time.
- Only LKH-3 gives per-trial timestamps; EAX gives final-only → large-deviation work limited to LKH.

## Next concrete questions / 3 experiments
1. **Fix causal hazard estimator** and test memorylessness: h(w) vs w (w≥1) on u1k/pcb3038; held-out model comparison const λ vs λ(t) vs λ(w) vs λ(t,w) (logistic/GLM, run-resampled CI). Decides whether age is a state variable.
2. **Ensemble diversity → future improvement (predictive-value test):** for u1k/pcb3038/u5k, take running elite set at trial t (best-so-far tours from K independent seeds), compute N_eff(t), q̄(t); regress improvement rate in (t,t+Δ] on diversity conditioned on t; held-out seeds. Requires finishing u5k cells (8 seeds B=60 with TRACE_LEVEL=2, ~10 min with 2 procs).
3. **Replica overlap distribution P(q) and cost-overlap correlation** on a harder ensemble: u5k B=5/30/60, K=16 tours each; test unimodality/CV and whether low-q tours are worse (information about backbone). Include random-tour and shuffled-instance controls.

## Must-read
research/MATHEMATICS_PROGRAM.md; research/MATHEMATICS_PROGRAM.md §2 (evidence standards); research/templates/KNOWLEDGE_RECORD.md; research/routes/MF/REPORT.md; research/notes/mf-inf.md; IDs D-MF-001, D-MF-002, C-MF-001, C-MF-002, E-MF-001. Instrument notes: research/notes/r1-anytime-scheduling.md "DURABLE FACTS" (LKH preprocessing/DNF caveats before drawing anytime conclusions).

## Running experiments / resume
None running (all LKH children stopped; no background jobs). Data: tsp/routes/mf_info/data/{logs,tours,analysis_quick.json}; gen script src/gen_traces.py (plan plan_traces.json; 2 pinned procs on 13/14; writes traces.csv/runs.csv only at end — parse logs directly if interrupted). Complete cells: u1k 8×B20, pr1002 8×B20 (anomalous), pcb3038 6×B30 (seeds1–6). Missing: u5k 8×B60, ens_u5k_b5 16×B5.
Status: definitions fixed; 1 empirical finding numerically supported; conjectures 2 supported (one degenerate); no theorems, no algorithms.
