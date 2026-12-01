# GA-EAX-restart (vendored baseline) — provenance, semantics, measurements

STATUS: auxiliary baseline instrument. Vendored, built, validated, and measured by the
EAX baseline lab. All numbers below were produced by this repo's `run_campaign.py`,
one fresh EAX process per cell, and every returned tour was re-verified from the raw
coordinates by `verify_eax.py` (see `summary.csv` / `summary.md` for the long tables).

## Provenance and licence

- Upstream: <https://github.com/senshineL/GA-EAX-restart> — "restart version of GA-EAX"
  (Nagata & Kobayashi Edge Assembly Crossover GA for the TSP), by shengcailiu.
- Commit cloned: `1e4b2c5ae448e600874ea39a8f89786eb86b23b3` (2020-11-21,
  "standarize output format"). The vendored `src/*` files are byte-identical to that
  commit (sha256 recorded in `bin/build-info.txt`; verified against `/tmp/eax-src`).
- Licence: Apache License 2.0 (`LICENSE` copied verbatim from upstream).
- Derived from GA-EAX (<https://github.com/sugia/GA-for-TSP>) with restart logic,
  command-line parameters and a time/quality termination criterion (upstream README).
- This version does **not** write `bestSolution.txt`: `TEnvironment::writeBest()` is
  dead code in the upstream source (only defined, never called; confirmed by `grep`
  and empirically — no file is ever created). The final tour is only available on
  stdout. This contradicts older notes about the binary; the stdout parse is the only
  reliable channel.
- TSPLIB reading is token-based and fragile to header style: keys must be separated
  from `:` by whitespace (`DIMENSION : 100`). Files using the common `DIMENSION: 100`
  style (e.g. most of the expanded `data/raw/tsplib/` corpus) are rejected with
  `EDGE_WEIGHT_TYPE is not supported` or crash. Recipe: insert one space before `:`
  on header keys; normalized copies are in `tsp/runs/eax/extras/instances/`.
  Supported EDGE_WEIGHT_TYPEs: EUC_2D (nint), CEIL_2D, ATT. Coordinates/EOF beyond
  `NODE_COORD_SECTION` are ignored as in `evaluator.cpp`.

## Build

```bash
cd tsp/baselines/eax && ./build.sh          # writes bin/GA-EAX-restart + bin/build-info.txt
# g++ -O3 main.cpp environment.cpp cross.cpp evaluator.cpp indi.cpp randomize.cpp kopt.cpp sort.cpp
```

- Compiler recorded in `bin/build-info.txt`: `g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0`,
  flags `-O3`, host Linux `7.0.0-43-generic x86_64`.
- Deterministic: rebuilding produces a byte-identical binary
  (`sha256 a2d95a9be7a1d9025444b1c43ec8e65e8c8736bc9fdaa6b678d1c70bc5735d2d`).
- Binary path matches the shared harness's `EAX_BIN_CANDIDATES`
  (`tsp/baselines/eax/bin/GA-EAX-restart`). `build/` is the same binary built earlier
  during the campaign; `bin/` is canonical.

## CLI

```
GA-EAX-restart <tsp_file> <pop_size> <offspring_size> <optimum> <cutoff_time> <random_seed>
```

All six arguments are mandatory (the program exits if `argc != 7`); there are no
built-in defaults despite the upstream README. Example:

```bash
bin/GA-EAX-restart data/raw/instances/TSP-eil101/eil101.tsp 100 30 -1 5 1
```

- `optimum`: pass a known optimum to stop early (`Find optimal solution ...`), or
  `-1` (or any value larger than the true optimum) to never early-exit. `-1` was used
  for all budgeted grid cells so that the full CPU budget is consumed.
- `cutoff_time`: **CPU-clock seconds** (`clock()`), integer.
- `random_seed`: seeds C `srand` (`InitURandom`); identical seeds reproduce the same
  search trajectory in generation values, but the amount of work before the CPU
  cutoff is machine-state dependent, so costs may differ slightly across machines.

## Semantics / gotchas (verified against the source and by measurement)

1. **CPU-clock cutoff, not wall.** `fTimeStart = clock()` is set at the *end* of
   `TEnvironment::define()`, i.e. after reading the instance, building the int
   `n×n` distance matrix and the O(50·n²) 50-nearest-city lists. Those pre-steps and
   any descheduling are outside the cutoff.
2. **Cutoff is sampled only every 50 generations** (`fCurNumOfGen % 50 == 0`) and at
   restart boundaries. Measured whole-process CPU therefore exceeds the requested
   cutoff, typically by 0.1–2 s for small n and by up to one 50-generation block for
   n ≳ 5000 (e.g. u5000 60 s cells: 64.8 s CPU). Always record the actual
   `/usr/bin/time` user+sys, never the nominal budget.
3. **Initial population construction is inside the clock budget and is expensive:**
   `initPop()` runs 100 random tours each followed by 2-opt local search before the
   first generation. Measured (n=5000, pop=100, current box): ≈10.5–14 s CPU just for
   initialisation. If that alone exceeds `cutoff_time`, the while-loop never executes,
   `gBest` is never set and the program prints `bestval = -1` with an **invalid tour
   of zeros** (`Individual is invalid`, exit code 0). This is a real failure mode, not
   a verifier artefact: the two `tsp/runs/eax/u5000/5s/seed{1,2}` cells record it.
4. **Restart loop:** `main` repeatedly calls `doIt()` (each call re-initialises a fresh
   population and runs the two-stage GA until the paper's convergence criterion) until
   the CPU cutoff. `Total time:` prints the integer CPU seconds measured at the last
   sample, so it can be smaller than the cutoff that was requested (e.g. 60 s request
   → `Total time: 63`).
5. **stdout format** (no timestamps anywhere):

   ```
   Initialization ...
   Run <k>                                  # one per restart
   <gen>:\t<best>\t<average>                # every 50 generations, no time stamps
   Find optimal solution <c>, exit          # only when optimum arg is reached
   Total time: <CPU seconds>
   bestval = <c>, optimum = <arg>
   <n> <best>                               # final answer header
   <city ids separated by spaces>           # tour, 1-based, trailing space
   Successful | Unsuccessful                # best <= optimum arg ?
   ```

   The final tour is 1-based and reported by its internal `fEvaluationValue`; our
   verifier confirms it is a permutation and that the recomputed nint length equals
   the claimed `bestval` for every successful cell.
6. **Memory is O(n²):** `int fEdgeDis[n][n]` (4n² B), `int fEdgeFreq[n][n]` (4n² B),
   `int fABcycle[2000][2n+4]` (≈16 KB·n), `int fWeightRR[2000][2000]` (16 MB), plus
   O(n·pop) tour storage and O(50n) nearest lists. No threading; one core per run.
   `fMaxNumOfABcycle` is hard-coded to 2000 (source comment: "usually enough"); at
   large n this may cap the number of applied AB-cycles (source-level observation, not
   measured).
7. **Verification is part of the tool:** `verify_eax.py` re-parses the TSPLIB file and
   recomputes the nint/ceil/ATT length in Python, checks the permutation and compares
   with the claimed `bestval`; `--self-test` covers a synthetic instance.

## Measurement protocol (what produced `summary.csv`)

- One measured cell = one fresh process with its own freshly created directory under
  `tsp/runs/eax/`; `taskset -c <core>` pins each run to a core (2 concurrent max).
- Each run dir: `cmd.txt`, `stdout.log`, `stderr.log`, `time.txt`
  (`/usr/bin/time -f 'wall=%e user=%U sys=%S rss=%M exit_status=%x'`), `meta.json`
  (params, wall/CPU/RSS, EAX's printed total time/restarts, verification result).
  `meta.json` also carries shared-harness `RunResult` fields (`solver="eax"`,
  `instance`, `n`, `budget`, `seed`, `status`, `cost_at_budget`, `final_cost`,
  `verified`, `wall_s`, `cpu_s`, `extra`).
- Instances: TSPLIB from `data/raw/instances/TSP-<name>/<name>.tsp`; calibration
  uniform-random copies committed at `tsp/runs/eax/instances/u1000.tsp` and
  `u5000.tsp` (sha256 `18e44f74…` and `ccc4e208…`, identical to `/tmp/calib`).
  **Note:** these differ from the shared harness's generated suite instances
  `u1k`/`u5k` (`tsp/instances/generated/`, different sha256).
- Seeds 1,2 for the grid; EAX's `optimum` argument set to `-1` for budgeted cells,
  to the known optimum for validation cells.
- **Machine state during these measurements (important):** all cells were run on the
  same box while 5 other research agents were active (load average observed 3–11;
  CPU governor `powersave`, observed core frequency 0.8–3.4 GHz of 4.8 GHz max).
  Wall times are inflated wherever `wall > CPU` in `summary.csv` (e.g. u5000 60 s:
  mean wall 97.3 s vs mean CPU 64.9 s). CPU times are the process's own user+sys and
  are the robust quantity, but see the caveat below.

## Validation evidence

Known optima passed as the `optimum` argument (early exit on reaching them), seed 1,
tour length recomputed independently:

| instance | n | cutoff s | CPU s | wall s | verified cost | known optimum | result |
|---|---|---|---|---|---|---|---|
| eil101 | 101 | 30 | 0.02 | 0.03 | 629 | 629 | optimal, verified |
| pr1002 | 1002 | 60 | 2.49 | 2.49 | 259045 | 259045 | optimal, verified |
| pr2392 | 2392 | 120 | 6.22 | 6.23 | 378032 | 378032 | optimal, verified |

Additional independent checks on the expanded TSPLIB corpus (headers normalized as
described above, cutoff 5 s, optimum=-1): `berlin52` → 7542 (known 7542),
`ch130` → 6110 (known 6110), `kroA100` → 21282 (known 21282); all recomputed
lengths equal the claimed values (`tsp/runs/eax/extras/`).

No cell ever produced a claimed cost that disagreed with the recomputed cost once a
valid tour was printed. The only failed cells are the two u5000 5 s cells (see
semantics gotcha 3), three scaling cells with cutoff 10 s at n=8000/10000/11000
(initialisation alone exceeds the cutoff at that n), and u5000 pop200/offspring50 at
20 s (initialisation alone ≈20 s at pop=200).

## Baseline table (default pop=100, offspring=30, seeds 1–2, mean over seeds)

Costs are verified tours; "CPU" is whole-process user+sys (includes pre-processing
and the 50-generation sampling overshoot); budget is EAX's CPU cutoff.

| instance | n | 5 s | 20 s | 60 s | CPU 5/20/60 s |
|---|---|---|---|---|---|
| eil101 | 101 | 629 (opt) | 629 | 629 | 5.06 / 20.04 / 60.02 |
| u1000 | 1000 | 2309505 (2309333/2309677) | 2309333 | 2309333 | 6.07 / 20.49 / 61.13 |
| pr1002 | 1002 | 259045 (opt) | 259045 (opt) | 259045 (opt) | 5.54 / 20.46 / 60.50 |
| pr2392 | 2392 | 380561 (378766/382356) | 378032 (opt) | 378032 (opt) | 6.00 / 21.14 / 61.01 |
| u5000 | 5000 | **DNF** (init > cutoff) | 5315684 | 5134714 | — / 23.53 / 64.86 |

(u5000 optimum unknown; 20 s seeds: 5315548/5315819; 60 s seeds: 5126200/5143227.
pr2392 5 s gaps to optimum: +0.19 %/+1.14 %; 20 s already optimal on both seeds.)

## Parameter observations (20 s, seed 1, optimum=-1; exploratory, single seed)

- u1000: all six pop/offspring combinations reach 2309333; no discrimination
  (only the number of restarts differs: pop 30 → 10–12 restarts, pop 200 → 2).
- u5000: pop30/off30 = 5,114,758 (best) < pop30/off50 = 5,230,630 <
  pop100/off30 = 5,315,548 ≈ pop100/off50 = 5,343,908 ≈ pop200/off30 = 5,338,958;
  pop200/off50 = **DNF** (initialisation alone ≈20 s at pop=200).
- Interpretation (factual): at a fixed CPU budget, larger pop buys a smaller share of
  the budget for actual generations because `initPop()` is charged to the same clock.
  At n=5000/pop=100 initiation is ≈10.5–14 s, i.e. half of a 20 s budget. Parameter
  sweeps at fixed CPU budget are therefore confounded by parameter-dependent start-up
  cost; do not rank configurations from this probe.
- Measured init-only CPU at n=5000 (cutoff negative so no generations run): pop=1
  ≈1.0 s, pop=10 ≈1.2 s, pop=50 ≈8.0 s, pop=100 ≈11.3–14.0 s (the pop≥50 step is
  steep; mechanism not investigated).

## Scalability limit (memory) — for this box, ~2–3 GB usable; ceiling 1.5 GB enforced

`/usr/bin/time %M` peak RSS on deterministic generated uniform instances
(`tsp/runs/eax/instances/gen_n<N>.tsp`, generated by `measure_scaling.py`), one
process at a time, `RLIMIT_AS=1536 MB`:

| n | peak RSS | wall/CPU at 10 s cutoff | status at 10 s cutoff |
|---|---|---|---|
| 5000 (u5000) | 249 MB | 23.5/23.5 (20 s cell) | valid at 20/60 s; DNF at 5 s |
| 8000 | 573 MB | 30.1/30.0 | no valid tour: init ≈30 s > 10 s |
| 10000 | 868 MB | 45.2/45.2 | no valid tour: init ≈45 s > 10 s |
| 11000 | 1039 MB | 51.9/51.9 | no valid tour at 10 s; **valid at 60 s**: cost 7,926,552, CPU 71.5 s, RSS 1,039,300 KB |

Linear model in n² fitted to these points: `RSS_MB ≈ 8.15·(n/1000)² + 52`
(±2 %). 1.5 GB ⇒ n ≈ 13,300; 2.0 GB ⇒ n ≈ 15,500.
**Largest n actually run: 11,000 at 60 s (1.04 GB, valid tour).**
Largest n tested at 10–30 s: only n ≈ 5,000 is feasible under the current machine
state (at n=5000 even 10 s is too small for initialisation; 20 s works; at n=8000
init alone is ≈30 s, so 10–30 s budgets are marginal/infeasible). The binding
constraint at small budgets is start-up CPU, not memory; at large n it is memory
(n ≈ 13 k under 1.5 GB; TSPLIB `brd14051` would need ≈1.7 GB and is therefore not
runnable by this baseline on this box).

## CPU vs wall caveat / equal-wall-budget comparison (honest statement)

EAX's budget is process **CPU** seconds measured by `clock()`, sampled only every
50 generations, with instance loading and the O(50·n²) nearest-city precompute outside
the clock and the first population's local search inside it. Wall time therefore
equals CPU work + uncounted pre-processing + cutoff overshoot + time descheduled.
With other agents active we observed wall/CPU up to ≈2× (u5000 60 s: 97.3 s wall for
64.9 s CPU; one param cell 47.2 s wall for 22.8 s CPU), because a CPU-clock cutoff
keeps running until it has *executed* the requested CPU time. Moreover the work done
per CPU second depends on the CPU frequency/thermal state: an earlier calibration on
this same box and binary produced u5000 60 s cost 5,088,764 and could complete 150
generations in a 10 s CPU cutoff, whereas under the current load/state the initial
population alone needs ≈10–14 s CPU and 60 s cells yield 5,126,200/5,143,227.
Consequently: (a) EAX numbers are only comparable to other EAX numbers measured under
the same machine state; (b) an "equal wall-clock budget" comparison must either give
EAX the same wall budget with a kill at B+grace large enough to cover pre-processing
and sampling (otherwise EAX is killed before printing a tour at small budgets — e.g.
our valid u5000 runs needed 10.5 s CPU for a 5 s request, so a harness with
`grace=max(3,0.3·B)` would kill them) and report actual CPU+wall, or must state that
EAX received ≈B CPU seconds while LKH received B wall seconds. Any comparison that
puts an EAX CPU-time number next to a wall-limited number without this caveat is not
an equal-budget comparison.

## Defaults chosen for the programme baseline

- **pop = 100, offspring = 30** (upstream/GA-EAX defaults; used for the whole grid).
  The parameter probe does not justify deviating for the baseline, and baseline
  numbers are only comparable if the configuration is fixed.
- **optimum = -1** for budgeted runs (consume the full cutoff; report anytime
  quality). Pass the known optimum only for "time to optimum" validation.
- **cutoff_time = int(round(B))** because EAX only accepts integer CPU seconds.
- Record and report actual `/usr/bin/time` user+sys and wall and peak RSS per cell;
  never report the nominal cutoff as measured time.
- Seed explicitly; one fresh process per cell; verify every tour with
  `verify_eax.py`.
- Do **not** run more than 2–3 EAX processes concurrently on this box (O(n²) memory);
  pin with `taskset` and expect wall inflation when other agents run.

## Files

- `src/` — vendored, byte-identical upstream C++ (Apache-2.0), `LICENSE`.
- `build.sh` — deterministic build, writes `bin/GA-EAX-restart` + `bin/build-info.txt`.
- `verify_eax.py` — independent TSPLIB parser + nint/ceil/ATT tour verifier.
- `run_campaign.py` — cell runner (`validate` / `grid` / `param` campaigns).
- `measure_scaling.py` — deterministic generated instances + RSS/RLIMIT probe.
- `make_summary.py` → `summary.csv`, `summary.md` — aggregated results.
- Runs: `tsp/runs/eax/<instance>/<budget>s/seed<seed>/`, `validation/`, `param/`,
  `scaling/`, `extras/`, committed instance copies in `tsp/runs/eax/instances/`.
