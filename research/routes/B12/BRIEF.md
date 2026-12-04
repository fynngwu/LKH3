# B12 — route brief (Round 6, CDM)

**Read first, in this order:** `AGENTS.md` → `research/ROUND6_CHARTER.md` →
`research/domains/PRIOR_COVERAGE.md` → `research/RESEARCH_STATE_ROUND6.md` →
`research/templates/{TECHNIQUE_PROFILE,DOMAIN_REPORT,TRANSFER_HYPOTHESIS}.md`.

**Write scope:** `research/domains/B12-*.md`,
`research/knowledge/K6-B12-*.md`, `research/hypotheses/H6-B12-*.md`,
`research/routes/B12/`, `tsp/routes/r6_b12/`. Nothing else. Do not commit.

**Deliverables:** (1) domain report 150–300 lines; (2) 10–14 technique profiles,
all 15 sections, ≥4 deep dives; (3) 2–3 transfer hypotheses; (4) `REPORT.md` +
`HANDOFF.md`; (5) append your rows to `research/knowledge/INDEX.md` and
`research/hypotheses/INDEX.md`.

**Domain:** high-performance computing, databases, scheduling and the open frontier

## Seeds (not a ceiling — add what you find)

- Cache-oblivious algorithms, cache-friendly layouts, blocking, Morton order for locality
- SIMD/vectorisation, branch-free code, bit-parallelism (bitset tours, popcount DP)
- Work stealing, task parallelism, parallel branch and bound, parallel local search
- Lock-free data structures, concurrent hash maps, memory pooling
- Transposition tables, Zobrist hashing, hash-consing, memoisation, dominance caching
- Monte Carlo tree search: UCT, PUCT, progressive widening, transposition-aware MCTS
- Streaming algorithms, sketches (HyperLogLog, count-min), reservoir sampling
- Data compression: LZ, arithmetic/range coding, delta encoding of tours
- Coding theory: error-correcting codes, LDPC decoding as belief propagation, rateless codes
- Network scheduling: fair queuing, backpressure, max-weight scheduling, load balancing
- Logistics/production scheduling: VRP insertion heuristics, savings algorithm, OR-tools, shift scheduling
- Online algorithms and competitive analysis: k-server problem, metrical task systems, work-function algorithm
- Query optimisation: join ordering as a permutation problem with a cost model, DP/greedy/interesting orders
- Learned indexes, LSM trees, external-memory algorithms
- Succinct data structures; rank/select; wavelet trees
- Competitive-programming exact techniques: meet-in-the-middle, bitset DP, pruning by bound

## Questions that must be answered somewhere in your report

1. **Join ordering** is a permutation problem with a cost model solved by DP over subsets with pruning — structurally the closest thing to TSP outside OR. What does the DB literature know about *when DP over subsets stops scaling and what replaces it* (greedy + interesting orders, genetic optimisers) that TSP has not exploited?
2. **k-server / metrical task systems** come with *potential-function* proofs that bound the cost of an online strategy by the offline optimum. Is there a potential function usable as an evaluation heuristic (a lower bound on remaining cost) for offline TSP?
3. **MCTS** with transposition awareness is a general anytime search that handles huge branching factors. Does a PUCT-style selection over *move families* (2-opt, 3-opt, or-opt, kicks) beat LKH's fixed move schedule at fixed budget? This is a `BUDGET`/`GLOBAL` mechanism with a clear control.
4. **Bitset/bit-parallel** exact DP is how competitive programming solves n≤20–24 TSP. Does a bit-parallel *local* DP (window of 20 cities) at 10⁶ windows/s change the economics of exact window optimisation (which got 0 ppm in Round 2)?
5. **Cache-oblivious layout** of the candidate graph and tour arrays: what is the actual speedup on this host, and does it multiply the trial budget enough to matter? Measure, don't guess.
6. **Work stealing / parallel portfolios**: at 24 cores but 2 GB free, what is the honest parallel speedup of independent LKH runs, and does a portfolio beat a single long run at equal total CPU?

Note: you are also the route that must *find* fields nobody assigned. Spend up to 20 % of the block on that, and write what you find as K6-B12 records with a `## 0` note saying it is an unassigned field.

## Boundary — these belong to another route, do not duplicate

- Database *theory* of query optimisation is yours; graph partitioning inside a query optimiser → B2.
- MCTS as a game-playing algorithm is yours; MCTS for SAT → B8.
- Compression of *tours* is yours; compression of *point sets* → B1/B5.
- Online algorithms (k-server) are yours; their metric-space geometry → B1.

## Prior-coverage hooks (read the linked records before claiming novelty)

- `research/notes/r1-anytime-scheduling.md` — budget-aware anytime scheduling; stall-triggered restarts negative.
- Round-4 handoff: per-trial cost 8–13 ms at n≈2.4k, 14–23 ms with α; `LinKernighan.c:60-70` reactivates all nodes every trial. The cheapest-trial lever is **untested** and is partly an HPC question (data layout, incremental state).
- `E5-A5-001` — exact window/segment local optimisation on mature tours got 0 ppm (Round 2), which is the baseline any bit-parallel window scheme must beat.
- `research/notes/lead-round4-candidates.md` — DELAUNAY candidate generation 0.10 s vs α 4.1 s at n=5k; preprocessing dominates at large n.
- Host: 24 cores, 15 GB RAM with 1–3 GB free, load 1.5–8. Memory is the binding constraint; timing must be serial and interleaved.

## Optional probe

At most one ≤2-minute single-process probe on ≤3 dev instances, only if it
changes a ranking. No LKH timing runs. Record command + artifact or write "no
probe".
