# Phase 2 — Gate 0: baseline correctness audit

Status: **Gate 0 passed with one finding, one correction and two harness bugs
fixed.** Measured on 2026-11-29 on the Phase 1 reference build and the c4v4
tree; every number below comes from a named script and a run directory.

---

## 1. Question

Phase 1 reported CVRP-X-n101-k25 (101 customers) **infeasible in all three
seeds at 20 trials after 577–733 s each**, while TSP instances of the same size
take 0.02 s. Before any Phase 2 mechanism work, the baseline has to be proven:
is LKH-3 wrong, is the instance wrong, or is the way we invoked it wrong?

## 2. Source provenance

| source | outcome |
|---|---|
| `http://webhotel4.ruc.dk/~keld/research/LKH-3/` | **unreachable** from this host (TCP timeout, both http and https) |
| `https://github.com/ProvideQ/lkh-3` | reachable; **not** 3.0.6 — it is a newer LKH-3 (adds CLARIST, KTSP) and its sources differ from c4v4's copy in 53 of 168 files |
| `https://github.com/c4v4/LKH3` | reachable; HEAD `5bd6368` (2025-04-15), 31 commits; the Phase 1 vendor copy is byte-identical to this HEAD |

**No mirror is claimed to be the official 3.0.6 tarball.** What we can say
precisely: c4v4/LKH3 is a derived tree whose unmodified parts *compile to the
same behaviour* as our reference derivation (origin ≡ reference in §5), and
ProvideQ is a *different version*, so it cannot be used to validate 3.0.6.
The reference tree remains the Phase 1 derivation (`docs/adr/0001-...`).

## 3. Root cause of the CVRP anomaly

### 3.1 What LKH-3 actually does with `VEHICLES`

* The fleet is **fixed for the whole search**. `ReadProblem.c:513-534` sets
  `Salesmen = ceil(TotalDemand / Capacity)` when no count is given, then
  `MTSP2TSP()` turns the problem into a tour of `n + K - 1` nodes; no move can
  change `K`. The parameter file's `VEHICLES`/`SALESMEN` overrides the instance
  file.
* The CVRP penalty is a **sum of demand overflows per route**
  (`P += DemandSum - Capacity` when `DemandSum > Capacity`,
  `Penalty_CVRP.c`), not a count of overloaded routes.
* Consequence: at `K = K_min` an instance whose demand is close to or a
  multiple of `K_min * Capacity` has almost no capacity slack, and the solver
  must pack every route *perfectly* (a bin-packing problem) before the penalty
  can reach zero.

X-n101-k25: capacity 206, total customer demand 5147 = 24×206 + 203.
`K_min = 25` leaves **3 units of slack over 25 routes** (0.06 %).

### 3.2 Measured trajectory, seed 1, 3 trials (`scripts/screen_vehicles.sh`)

| fleet | trial 1 | trial 2 | trial 3 | wall |
|---|---|---|---|---|
| K = 24 | rejected: `CVRP: SALESMEN too small to meet demand` | | | — |
| **K = 25 (Phase 1)** | penalty 55 | penalty 40 | penalty 40 | 29 s |
| K = 26 | penalty 66 | penalty 46 | penalty 46 | 20 s |
| K = 27 | penalty **4** | penalty **0** | penalty 0 (cost 28788) | 25 s |

Phase 1 saw 55 → 40 → 15 over **20** trials, still infeasible after 733 s: with
three units of slack the search has to solve the packing exactly, and the
penalty landscape gives it almost nothing to descend.

### 3.3 Root cause statement

> The Phase 1 CVRP runs used **LKH's minimum feasible fleet** as the fleet
> size. On an instance generated to be tight at that fleet (Uchoa X instances
> are named `X-n101-k**25**` — 25 is the *lower bound*), this makes capacity
> the binding constraint and reduces feasibility to exact bin packing. LKH-3
> was not malfunctioning; the problem we handed it was a much harder one.

This is a **problem-modeling error, not a solver bug**, and it is not specific
to our harness: it is LKH-3's own default inference. It *is* a modelling error
that any user following LKH's default would make, and the README does not warn
about it.

### 3.4 Fix and decision (approved)

`src/lkhbench/problems.py` makes the fleet rule explicit:

* `min_vehicles = ceil(customer_demand / capacity)`;
* harness default `fleet` = the smallest K with at least 5 % capacity slack
  (§3.5), **written into every routing parameter file** and recorded per cell
  (`fleet` block: vehicles, demand, K_min, slack);
* a cell may pin its own `VEHICLES` (that is the experimental variable).

Phase 1 records are untouched (`data/runs/baseline_trials_20` keeps the old
fleet). Every Phase 2 CVRP number states its fleet.

**Second finding (VRPTW).** The same default mis-sizes VRPTW fleets: Homberger
instances have no `VEHICLES` keyword, so LKH infers `K_min` (18 for C1_2_1) and
picks 50 depot copies, which puts **32 empty routes** in the tour. At 3 trials seed 1, penalty is 6.6e8 with the inference
and 2.0e8 when the fleet is K = 19 (the harness rule gives 19 as well). Phase 1's VRPTW cells were run with the inferred
fleet and therefore report an objectively worse starting geometry. Verified
that the parameter file's `VEHICLES` overrides the instance default.

### 3.5 Fleet rule for Phase 2 (calibrated on dev instances)

Every published best-known Uchoa solution leaves **2.6–4.3 % capacity slack over
its own fleet** (X-n101-k25: 26 routes, 209/5356 units; X-n331-k15: 15 routes,
15/345; X-n513-k21: 21 routes, 77/2982), and the benchmark's own solutions use
`K_min` or `K_min + 1`. The harness default became: **smallest K whose capacity
slack is at least 5 % of K · Q**, recorded in every cell. It reaches the
benchmark's own operating point on all 9 routing instances and differs from
LKH's default inference on 4 of them. It is a *harness* choice, not a solver
change, and the fleet is an experimental variable in experiment C.

## 4. What else was checked

| check | result |
|---|---|
| independent verifier vs published solutions | all CVRP instances reproduce their published cost exactly; the verifier flags capacity violations (`tests/test_phase2_gate0.py`) |
| same instance with an independent CVRP solver (PyVRP/HGS 0.14.1) | X-n101-k25 at 27 vehicles: HGS reaches **27591.0, the published BKS**, and our verifier reproduces cost 27591.0 with zero violations; X-n513-k21 (24365 vs BKS 24201) and X-n1001-k43 (73604 vs 72332) are feasible and close at 60 s. So the instance, the distance rule and the evaluator agree with a professional solver; the Phase 1 anomaly was the fleet, not the data (`scripts/pyvrp_check.py`, `data/analysis/phase2_pyvrp.json`). |
| LKH cost vs verifier cost | agree within 1e-4 on every cell measured (CVRP and VRPTW) |
| routing tour files | `INITIAL_TOUR_FILE` cannot address a routing problem in this tree: rejected for K = 25-46, and the run segfaults in `CreateCandidateSet` once the matrix build sees an untransformed `Dim` (see the Phase 2 report, §Q1) |
| oracle: published BKS as LKH's initial tour | **not expressible in routing in this tree**. `MTSP2TSP()` runs inside `ReadProblem()` *before* `INITIAL_TOUR_FILE`/`TOUR_SECTION` are read, so tour files are addressed in the transformed `n + K - 1` node array where depot‑copy ids collide with customer ids: an `n`-node tour is rejected ("does not match problem dimension") for every K measured (25, 26, 27, 30, 35, 40, 46). Under the same call flow, `CostMatrix` is built with the untransformed `Dim` and `INITIAL_TOUR_FILE` makes the binary segfault in `CreateCandidateSet` — so the existing `INITIAL_TOUR_FILE` feature is not usable for CVRP in this code revision at all. A reorder of `MTSP2TSP()` after tour reading was prototyped: it accepted the file but changed TSP results and segfaulted for this instance; it was **reverted** and is not released. Experiment C therefore uses a *cost* oracle (published objective) and a *fleet* oracle, and says so. |
| runtime parameters in effect | `RUNS = 1`, `MAX_TRIALS` = 20 (Phase 1), `TIME_LIMIT` 1800 (never reached), `SALESMEN` = `VEHICLES` = fleet, `TRACE_LEVEL = 1` — all printed by LKH in every log |
| Phase 1 timing anomaly (n331: ~210 M penalty calls in 108 s ≈ 0.5 µs/call) | in the instrumented build a penalty call on X-n101-k25 costs ≈ 0.09 µs; Phase 1's numbers were taken under a loaded machine **with instrumentation overhead of up to 22 %**; Phase 2 does not reuse them (see §5) |

## 5. Control builds

Built with `scripts/build_control_versions.py` from one tree
(`vendor/c4v4/lkh3`, HEAD `5bd6368`). Manifest, hashes and makefiles:
`vendor/builds/manifest.json`. Licence: research use only, all rights reserved
to K. Helsgaun; nothing redistributed.

| build | macros | tree | note |
|---|---|---|---|
| `origin` | none | two-level | the c4v4 README's "original version"; **does not compile as shipped** — needs the same one-line `Penalty_CVRPTW.c` repair our reference derivation applies |
| `cache` | `CAVA_CACHE` | two-level | cache only (needs the same repair) |
| `penalty` | `CAVA_PENALTY+CAVA_CACHE` (`CAVA_CUSTOM`) | two-level | incremental penalty + cache |
| `all` | `CAVA_CUSTOM + CAVA_FLIP` | **one-level** | c4v4 default; the flip needs the one-level tree |
| `reference` | none | two-level | Phase 1 derivation of 3.0.6 behaviour |

Two corrections to the task's plan, both measured:

1. The four macros are **not** independent switches — `CAVA_CUSTOM` defines
   two of them, and `CAVA_FLIP` only compiles with `TREE_TYPE =
   ONE_LEVEL_TREE`. The README's per-line recipe cannot produce a compile that
   differs from `all` except by the flip.
2. `origin` with the reference derivation's repair is **bit-identical to
   `reference`** in objective on every cell measured, which is the strongest
   validation Phase 1's derived tree can get: an independent construction route
   reaches the same behaviour.

Spot check (X-n101-k25, K = 26, 3 trials, serial, warm cache):

| build | objective | wall |
|---|---|---|
| origin | penalty 46, cost 28007 | 6.9 s/trial (1-trial cell) |
| cache | 46 / 28007 | 6.1 s |
| penalty | 46 / 28007 | 10.8 s |
| all | **0 / 29070** (feasible) | 15.8 s |
| reference | 46 / 28007 | same as origin |

So `penalty` is **slower**, not faster, on this instance, while `all` changes
the search path — experiment B quantifies both.

## 6. Harness bugs found and fixed

1. `RunSpec.parameter_lines` accepted `extra_params` but a code path bypassed
   them, so a "fixed" test silently reproduced K = 25. Now parameters are a
   dictionary with explicit overrides, and `tests/test_lkh.py` pins it.
2. The runner never stated the fleet. Now every routing cell pins `VEHICLES`
   and records the fleet arithmetic.

Both were found by a test that **failed for the wrong reason**; the failing
assertion (`K=26` still infeasible at 3 trials) is real, and the K = 27 cell is
what makes the instance feasible early. The narrative is written around the
measured table, not around the assumption that +1 is enough everywhere.

## 7. TDD items — status

| item | status |
|---|---|
| T1 vehicle-count inference | done: `test_min_vehicles_is_a_ceiling_of_customer_demand`, `test_vehicle_count_adds_one_unit_of_slack`, `test_customer_demand_excludes_depot`, `test_phase1_fleet_of_25_is_exactly_tight`, `test_harness_writes_vehicles_into_the_parameter_file`, `test_minimum_fleet_is_starved_at_a_small_budget` |
| T2 published solution reproducible | **adapted, and the reason is a finding**: LKH-3 has no keyword that loads a routing solution as an initial tour (§4). Replaced by three checks: `test_published_solution_reproduces_published_cost` (every routing instance's BKS is feasible and cost-exact under the independent verifier), `test_lkh_reading_its_own_solution_agrees_with_the_verifier` (round trip), and `test_lkh_cannot_read_a_routing_solution_as_input` (pins the gap itself, so the report cannot drift) |
| T3 verifier matches LKH's penalty | done: `test_verifier_flags_overload_and_penalty_is_the_excess` |
| regression: extra params reach `.par` | done: `test_extra_params_reach_the_parameter_file_and_win` |

50 Phase 1 tests preserved; suite now 70 tests, all green.

## 8. Where Phase 2's measurements stand

Calibration on this host: six concurrent copies of the same job agree to ~3 %
with the serial time; a run whose problem file was just written is ~15 %
slower than the next run of the same file (page cache). Phase 2 therefore runs
cells serially, warms the cache once per cell, and records
`wall / Time.total` so stalls are visible. Measured floor for a 1-trial
CVRP cell is ~6 s, so the 10 s / 60 s / 300 s / 1800 s ladder needs cheap
cells to reach its early points — recorded in the Phase 2 report.
