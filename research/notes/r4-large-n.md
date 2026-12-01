# R4 — large-n hierarchical decomposition (lab notebook)

**STATUS: AUXILIARY (demoted by programme pivot 2026-12-01).** Engineering route stopped
after first measurement; no further variants/experiments. Kept as a reusable artifact and
as a negative/neutral result for the decomposition hypothesis. Research priority is now the
mathematics programme (route M-D).

Route: R4, owner `large-n`, shared task `task-4`. Write scope:
`tsp/solvers/large_n/**`, `tsp/runs/largen/**`, this note, `research/findings/F4-*`.

## Hypothesis under test

At n >= 20k with wall budgets 10–120 s, default LKH-3 spends its whole budget (or more)
on preprocessing (candidate generation ascent before the first trial), and GA-EAX cannot
hold O(n^2) memory above n~10k. Therefore a geometric divide-and-conquer construction plus
cheap local search can produce a good tour inside the budget where the baselines produce
nothing. Sub-hypothesis (the interesting one): most of the construction's excess cost sits
on cell-boundary (cross-cell) edges, so "boundary repair" is the mechanism to build.

## Code (durable artifact)

`tsp/solvers/large_n/`:
- `src/large_n.cpp` — self-contained C++17, single-threaded, no deps.
- `Makefile` — `make` -> `bin/large_n` (`-O3 -march=native`).
- Harness contract: `large_n --instance I.tsp --budget B --seed S --tour-out O.tour
  [--stats-out J]`, prints anytime lines `T <elapsed_s> <cost>`, writes a TSPLIB tour,
  honours the wall budget internally (reserve = 0.35 + 0.005*B s).
- Extra flags for experiments: `--variant kd|hilbert|nn`, `--k K` (candidate-list size,
  default 10), `--cell C` (kd leaf size, default 32), `--no-ls`, `--no-ils`, `--debug`
  (internal cost/permutation invariants; catches 2-opt/Or-opt bugs).

Components implemented (all measured only as construction/phase timings below):
1. k-d tree kNN candidate lists (`K` nearest by squared Euclidean; bbox-pruned query).
2. (a) variant `kd`: recursive median bisection (alternating axis); leaves of `--cell`
   nodes solved by NN + exhaustive 2-opt; sibling cells merged bottom-up by the single best
   2-opt reconnection `{a1,a2},{b1,b2} -> {a1,b1},{a2,b2}` or `{a1,b2},{a2,b1}` found by
   kd-tree nearest queries of smaller-tour nodes into the other tour's kd-tree.
   (b) variant `hilbert`: Hilbert space-filling-curve order.
   (c) variant `nn`: exact greedy nearest neighbour via expanding-ring uniform grid.
3. Local search: candidate-list 2-opt (array tour, `pos[]`, reverse shorter arc) +
   Or-opt (segment length 1–3, doubly-linked-list splice) with don't-look-bit queue,
   alternating passes until no improvement. `--debug` verifies tracked cost == recomputed
   cost and tour is a permutation after every phase.
4. Iterated local search: random double-bridge kick, limited local search from the 8 cut
   endpoints and their neighbours, strict accept/best-revert, anytime `T` report.
5. Stats JSON per run: phase seconds, phase costs, two-opt/Or-opt move counts, ILS
   iterations/accepts, and cross-cell cost share (cost fraction of tour edges whose
   endpoints fall in different leaves of a fixed median-split partition with the same
   granularity as `--cell`, so all variants are comparable).

## Exact commands used

```bash
# build
cd tsp/solvers/large_n && make

# smoke test + independent verification (n=1000)
taskset -c 15 tsp/solvers/large_n/bin/large_n --instance tsp/instances/generated/u1k.tsp \
  --budget 2 --seed 1 --tour-out /tmp/r4smoke/u1k.tour --stats-out /tmp/r4smoke/u1k.json --debug
.venv/bin/python - <<'PY'   # harness parse/check_tour = independent permutation + length
import importlib.util, sys
spec = importlib.util.spec_from_file_location("h", "tsp/harness.py")
h = importlib.util.module_from_spec(spec); sys.modules["h"] = h; spec.loader.exec_module(h)
inst = h.parse_tsplib("tsp/instances/generated/u1k.tsp")
print(h.check_tour(inst, h.read_tour("/tmp/r4smoke/u1k.tour")))
PY

# target-regime measurement (n=20000, budget 10 s)
taskset -c 15 tsp/solvers/large_n/bin/large_n --instance tsp/instances/generated/u20k.tsp \
  --budget 10 --seed 1 --tour-out tsp/runs/largen/ours/u20k/10s/seed1/tour.tsp \
  --stats-out tsp/runs/largen/ours/u20k/10s/seed1/stats.json --debug \
  > tsp/runs/largen/ours/u20k/10s/seed1/solver.log 2>&1

# LKH-3 default calibration probe (n=5000)
cat > /tmp/lkh_probe_u5k.par <<'EOF'
PROBLEM_FILE = /home/wufy/projects/LKH3/tsp/instances/generated/u5k.tsp
OUTPUT_TOUR_FILE = /home/wufy/projects/LKH3/tsp/runs/largen/calib/lkh_u5k_probe/best.tour
RUNS = 1
SEED = 1
TIME_LIMIT = 25
TRACE_LEVEL = 2
EOF
cd tsp/runs/largen/calib/lkh_u5k_probe && /usr/bin/time -v stdbuf -oL \
  taskset -c 15 ../../../../../vendor/lkh3-official/LKH /tmp/lkh_probe_u5k.par > solver.log 2>&1
```

## Measurements actually obtained (2026-12-01, ~17:05-17:20 local)

Machine/load caveat: 24 logical cores (i7-13700HX, 8P+8E), ~15.7 GB RAM, other programme
agents running concurrently; load average 11–13 during these measurements; ~2.4 GB
available RAM. All solver runs pinned `taskset -c 15`. These are single runs, not a
benchmark matrix; the programme pivoted before a full table was produced.

| # | run | setting | result |
|---|---|---|---|
| 1 | LKH-3 default, u5k (n=5000) | TIME_LIMIT=25 s, seed 1, TRACE_LEVEL=2 | **DNF**: "Lower bound = 5041835.2, Ascent time = 45.28 sec. Preprocessing time = 47.53 sec." then "*** Time limit exceeded ***"; no trial before the limit. Max RSS 60.6 MB. wall 47.6 s |
| 2 | LKH-3 default, u20k (n=20000) | TIME_LIMIT=30 s, seed 1 | killed after **562 s CPU**, still not finished; no trial output (stdout block-buffered, so this is a lower bound: preprocessing + first trial > 9 min CPU). |
| 3 | ours `kd`, u20k | budget 10 s, seed 1, K=10, cell=32, debug on | **verified** tour 10 705 935 (independent Python recomputation). wall 9.60 s. Phases: parse 0.007 s, kNN 0.036 s, cells 0.003 s, construction 0.044 s -> 12 263 012; LS 0.073 s -> 10 970 130; ILS 9.44 s -> 10 705 935. 221 ILS iterations, 48 accepts; 27 928 two-opt + 13 859 Or-opt moves. |
| 4 | ours `kd`, u1k | budget 2 s, seed 1, debug on | verified 2 307 660; wall 1.64 s. |
| 5 | EAX | n>=20k | **not run** (design O(n^2) memory; programme brief states it cannot scale; machine had only ~2.4 GB free). No EAX number is claimed here. |

Derived facts from run 3:
- construction cost is 14.5 % above the final 10 s tour; local search (2-opt+Or-opt)
  removes 10.6 % in 73 ms, ILS removes a further 2.4 % in 9.4 s.
- cross-cell cost share (fixed median-split partition, leaf=32): construction **12.89 %**,
  final tour **24.52 %**. I.e. LS *increases* the boundary cost share while lowering total
  cost by 12.7 %. The kd-merge construction is boundary-averse by construction (siblings
  are merged through their best cross-edge pair, so it minimises inter-cell edges), and its
  excess cost is therefore **intra-cell**, not boundary. See F4 finding.

## Honest win/loss statement

* n >= 20k, B <= 120 s, LKH-3 default: DNF (no tour) under the measured conditions
  (run 1 shows preprocessing alone > budget at 5k under load; run 2 shows > 9 min CPU at
  20k). A verified tour inside the budget therefore *wins by default* — this is a
  no-contest regime, not a quality win. The one measured quality: ours u20k 10 s =
  10 705 935, which is ~6 % above the BHH asymptotic estimate 0.7124*sqrt(n*A) ~ 10.07e6,
  i.e. mediocre; LKH given 600 s would be far better. **At long budgets LKH wins clearly;
  the route never demonstrated a quality win.**
* EAX: untested here.
* Not established: whether `--variant hilbert`/`nn` or other `--cell`/`--k` beat `kd`;
  no cell-size sweep was completed (the route was stopped first).

## Why the ILS is slow at large n (reuse notes)

At n=20k each ILS iteration costs ~42 ms (only 221 iterations in 9.4 s) because every
iteration (i) rebuilds the linked-list Or-opt representation in O(n) (`build_linked`) and
(ii) re-seeds local search from a dirty set that can grow to O(n) after a global double
bridge. For reuse, do LKH-style position arrays with no representation rebuild, keep the
kick local (limit cut positions to a tour window, or candidate-guided 4-opt), and use a
proper "active node" queue. Also: seed the ILS with the LKH-3 hybrid
(`INITIAL_TOUR_FILE`) once a long-budget reference exists. Construction itself is cheap
(44 ms at 20k) and leaves 99 % of a 10 s budget to search; the bottleneck is purely the
local-search/ILS engine.

## Artifacts

- code: `tsp/solvers/large_n/src/large_n.cpp`, `Makefile`, `bin/large_n`
- runs: `tsp/runs/largen/ours/u20k/10s/seed1/{tour.tsp,stats.json,solver.log}`,
  `tsp/runs/largen/calib/lkh_u5k_probe/{solver.log,best.tour}`
- finding: `research/findings/F4-large-n-decomposition.md`
- no full matrix was run; no `results/*.csv` exists.

## Status / next steps if ever revived

STOPPED (pivot). If revived: (1) fix ILS engine cost as above; (2) run the planned matrix
ours vs LKH vs EAX at u20k/c20k 10/30/60 s and u50k 30/60/120 s, 2–3 seeds, taskset core
11/15, interleaved; (3) long-budget LKH 300–600 s reference on u20k/u50k and the
INITIAL_TOUR_FILE hybrid; (4) sweep `--cell` 16/32/64 and `--k` 8/10/12; (5) verify every
tour with the harness `check_tour` and report `cost_at_budget` vs `final_cost` separately.
