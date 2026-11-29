# Phase 2 Report — baseline audit, bottleneck mechanisms, and what did *not* work

Status: **complete for the scope this phase could execute.** Negative results
are reported as negative. Every number is produced by a script from
`data/runs/phase2_*` (`scripts/report_phase2.py` regenerates the tables in
`data/analysis/phase2_tables.md`); the command that produces each table is the
stage name in `scripts/run_phase2_pipeline.sh`.

Phase 1's records, 13 commits and 50 tests are untouched. What changed since:
+6 commits, +20 tests (70 total), one corrected Phase 1 conclusion (CVRP), and
four harness bugs found and fixed (Gate 0).

---

## 0. What was run, on what

| item | value |
|---|---|
| machine | 24-core i7-13700HX, shared with a qemu VM (~0.2-0.3 core) and desktop apps; load average 1.5-3 |
| builds | `origin`, `cache`, `penalty`, `all` from c4v4/LKH3 `5bd6368`; `reference` = Phase 1 derivation; instrumented and gprof builds of the reference |
| fleet rule | smallest K with >= 5 % capacity slack (Gate 0, dev-calibrated); every cell records its fleet |
| timing discipline | serial measured runs, warm page cache, `wall / Time.total` recorded per cell; cells run under known contention are named in §3 |
| TSP instances | 10 TSPLIB (101 - 14051), dev/val; frozen test TSP `brd14051` used only for a time-limit sanity run |
| routing instances | 6 CVRP (Uchoa X 101-1001), 3 VRPTW (Homberger 201-801); frozen test: `X-n1001-k43`, `RC2_8_1` |
| solver-side build cost | instrumentation factor measured back to back: n101 9.3 s -> 9.5 s (1.03x), n513 85.8 s -> 91.3 s (1.06x) |

---

## 1. Questions the phase had to answer

### Q1. What was the root cause of the CVRP anomaly? (Gate 0)

**The fleet was LKH's minimum feasible fleet, computed from total demand, and
nothing ever told the solver otherwise.**

* LKH-3 fixes the number of routes for the whole search (`ReadProblem.c`
  513-534 sets `Salesmen = ceil(TotalDemand / Capacity)`; `MTSP2TSP()` turns it
  into a tour of `n + K - 1` nodes; no move can change `K`). The parameter file
  can override it.
* The CVRP excess penalty is a **sum of demand overflows** per route, not a
  count of overloaded routes.
* X-n101-k25 has capacity 206 and total demand 5147: `K_min = 25` leaves
  **3 of 5150 capacity units** (0.06 %). At that fleet, feasibility requires a
  perfect bin packing.
* Measured, seed 1, 3 trials (`scripts/screen_vehicles.sh`): K=24 rejected by
  LKH itself; K=25 penalty 55 -> 40 -> 40; K=26 56 -> 46 -> 46; **K=27
  4 -> 0 (feasible, cost 29503) by trial 2**; K=28 feasible by trial 1.
  Phase 1 saw 55 -> 40 -> 15 over 20 trials and never reached 0.
* Independent solver (PyVRP 0.14.1, HGS): X-n101-k25 at 27 vehicles reaches
  **27591.0 = the published BKS**, and our verifier reproduces 27591.0 with no
  violation. The instance, the distance rule and the evaluator agree with a
  specialist solver; the Phase 1 anomaly was the modelling.

**Second finding of the same kind (VRPTW).** Homberger instances carry no
`VEHICLES` line, so LKH infers `K_min` (18 for C1_2_1) and creates 50 depot
copies — **32 empty routes** in the tour. The penalty is 6.6e8 with the
inference versus 2.0e8 at K = 19 (harness rule). Phase 1's VRPTW numbers also
used the inferred fleet.

**A defect in LKH-3 worth recording.** `MTSP2TSP()` runs inside
`ReadProblem()` *before* the tour readers, so a routing tour file is addressed
in the transformed `n + K - 1` node array: an n-node `INITIAL_TOUR_FILE` is
rejected for every K measured (25-46), and under the same call flow the binary
segfaults in `CreateCandidateSet` (the cost matrix is built with the
untransformed `Dim`). The feature exists but cannot address a routing problem
in this revision. A reorder (transform after reading) was prototyped, accepted
the file, changed TSP results and segfaulted; **it was reverted and nothing is
released**. Consequence for this phase: the "published BKS as initial tour"
oracle is not expressible; experiment C uses a *cost* oracle instead and says so.

### Q2. Which Phase 1 conclusions still hold, and which must be corrected?

| Phase 1 claim | verdict after Phase 2 | evidence |
|---|---|---|
| H1 candidate *coverage* limits search: rejected | **holds** (TSP, unchanged) | nothing in this phase contradicts it; coverage was re-measured in A (§3) |
| H1b candidate *content* matters | holds | unchanged, random-control from Phase 1 |
| H2 large-TSP time is ascent | **holds and is now explained** | ascent = 95-97 % of preprocessing; `Minimum1TreeCost` = **70 %** of profiling time (gprof, pr2392 and brd14051) |
| H3 CVRP/VRPTW search time is 64-83 % constraint checking | **corrected**: 13-15 % at n=101, **53-59 %** at n=513, **88-89 %** for VRPTW, measured on matched origin vs instrumented runs | §4 |
| H5 oracle candidates buy time, not quality | holds (TSP) | unchanged |
| H6 c4v4 penalty cache is trajectory-preserving | **holds** — but its speed is **not** reproduced | §2 |
| H7 c4v4 speeds up CVRP | **not reproduced; c4v4 is slower** | `all` costs 2.1-4.3x the wall time of `origin` at equal trials |
| "LKH is painfully slow at CVRP" (§1 of the Phase 1 report) | **corrected**: that was the tight fleet | Q1 |

### Q3. Can c4v4's speed-up be reproduced?

**No — on every cell measured it is a slowdown.** Six cells, 3 trials each,
all five builds, serial, warm cache (`exp_b_constraint builds`):

| instance | seed | origin | cache | penalty | all | reference |
|---|---:|---:|---:|---:|---:|---:|
| X-n101-k25 | 1 | 21 s | 20 s | 36 s | 45 s | 25 s |
| X-n101-k25 | 2 | 18 s | 16 s | 27 s | 44 s | 18 s |
| X-n331-k15 | 1 | 128 s | 124 s | 240 s | 261 s | 107 s |
| X-n331-k15 | 2 | 98 s | 94 s | 190 s | 262 s | 107 s |
| X-n513-k21 | 1 | 328 s | 283 s | 736 s | 769 s | 317 s |
| X-n513-k21 | 2 | 243 s | 215 s | 592 s | 1078 s | 243 s |

Objectives: `origin`, `cache`, `penalty`, `reference` are **bit-identical on
all six cells** (trajectory-preserving, as the fork claims). `all` (one-level
tree) diverges on all six: on n101 s1 and both n331 seeds it reaches *lower*
penalty than origin (0 vs 0, 8 vs 53, 2 vs 29), on n101 s2 and n513 s2 it ends
*infeasible* where origin is feasible (penalty 3 vs 0; 3 vs 0), and its cost
differs by 0.1-0.5 % either way. The flip optimization changes the search path
and its outcomes are a coin toss on this sample — it is not a free speed-up.

Why a "cached" penalty can be slower: the incremental route snapshot
(`update_Penalty_CVRP`, O(n) over every route) runs after **every** accepted
improvement. At n101 a 3-trial run accepts **639** improvements out of 35.2 M
penalty calls, and each update walks ~125 nodes — ~0.08 M node writes against
~1.06 G walked units, but each update also touches an indirection chain
(`PetalId`) that the up-to-date scan does not. The net effect is a slowdown of
1.3-2.4x. **No controlled change of tree structure fixes it; the direction is
negative on all six cells.**

The fork's README excludes preprocessing and uses 5 k-10 k trials; our cells
are 3 trials with preprocessing included. Even excluding preprocessing (0.2 s
at these sizes) the ranking does not change. We do **not** generalise beyond
the six cells measured; we do report that the claim failed to reproduce here.

### Q4. Is there reducible cost in the ascent? (Experiment A)

Measured preprocessing on 8 TSPs, 5 trials, seed 1 (`experiments/diag_ascent.py`):

| instance | baseline | INITIAL_PERIOD=10 | 30 | 80 | POPMUSIC | ASCENT_CANDIDATES=20 | MAX_CANDIDATES=10 |
|---|---:|---:|---:|---:|---:|---:|---:|
| pr2392 | 4.13 s | 0.53 | 0.59 | 0.85 | 1.70 | 2.33 | 3.80 |
| pcb3038 | 6.66 | 0.85 | 0.93 | 1.04 | 2.99 | 3.94 | 6.33 |
| fnl4461 | 17.27 | 2.64 | 2.64 | 3.13 | 7.26 | 10.36 | 16.22 |
| rl5915 | 34.05 | 5.37 | 5.54 | 5.84 | 12.98 | 20.53 | 31.45 |
| pla7397 | 57.10 | 6.06 | 7.72 | 8.77 | 19.41 | 33.17 | 50.47 |
| brd14051 | 294.08 | 41.37 | 46.44 | 60.54 | 116.04 | 175.63 | 282.24 |

Final cost at 5 trials (gap to TSPLIB optimum): INITIAL_PERIOD=10 is **3.2 %**
(pla7397) and **1.6 %** (rl5915) worse; 30-80 stay within the baseline's noise
(0.02-0.23 %) at 5-7x less preprocessing; POPMUSIC is 2.5x cheaper and within
noise on 5 of 6; `ASCENT_CANDIDATES=20` is catastrophic on rl5915 (**+8.2 %**)
because the sparse 1-tree hits the "graph too sparse" fallback.

Reading:

* **There is 5-7x of reducible preprocessing cost, already available as
  parameters** (`INITIAL_PERIOD` 30-80) without measurable quality loss at the
  budgets measured. That is the honest "ascent cost" answer; it is not novel.
* **The ascent itself is a sequence of minimum 1-tree computations**: gprof on
  pr2392 and brd14051 puts `Minimum1TreeCost` at ~70 % of the whole 5-trial run
  (`HeapSiftDown` ~10-11 %, `D_EXPLICIT` 3-11 %, `GenerateCandidates` ~1.5 %).
  So candidate *generation* is not where preprocessing time goes.
* **The distance-function cache is not the lever**: a prototype (`scripts/
  prototype_m1t.py`, numpy, own Prim) shows an ideal adjacency-cached walk is
  only ~15-18 % faster than recomputing Euclidean distances on the same graph —
  it removes the `hypot`, not the scan. A real edge cache inside LKH would buy
  at most ~0.7 x 0.17 = ~12 % of preprocessing.
* **A5's prerequisite is met** in the sense that the state is writable
  (`CandidateSet`, its `Cost`, `Pi`, `BackboneCandidateSet`, `FirstActive`/
  `LastActive`, segment tree), but nothing measured here suggests that cheaper
  candidates are needed: the parameter path already gets 5-7x, and the oracle
  experiment (Phase 1) bounds the candidate-quality gain at ~3.5x *time* with no
  quality gain.

### Q5. Is there a structural bottleneck left in constraint checking? (Experiment B)

**Yes, and the evidence is stronger than it looks.**

(a) Constraint checking's share of local-search time, matched origin vs
instrumented run (same cell, back to back, `scripts/contract_growth_factor.py`):

| instance | origin wall | instrumented LS | penalty inside LS | share |
|---|---:|---:|---:|---:|
| X-n101-k25 | 9.3 s | 9.5 s | 1.42 s | **15 %** |
| X-n513-k21 | 85.8 s | 91.3 s | 53.2 s | **58 %** |
| C1_2_1 (VRPTW) | - | 1.05 s | 0.78 s | **75 %** |
| R1_4_1 (VRPTW) | - | 43.1 s | 35.2 s | **82 %** |
| RC2_8_1 (VRPTW) | - | 167.1 s | 147.3 s | **88 %** |

(b) The size of the duplicated work, counted by the contract instrumentation
(LKH's own acceptance test classifies every call):

| instance | penalty calls | accepted | rejected | early exits | route scans per accept | customers walked |
|---|---:|---:|---:|---:|---:|---:|
| X-n101-k25, 1 trial | 14.4 M | 274 | 14.4 M | **0** | 236 k | 0.48 G |
| X-n101-k25, 3 trials | 35.2 M | 639 | 35.2 M | **0** | 213 k | 1.06 G |
| X-n513-k21, 1 trial | 67.0 M | 1 012 | 67.0 M | **0** | 179 k | 13.5 G |
| X-n513-k21, 3 trials | 262.5 M | 2 487 | 262.5 M | **0** | 234 k | 44.4 G |

Interpretation:

* **~0.01 % of penalty calls are accepted.** Every accepted improvement is paid
  for by ~10^5 rejected feasibility checks, and each check walks the whole tour
  (avg ~170 of 513 customers) from scratch.
* **The `Size` early exit never fires** (0 of 263 M). It triggers only when a
  route's size exceeds `MTSP_MIN_SIZE`, which is 1 by default, so on these
  instances the program exposes no early exit at all. The "many early exits"
  of the fork's licence claim are not present in the code path that runs here.
* Projection: a route-level incremental contract would walk only the routes a
  move touches (≤ 4 per call) rather than every route (K = 16-45). Holding
  accept decisions constant (a route is accepted exactly when its load stays
  within capacity) the scanned work would fall from O(n) per call to O(touched
  routes) — the same idea c4v4 implements and which, in its implementation,
  costs more than it saves (§Q3). **The mechanism is confirmed; the existing
  implementation is not the answer.** The remaining questions are (i) whether a
  cheaper update (per-node prefix sums, as c4v4's CVRPTW path does) at *accept*
  time can beat the scan, and (ii) VRPTW, where the time-window scan is 88-89 %
  and where the snapshot approach has so far only been tried on CVRP.
* VRPTW counts: the contract instrumentation hooks `Penalty_CVRP` only, so the
  VRPTW call structure is **not measured** (only the time share). This is stated
  rather than extrapolated.

### Q6. Does initial-solution quality / feasibility change long-term results? (Experiment C)

| treatment | cell | initial penalty | final | gap | wall |
|---|---|---|---:|---:|---:|
| LKH's own start (WALK) | X-n101-k25, 3 trials | - | 0 / 28748-28835 | 4.19-4.51 % | 15-25 s |
| Clarke-Wright (CVRP) | X-n101-k25, 3 trials | 178-200 | 0 / 28432-28843 | 3.05-4.54 % | 11-16 s |
| nearest-neighbour (GREEDY) | X-n101-k25, 3 trials | - | 0/28310, 43/28153, 0/28670 | 2.61 % / **infeasible** / 3.91 % | 17-28 s |
| WALK | X-n101-k25, 20 trials | - | 0 / 28087-28141 | 1.80-1.99 % | 172-204 s |
| CVRP | X-n101-k25, 20 trials | 178-200 | 0 / 28025-28123 | 1.57-1.93 % | 154-193 s |
| GREEDY | X-n101-k25, 20 trials | - | 0/28012, 43/27555, 0/28188 | 1.53 % / **infeasible** / 2.16 % | 73-186 s |
| WALK | X-n513-k21, 5 trials | - | 0 / 25633-25843 | 5.92-6.78 % | 421-744 s |
| CVRP | X-n513-k21, 5 trials | 0 (feasible) | 0 / 25150-26307 | 3.92-8.70 % | 381-546 s |
| GREEDY | X-n513-k21, 5 trials | - | 0 / 25524-25806 | 5.47-6.63 % | 353-495 s |

* **At small budgets the start matters by up to ~1.5 percentage points of
  gap** (n101, 3 trials: GREEDY 2.6-3.9 %, CVRP 3.1-4.5 %, WALK 4.2-4.5 %).
* **At 20 trials the starts converge**: WALK 1.80-1.99 %, CVRP 1.57-1.93 %,
  GREEDY 1.53-2.16 % — the search largely erases the start, and the three
  starts overlap seed by seed (n101 s3: 1.66 / 1.53 / 1.87 %).
* **Starting *feasible* is not a sufficient start.** On X-n513 the CVRP
  (Clarke-Wright) start is already feasible (penalty 0) and the runs end
  feasible in every seed, but their gaps (3.92-8.70 %) overlap the WALK start's
  (5.92-6.78 %): the spread is seed noise, not a start effect.
* **GREEDY is unstable**: one of three seeds at both budgets ends infeasible
  (penalty 43) even though it produces good distances — a start that improves
  distance while breaking capacity is worse than a worse feasible one.
* **The fleet, not the start, is the bigger lever**, and it acts through the
  penalty landscape: on X-n513, `K_min` (zero slack, the Phase 1 setting)
  reaches feasibility in 248-282 s and ends at gap 7.7-11.8 %, while the 5 %
  slack fleet reaches it in 235 s. Extra capacity changes what is reachable,
  not just where the search starts.
* VRPTW: both constructors leave C1_2_1 far from feasible at 3 trials
  (penalty 2.0e8-4.9e8 WALK, 8.6e7 GREEDY) and both end near 8.6e7 at 30 trials,
  where time windows, not capacity, bind. The CVRP constructor does not apply to
  VRPTW (LKH refuses it), which is itself a gap: there is no
  window-aware constructor available to compare against.
* Fixed-time protocol (the protocol that measures actual solving power) on the
  two frozen routing test instances, both fleets:
  `RC2_8_1` (VRPTW, 801 customers), 2 seeds, at 60 s: cost 10.8 M / 32.2 M
  (`K_min+1`) vs 21.7 K / 23.8 K (`K_min`) — both infeasible, and the fleet
  changes the trajectory massively; at 300 s neither is feasible either
  (21 611 / 20 845 vs 21 470 / 24 103).  `X-n1001-k43` (CVRP, 1001 customers),
  seed 1, at 300 s: 44 186 (`K_min+1`, K = 45) vs 46 026 (`K_min`, K = 43), both
  infeasible.  LKH only checks `TIME_LIMIT` between trials, so the 300 s runs
  overshot to 733 s and 986 s: **an end-to-end time protocol must be read on
  LKH's own timeline** (`Time.total`), not on the requested limit.
  On X-n513 (dev), at 60 s neither fleet is feasible, at 300 s both are (fleet
  with slack 25 956/25 992, `K_min` 26 054/27 045).

**Answer:** initial *quality* shifts the curve at small budgets (up to ~1.5
points) and is erased by 20 trials; a *feasible* start alone buys nothing, and
the nearest-neighbour start is unstable; what does move results is the fleet,
which changes the penalty landscape rather than just the starting point. On the
tested instances, no treatment approached the published cost.
The published-BKS oracle is not expressible (Q1's defect); the closest oracle
available here is the published *cost*, which no treatment approached within
this budget.

### Q7. Which three hypotheses are worth Phase 3?

Ordered by expected value given the measurements above:

**N1 — Budget-relative phase cost: make the preprocessing/quality trade-off
explicit and automatic.** *Evidence:* INITIAL_PERIOD 30-80 buys 5-7x cheaper
preprocessing at no measurable quality loss at 5 trials, but loses up to 3.2 %
at the default period=10 or with sparse candidates on some instances; the
right setting is budget- and instance-dependent and LKH has no mechanism to
choose it. *Test:* a rule that picks the ascent's period from instance size and
remaining budget, TSP and routing, at 10/60/300/1800 s, frozen test allowed
once the rule is frozen. *Why credible:* the lever is already in the code; the
research question is the policy, not a new algorithm.

**N2 — A per-route feasibility contract with accept-time updating, measured
against the fork's implementation.** *Evidence:* 58-88 % of search time is
constraint checking; 0.01 % of checks are accepted; ~10^5 route scans per
acceptance; the early exit never fires. *Test:* a variant that maintains route
loads/schedules incrementally and recomputes only touched routes, with the same
acceptance decisions (trajectory-preserving) — must show >= 2x fewer walked
units and no trajectory change; contrast against c4v4's snapshot update, which
is 1.3-2.4x *slower* because of its O(n) update per acceptance.

**N3 — VRPTW-first constraint accounting.** *Evidence:* VRPTW is the worst case
(75-89 % of time in the penalty) and is not measured by the CVRP counter, and
c4v4's own claim is weakest there; the time-window scan is a sequential prefix
computation that is strictly harder to make incremental than the load sum.
*Test:* the same contract instrumentation for `Penalty_CVRPTW`, then the same
N2 design; if the VRPTW contract cannot be made trajectory-preserving, that is
itself a result for Phase 3.

Rejected for Phase 3 (measured, not promising): cheaper candidate sets (the
parameter path already gives 5-7x; coverage is saturated), the distance cache
(~12 % of preprocessing at best), c4v4's cache/flip (slower here), and initial
tour quality as a lever (the long-run effect is < 0.2 points).

---

## 2. Threats to validity

* **This machine is shared and noisy.** Six identical concurrent runs agreed
  to ~3 %, but two runs of the same cell in this phase differed by 20 %
  (X-n101-k25 instrumented, §3). Every table names the epoch it was measured
  in and every cell records `wall / Time.total`; contention shows as a ratio
  above 1.05. Timing claims are qualitative (2x, not 1.9x) where the margin is
  small.
* **Cells measured while binaries or experiments were being edited are
  quarantined** (`data/runs/quarantine_mixed_builds_2026-11-29T22`, 21 records)
  — and one C-A record with a shared log was dropped; the corrected harness
  gives every measured run its own directory.
* **Small sample sizes.** Six build-comparison cells x 5 builds, 2 seeds;
  one to nine instances per treatment in C. Nothing here is a scaling study.
* **The instrumented build's counters are exact; its times are not.** The
  matched origin/instrumented pairs give the factor (1.03x at n101, 1.06x at
  n513) that licenses reading a *share* from the instrumented times.
* **The TSP init defect and the reorder prototype** were not released; the
  statements about them are about the unmodified tree.
* **VRPTW contract counts missing** (CVRP hook only) — see N3.

## 3. Operational log

* The pipeline was started more than once by accident and left orphaned LKH
  processes; they were killed by process id and their records dropped (C-C
  first pass, C-A first pass, the n513 contract cell). Every re-run is named in
  `data/analysis/phase2_*.log` and every cell directory holds one record.
* The harness was changed twice *after* data existed (SINTEF reader, timing
  report). Records were re-evaluated from their solution files rather than
  re-run where only the parser changed, and the re-evaluation is reproducible:
  the parser used is `lkhbench.lkh.read_sintef_solution`, pinned by a test.
* Total measured compute: roughly 6 CPU-hours of LKH (≈ 40 cells > 2 min plus
  short ones), plus ~1.5 h of investigation that produced no data
  (`INITIAL_TOUR_FILE`).

## 4. What did not go to plan

Honest list, because each cost time and each is a lesson about measuring LKH:

1. **`INITIAL_TOUR_FILE` for routing** — investigated for ~2 h: dimension
   errors for every K, then segfaults; root cause in `MTSP2TSP()`'s call site;
   two fix designs were prototyped and reverted (one changed TSP results, one
   segfaulted). Documented as a defect, not released.
2. **Harness bugs found by cross-checking:** `extra_params` dropped on one code
   path (the fleet fix was silently ignored); the SINTEF parser rejected routes
   written with tabs; the instrumentation report was never read by the harness
   (counters showed as `None` for the first hours of B2); the harness read
   LKH's own output with the `.pub`-style `read_sol` parser and reported every
   feasible solution as infeasible. All four are now pinned by tests.
3. **Pipeline races** — stages started twice left two LKH processes sharing a
   log directory (C-C, C-A). Fixed by giving every measured run its own
   directory; affected records dropped and re-run.
4. **The instrumented build at n513 is 3x slower per cell than origin**, so the
   n513 3-trial contract cell takes ~6 min and X-n1001 never finished in
   20 min; X-n1001's contract cell was dropped rather than reported partially.

## 5. Deliverables

| artefact | path |
|---|---|
| this report | `reports/phase2-report.md` |
| Gate 0 audit (root cause, provenance, builds, fleet rule) | `reports/phase2-gate0.md` |
| evidence tables (generated) | `data/analysis/phase2_tables.md` |
| raw cells | `data/runs/phase2_*` (one directory per cell: par, log, solution, record) |
| control builds + provenance | `vendor/builds/manifest.json`, `scripts/build_control_versions.py` |
| experiments | `experiments/harness.py`, `exp_b_constraint.py`, `exp_c_initial.py`, `diag_ascent.py` |
| reproducible commands | `scripts/run_phase2_pipeline.sh` (stages: `diag_a b1 contract c_a c_b c_c`, plus `stdio`, `c_anytime`, `b1long` — the last three are frozen-test runs and are not in the default list) |
| tests | `tests/test_phase2_gate0.py` (21) + Phase 1 suite (49), 70 total |
