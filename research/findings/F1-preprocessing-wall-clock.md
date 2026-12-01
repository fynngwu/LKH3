# F1 — Wall-clock accounting of LKH-3 preprocessing, and the DNF boundary

**STATUS: AUXILIARY** (programme pivot 2026-12-01: mathematics-driven discovery
is primary; scheduling/tuning demoted). This finding is measured evidence kept
for fair evaluation and for context in mathematical work. Claims are empirical
(dev instances, seed 1 unless stated), not proofs. Notebook:
`research/notes/r1-anytime-scheduling.md`. Raw cells:
`tsp/runs/r1sched/<tag>/<instance>/<B>s/seed<S>/` + `meta.json`; tables in
`tsp/routes/r1_sched/results/*.csv`; driver `tsp/routes/r1_sched/run_lkh.py`.

## Propositions

**P1 (time-to-first-trial law).** With LKH-3 defaults (ALPHA candidates,
`INITIAL_PERIOD=max(100,n/2)`, `MAX_CANDIDATES=5`), all preprocessing is paid
before trial 1, and on the programme dev suite
`T_first_trial(n) ≈ 2.4e-7 · n^2.16 s` for n∈[1000,5000] (fit residual −17…+23%).
Measured: 0.65–0.71 s at n=1000, 3.81 s at n=2392, 6.44 s at n=3038, 17.22 s at
n=4461, 24.63 s (u5k) / 26.67 s (c5k) at n=5000.

**P2 (DNF boundary).** LKH checks `TIME_LIMIT` only between trials. Therefore for
any budget `B < T_first_trial(n)` a default LKH-3 run writes **no tour at all**
(unconditional no-solution, independent of external kill grace). On the dev
budget ladder this hits (u5k,10 s), (c5k,10 s), (fnl4461,10 s) at n=5k/4461.
For `B > T_first_trial(n)` the wasted wall fraction is
`T_first_trial(n)/B`: 41–55% at n=5000,B=60; 14–18% at B=180; 6–11% at n=3038.

**P3 (decomposition and price).** Preprocessing = O(n²) alpha-candidate
generation floor (4.08 s at u5k, 4.81 s at fnl4461 with `INITIAL_PERIOD=0`;
0.02–0.87 s for n≤3038) + subgradient ascent ≈ linear in `INITIAL_PERIOD`
(6–9 ms per unit at n=5000, ~1–2 ms at n=3000, ~0.35 ms at n=1000). Default
`INITIAL_PERIOD=n/2` is the reason preprocessing is 25–33 s at n=5000.

**P4 (substitution).** `CANDIDATE_SET_TYPE=DELAUNAY` removes the O(n²) floor
(preprocessing 0.10 s with IP=0, 0.71 s with IP=100 at n=5000) and, with full
ascent, reaches the same dual lower bound as ALPHA to within 0.001% on
u5k/fnl4461/pcb3038/pr2392. *Delaunay-default preprocessing is ≈half of
ALPHA-default (13.1 s vs 24.6 s at u5k) with an equal dual bound.*

**P5 (negative / limit).** Cutting preprocessing does not by itself improve
anytime cost at moderate budgets in the measured regime: at u5k B=60 s (seed 1,
one load regime) ten configs spanning preprocessing 0.03–32.9 s land in
5,077,322–5,084,851 (spread 0.15%); the best (ALPHA IP=100 with 7.99 s
preprocessing / 1385 trials) ties DELAUNAY IP=100 MAX_CANDIDATES=8 with 0.67 s
preprocessing / 428 trials at 5,077,322 vs default's 5,077,931 (Δ=0.012%,
unresolvable at this load/replication). Extra trials beyond a few hundred did
not buy cost: the 60 s window is a slow tail with 18–52 improving trials per run
for every config. Hence the "more trials per budget" premise is *not* by itself
sufficient; the defensible win from cheap preprocessing is confined to the DNF
boundary (P2: large n, short B), where default produces no tour at all.

**P6 (measurement).** The shared harness reconstructs LKH `cost_at_budget` from
trial lines whose timestamps exclude preprocessing, so it credits LKH with
post-budget improvements by `T_first_trial(n)` (0.7 s at n=1k … 25–33 s at
n=5k). Measured cells store both conventions (`cost_at_budget_wall` strict,
`cost_at_budget_legacy` harness-style) and F1's tables use the strict one.

## Evidence and limits

* Exact commands: `tsp/routes/r1_sched/plan1_preproc.json`,
  `plan2_candset.json`, `plan3_u5k.json` run as
  `.venv/bin/python tsp/routes/r1_sched/run_lkh.py <plan>`; per-cell params,
  log, anytime trace under `tsp/runs/r1sched/`.
* One process at a time, `taskset -c 4`, wall-clock budgets; hardware i7-13700HX
  (P-core 4). Ambient load varied (load avg 1.1–3.5 then ≈12 during P3);
  same-config repeatability of preprocessing ≈±20–35%. No claim here depends on
  a difference smaller than that, except P4's dual-bound equality (which is
  deterministic, seed-independent) and P5's near-equality (within noise).
* Only dev-split instances were used (no test/val tuning beyond measurement);
  no policy was tuned, because the route was frozen by the pivot.
* Moderate-budget DELAUNAY-vs-default quality was measured only at u5k B=60,
  seed 1 (P3 partial: 5/10 planned cells); 3-seed, multi-instance, interleaved
  confirmation is *not* available.
* P1's power-law is a fit to 6 dev points, not a law; extrapolations (n=10k,
  n=20k) are order-of-magnitude context only.
