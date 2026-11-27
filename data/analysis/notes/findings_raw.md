# Raw measurements (Phase 1) — every number traceable to a command in the log

## Profiling (30 trials, seed 1, /home/.../scripts/profile_lkh.py)
| instance | n | total s | ascent s | ascent % | overhead % | same trajectory |
|---|---|---|---|---|---|---|
| TSP-eil101 | 101 | 0.01 | 0.01 | 100 | -2.6 | yes |
| TSP-att532 | 532 | 0.54 | 0.15 | 28 | 3.7 | yes |
| TSP-pr1002 | 1002 | 0.77 | 0.73 | 95 | 10.4 | yes |
| TSP-vm1084 | 1084 | 1.01 | 0.64 | 63 | 13.6 | yes |
| TSP-pr2392 | 2392 | 4.12 | 3.22 | 78 | 5.0 | yes |
| TSP-pcb3038 | 3038 | 6.59 | 5.34 | 81 | -3.4 | yes |
| TSP-fnl4461 | 4461 | 14.67 | 12.80 | 87 | 2.5 | yes |
| TSP-rl5915 | 5915 | 24.99 | 22.94 | 92 | 8.2 | yes |
| TSP-pla7397 | 7397 | 45.91 | 36.99 | 81 | 11.1 | yes |
| TSP-brd14051 | 14051 | 192.12 | 175.48 | 91 | 4.1 | yes |

## Candidate coverage of the reference tour (scripts/analyze_candidates.py)
| instance | ref edges | coverage % | purity % |
|---|---|---|---|
| TSP-pr1002 | 1002 | 99.4 | 39.8 |
| TSP-att532 | 532 | 100.0 | 40.1 |
| TSP-pr2392 | 2392 | 100.0 | 40.0 |
| TSP-rl5915 | 5915 | 99.3 | 39.7 |

## Candidate-size sensitivity (reference build, manual)
TSP rl5915, 20 trials: MAX_CANDIDATES 5 -> 566581 (27.0 s); 10 -> 565659 (41.1 s);
20 -> 565989 (63.2 s). Ascent ~24 s in all three cases. BKS 565530.
CVRP X-n101-k25, 3 trials: MAX_CANDIDATES 5 -> excess 40, cost 28073 (27.3 s);
10 -> excess 14, cost 30368 (516.4 s). i.e. 19x wall for no excess reduction.

## Per-trial cost by family (50 trials budget, seed 1)
TSP-eil101: 50 trials in 0.01 s.
CVRP-X-n101-k25: 14 trials in 307.6 s (22 s/trial), still infeasible (excess 40).
CVRP-X-n331-k15: 7 trials in 260 s, excess 3.

## Instrumentation overhead
rl5915: reference 25.60/25.53 s vs instrumented 27.19/27.44 s -> +6.5%
(range across instances from the sweep: 2.5% .. 13.6%)
