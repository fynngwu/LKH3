# K6-B12-006 — Parallel portfolios of independent LKH runs at equal total CPU, and work stealing / cooperative restarts

- **Domain:** high-performance computing — parallel search portfolios, work stealing
- **Route:** B12
- **Owner:** b12-hpc
- **Date:** 2026-12-04
- **Status:** profiled (arithmetic + inherited measurements; **no parallel run this block**)
- **Maturity:** production (portfolios are standard in solver competitions) / open for LKH specifically
- **Modules:** SELECT, RESTART, BUDGET
- **Scores:** gain=3 match=4 scope=5 overhead=2 difficulty=2 maturity=4 novelty=2 cheap=3 → priority=3+4+4+2+2−2−2=**11**
- **Sources:**
  - `[MEASURED]` inherited host measurements, recomputed arithmetic only: `research/notes/r1-anytime-scheduling.md` P1 (preprocessing 0.71 s at u1k, 24.63 s at u5k, 26.67 s at c5k, 17.22 s at fnl4461); P3 protocol (one LKH process at a time, `taskset -c 4`, load 1–4); `research/notes/lead-round4-candidates.md` Finding 1 (LKH DNFs when the budget is below preprocessing) and Finding 3 (two-phase escalation table).
  - https://arxiv.org/abs/1809.09330 — `[LIT]` parallel cache-oblivious DP (k-d grids): the only fetched source on parallelism; supports only the claim that *independent* parallel DP/FPT tasks are I/O-analysable, not portfolio theory.
  - No fetched source supports portfolio speedup theory (Gomes–Selman run-time distributions, Luby–Sinclair–Zuckerman universal portfolios) — those are `[LIT-UNVERIFIED]`.

## 1. Origin problem and history

`[LIT-UNVERIFIED]` Solver portfolios (run k configurations/random seeds in parallel and
take the best) were the dominant practical answer to heavy-tailed, instance-dependent
run-time distributions (Gomes–Selman; SAT competition portfolios; the universal
portfolio of Luby, Sinclair & Zuckerman). The theory rests on one fact: for a
heavy-tailed distribution, `min` over k i.i.d. draws has a much better tail than one
long draw. `[MEASURED]` (inherited, `r1-anytime-scheduling.md`) the programme has
already established the *non-parallel* facts needed here: per-instance run-to-run spread
of LKH at fixed budget exists (Finding 3's seed table) and preprocessing is a
fixed, serial, per-process cost.

## 2. Core mechanism and data structure

Two distinct mechanisms:

1. **Independent portfolio** (embarrassingly parallel): k LKH processes, each with its
   own seed (and optionally config from `{ALPHA, QUADRANT, DELAUNAY}`), same wall
   budget B; result = min cost. Equal *total CPU* comparison: k processes for B/1 s
   wall each vs one process for k·B s wall (or equivalently k disjoint B-second seeds
   run sequentially). No shared memory, no communication.
2. **Work stealing** (needs shared state): k worker *threads* each running trials, a
   shared incumbent; a worker whose current tour is far below the incumbent can
   **give or take** a trial plan (steal a seed / donate an incumbent). LKH is not
   thread-safe: `SRC/` uses one global `Node` array, global `Rand()` state, global
   `Problem` struct. A work-stealing LKH is therefore a *rewrite*, not a patch.

## 3. Why it wins

- Portfolio: heavy tail in *seeds*, plus **preprocessing amortisation** — the k processes
  each pay preprocessing `P(n)` (0.7 s at n=1k, 24.6 s at n=5k), so the portfolio pays
  `k·P(n)` for `k·B` of search. At n=5k, B=10 s, k=4: each process spends 24.6 s on
  preprocessing and DNFs at B=10 — **a portfolio of 4 is strictly worse than one run
  with a longer budget** because no process ever reaches a trial. At n=1k, P=0.7 s,
  B=10 s: 7 % overhead per process, acceptable.
- Work stealing: shares the incumbent and the candidate set ⇒ pays `P(n)` once. Its win
  is exactly the elimination of the k·P(n) term — which on this host is the dominant
  term at n ≥ 2.4k (P = 3.8 s vs 10 s budget).

## 4. Complexity

- Portfolio at equal total CPU `k·B`: wall `B`; each process does `B − P(n)` of trials,
  total trial work `k(B − P(n))` vs the serial baseline `kB − P(n)` in one process over
  `kB` wall. The ratio = `k(B−P)/(kB−P)`. At n=1k (P=0.7), B=10, k=4: 4·9.3/(40−0.7) =
  **0.95** — portfolio loses 5 % of trial work to amortise preprocessing, i.e. it starts
  5 % behind and must win it back from seed variance. At n=5k with B=10 < P: both
  processes produce **nothing**.
- Memory: `k` processes × LKH's footprint. LKH holds O(n·k') candidate and node
  arrays, but the α-ascent path builds dense O(n²)-sized structures during
  preprocessing; at n=5k an n² double array alone would be 200 MB, and the programme's
  rule that Python may not build an n×n float matrix above n ≤ 5000 exists for that
  reason. **Memory is therefore the binding constraint on `k`, not CPU**: the exact
  per-process peak RSS of the vendored binary was *not measured this block* (no LKH
  runs), so the honest statement is "k is limited by RSS × k ≤ 1–3 GB, and this must be
  measured once before any portfolio is scheduled".
- Work stealing k threads: one `Node` array (shared), per-thread trial state
  (don't-look bits are per-tour anyway), shared incumbent + candidate set. Memory
  ≈ one LKH + k × O(n) — the only configuration that scales in memory.

## 5. Implementations

- Portfolio: exists today as a shell script over `vendor/lkh3-official/LKH`
  (`RUNS=1`, distinct `SEED`); no code needed. Licence of LKH itself is
  `[LIT-UNVERIFIED]` here (not read this session) — but the binary is already vendored.
- Work stealing: no thread-safe LKH exists. OR-Tools (`google/or-tools`) advertises
  multi-threaded local search; its licence **Apache-2.0** was read
  (`.../or-tools/main/LICENSE`). Not evaluated for TSP quality here; `[LIT-UNVERIFIED]`
  that its TSP LNS is a credible baseline.

## 6. Preconditions and known limitations

1. **Heavy tail must be real.** If LKH's seed-to-seed spread at fixed budget is small
   (the programme's own data: Finding 3 shows fl1400/u5k spreads of a few hundred ppm
   across seeds and usually converges to the same tour), `min` over k gains little;
   the portfolio's `k·P` cost is then a pure loss. This is the deciding measurement and
   it is derivable from existing run data without new LKH runs.
2. **Preprocessing dominates at large n** (inherited, `lead-round4` Finding 1, P1):
   portfolios are undefined (all DNF) at n=5k, B < 25 s.
3. Work stealing needs a thread-safe LKH; the rewrite cost (global state) is weeks,
   not days.

## 7. TSP sub-problem match

`SELECT` (which seed/config to run), `RESTART` (re-seeding = restart with a different
stream), `BUDGET` (splitting a fixed CPU between independent runs). Work stealing is
`BUDGET` + `RESTART` combined across workers.

## 8. Transfer: whole algorithm or mechanism only

**mechanism** for the portfolio (= nothing new; it is "run the binary k times"), and
**whole** (new system) for work stealing, which is too large for this block's
falsifiable-experiment standard.

## 9. Target instance families

1k–2.4k where preprocessing is a small fraction of B (n=1k: 0.7/10 s) and seed variance
exists; NOT ≥5k at 10 s (DNF). Grid/clustered families with high seed variance
(two-phase escalation table in `lead-round4` Finding 3 shows seed-dependent winners).

## 10. Integration with LKH or our stack

Portfolio: `tsp/harness.py` already runs one process per cell; a portfolio cell runs k
seeds and takes the min — record `k` in the cell meta so equal-total-CPU comparisons
are honest. Work stealing: would require `Makefile`-level restructuring of `SRC/`
(global `Rand()`, `Problem`, allocators); out of block-1 scope.

## 11. Expected gain and its source

`[HYP]` At equal total CPU the portfolio's gain equals
`E[min_k] − E[one run with k·B]`, which is **negative** wherever preprocessing is a
non-trivial fraction (n≥2.4k, B=10–60 s) and **≈0** where it is small, unless seed
variance is large. Bracket: **−1 %…+0.3 %**; falsified if < +0.05 % at equal total CPU
on ≥6/10 dev instances. The genuinely favourable site is not the portfolio but the
*preprocessing-once* observation (§3): one candidate set, many independent trials —
which is what multi-threading would give, and which is what LKH's `RUNS` already does
within one process.

## 12. Expected cost

Portfolio: `k × P(n)` preprocessing (0.7–27 s per process, `r1` P1) and `k ×` RSS
(unmeasured, see §4; plausibly the limiting factor at n=5k, k ≥ 4) is 25–80 % of the
free budget — **the binding constraint**, more than CPU. Work stealing: weeks of
implementation; memory ≈ single-process + O(kn).

## 13. Minimal falsifiable experiment

Offline, no LKH runs: from the existing per-seed results
(`tsp/runs/lkh/<instance>/<budget>/seed*/meta.json`, ~195 meta files), for each dev
instance and budget compute (a) the spread across seeds, (b) `min_k` vs the best single
seed, (c) the equal-total-CPU penalty `k·P/(kB)`. Pre-registered: portfolio nominated
only if `min_4` beats the median single seed by ≥ 3× the `k·P` penalty on ≥6/10 dev
instances. Cost: ≤ 5 CPU-min of parsing; memory trivial.

## 14. Prior TSP attempts

Searched the programme for "portfolio", "equal total CPU", "work stealing": the
Round-6 Lead note on an ideal-selector upper bound (S2's `PORTFOLIO_ROUND6.md`) already
computes a `{config, budget}` library bound — that is a *selector* bound, not an
equal-CPU portfolio bound. Externally, parallel LKH implementations (e.g. threaded
versions in the literature) are `[LIT-UNVERIFIED]`; no fetched source.

## 15. Risks and kill criteria

1. **Preprocessing dominates (very strong at large n):** kill the portfolio for all
   instances with `P ≥ 0.1·B`; this leaves only n=1k-ish cells.
2. **Memory:** k × peak RSS above 1 GB total unmeasured but plausible at n=5k —
   measure peak RSS first and kill any k whose product exceeds 1 GB.
3. **Inherited negative:** cheaper/more numerous trials did not buy quality
   (r1 P3; E5-A7-002) — kill if the offline computation in §13 does not show a 3×
   margin over the penalty.
