# R2 — exact block large-neighbourhood search (lab notebook)

**STATUS: AUXILIARY tool (demoted by the 2026-12-01 programme pivot).**
Route R2 was demoted from a primal-improvement route to an *instrument* for
segment-level local-optimality structure; this notebook records what was built
and measured before the pivot. Everything below is append-only.

Owner: block-lns. Code: `tsp/solvers/blocklns/` (README there).
Run dirs: `tsp/runs/blocklns/`. Scripts: `tsp/runs/blocklns/scripts/`.
Write scope: `tsp/solvers/blocklns/**`, `tsp/runs/blocklns/**`, this file,
`research/findings/F2-*`.

## 2026-12-01 — mechanism and implementation

Mechanism: cut the tour into contiguous segments of `m` nodes; reconstruct each
segment exactly with a Held–Karp DP for the shortest Hamiltonian path through
the segment with the two **outside** tour neighbours fixed (both boundary edges
may change); accept strict improvements; repeat passes with new cuts until a
pass is dry.

* `blocklns --instance I.tsp --tour T.tour --out O.tour --m 14 --passes 3
  [--cut-rule uniform|weak|random] [--window-mode fixed_outside|fixed_inside]
  [--seed s] [--overlap K] [--segments-out F] [--verify]` — one JSON line of
  stats (`initial_cost, final_cost, gain, gain_ppm, improvements,
  windows_evaluated, dp_nodes, dp_transitions, ms, ms_total, per-pass`).
* DP cost per window `m(m-1)2^{m-2}` transitions, state `2^m·m` (int32 dp +
  uint8 parent); practical ceiling m≤19 (~24 MB at m=18). Deterministic given
  `--seed`. Strict improvements only (termination guaranteed, cost monotone).
* Correctness: `--selftest` = deterministic synthetic tests, DP vs brute-force
  permutation enumeration for m=3..10 (53 comparisons, all exact) plus full
  pipeline sanity (permutation, monotone cost, accounting) — passes.
  `--verify` on real runs: output permutation + independent length recompute +
  `initial−final == gain` + DP-vs-brute-force on random real windows (m≤9).
  All 35 measured cells below passed independent Python-harness verification.

## 2026-12-01 — LKH-3 input tours

Generated with `vendor/lkh3-official/LKH`, `RUNS=1`, `TIME_LIMIT=B`,
`TRACE_LEVEL=1`, pinned `taskset -c 8/9/10`, ≤3 concurrent
(`scripts/gen_lkh_inputs.py`; inputs under `tsp/runs/blocklns/inputs/lkh/`).

Observed LKH-3 preprocessing cost (ascent + candidate sets) before the first
trial: ~1.5 s at n≈1k, ~8 s at n=2392, ~12 s at n=3038, ~20–28 s at n=4461–5000.
Consequence: at a 5 s budget the large dev instances produce **no tour at all**
(TIME_LIMIT is only checked between trials); the "short-budget" arm below uses
the smallest budget that still yields a tour (20 s pr2392, 30 s pcb3038, 45 s
fnl4461/u5k/c5k, 5 s for n≤1000).

Tours used (60 s budget, seed 1, verified): u5k 5,079,551 · c5k 3,189,341 ·
pr2392 378,032 (= TSPLIB optimum) · pcb3038 137,694 (= optimum) ·
fnl4461 182,571 (TSPLIB optimum 182,566; **5 above optimum**).

## 2026-12-01 — Experiment A: near-optimal LKH-3 (60 s) tours, m frontier

25 cells (5 instances × m∈{10,12,14,16,18}), uniform disjoint cuts, passes until
a dry pass, seed 1, single-threaded, cores 8–10. Every cell independently
re-verified. Full table: `tsp/runs/blocklns/results/table_main.md`,
raw `tsp/runs/blocklns/results/main.csv` / `main.jsonl`, segments under
`tsp/runs/blocklns/cells/main60s_s1/`.

| m | windows | improvable | fraction | gain | dp transitions | ms total | ms/window |
|---|---|---|---|---|---|---|---|
| 10 | 1988 | 0 | 0.000% | 0 | 23,040,000 | 265 | 0.13 |
| 12 | 1655 | 0 | 0.000% | 0 | 112,459,776 | 1,487 | 0.90 |
| 14 | 1419 | 0 | 0.000% | 0 | 532,267,008 | 7,420 | 5.23 |
| 16 | 1240 | 0 | 0.000% | 0 | 2,453,667,840 | 23,245 | 18.75 |
| 18 | 1101 | 0 | 0.000% | 0 | 11,109,924,864 | 96,989 | 88.09 |

**7,403 disjoint uniform-cut windows evaluated exactly (table sum); 0 improvable;
total gain 0 at every m.** The cell directory also holds 2,168 weak-cut windows
(0 improvable), so 9,571 windows were evaluated in total — but the number cannot
be read off this table (correction 2026-12-02, EXT1-08).
The 60 s LKH tours are segment-optimal with fixed outside endpoints for every
tested segment length on all five instances (including fnl4461, which is 5
length units above the published optimum, and u5k/c5k whose true optimum is
unknown). Wall cost is under concurrent load (system load 6–8, other agents on
the same box); treat relative timings as ±2×, DP-transition counts are exact.

## 2026-12-01 — Experiment B: shorter-budget LKH tours (m=14)

Smallest-budget LKH tours: pr2392 20 s (378,032 = optimum), pcb3038 30 s
(137,694), fnl4461 45 s (182,576), u5k 45 s (5,080,106), c5k 45 s (3,189,341).
10 cells (2 cut rules × 5 instances), m=14, passes until dry: **2525 windows,
0 improvable, gain 0**. So these tours, though not obtained by a converged LKH
run, are also segment-optimal at m=14; LKH's 5-opt convergence is fast and the
residual global gaps (u5k: 555 above its 60 s tour; fnl4461: 10 above optimum)
are not reachable by any length-14 segment reordering.

## 2026-12-01 — Control: does the operator find gains when they exist?

Double-bridge kicks applied to the u5k 60 s tour (4 random cut positions,
seed 7), then block LNS m=14, uniform cuts, passes until dry (3 passes):

| kick | kicked cost | damage | recovered | % damage | improv. windows/windows | mean max-edge improved | mean max-edge others |
|---|---|---|---|---|---|---|---|
| 0 | 5,286,716 | 207,165 | 7,053 | 3.41% | 5/1071 (0.47%) | 45,272 | 2,465 |
| 1 | 5,170,218 | 176,667 | 3,085 | 1.75% | 3/1071 (0.28%) | 27,616 | 2,310 |

Structural observation: when gains exist they are concentrated in windows that
contain an abnormally long edge — improved windows' max edge is 12–18× the
non-improved mean. Yet only 1.7–3.4% of the kick damage is recovered: a double
bridge globally rearranges tour order, and a local segment DP can only repair
the part of the damage that is spatially inside one segment. Improved windows
overlap the kicked positions, but most damage is *between* segments and remains.

## 2026-12-01 — Interpretation (for the mathematics programme)

1. **Exact segment-optimality is a strong, measurable property of converged
   LKH-3 tours** — stronger than 5-opt: the DP fixes only the two outside
   neighbours and searches all `m!` internal orders *and* both boundary edges
   (for m=18 that is 2^18·18·… states per window). Zero violations over 9,571
   windows is strong numerical evidence that near-optimal Euclidean tours are
   locally "strip-like" at segment scale.
2. **Segment-optimality does not imply global optimality.** Three witnesses:
   fnl4461 60 s (5 above optimum), u5k 45 s (555 above its own 60 s tour),
   fnl4461 45 s (10 above optimum). All are segment-optimal at m=14 (and for
   the 60 s fnl4461 tour at m=18). Therefore any escape from these tours must
   be non-local in tour order (as expected from k-opt landscape theory), which
   is a natural target for the mathematical routes (basin/barrier questions).
3. **For engineering, R2 is a clean negative result:** exact block LNS adds
   exactly 0 length over LKH-3's heuristic 5-opt on converged tours at
   m≤18, while costing 0.13–88 ms per window (10–97 s per pass at n=5000 for
   m=18). Running it after LKH cannot pay.
4. Open question worth a mathematical record: what is the smallest `m` at which
   a converged LKH tour stops being segment-optimal, as a function of n and
   instance structure? At m≤18 the answer is "no such m" on this sample; the
   fnl4461 witness (5 above optimum, segment-optimal at 18) suggests the escape
   radius is larger than 18 in tour order for that instance.

## 2026-12-01 — Caveats

* Five dev instances only (u5k, c5k, pr2392, pcb3038, fnl4461); no test-split
  data touched. One tour seed per instance for the 60 s arm.
* Uniform disjoint cuts sample `floor(n/m)` windows per pass; windows straddling
  the cut pattern are excluded by construction (different offsets across passes
  were not needed because pass 1 already found nothing).
* m=18 is the practical ceiling; m≥20 unexplored (cost ~10 s/window).
* `--cut-rule weak` (select the most expensive windows first) was implemented
  and exercised in Experiment B: still 0 improvable, so the negative is not an
  artefact of uniform cut placement.
* Timings measured under concurrent multi-agent load (load average 6–8) on
  pinned cores 8–10; use DP-transition counts for cost comparisons.

## Artifacts

| path | content |
|---|---|
| `tsp/solvers/blocklns/blocklns.cpp`, `Makefile`, `bin/blocklns` | implementation + binary |
| `tsp/solvers/blocklns/README.md` | CLI/API, limits, verification |
| `tsp/runs/blocklns/inputs/lkh/{5,20,30,45,60}s/<inst>/seed*/tour.tsp` | verified LKH input tours |
| `tsp/runs/blocklns/results/main.csv`, `main.jsonl` | Experiment A cells |
| `tsp/runs/blocklns/results/weak14.csv` | Experiment B cells |
| `tsp/runs/blocklns/results/table_main.md`, `segment_stats.json` | generated tables |
| `tsp/runs/blocklns/cells/**/*.segments.csv` | per-window gains + edge statistics |
| `tsp/runs/blocklns/scripts/{gen_lkh_inputs,run_blocklns_sweep,analyze_r2}.py` | reproduce |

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
