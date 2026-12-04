# B12 — working notebook (Round 6, block 1)

Owner: `b12-hpc`. Append-only. Everything here is provisional until it is in a
K6/H6 record or REPORT.md.

## 0. Plan and budget

| deliverable | path | state |
|---|---|---|
| domain report 150–300 lines | `research/domains/B12-hpc-db-scheduling.md` | to write |
| 12–16 K6 profiles, 15 sections, ≥5 deep dives, ≥half with fetched sources | `research/knowledge/K6-B12-NNN-*.md` | to write |
| 2–3 H6 hypotheses | `research/hypotheses/H6-B12-NNN-*.md` | to write |
| REPORT + HANDOFF | `research/routes/B12/` | to write |
| INDEX rows (append only) | `research/knowledge/INDEX.md`, `research/hypotheses/INDEX.md` | to append |
| probe (≤2 min, 1 process, ≤3 dev instances) | `tsp/routes/r6_b12/` | **run** 6 s: layout kernel, see §3 |

Files are written as soon as they are complete (route-death rule of the brief).

Assignment split of the block:
- ~65 % the six assignment questions (Q1–Q6 of BRIEF §"Questions").
- ~20 % **unassigned fields** — techniques that belong to no route's brief. Each
  such record carries a `## 0` note "unassigned field".

## 1. Host facts to carry into every memory claim

- 24 cores, 15 GB RAM, `free` this session reports ~5–7 GB available but the
  charter states 1–3 GB free and swap actively used (35 GB swap, 17 GB in use).
  **Treat memory as the binding constraint**: any technique whose working set is
  O(n²) bytes is dead at n=5k (5k²×4 B = 100 MB, ×8 B = 200 MB) and catastrophic
  at n=20k (1.6–3.2 GB). A technique counts as "memory-cheap" here only if it is
  O(n) or O(n log n) words, i.e. ≤ ~0.5 GB at n=50k.
- LKH preprocessing is already the wall at large n: 24.6 s at u5k, 26.7 s at c5k,
  17.2 s at fnl4461 (`research/notes/r1-anytime-scheduling.md`, P1). Any HPC
  mechanism that trades memory for preprocessing time trades against the *only*
  budget that exists at short horizons.

## 2. Inherited claims I must not repeat

- Per-trial 8–13 ms at n≈2.4k (α), 14–23 ms (quadrant); DELAUNAY IP=0 preproc
  0.10 s vs ALPHA 4.1 s at n=5k (`research/notes/lead-round4-candidates.md`).
- Exact block LNS at m=10..18 on mature tours: 9 571 windows, 0 improvable, gain
  0 (`research/notes/r2-block-lns.md`, `E5-A5-001`). Any exact-window scheme must
  beat **0 ppm**, not a weak baseline.
- Stall-triggered restarts were negative (`research/notes/r1-anytime-scheduling.md`).
- Lead correction: LKH does **not** reactivate all nodes every trial; it applies
  a best-tour mask (`research/notes/lead-round6.md`, 2026-12-04).

## 3. Probe design (one probe only)

Question: does data layout of the tour + candidate arrays change trial cost?
The brief's Q5 ("cache-oblivious layout … measure, don't guess"). Constraints: one
process, `OMP_NUM_THREADS=1`, ≤2 min, ≤3 dev instances, no LKH invocation.
Design: an LKH-shaped micro-kernel in C written to `tsp/routes/r6_b12/` — node
record as struct-of-arrays vs array-of-structs (LKH's actual layout), tour stencil
scans (k-opt needs Pred/Suc and candidate lists of neighbours), random-order vs
space-filling-curve renumbering of node ids. Measure ns/node-test at n = 1k, 5k
and at 5k with the 5k-scale candidate degree. Record the artifact path here when
run. Kill the probe if `load` makes timings meaningless (report as such instead).

## 4. Unassigned-field harvest (the 20 %)

Candidate under-explored fields I will check for a route owner before profiling:
join-ordering lessons (assigned to me, Q1); *scheduling theory itself* — RCPSP /
list scheduling / Johnson's rule / cumulatives — belongs to no brief; *auction and
assignment markets* (Hungarian algorithm economy, s**t at assignment) is B3-adjacent
but the *market/pricing* framing is unowned; *streaming lower bounds and
communication complexity* (multi-pass streaming, adversarially robust sketches)
unowned; *branch-and-bound proof-number search* (PN-search, df-pn from game
solving) unowned; *parallel SAT portfolio / cube-and-conquer* partly B8;
*distributed/MapReduce cost models (Grötschel-style)* unowned; *approximate
nearest-neighbour search (ANN/HNSW) as candidate generator* intertwined with B1/B10;
*persistent/versioned data structures* (relevant to tour history) unowned;
*hardware-level (SIMD gather/scatter, non-temporal stores, NUMA first-touch)*
partly mine by default. Decide after source checks; write at most one record per
found field and mark it.

## 5. Fetched sources (this session) and what each was used for

| URL | used for |
|---|---|
| https://www.postgresql.org/docs/current/geqo.html + geqo-intro2.html + geqo-pg-intro.html | GEQO: steady-state GA, edge-recombination, mutation deprecated, "approaches the query optimization problem as though it were the well-known traveling salesman problem" |
| https://www.postgresql.org/docs/current/runtime-config-query.html | `geqo_threshold` default 12, `from_collapse_limit` 8, `join_collapse_limit` 8 |
| https://www.postgresql.org/docs/current/explicit-joins.html | "Beyond ten or so input tables it's no longer practical to do an exhaustive search" |
| https://www.sqlite.org/optoverview.html | SQLite: inner joins freely reordered, outer joins never; NGQP |
| https://www.duckdb.org/2024/11/14/optimizers.html | DuckDB Join Order Optimizer role; filter push-down removing cross products |
| https://api.crossref.org/works?query…Moerkotte+Neumann | DOI 10.1145/1376616.1376672 "Dynamic programming strikes back" (title/venue checked; **PDF not read**) |
| https://en.wikipedia.org/wiki/K-server_problem | k-server history, WFA (2k−1) (Koutsoupias–Papadimitriou 1995), k-server conjecture, offline poly-time |
| https://arxiv.org/abs/0902.1378 | WFA strictly (4k−2)-competitive statement |
| https://arxiv.org/abs/1203.4920 | WFA history-forgetting condition; O(i²) per request history cost |
| https://arxiv.org/abs/2205.08103 | canonical potential functions limitation; 3-server on a circle |
| https://arxiv.org/abs/1809.09330 | parallel cache-oblivious DP (k-d grid abstraction) |
| https://arxiv.org/abs/2006.12804 | Benchmarking Learned Indexes: learned indexes win in read-only in-memory over dense arrays |
| https://raw.githubusercontent.com/tlk00/BitMagic/master/LICENSE | Apache-2.0 (BitMagic) |
| https://raw.githubusercontent.com/simongog/sdsl-lite/master/README.md | SDSL is a C++11 succinct-DS library ("40 research publications") |
| https://raw.githubusercontent.com/google/cityhash/master/COPYING | MIT (CityHash) |
| https://raw.githubusercontent.com/emmanuel-marty/lzsa/master/LICENSE | Zlib + CC0 for matchfinder.c |
| https://raw.githubusercontent.com/conor42/fast-lzma2/master/LICENSE | BSD-3-style (fast-lzma2) |
| https://raw.githubusercontent.com/duckdb/duckdb/master/LICENSE | MIT (DuckDB, Stichting DuckDB Foundation) |

Rejected / unusable fetches (record for honesty): `www.vldb.org/conf/2002/S29P0*.pdf`
(403); `duckdb.org/2025/05/14/sqlserver-outer-join-reorder.html` (404);
`static.googleusercontent.com/…/40837.pdf` returned the wrong paper (speech
synthesis), so Kraska et al. is **not** cited as fetched unless a real copy is
retrieved; `vldb.org/pvldb/2/vldb09-98.pdf` returned an HTML page, not the paper;
three guessed arXiv ids for TSP papers resolved to unrelated physics papers —
deleted from memory, never to be cited.

## 5b. Probe result (recorded here at run time)

`tsp/routes/r6_b12/probe_layout.c`, `results/probe_layout_2026-12-04.csv`, summariser
`results/summarize.py`. One process, `taskset -c 1`, load 2.70, 24 rows = 4 configs ×
3 seeds × 2 passes, 6 s total. Medians: SoA is 8.4 % (n=1k) / 13.8–15.3 % (n=5k) faster
than AoS; tour-order and Morton renumbering are 0.99–1.02× of SoA (no effect). Negative
control (sabotaged accessor) changes `acc`; the four variants agree within a seed.
Interpretation is in K6-B12-005. This is a kernel, not an LKH trial.

## 6. Open threads

- (Q2) A lower bound usable for a partial tour: the natural candidates are
  (a) the Held–Karp 1-tree with degree-constrained π (already LKH's dual),
  (b) a work-function-style potential of the *set of open ports*, (c) the k-server
  lower bound on a "servant" tour. Only (b) is genuinely new here; the k-server
  literature says WFA's guarantee is amortised over a *request sequence*, not a
  pointwise lower bound, which is exactly why (b) is a conjecture and not a theorem.
- (Q4) Bit-parallel window DP: 2^20 × 20 × 4 B = 80 MB of g-values per window —
  fits one window but not a batch; reload cost per window ~80 MB / 20 GB/s ≈ 4 ms,
  which alone kills 10^6 windows/s. The remedy is *recurrence restructure*
  (forward DP with one layer of 2^w and a parent pointer in the other), which is
  memory O(2^w) words but still ~4 MB at w=20 — 10^6 windows/s × 4 MB touches is
  ~4 TB/s of memory traffic. This is an arithmetic argument, not a measurement;
  the probe will not cover it (probe is spent on Q5).

## 7. Decisions taken at close (supersede §3–§4 above)

- The SFC-renumbering line in §4 is **withdrawn**: B1's `K6-B1-003` owns the object, and
  the probe measured renumbering at 1.00×. It was replaced by `K6-B12-013`.
- `arXiv 1901.09092` (used briefly in K6-B12-008) resolved to an unrelated astronomy
  paper; the record now carries an explicit "attempted and rejected" note and no citation.
- `PRIOR_COVERAGE.md` B12 rows updated in place (status column only) + annotation; the
  charter's anti-duplication rule requires the next routes to see the closed lines.
- Probe budget spent entirely on Q5; Q6 stayed an offline computation whose input
  (`tsp/runs/**/meta.json`) exists and is ignored by git as designed.
