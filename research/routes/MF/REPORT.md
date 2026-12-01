# M-F route report — Information theory & statistical physics of TSP search
STATUS: **2nd gen (math-inf2) STOPPED by Lead mid-block 2026-12-01 ~21:30 after ~15 min.**
This block produced instrument diagnostics + a (not yet trustworthy) causal estimator
skeleton + one new 8-seed cell. **No new KB record was published**; nothing here
meets §2 evidence standards yet. Previous block report is superseded in the points
marked CORRECTED.
Owner: math-inf2 (this block) / math-inf (block 1). Notebook: research/notes/mf-inf.md. Code/data: tsp/routes/mf_info/.

## CORRECTED from block 1 (verified this block against raw logs)
1. **Trial length is `MAX_TRIALS = n` (LKH default), not the TIME_LIMIT.** u1k and
   c1k seeds all end at exactly T=1000; pcb3038 runs end at T ∈ {83…1023} because
   they hit the 30 s wall limit (random censoring). ⇒ E-MF-001's "≈3 orders of
   magnitude decline over 500 trials" mixes runs of different length and is **not
   a valid measured decay**; the claim must be re-derived on fixed-T cells.
2. **pr1002 "anomaly" explained**: T=1002 is MAX_TRIALS (n=1002), not an early stop;
   the "all seeds at the optimum" part was real (easy instance), the "stops at
   exactly n trials" part is the default trial limit. The traces are *not* corrupt,
   but 1002 trials × 20 s budget means the budget is inert — regenerate with
   MAX_TRIALS ≫ n before use.
3. The block-1 "gap hazard" binning bug is confirmed and the replacement estimator
   (`src/hazard_causal.py`) is written; its `--selftest` is **still red** (see below),
   and no full run was performed.

## Established objects (unchanged)
- D-MF-001 improvement process + hazards; D-MF-002 edge-occupation H, N_eff=exp(H/n),
  overlap q, random-tour null q_null≈2/n.
- C-MF-001 (a),(b) supported (status must be re-checked after correction 1);
  C-MF-001(c) untested; C-MF-002 supported on pcb3038, degenerate on u1k/c1k/pr1002.

## New this block
- `src/hazard_causal.py`: causal age w_t = t − τ_last (*before* trial t), event at w,
  right-censoring, run-resampling **paired** bootstrap, pre-specified harmonics
  (exp2 bins + Beta-Binomial shrinkage), models const / t / w / t,w / decay
  (plain logit h = a0 + a1 log t, the mandatory control) / logist / t,decay, with
  contrasts w−decay and w−t. `--selftest` partially green (causal array, MLE,
  leakage check) and partially **red because the simulated generators are
  mis-specified** — do not use its numbers.
- New cell `haz_c1k` (clustered n=1000, TSPLIB-style layout), 8 seeds × 1000 trials,
  TRACE_LEVEL=2, core 12: 37 improvements total, all seeds reach cost 1123516.
- **Mechanism hypotheses (not tested, priority for next block):**
  (H1) the per-trial decay is forced by LKH's trial structure: trials are render-time
  units of a random walk, so per-trial hazard = (render-time hazard) × (trials per
  render unit); with ArrivalTime_X(y) ~ y^{1+δ, δ≳½} the deterministic prediction is
  h ∝ y^{-(1+δ)} ≪ 1/t, i.e. a plain 1/t decay does NOT look like the observed data —
  untested; (H2) age w is a state variable that proxies for accumulated render time
  (simulation control shows w predicting *harder* than t in the opposite direction
  to a memoryless wait).

## Support/refute summary
- Non-stationarity of the hazard: **under re-examination (block-1 evidence invalid
  in its "3 orders" form; direction likely robust, magnitude unknown).**
- Memorylessness in causal waiting time: **still untested** (estimator not yet validated).
- Overlap concentration: supported (pcb3038), degenerate elsewhere.
- Mechanism of decay / joint-entropy correction: **not started** (EXT1-06 iii, iv).

## Next block (see HANDOFF for exact steps)
1. Fix the `--selftest` generators (per-trial Bernoulli aging model; scaled trial
   lengths; render model with the *predicted* sign). 2. Emit E-MF-002 on
   u1k + c1k + a regenerated fixed-T pcb3038 cell (MAX_TRIALS=1000, TIME_LIMIT=600).
3. Then the joint-entropy correction (exact n≤10) and the mechanism tests.
