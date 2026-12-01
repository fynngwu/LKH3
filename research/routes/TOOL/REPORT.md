# TOOL / R2 — block-LNS instrument and segment-optimality measurements

- **Route:** TOOL (former R2 exact block LNS), AUXILIARY after the 2026-12-01 pivot
- **Owner:** block-lns (session handoff, see HANDOFF.md)
- **Date:** 2026-12-01
- **Status:** tool works and is measured; `tsp/mathtools/` **not started** (task-13 released)

## What works (verified)

`tsp/solvers/blocklns/` — single-threaded deterministic C++17 exact block LNS.
Binary: `tsp/solvers/blocklns/bin/blocklns` (rebuild: `make` in that dir).

```
./bin/blocklns --instance I.tsp --tour T.tour --out O.tour --m 14 --passes 3 \
   [--cut-rule uniform|weak|random] [--window-mode fixed_outside|fixed_inside] \
   [--seed 1] [--overlap K] [--max-ms T] [--accept-eq] \
   [--segments-out F] [--stats-out F] [--verify]
```

* Mechanism: cut tour into contiguous segments of `m` tour nodes; Held–Karp DP
  (`O(2^m m^2)`) finds the shortest path through the segment with the two
  **outside** tour neighbours fixed (both boundary edges may change); accept
  improvements; repeat passes until dry. `m≤19` practical (24 MB at m=18).
* JSON stats line: `initial_cost, final_cost, gain, gain_ppm, improvements,
  windows_evaluated, dp_nodes, dp_transitions, ms, ms_total, passes[]`
  (+`verify{}` with `--verify`).
* `--segments-out` CSV: per window `pass,start,old_path,new_path,gain,improved,
  max_edge,mean_edge,n_edges` — the instrument for segment-level studies.
* Correctness evidence: `--selftest` deterministic DP-vs-brute-force for
  m=3..10 (53 comparisons exact) + pipeline sanity; `--verify` adds permutation,
  independent length recompute, accounting and DP-vs-brute-force on random real
  windows (m≤9). All 35 measured cells independently re-verified with
  `tsp/harness.py` (`check_tour`). CLI details: `tsp/solvers/blocklns/README.md`.

Reusable pieces for `tsp/mathtools`: the fixed-endpoint path DP in
`blocklns.cpp` (`BlockSolver::solve`) is a correct reference for `exact.py`;
input tours under `tsp/runs/blocklns/inputs/lkh/` are verified LKH-3 tours
(5/20/30/45/60 s budgets, dev instances).

## The one auxiliary table (STATUS: AUXILIARY tool, demoted by pivot)

LKH-3 60 s tours, uniform disjoint cuts, passes until dry, seed 1, cores 8–10,
every cell verified. Full: `tsp/runs/blocklns/results/table_main.md`, raw
`results/main.csv`, per-window CSVs under `tsp/runs/blocklns/cells/`.

| m | windows | improvable | fraction | gain (all 5 inst.) | dp transitions | ms total | ms/window |
|---|---|---|---|---|---|---|---|
| 10 | 1988 | 0 | 0.000% | 0 | 23,040,000 | 265 | 0.13 |
| 12 | 1655 | 0 | 0.000% | 0 | 112,459,776 | 1,487 | 0.90 |
| 14 | 1419 | 0 | 0.000% | 0 | 532,267,008 | 7,420 | 5.23 |
| 16 | 1240 | 0 | 0.000% | 0 | 2,453,667,840 | 23,245 | 18.75 |
| 18 | 1101 | 0 | 0.000% | 0 | 11,109,924,864 | 96,989 | 88.09 |

Instances (n / LKH-60 s tour): u5k 5000 / 5,079,551 · c5k 5000 / 3,189,341 ·
pr2392 2392 / 378,032 (= opt) · pcb3038 3038 / 137,694 (= opt) ·
fnl4461 4461 / 182,571 (opt 182,566; **5 above optimum**).

**Result: 7,403/7,403 disjoint uniform-cut windows exactly segment-optimal at
every m (a further 2,168 weak-cut windows in the same cell directory are also
0-improvable, giving 9,571 evaluations; see the correction note below). Exact block
re-optimisation finds 0 length that LKH-3's 5-opt left behind on converged
tours.** Segment-optimality ≠ global optimality: fnl4461 (5 above optimum) and
a u5k 45 s tour (555 above its own 60 s tour) are both segment-optimal at m=14.
Control (double-bridge kicks on the u5k tour): the operator does find gains when
they exist — 5/1071 and 3/1071 windows, all containing an abnormal long edge
(improved-window max edge 45.3k/27.6k vs 2.5k/2.3k for the rest), yet it repairs
only 1.7–3.4% of the kick damage: escapes are non-local in tour order.

Caveats: 5 dev instances, one tour seed, m≤18, uniform cut sampling, timings
under multi-agent load (load 6–8; use DP-transition counts), no test-split data.

## Artifacts

| path | content |
|---|---|
| `tsp/solvers/blocklns/{blocklns.cpp,Makefile,bin/blocklns,README.md}` | tool + docs |
| `tsp/runs/blocklns/inputs/lkh/{5,20,30,45,60}s/<inst>/seed*/tour.tsp` | verified LKH input tours |
| `tsp/runs/blocklns/results/{main.csv,main.jsonl,weak14.csv,table_main.md,segment_stats.json}` | measurements |
| `tsp/runs/blocklns/cells/**/*.segments.csv` | per-window gains + edge stats |
| `tsp/runs/blocklns/scripts/{gen_lkh_inputs,run_blocklns_sweep,analyze_r2}.py` | reproduction |
| `research/notes/r2-block-lns.md` | full lab notebook |

---

## Correction 2026-12-02 (Lead, EXT1-08) — window accounting

The window count in this document mixed two cell sets. Verified against the raw
artifacts (`tsp/runs/blocklns/results/main.csv`, `weak14.csv`, and every
`cells/**/*.segments.csv`):

| cell set | windows | improvable |
|---|---:|---:|
| `cells/main60s_s1/`, uniform-cut cells (= `results/main.csv`) | 7,403 | 0 |
| `cells/main60s_s1/`, weak-cut cells (not in `main.csv`) | 2,168 | 0 |
| total of that cell directory | 9,571 | 0 |
| `cells/weak14_*/` (= `results/weak14.csv`), separate experiment | 2,525 | 0 |

The summary table in this document reports only the 7,403 uniform-cut windows.
"9,571 windows, all segment-optimal" is true only as a total of *evaluated*
windows (uniform + weak in `main60s_s1`), not as the table's sum. No claim is
made about contiguous windows that were never selected. See
`research/audits/EXT-2026-12-02-external-review-1.md` item EXT1-08.
