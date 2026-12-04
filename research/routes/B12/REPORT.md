# B12 — route report (Round 6, block 1)

Owner: `b12-hpc`. Date: 2026-12-04. Domain: high-performance computing, databases,
scheduling and the open frontier.

## 1. What was produced

| deliverable | path | count |
|---|---|---|
| domain report | `research/domains/B12-hpc-db-scheduling.md` | 1 (222 lines) |
| technique profiles | `research/knowledge/K6-B12-001 … 014` | 14 |
| deep dives with fetched sources | 001, 002, 004, 005 (but see §5: 005's fetched source does not support its core claim), 006, 012, 013 (partial) | 6–7 |
| deep dives without fetched sources (mechanism/arithmetic) | 003, 007, 008, 009, 011 | 5 |
| screened out | 014 (and 002, 004, 005 carry screened-out sub-claims) | 1 |
| hypotheses | `H6-B12-001`, `-002`, `-003` | 3 |
| probe | `tsp/routes/r6_b12/{probe_layout.c, results/*}` + `NOTES.md` | 1 |
| unassigned-field records | 008, 009, 010, 011, 012, 013 (each has a `## 0` note) | 6 |

## 2. Answers to the six assigned questions

1. **Join ordering.** The DB cliff is at ~12 FROM items (`geqo_threshold = 12`,
   `from_collapse_limit = 8`); beyond it production systems use greedy + interesting
   orders or a seeded GA with edge recombination, never a bigger DP. TSP has *not*
   exploited this — our knowledge base had no DB record. The transferable object is a
   **gate on exactness**, not a bigger exact horizon; the programme's `k ≤ 16`
   (`coarsen.py:668`) is a memory constant. See K6-B12-001, K6-B12-007, H6-B12-003.
2. **k-server potentials.** No admissible remainder-cost heuristic is derivable: the
   WFA guarantee is amortised over a request sequence, and offline k-server is
   polynomial. Closed by argument in K6-B12-002 §6–8. It is not reopened by any H6.
3. **MCTS over move families.** Well-posed, clean control, 10 CPU-min screen —
   H6-B12-002. Dominant risk: silence (most trials zero gain), hence a zero-reward gate.
4. **Bit-parallel 20-city windows.** 10⁶ windows/s is ~5–6 orders off the arithmetic
   (10⁸ transitions per window, ~0.1 s/window at 1 ns each). The layer sweep does cut
   memory 84 MB → ~2 MB, which matters here because **memory is the binding constraint**
   (1–3 GB free). It cannot change the 0 ppm result. K6-B12-004.
5. **Cache-oblivious layout.** Measured, not guessed: SoA is 8.4–15.3 % faster on the
   2-opt node-test kernel; renumbering by tour order or Morton order adds nothing
   (ratios 0.99–1.02). The node arrays are ≤0.2 MB at n=5k, so layout is not a budget
   lever. K6-B12-005.
6. **Parallel portfolios at equal CPU.** Negative by arithmetic: k runs pay k·P(n)
   preprocessing (0.7 s at n=1k … 26.7 s at c5k), so at n=5k and B=10 s no process
   reaches a trial. k is limited by memory, not cores; peak RSS of the binary was *not*
   measured. K6-B12-006 (offline decision, no LKH runs).

## 3. Top-3 nominations

| # | hypothesis | derived from | cheapest decisive experiment | why now |
|---|---|---|---|---|
| 1 | H6-B12-001 RMQ-extreme kick cuts | K6-B12-008 | 20 paired kicks on existing u5k artifacts, `blocklns` m=14, ≤10 CPU-min | no LKH, existing data, targets the PERTURB channel where r2 measured only 1.75–3.41 % recovery |
| 2 | H6-B12-002 UCB allocation over move families | K6-B12-003 | 6 dev instances × 10 s × 2 arms × 5 seeds ≈ 10 CPU-min | only BUDGET/GLOBAL mechanism with a mechanically identical control; gate prevents waste |
| 3 | H6-B12-003 cheap-planner disagreement gate | K6-B12-001/007/004 | existing `blocklns` segments, AUC ≥ 0.6 test, ≤10 CPU-min | turns `k ≤ 16` into a measured rule; explicit cost lever, no quality claim |

## 4. Probes

One probe, as allowed:

```
cd tsp/routes/r6_b12 && gcc -O2 -march=native probe_layout.c -o probe_layout
OMP_NUM_THREADS=1 taskset -c 1 ./probe_layout {1000 10 2000|5000 10 600|5000 4 600|5000 16 400} <seed>
# run twice over the 4 configs × seeds 11,12,13; load average 2.7; 6 s total
results/probe_layout_2026-12-04.csv ; python3 results/summarize.py  (needs the repo .venv)
```

Result (`[MEASURED]`, medians over 6 rows/config):

| n | deg | AoS ns/test | SoA ns/test | SoA tour-order | SoA Morton | SoA advantage |
|---:|---:|---:|---:|---:|---:|---:|
| 1000 | 10 | 2.242 | 2.070 | 2.090 | 2.040 | 8.4 % |
| 5000 | 4 | 3.478 | 2.937 | 2.929 | 2.955 | 15.3 % |
| 5000 | 10 | 2.901 | 2.510 | 2.607 | 2.551 | 13.8 % |
| 5000 | 16 | 2.670 | 2.385 | 2.397 | 2.392 | 11.1 % |

Integrity: a sabotaged kernel (reading `Pred` where `Suc` is required) returns a
different check value (8.0–8.0×10⁷ vs 1.11×10⁸), so the checksum detects a wrong accessor;
the four layouts share one RNG stream and produce identical checksums per seed
(39660000/40374000 at n=1k, 59205600/59643600/59643600 at n=5k deg 10, etc.).
**Caveat:** the 2-opt *test* also reads `Suc(t2)` (an indirect read) — the kernel is a
faithful *subset* of LKH's access pattern, not a faithful copy; the numbers price a
kernel, not an LKH trial.

## 5. What could not be verified

- **Every source cited as `[LIT-UNVERIFIED]`** (see `domains/B12-hpc-db-scheduling.md` §9):
  MCTS/UCT/PUCT papers, pairing/4-heaps, RMQ variants, learned indexes, Leis et al. 2015,
  Moerkotte–Neumann algorithm content, Misra–Gries/Space-Saving, portfolios theory, MTS
  synthesis, ALNS, Genitor. H6-B12-002 rests on ONE fetched adjacent fact (`geqo_effort`
  effort dial) plus the trial-log gate; treat its literature base as thin.
- **K6-B12-005's fetched source (arXiv 1809.09330) does not support its core claim** — it
  is about parallel cache-oblivious DP, not layouts. The record's substance is the
  measurement, which stands on its own; the literature base is weak.
- **SDSL-lite licence not read** (README only); `BitMagic` (Apache-2.0), `CityHash` (MIT),
  `DuckDB` (MIT), `lzsa` (Zlib+CC0), `fast-lzma2` (BSD-3 text), `or-tools` (Apache-2.0)
  licences were read.
- Crossref verified only *metadata* for DOI 10.1145/1376616.1376672 (title/venue/year);
  the k-server DOIs in the Wikipedia references were read from the citation list, not
  dereferenced by us.
- The r2 block-LNS "0 improvable over 9,571" figure is two cell sets (7,403 uniform +
  2,168 weak), per the r2 correction note — quoted correctly in the records.
- Peak RSS of `vendor/lkh3-official/LKH` unmeasured (no LKH runs allowed); K6-B12-006's
  memory statement is therefore conditional.
- The kernel measured does **not** include the write side of 2-opt; so the 8.4–15.3 %
  is an upper bound on the whole-trial effect.

## 6. Rejected candidates (non-empty by rule)

Cache-oblivious renumbering (measured zero), k-server admissible heuristic (closed by
argument), bit-parallel quality claim (0 ppm is an instance property), portfolio as a
win (k·P(n) arithmetic), SFC renumbering of LKH arrays (withdrawn for overlap with
K6-B1-003 plus zero measured benefit), meet-in-the-middle recombination (exponential in
fragments), TTP as a TSP technique (analogy only). GPU/SIMD kernels are named as
unowned and out of reach this block.
