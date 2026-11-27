## Module decomposition (instrumented build, 30 trials)

| instance | ascent s | candidates s | initial tour s | local search s | penalty s | penalty % of LS |
|---|---:|---:|---:|---:|---:|---:|
| CVRP-X-n101-k25 | 0.01 | 0.00 | 0.00 | 26.98 | 4.14 | 15% |
| CVRP-X-n331-k15 | 0.06 | 0.00 | 0.00 | 112.97 | 71.98 | 64% |
| TSP-eil101 | 0.02 | 0.00 | 0.00 | 0.00 | 0.00 | 0% |
| TSP-att532 | 0.16 | 0.00 | 0.00 | 0.41 | 0.00 | 0% |
| TSP-pr1002 | 0.84 | 0.00 | 0.00 | 0.03 | 0.00 | 0% |
| TSP-vm1084 | 0.71 | 0.00 | 0.00 | 0.35 | 0.00 | 0% |
| TSP-pr2392 | 3.47 | 0.00 | 0.00 | 0.80 | 0.00 | 0% |
| TSP-pcb3038 | 5.68 | 0.00 | 0.00 | 1.01 | 0.00 | 0% |
| TSP-fnl4461 | 14.07 | 0.00 | 0.00 | 1.53 | 0.00 | 0% |
| TSP-rl5915 | 25.22 | 0.00 | 0.00 | 1.19 | 0.00 | 0% |
| TSP-pla7397 | 40.36 | 0.00 | 0.00 | 7.73 | 0.00 | 0% |
| TSP-brd14051 | 192.33 | 0.00 | 0.00 | 10.49 | 0.00 | 0% |
| VRPTW-GH_C1_2_1 | 0.16 | 0.00 | 0.00 | 1.29 | 1.06 | 83% |

## Ascent share of wall time

| instance | family | n | total s | ascent s | ascent % | search s | overhead % | trajectory |
|---|---|---:|---:|---:|---:|---:|---:|---|
| CVRP-X-n101-k25 | CVRP | 101 | 25.84 | 0.02 | 0 | 25.82 | +4.4 | identical |
| CVRP-X-n331-k15 | CVRP | 331 | 107.78 | 0.06 | 0 | 107.72 | +4.9 | identical |
| TSP-eil101 | TSP | 101 | 0.02 | 0.01 | 50 | 0.01 | +22.2 | identical |
| TSP-att532 | TSP | 532 | 0.52 | 0.14 | 27 | 0.38 | +0.1 | identical |
| TSP-pr1002 | TSP | 1002 | 0.83 | 0.79 | 95 | 0.04 | +5.0 | identical |
| TSP-vm1084 | TSP | 1084 | 1.02 | 0.65 | 64 | 0.37 | +3.4 | identical |
| TSP-pr2392 | TSP | 2392 | 4.07 | 3.21 | 79 | 0.86 | +5.3 | identical |
| TSP-pcb3038 | TSP | 3038 | 6.45 | 5.22 | 81 | 1.23 | +1.7 | identical |
| TSP-fnl4461 | TSP | 4461 | 14.95 | 13.00 | 87 | 1.95 | +1.6 | identical |
| TSP-rl5915 | TSP | 5915 | 24.76 | 22.74 | 92 | 2.02 | +7.0 | identical |
| TSP-pla7397 | TSP | 7397 | 46.05 | 37.37 | 81 | 8.68 | +2.3 | identical |
| TSP-brd14051 | TSP | 14051 | 173.19 | 157.22 | 91 | 15.97 | +17.5 | identical |
| VRPTW-GH_C1_2_1 | VRPTW | 201 | 1.38 | 0.14 | 10 | 1.24 | +4.7 | identical |

## Candidate coverage of the reference solution

| instance | n | reference edges | coverage % | candidate purity % |
|---|---:|---:|---:|---:|
| TSP-att532 | 532 | 532 | 100.0 | 40.1 |
| TSP-pr1002 | 1002 | 1002 | 99.4 | 39.8 |
| TSP-pr2392 | 2392 | 2392 | 100.0 | 40.0 |
| TSP-rl5915 | 5915 | 5915 | 99.3 | 39.7 |

