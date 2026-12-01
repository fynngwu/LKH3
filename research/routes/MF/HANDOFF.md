# M-F handoff — information theory & statistical physics of TSP search

Session 2026-12-01, block 3, owner **route-mf** (permanent M-F owner). Block 2
(`math-inf2`) was stopped mid-block; its work-in-progress estimator was **not**
used. Fresh agent: read this, `REPORT.md`, `research/notes/mf-inf.md` (§block 3),
`research/routes/MF/PARSER-AUDIT.md`, and records **E-MF-002 … E-MF-006,
C-MF-003, D-MF-004** (plus the corrected D-MF-002, C-MF-002, D-MF-001).

## State

The EXT1-06 items (i)–(iv) all have records with measured numbers and CIs.
Nothing in this block is a theorem; everything is numerical with stated scope.

## Durable facts of this block (all re-derivable from the artifacts)

1. **LKH trace structure (E-MF-002).** `TRACE_LEVEL=2`: every trial prints ≥ 1 line with
   an ordinal (`* r:` improving, bare `r:` otherwise) and non-improving trials are printed
   **without** the two-space prefix; the first trial has no ordinal line. `TRACE_LEVEL=1`:
   ordinal only on improving trials. **Acceptance test: `#ordinal lines == Trials.min`**
   (level ≥ 2). Decoder: `src/decode_lkh_trace.py`.
2. `MAX_TRIALS` defaults to `DIMENSION` (`ReadProblem.c:505`); `TIME_LIMIT` is checked
   only between trials ⇒ any cell that "ends at n trials" is at its trial limit, and any
   cell that ends early is time-censored (check `censored`). Set `MAX_TRIALS` explicitly
   and `STOP_AT_OPTIMUM=NO`.
3. **Age is not a state variable** (C-MF-003 refuted; E-MF-003): `w − plaw-P` =
   +0.0158 [+0.0121,+0.0194] (pr2392), +0.00375, +0.0136 nats/trial; `w − t` ≈ 0.
   Index hazard α = 1.46 (pr2392); exponential decay is worse than constant.
4. **Non-parametric hazards overfit** with ~100 events: 10 index bins lose +0.016 nats
   to the constant model on held-out seeds. Use the parametric law or 10× the events.
5. **N_eff is a bounded proxy** (E-MF-004): N_eff ≤ m always, measured 0.25–0.74 m;
   H_marg ≤ 0.57 n log m; gap linear in uncertain edges.
6. **The improvable window is the first 3–17 % of the budget** (E-MF-005): 16/16 pr2392
   and 16/16 c1k runs have no improvement after T/2. The "decay law" is a fit to a
   transient + silent tail.
7. **Elites are information-singular** at these budgets (E-MF-006): d_inf = 0 for all
   delivered u1k/c1k tours; pr2392 within d_inf ≤ 40 of 2392.

## Instrument recipe (copy exactly)

```
RUNS=1, SEED=s, TRACE_LEVEL=2, STOP_AT_OPTIMUM=NO, MAX_TRIALS=<fixed>,
TIME_LIMIT=<generous, >= 2x the expected wall>,
CANDIDATE_SET_TYPE=DELAUNAY, INITIAL_PERIOD=100, MAX_CANDIDATES=5
```
one process, `taskset -c 12`, runner `src/haz2_run.py` (streams per-trial CSV,
resume-safe, flags `censored`), plan `plan_haz3.json` (pr2392 16 seeds T=2392;
c1k 16 seeds T=2000). u1k uses the block-1 logs `haz_u1k` (decoded now with the certified
decoder; 8 seeds T=1000).

## Next concrete steps

1. **Cost-state variable** (successor of age): does `ρ_t` = relative gap to the instance's
   best-known cost pass D-MF-004(b) (beat the trial index on held-out runs)? Needs only
   the stored logs — no new runs. Note E-MF-005: `ρ` is confounded with the window.
2. **Between-instance α law**: pr2392-instrument cells at n = 1000/2000/5000 (TSPLIB
   pr1002/pr2392 + generated u5k) with T fixed; is α(n) or α(family) real?
3. **Mechanism instrumentation**: patch LKH to print the trial's tour hash (or dump the
   tour every trial) so defect/backbone trajectories can be measured instead of the
   run-end only; then M-b (defect saturation) becomes testable.
4. **n ≥ 16 exact ensembles** for E-MF-004 (needs a smarter patch family; the tie-rich
   generator's n = 16 enumeration did not finish in 10 min).

## Must-read

MATHEMATICS_PROGRAM.md §2; REPORT.md; parser audit; this file; the records.
