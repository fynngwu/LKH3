## B1 — builds at equal work (3 trials per cell, serial, warm cache)

_Objective_ shows whether a build is trajectory-preserving; _speedup_
is origin wall time / `all` wall time on the same cell (>1 means c4v4
is slower).  Cells dropped for being measured under a rebuild: 0.

| instance | seed | builds | identical objective | wall time | origin/all |
|---|---|---|---|---|---|
| CVRP-X-n101-k25 | 1 | 5 | NO | origin=21s cache=20s penalty=36s all=45s reference=25s | 0.47 |
| CVRP-X-n101-k25 | 2 | 5 | NO | origin=18s cache=16s penalty=27s all=44s reference=18s | 0.41 |
| CVRP-X-n331-k15 | 1 | 5 | NO | origin=128s cache=124s penalty=240s all=261s reference=107s | 0.49 |
| CVRP-X-n331-k15 | 2 | 5 | NO | origin=98s cache=94s penalty=190s all=262s reference=107s | 0.37 |
| CVRP-X-n513-k21 | 1 | 5 | NO | origin=328s cache=283s penalty=736s all=769s reference=317s | 0.43 |
| CVRP-X-n513-k21 | 2 | 5 | NO | origin=243s cache=215s penalty=592s all=1078s reference=242s | 0.23 |


## C-A — initial-tour algorithm (seed 1 while running; final table from all seeds)

| instance | max_trials | arms |
|---|---|---|
| CVRP-X-n101-k25 | t20 | WALK: pen 0/cost 28106/gap 1.867%/init nans CVRP: pen 0/cost 28048/gap 1.656%/init 0.0s GREEDY: pen 0/cost 28012/gap 1.526%/init nans |
| CVRP-X-n101-k25 | t3 | WALK: pen 0/cost 28835/gap 4.509%/init nans CVRP: pen 0/cost 28843/gap 4.538%/init 0.0s GREEDY: pen 0/cost 28310/gap 2.606%/init nans |
| CVRP-X-n513-k21 | t5 | WALK: pen 0/cost 25843/gap 6.785%/init nans CVRP: pen 0/cost 25447/gap 5.149%/init 0.0s |
| VRPTW-GH_C1_2_1 | t3 | WALK: pen 493957794/cost 53689351/gap 0.000%/init nans GREEDY: pen 85904139/cost 10740026/gap 0.000%/init nans |
| VRPTW-GH_C1_2_1 | t30 | WALK: pen 85903283/cost 10740097/gap 0.000%/init nans GREEDY: pen 85903321/cost 10740089/gap 0.000%/init nans |


## C-C — fleet at equal time (X-n513-k21)

| instance | fleet | time_limit | seed | K | feasible | cost | gap % | wall s | first feasible s |
|---|---|---|---|---|---|---|---|---|---|
| VRPTW-GH_RC2_8_1 | slack0.05 | T300.0s | 1 | 16 | False | 21611 | None | 315 | None |
| VRPTW-GH_RC2_8_1 | slack0.05 | T300.0s | 2 | 16 | False | 20845 | None | 317 | None |
| VRPTW-GH_RC2_8_1 | slack0.05 | T60.0s | 1 | 16 | False | 10760514 | None | 74 | None |
| VRPTW-GH_RC2_8_1 | slack0.05 | T60.0s | 2 | 16 | False | 32236010 | None | 78 | None |
| VRPTW-GH_RC2_8_1 | slack0 | T300.0s | 1 | 15 | False | 21470 | None | 403 | None |
| VRPTW-GH_RC2_8_1 | slack0 | T60.0s | 1 | 15 | False | 21672 | None | 150 | None |
| VRPTW-GH_RC2_8_1 | slack0 | T60.0s | 2 | 15 | False | 23844 | None | 173 | None |


## B2 — constraint contract (instrumented build, 3 trials)

| instance | n | penalty calls | accepted | rejected | early exits | route entries | customers walked | route entries / accept | penalty s | LS s |
|---|---|---|---|---|---|---|---|---|---|---|
| CVRP-X-n101-k25 | 101 | 14423378 | 274 | 14423104 | 0 | 64663849 | 483714107 | 235999.45 | 1.32 | 8.65 |
| CVRP-X-n101-k25 | 101 | 35183468 | 639 | 35182829 | 0 | 135880241 | 1056627169 | 212645.13 | 3.41 | 25.40 |
| CVRP-X-n513-k21 | 513 | 66976224 | 1012 | 66975212 | 0 | 181228087 | 13502993759 | 179079.14 | 49.69 | 84.83 |
| CVRP-X-n513-k21 | 513 | 262499261 | 2487 | 262496774 | 0 | 581751528 | 44420758941 | 233916.98 | 183.85 | 345.08 |
| VRPTW-GH_C1_2_1 | 201 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 | 0.11 | 0.13 |
| VRPTW-GH_C1_2_1 | 201 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 | 0.78 | 1.05 |
| VRPTW-GH_R1_4_1 | 401 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 | 2.98 | 3.34 |
| VRPTW-GH_R1_4_1 | 401 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 | 35.20 | 43.12 |
| VRPTW-GH_RC2_8_1 | 801 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 | 52.04 | 58.54 |
| VRPTW-GH_RC2_8_1 | 801 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 | 147.26 | 167.11 |

_One row per cell (t=1 and t=3 trials).  VRPTW rows count zero calls_
because the contract hook instruments `Penalty_CVRP` only; their penalty_
seconds come from the module timer around `Penalty_CVRPTW`._


## A — preprocessing cost by construction (5 trials, seed 1)

_Each cell: preprocessing seconds / gap of the final tour to the TSPLIB
optimum.  A gap of a few hundredths of a percent at five trials is
search noise; anything above ~0.3 % is a quality loss._

| instance | baseline | arm: prep s / gap |
|---|---|---|
| TSP-eil101 | 0.01s/+0.000% |  |
| TSP-pr1002 | 0.94s/+0.002% |  |
| TSP-pr2392 | 4.13s/+0.159% | period-10: 0.53s/+0.150% period-30: 0.59s/+0.022% popmusic: 1.70s/+0.022% ascentcand-20: 2.33s/+0.199% ascentcand-100: 5.81s/+0.112% |
| TSP-pcb3038 | 6.66s/+0.142% | period-10: 0.85s/+0.161% period-30: 0.93s/+0.123% popmusic: 2.99s/+0.072% ascentcand-20: 3.94s/+0.131% ascentcand-100: 9.55s/+0.096% |
| TSP-fnl4461 | 17.27s/+0.060% | period-10: 2.64s/+0.045% period-30: 2.64s/+0.044% popmusic: 7.26s/+0.095% ascentcand-20: 10.36s/+0.051% ascentcand-100: 23.77s/+0.077% |
| TSP-rl5915 | 34.05s/+0.394% | period-10: 5.37s/+1.631% period-30: 5.54s/+0.951% popmusic: 12.98s/+0.104% ascentcand-20: 20.53s/+8.197% ascentcand-100: 45.68s/+0.527% |
| TSP-pla7397 | 57.10s/+0.226% | period-10: 6.06s/+3.208% period-30: 7.72s/+0.116% popmusic: 19.41s/+0.195% ascentcand-20: 33.17s/+0.162% ascentcand-100: 77.85s/+0.133% |
| TSP-brd14051 | 294.08s/+0.083% | period-10: 41.37s/+0.118% period-30: 46.44s/+0.073% popmusic: 116.04s/+0.066% ascentcand-20: 175.63s/+0.091% ascentcand-100: 366.28s/+0.081% |

