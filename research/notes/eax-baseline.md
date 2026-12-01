STATUS: AUXILIARY baseline instrument (demoted by pivot)

# GA-EAX-restart baseline — what was established and what it implies

Vendored GA-EAX baseline: `tsp/baselines/eax/` (source + Apache-2.0 licence + build.sh);
raw runs in `tsp/runs/eax/`; full protocol, provenance and tables in
`tsp/baselines/eax/NOTES.md` and `summary.csv`/`summary.md`. Every cost below is an
independently recomputed tour length (`verify_eax.py`), not a printed solver number.

## Validation (status: PASS)

Fresh process, known optimum passed so EAX exits on reaching it, seed 1:

| instance | n | CPU s | wall s | verified cost | published optimum |
|---|---|---|---|---|---|
| eil101 | 101 | 0.02 | 0.03 | 629 | 629 |
| pr1002 | 1002 | 2.49 | 2.49 | 259045 | 259045 |
| pr2392 | 2392 | 6.22 | 6.23 | 378032 | 378032 |

Three extra new-corpus instances (`berlin52` 7542, `ch130` 6110, `kroA100` 21282) were
also solved to their known optima and verified after normalising TSPLIB headers.
The vendored binary is byte-identical to the `/tmp/eax-src` build
(`sha256 a2d95a9b…`) and reproducible with `./build.sh`. Note the binary never writes
`bestSolution.txt` (dead code upstream); stdout is the only tour channel.

## Baseline at equal CPU cutoff (pop=100, offspring=30, seeds 1–2, mean verified cost)

| instance | n | 5 s | 20 s | 60 s |
|---|---|---|---|---|
| eil101 | 101 | 629 (opt) | 629 | 629 |
| u1000 | 1000 | 2309505 | 2309333 | 2309333 |
| pr1002 | 1002 | 259045 (opt) | 259045 | 259045 |
| pr2392 | 2392 | 380561 | 378032 (opt) | 378032 |
| u5000 | 5000 | DNF (init>budget) | 5315684 | 5134714 |

Budget is EAX's integer **CPU-second** cutoff; measured whole-process CPU was
5.1/20.4/61.0 s at nominal 5/20/60 s (overshoot from 50-generation sampling).
The 5 s u5000 cells failed legitimately: the initial population's 2-opt construction
alone takes ≈10.5–14 s CPU at n=5000/pop=100, so the GA never starts and EAX prints an
invalid all-zero tour. `pr2392`/`pr1002`/`eil101` already hit their optima at 5 s (and
in validation at 0.02–6.2 s), so small instances saturate and cannot differentiate
methods at this budget.

## Scalability limit (measured, `/usr/bin/time %M`, one process, RLIMIT_AS 1.5 GB)

| n | peak RSS |
|---|---|
| 5 000 | 0.25 GB |
| 8 000 | 0.56 GB |
| 10 000 | 0.85 GB |
| 11 000 | 1.01 GB (valid 60 s run, cost 7,926,552) |

Fit `RSS ≈ 8.15·(n/1000)² + 52 MB` → 1.5 GB at n ≈ 13 300, 2 GB at n ≈ 15 500.
**Largest n actually run: 11 000 (60 s cutoff, 1.04 GB).** Largest n feasible at
10–30 s under the current machine state is only ≈5 000, because start-up CPU (inside
the cutoff!) grows with n: init ≈30 s at n=8000, ≈45 s at n=10000. TSPLIB `brd14051`
(≈1.7 GB) and anything above ≈13 k are not runnable by this baseline on this box.

## Honest statement on equal-wall-budget comparison

EAX's clock starts after instance loading and the O(50·n²) nearest-city precompute,
but includes the expensive first population, and is only sampled every 50 generations;
it stops after *CPU* seconds, not wall seconds. With other agents running, measured
wall/CPU reached ≈2× (u5000 60 s: 97.3 s wall for 64.9 s CPU). Its work per CPU second
also depends on the machine's frequency/load state: an earlier isolated calibration
got u5000 60 s = 5,088,764 and 150 generations within a 10 s CPU cutoff, while under
current load the same binary/instance needs ≈10–14 s CPU just to initialise and gives
5,126,200/5,143,227 at 60 s. Therefore an EAX CPU-second number is **not** comparable
to a wall-limited LKH number unless both were measured under the same concurrent
conditions and the actual CPU+wall is reported; and if EAX is given a wall budget with
a kill at B+grace, grace must cover pre-processing plus one 50-generation block
(e.g. the 5 s u5000 requests consumed ≈10.5 s CPU and still printed no valid tour; a harness
with grace=max(3,0.3·B) would have killed them at 8 s). All numbers here
were taken while 5 other agents were active (load 3–11) and are labelled accordingly.

## Implications for the research programme (5)

1. **Small/medium TSPLIB cannot separate methods against EAX at 5–60 s**: EAX solves
   eil101/pr1002 to optimality in 0.02–2.5 s CPU and pr2392 in ≈6 s. Any claim of
   superiority at these sizes must use time-to-optimum or objective values below the
   optimum (impossible), i.e. comparisons there are only about time, not quality.
2. **EAX's real weakness is start-up and scale, not search quality**: its per-instance
   fixed cost (initial population + O(n²) arrays) makes it unusable at n≈5 k for
   budgets under ≈15 s and at n≳13 k on a 2 GB box. It is vulnerable in the
   10–30 s small-budget regime and on n≥13 k (brd14051-class), where it cannot be a
   baseline at all.
3. **Comparisons must be stated in CPU-vs-wall terms**: EAX consumes its budget in CPU
   seconds that can stretch to ≈2× wall under load; an equal-wall protocol either
   short-changes EAX or must give it a large grace. Our own LKH numbers measured alone
   must not be put beside EAX numbers measured under load without this caveat.
4. **Fix the programme EAX configuration at pop=100/offspring=30, optimum=-1 for
   budgeted cells, integer cutoff, seed explicit, verified tours only.** The parameter
   probe (single seed, 20 s) does not justify retuning — at fixed CPU budget larger pop
   is penalised by its own initialisation cost (u5000: pop30/off30 5,114,758 better than
   pop100/off30 5,315,548, pop200/off50 DNF), so the probe is confounded and rankings
   from it are not evidence about the GA.
5. **Tooling is reusable**: `verify_eax.py` (independent nint/ceil/ATT verifier) and the
   fresh-process run-dir protocol already work for the expanded TSPLIB corpus after
   header normalisation (EAX's token parser rejects `KEY: value` without whitespace
   before the colon); raw tours in `tsp/runs/eax/**` are kept and can be reused by
   other labs as verified EAX reference solutions.
