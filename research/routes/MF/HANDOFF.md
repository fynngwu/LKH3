# M-F handoff — information theory & statistical physics of TSP search
Session 2026-12-01 (2nd gen, **math-inf2**, STOPPED by Lead mid-block at 21:30, ~15 min of work done).
Fresh Lead: read this + REPORT.md + research/notes/mf-inf.md + IDs D-MF-001, D-MF-002,
C-MF-001, C-MF-002, E-MF-001. **Nothing in this block is a published record yet** — all
of it is work-in-progress state.

## Current math problem (unchanged)
EXT1-06: (i) causal wait-time hazard with mandatory controls (time-decay baseline,
second instance family); (ii) fix the a-causal estimator; (iii) H / N_eff are *marginal*
proxies, not the joint entropy; (iv) the *mechanism* of decay and overlap
(information accumulation, history dependence, information distance between local
optima, perturbation information vs structure loss).

## Established (from block 1, unchanged)
- D-MF-001 (process + hazards), D-MF-002 (H, N_eff, overlap q, null), E-MF-001
  (declining hazard; u1k held-out const 0.0342 vs t-binned 0.0167; pcb3038 q̄=0.970).
- C-MF-001 (a),(b) supported; (c) gap-memorylessness UNTESTED; C-MF-002 supported but
  degenerate on u1k/pr1002.

## NEW IN THIS BLOCK — verified facts (re-derived from raw logs, not from block-1 prose)
1. **Trial length is MAX_TRIALS = n** (LKH default), not the TIME_LIMIT.
   u1k: every seed exactly T=1000 trials (5.09 s total); c1k: exactly 1000 trials.
   pcb3038: T ∈ {83, 131, 581, 655, 1005, 1023} — the short ones ended at the
   **wall-clock TIME_LIMIT** (their logs show "Time.total > 30 s"), so pcb3038
   runs are **trial-count-censored at a random time** → invalid as a fixed-T
   cell for held-out log-loss. `pr1002 T=1002` is therefore **explained**: it is
   simply MAX_TRIALS numerically equal to n (1002); the "anomaly" was the
   coincidence n = 1000 + 2, NOT early stopping.
   **Consequence: previous "3 orders of magnitude" decline (E-MF-001) is largely
   an artifact of comparing trial bins across runs that ended at different T.**
2. First improvement at t=1 in **every** run/seed of every cell (initial WALK tour
   is trivially improvable) → t=1 is a degenerate bin (h≈1).
3. u1k: ~40–50 improvements in 1000 trials ⇒ **~16 trials per event**; tuning-free
   models overfit (block-1 "t-binned" = 10 free bins). Fix: harmonics over
   exp2 bins, pre-specified.
4. **The decay may be a render-time (SPECIAL/TIME/CPU) artifact.** LKH trials = render
   time × random walk ⇒ trials-seen = ArrivalTime_X(Y_t) where Y_t is the y-index of
   an iid trial-cost record process in render time. In a self-similar/hierarchical
   domain ArrivalTime_X behaves like x^{1+δ} with δ ≳ ½ (Evans et al.), so the
   per-trial hazard ∝ y^{-1} × 1/„trials per render unit" ∝ **y^{-(1+δ)}**: a
   genuine ∝1/t ("age is not a state variable") far below the observed gentle
   decay. My simulated control reproduces the *sign*: at fixed t, age w predicts
   *harder* than t (w-t ≈ −5e-3 nats in the lognormal-render simulation), i.e.
   **age is a state variable that proxies for render time**. This is a
   hypothesis, NOT a measured result (the u1k/pcb3038/c1k measurement was not run).
5. Plan correction (measurement-only): use **MAX_TRIALS ≫ TIME_LIMIT** with
   TIME_LIMIT generous (or MAX_TRIALS fixed) so T is fixed per cell and equals
   the budget; otherwise pcb-sized cells are censored.

## Code / data produced this block
- `tsp/routes/mf_info/src/hazard_causal.py` — causal wait-time estimator
  (w_t = t − τ_last *before* trial t; event at w; right-censoring = no extrapolation
  past T), run-resampling **paired** bootstrap over held-out runs, fixed pre-specified
  harmonics (exp2 bins, K_T=10, K_W=6, Beta-Binomial shrinkage S0=20 trials), models
  `const / t / w / t,w / decay (logit h = a0+a1 log t) / logist / t,decay`, targeted
  paired contrasts incl. the decisive **w − decay** and **w − t**.
  `--selftest` present but **currently RED**: the hand-computed MLE, causal-age
  array and seed-disjointness checks PASS; the simulated-process checks are
  mis-specified (the "aging" generator encoded the effect in trial index, and the
  T3b render test asserts the wrong direction relative to the ArrivalTime
  prediction in item 4). **Do not trust any number from `--selftest` or from a
  full run until the generators are re-derived.** Full run on u1k/pcb3038/c1k was
  NOT executed (anything executed after the STOP is non-conforming).
- NEW DATA: `data/logs/haz_c1k/c1k/seed{1..8}/` — c1k (clustered, n=1000, seed 13),
  8 seeds × MAX_TRIALS=1000, TRACE_LEVEL=2, DELAUNAY/IP100/MAX_CANDIDATES=5, pinned
  `taskset -c 12`, 1 process, TIME_LIMIT=20 (never reached). Improvements per seed:
  7,3,2,3,6,2,5,9 (37 total, **half of u1k's ~45/seed** — fewer events, plan more runs).
  All 8 seeds end at cost 1123516 (same tour → c1k is easy/degenerate like u1k).
  Plan `plan_c1k.json`. `data/runs.csv` was overwritten by the c1k batch (only c1k rows).
- `data/traces.csv` holds the 8000 c1k trial rows.

## Next concrete steps (in order)
1. **Repair `--selftest`**: (a) aging generator = per-trial (Bernoulli) hazard
   λ_w(w) with trial costs iid — check w recovers 1/(60+w); (b) iid generator with
   scaled trial lengths t = a·u (a>0 iid) so that neither t nor w bins are
   skewed by bin cost — currently pure random arrival; (c) render generator,
   and assert the *predicted* sign (w beats t) rather than null.
2. **Run the held-out comparison** on u1k (T fixed 1000 ✓), c1k (✓), and a
   re-generated pcb3038-style cell with MAX_TRIALS=1000, TIME_LIMIT=600 (8 seeds,
   ~10 s per seed at MAX_TRIALS=1000 with TSPLIB DELAUNAY). Emit E-MF-002 with
   the table const / t / w / t,w / decay / w−decay CI.
3. Then EXT1-06 (iii)/(iv) as in the task: exact small-n joint entropy (n ≤ 10),
   information distance between local optima, defect-region saturation,
   perturbation information (double bridge) vs structure destroyed.

## Must-read
research/MATHEMATICS_PROGRAM.md §2; research/routes/MF/REPORT.md; research/notes/mf-inf.md;
D-MF-001/002, C-MF-001/002, E-MF-001; this file; R1 notebook DURABLE FACTS (preprocessing,
TIME_LIMIT only checked between trials).
