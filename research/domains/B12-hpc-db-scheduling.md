# B12 — High-performance computing, databases, scheduling and the open frontier

- **Route:** B12
- **Owner:** b12-hpc
- **Date:** 2026-12-04
- **Technique profiles:** K6-B12-001 … K6-B12-014 (14)
- **Hypotheses:** H6-B12-001, H6-B12-002, H6-B12-003
- **Probes run:** one. `tsp/routes/r6_b12/probe_layout.c` → `results/probe_layout_2026-12-04.csv`
  (`taskset -c 1`, one process, `OMP_NUM_THREADS=1`, load 2.7, 6 s total): SoA node/tour
  arrays are 8.4–15.3 % faster than LKH's AoS on the 2-opt node-test kernel, and
  tour-order/Morton renumbering adds nothing.

## 0. Scope and boundary

Covers: memory layout and cache behaviour, bit-parallel and succinct data structures,
parallelism and portfolios, query-optimiser planning economics, online algorithms
(k-server / metrical task systems), streaming, versioned structures, mergeable heaps,
and competitive-programming exhaustive-search idioms. Left to other routes: sparse-grid
HPC accelerators and GPU kernels (not in any brief; noted in §7), geometric structures
(B1), graph dynamic connectivity (B2), exact LP/duals (B3), SAT state reuse (B8), MCTS as
SAT (B8), point-set compression (B1/B5). Out of reach this block: any multi-threaded LKH
(no thread-safe LKH exists, and the host allows one CPU-heavy process per agent).

## 1. Why this field matters for the TSP

This field knows one thing TSP research has under-used: **the cost model of the search
itself**. Databases spend decades on *when to plan exhaustively* and *what planning costs
relative to execution* (PostgreSQL switches from exhaustive to genetic at 12 FROM items;
SQLite never reorders outer joins; DuckDB's join-order optimiser exists to remove cross
products). TSP solvers fix these decisions at compile time. Claim 1: at least one
planning-economics rule (gate the exact solver on disagreement of cheap planners,
K6-B12-001/007) is measurable on existing data and decides which windows deserve the
`k ≤ 16` horizon.

The second thing: **constant factors have been treated as out of scope**. The programme
quotes 8–13 ms per trial at n=2.4k and 24.6 s preprocessing at u5k, but nobody has priced
the machine-level components. Our probe prices one: layout. Claim 2: no layout change to
the node arrays buys more than ~10 % of trial time, because the arrays are L2-resident at
n ≤ 5k; the budget lever must come from *reducing work*, not from re-arranging it.

The third: **online algorithms know how to choose among actions without knowing the
instance**. k-server/WFA theorems are amortised (sum over requests), so they do **not**
give the admissible heuristic Q2 asked for (K6-B12-002 §6–8); but the *allocation* half —
pick the move family by observed gain per test — is well-posed and falsifiable
(K6-B12-003, H6-B12-002). Claim 3: allocation cannot help unless trials produce non-zero
gain often enough, which is a one-hour measurement from trial logs.

## 2. Technique inventory

| ID | technique | mechanism in one line | maturity | modules | priority | status |
|---|---|---|---|---|---|---|
| K6-B12-001 | Join-ordering tiers → gated exactness | exact DP only when its expected gain beats its planning cost | production | SUBSOLVE, DECOMP | 15 | deep-dive |
| K6-B12-002 | k-server work-function potential | amortised, not pointwise ⇒ no admissible heuristic | research-frontier | SUBSOLVE, BUDGET | 5 | deep-dive |
| K6-B12-003 | PUCT over move families | bandit allocation of trials among 2-/3-opt/or-opt/kicks | research-frontier | BUDGET, GLOBAL | 14 | deep-dive |
| K6-B12-004 | Bit-parallel 20-city window DP | 10⁶ windows/s is ~10⁶ off; layer sweep gives 4× cost | textbook | SUBSOLVE, BUDGET | 9 | deep-dive |
| K6-B12-005 | SoA layout / renumbering | measured 8.4–15.3 % on the kernel; no locality win | textbook | BUDGET | 13 | deep-dive (measured) |
| K6-B12-006 | Portfolios / work stealing | k·P(n) preprocessing kills it at n ≥ 2.4k | production | SELECT, RESTART, BUDGET | 11 | profiled |
| K6-B12-007 | Step-wise optimal search + variance | gate exact solving on cheap-planner disagreement | research-frontier | BUDGET, SELECT, CLASSIFY | 12 | profiled |
| K6-B12-008 | RMQ + 3-coordinate kicks | O(1) kick-site selection at the tour's worst edges | research-frontier | PERTURB, BUDGET | 15 | profiled (unassigned field) |
| K6-B12-009 | Traveling Tournament Problem | set-of-tours decomposition (analogy only) | production research | INIT, DECOMP, MERGE | 9 | profiled (unassigned field) |
| K6-B12-010 | Versioned DP / edit history | exact answers keyed by block content across kick versions | production (DB) | MEMORY, SUBSOLVE, COMPRESS | 9 | profiled (unassigned field) |
| K6-B12-011 | MTS master algorithm | deterministic regret scheduler over families | research-frontier | BUDGET, SELECT, MEMORY | 7 | profiled (unassigned field) |
| K6-B12-012 | Streaming heavy hitters | O(1) edge-spectrum tracker during moves | production | CLASSIFY, MEMORY | 15 | profiled (unassigned field) |
| K6-B12-013 | Mergeable heaps / bucket queues | frontier representation for beam k-opt | textbook | LOCAL, BUDGET | 11 | profiled (unassigned field) |
| K6-B12-014 | Meet-in-the-middle / memoised recombination | CP idiom = a weaker `coarsen.py`; screened out | textbook | MERGE, SUBSOLVE | 8 | screened-out |

## 3. Deep dives (the reasoning, not the record)

**(a) Join ordering, Q1.** The DB cliff is at **12 FROM items** (`geqo_threshold`), not at
20; production planners do not have a better exact algorithm than DP-over-subsets — they
have a *policy* that stops paying for planning when planning cost exceeds expected plan
regret. Transfer: the programme's `k ≤ 16` (`coarsen.py:668`) is a hardware constant
(the `2^k` table), not a value judgement, and `r2-block-lns` supplies the missing piece —
the exact solve has near-zero gain on mature tours. So the DB lesson is *not* "find a
bigger exact horizon" (K6-B12-004 shows 20 is memory-infeasible in the natural layout),
it is "gate the exact solve on disagreement" (K6-B12-007, H6-B12-003). Whether TSP has
been exploited: no record in our knowledge base consults the DB literature; the reverse
(GEQO *is* a TSP solver over join orders) is fetched and documented.

**(b) k-server potentials, Q2.** The decisive fact is in the fetched Wikipedia article and
abstracts: WFA's guarantee is `ALG(σ) ≤ c·OPT(σ)`, amortised over the *request sequence*;
the potential is compared at every step but the bound is on the sum. An admissible
heuristic needs `h(s) ≤ OPT(s)` at every node. Worse, **offline k-server is polynomial**
(fetched), so the k-server structure carries no TSP hardness. The only coherent
formulation — "two servers cover the unvisited set" — is a relaxation whose minimum is an
upper bound on remaining cost unless it is solved exactly, which is the tour. Verdict:
no admissible heuristic from this source; the line is closed with an argument.

**(c) MCTS over move families, Q3.** The mechanism is 50 lines (UCB1 over family,
reward = gain/tests, caps `M_f` identical in both arms). Two design facts decide it:
reward must be per node test, and the control must be round-robin *with the same caps*.
The biggest risk is silence: on near-mature tours most trials gain zero (the reason restarts
failed in r1), and a bandit over silent arms is a random switch. Hence the gate in
H6-B12-002: measure the zero-reward fraction first.

**(d) Bit-parallel window DP, Q4.** The premise "10⁶ windows/s at w=20" fails by 5–6
orders of magnitude: `w(w−1)2^{w−2}` = 10⁸ transitions per window at w=20, ≈0.1 s at 1 ns
each; a million windows/s would need 10¹⁴ transitions/s. The layer sweep (2·C(20,10) ≈
0.37 M live cells, 1.8 MB) makes w=20 *memory*-feasible (84 MB → 2 MB **matters on this
host** when 4 workers share 1–3 GB), which extends the horizon without changing the 0 ppm
finding. Exactness was never the constraint on Round 2's result; improvability was.

**(e) Layout and portfolios, Q5/Q6.** Measured: SoA 8.4–15.3 % on the kernel (n=5k,
deg 4/10/16), renumbering 0. Because the node arrays are ≤ 0.2 MB at n=5k, layout cannot
be the lever; the trial cost at n=2.4k (8–13 ms) is dominated by work, not by cache. The
honest portfolio statement is an arithmetic one: k runs pay k·P(n) preprocessing (0.7 s
at n=1k … 26.7 s at c5k), so at equal total CPU the portfolio loses `k·P/(kB)` of search,
and at n=5k, B=10 no process reaches a trial at all (carried over from `lead-round4`
Finding 1). Memory, not CPU, limits k: the peak RSS of the vendored binary was **not
measured** this block.

**(f) An unassigned field, K6-B12-008.** Tour positions + range-minimum queries give an
O(1) selector of the tour's worst edges and, with the "path profile" view, describe every
double bridge by 3 coordinates. That is a *perturbation targeting* mechanism — different in
kind from B6's radius rule, because it needs no geometry — and it is the cheapest test in
this report (H6-B12-001 runs on existing `blocklns` artifacts).

## 4. Prior TSP work

- Exact window/segment DP: `research/notes/r2-block-lns.md` — 9 571 windows, 0 improvable
  on mature tours; 1.75–3.41 % of kick damage recovered. The single most important
  baseline for Q4 and for K6-B12-001/007.
- Preprocessing cliff: `lead-round4-candidates.md` Finding 1 (DNF below preprocessing) and
  `r1-anytime-scheduling.md` P1 (`INITIAL_PERIOD` drives ascent cost).
- Budget scheduling: `r1-anytime-scheduling.md` — stall restarts negative; cheaper trials
  not converted to quality (P3 / E5-A7-002).
- Bit-parallel, cache-oblivious, parallel portfolio, join ordering, k-server, MCTS over
  families: **never tested** by the programme (`domains/PRIOR_COVERAGE.md` §B12).

## 5. Cross-links to Rounds 1–5

- `E5-A5-001` (0 ppm exact windows) — unchanged; K6-B12-004 explains why speed does not
  move it; H6-B12-003 uses it as a prior that gates should fire on ~0 % of mature windows.
- `E5-A7-002` (cost-preserving exits worse than kicks) — the strongest argument against
  H6-B12-002's expected direction; stated in the hypothesis.
- `K6-B8-014` (hash-consing inside DP) — adjacent to K6-B12-010; the difference (structural
  state vs. version-independent subproblem keys) is documented in both records.
- `K6-B1-003` (SFC order) — a "renumber arrays by SFC" idea was **withdrawn** in favour of
  K6-B12-013 when B1's record was read: the SFC object is owned by B1 and its novel part
  (tour-slot order) is exactly the thing our probe measured to be worth zero.
- `lead-round6.md` best-tour-mask correction — any "state reuse" transfer (D* Lite-like)
  must start from the corrected premise.

## 6. Top-3 nominations

1. **H6-B12-001 — RMQ-extreme kick cuts (from K6-B12-008).** Cheapest decisive
   experiment in the report (≤10 CPU-min, existing artifacts, no LKH); targets the
   PERTURB channel where r2 measured only 1.75–3.41 % damage recovery; the signal (improved
   windows have 12–18× the max edge) was already observed post hoc and is exactly what an
   RMQ selects pre hoc.
2. **H6-B12-002 — PUCT allocation over move families (from K6-B12-003).** The only
   `BUDGET`/`GLOBAL` mechanism with a mechanically identical control; 10 CPU-min screen;
   decision gate (zero-reward fraction) prevents wasting CPU on a silent bandit; feeds
   every other Round-6 move-family proposal.
3. **H6-B12-003 — cheap-planner disagreement gate (from K6-B12-001/007/004).** Converts
   the `k ≤ 16` horizon from a constant into a measured rule on existing segments; cost
   lever only, explicitly not a quality claim.

## 7. Rejected candidates

- **Cache-oblivious layout of tour arrays (Q5 as framed).** Measured: renumbering by tour
  or Morton order gives nothing, and SoA gives ≤15 % of a kernel. Screened out as a budget
  multiplier (K6-B12-005).
- **k-server potential as admissible heuristic.** Closed by argument (K6-B12-002).
- **Bit-parallel DP as a quality lever.** 0 ppm is an instance property (K6-B12-004).
- **Parallel portfolio at equal CPU (Q6 as a win).** Negative by the k·P(n) arithmetic at
  n ≥ 2.4k; retained only as an offline computation over existing meta.json files
  (K6-B12-006).
- **SFC renumbering of LKH arrays.** Withdrawn for overlap with B1's K6-B1-003 and zero
  measured benefit; replaced by K6-B12-013.
- **Meet-in-the-middle recombination.** Exponential in the number of fragments
  (K6-B12-014).
- **Traveling Tournament Problem as a TSP technique.** Analogy only (K6-B12-009).
- **Out-of-scope but named for the record:** GPU/SIMD gather-based 2-opt evaluation and
  sparse-grid accelerators are the classical HPC answer to the constant factor, but on a
  host with 1–3 GB free RAM and a single process per agent they cannot be evaluated this
  round; no route owns them either (see HANDOFF).

## 8. Sources fetched

| URL | what it supported |
|---|---|
| https://www.postgresql.org/docs/current/geqo.html | GEQO chapter present; steady-state GA |
| https://www.postgresql.org/docs/current/geqo-intro2.html | GA definitions |
| https://www.postgresql.org/docs/current/geqo-pg-intro.html | "approaches … as though it were the TSP"; edge recombination; mutation deprecated; `geqo_seed` |
| https://www.postgresql.org/docs/current/runtime-config-query.html | thresholds 12 / 8 / 8; pool 100–1000; effort dial |
| https://www.postgresql.org/docs/current/explicit-joins.html | cliff "beyond ten or so input tables" |
| https://www.sqlite.org/optoverview.html | outer joins never reordered; NGQP |
| https://www.duckdb.org/2024/11/14/optimizers.html | join-order optimiser removes cross products; statistics-driven re-planning |
| https://raw.githubusercontent.com/duckdb/duckdb/master/LICENSE | MIT |
| https://en.wikipedia.org/wiki/K-server_problem | k-server history, WFA (2k−1), offline poly-time |
| https://arxiv.org/abs/0902.1378 | WFA strictly (4k−2) |
| https://arxiv.org/abs/1203.4920 | WFA O(i²) history; windowed WFA loses competitiveness |
| https://arxiv.org/abs/2205.08103 | canonical potentials limitation |
| https://arxiv.org/abs/1809.09330 | parallel cache-oblivious DP (k-d grids) |
| https://arxiv.org/abs/2006.12804 | learned-index benchmark abstract: learned indexes "can indeed outperform non-learned indexes in read-only in-memory workloads over a dense array", with caching/pipelining/size studied (origin numbers not quoted) |
| https://en.wikipedia.org/wiki/Traveling_tournament_problem | TTP statement |
| https://raw.githubusercontent.com/tlk00/BitMagic/master/LICENSE + README | Apache-2.0; compressed/rank-select vectors |
| https://raw.githubusercontent.com/simongog/sdsl-lite/master/README.md | succinct DS library |
| https://raw.githubusercontent.com/google/cityhash/master/COPYING | MIT |
| https://raw.githubusercontent.com/emmanuel-marty/lzsa/master/LICENSE | Zlib + CC0 |
| https://raw.githubusercontent.com/conor42/fast-lzma2/master/LICENSE | BSD-3-clause text |
| https://raw.githubusercontent.com/google/or-tools/main/LICENSE | Apache-2.0 |

Rejected fetches (recorded so nobody rebuilds a citation on them): `vldb.org/conf/2002/S29P02.pdf`
(403), `duckdb.org/2025/05/14/sqlserver-outer-join-reorder.html` (404), `vldb.org/pvldb/2/vldb09-98.pdf`
(HTML, not the paper), `static.googleusercontent.com/…/40837.pdf` (wrong paper), `arxiv.org/abs/1901.09092`
(an astronomy paper), `arxiv.org/abs/1203.1512` / `1402.0904` / `2107.02544` (unrelated physics).
Crossref metadata checks: 10.1145/1376616.1376672 (Moerkotte–Neumann, SIGMOD 2008), and the
k-server references of the Wikipedia article — titles/venues only; no paper text read.

## 9. Unverified background

`[LIT-UNVERIFIED]` standard references used but not fetched: Held–Karp DP; Misra–Gries /
Space-Saving / count-min sketches; 4-heaps (Chazelle); pairing heaps (Fredman–Sedgewick–
Sleator); Fischer–Heun RMQ; Bender–Farach-Colton RMQ; Kraska et al. learned indexes;
Leis et al. 2015 step-wise optimal search + variance estimation; Moerkotte–Neumann
"Dynamic programming strikes back" algorithm content (only its metadata was verified);
Gomes–Selman heavy-tailed run-time distributions; Luby–Sinclair–Zuckerman universal
portfolios; Fiat–Karlin metrical task system synthesis; Whitley's Genitor edge
recombination; Ropke–Pisinger ALNS adaptive operator selection. None of these carries a
number in this report.
