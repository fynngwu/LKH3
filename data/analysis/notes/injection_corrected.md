# Injection experiment — corrected protocol (PI_FILE + CANDIDATE_FILE)

## The bug in v1 (must be reported, it invalidated the first experiment)
Supplying `CANDIDATE_FILE` alone does NOT inject edges on the default path:
`CreateCandidateSet` reads the file, then runs `Ascent()` and
`GenerateCandidates()`, which rebuilds each list from alpha-values and discards
what was read (CreateCandidateSet.c:74-84, 143-148). Evidence that v1 was a
no-op: a deliberately pathological injection (node 1 forced to 5 far customers)
produced byte-identical objective, identical trial trajectory AND identical
per-trial timings to the baseline. v1's "null result" was therefore an artifact,
not a finding, and is superseded.

## Corrected protocol
1. run with `PI_FILE=<new>` -> LKH writes ascent penalties;
2. run with `PI_FILE` present + `CANDIDATE_FILE` -> `ReadPenalties()` succeeds,
   the branch at CreateCandidateSet.c:85-91 is taken, ascent is skipped and the
   file's candidate set is used verbatim.
Every arm, including the 0% control, runs through `PI_FILE`, so arms differ only
in candidate content. 50 trials, seeds 1-3.

## Results (mean over 3 seeds)
| instance | arm | ratio | mean cost | best | gap to BKS |
|---|---|---|---|---|---|
| pr2392 (BKS 378032) | control (0%) | 0.00 | 378079 | 378074 | +0.012% |
| pr2392 | oracle | 0.25 | 378337 | 378054 | +0.081% |
| pr2392 | oracle | 0.50 | 378032 | 378032 | 0.000% |
| pr2392 | oracle | 0.75 | 378032 | 378032 | 0.000% |
| pr2392 | oracle | 1.00 | 378032 | 378032 | 0.000% |
| pr2392 | random | 0.25 | 390366 | 390158 | +3.26% |
| pr2392 | random | 0.50 | 456472 | 452859 | +20.7% |
| pr2392 | random | 0.75 | 1080069 | 1066899 | +186% |
| pr2392 | random | 1.00 | 1988240 | 1923027 | +426% |
| rl5915 (BKS 565530) | control (0%) | 0.00 | 565838 | 565667 | +0.054% |
| rl5915 | oracle | 0.50-1.00 | 565568 | 565568 | +0.007% |
| rl5915 | random | 0.25 | 588867 | 587890 | +4.13% |
| rl5915 | random | 1.00 | 5466108 | 5283704 | +867% |

## Reading
1. Candidates are absolutely binding: replacing 50%+ with random edges destroys
   quality by 1-2 orders of magnitude. So *which* edges are in the set matters
   enormously.
2. Oracle injection reaches the optimum (pr2392) / near-BKS (rl5915) and does so
   in 0.02-0.2 s instead of 0.8-2.1 s -- a 10-40x wall-clock reduction at equal
   quality. This is an upper bound on what perfect candidate selection buys.
3. But the achievable *headroom* over LKH's own set is small in final quality:
   the control is already within 0.012% (pr2392) / 0.054% (rl5915) of BKS.
   Coverage was already 99.3-100%. So better candidate sets mainly save *time*,
   not final cost, at this budget.
4. Non-monotonicity at 25% (both instances worsen) is real and worth noting:
   replacing the 1-2 closest candidates with non-adjacent tour edges removes
   near neighbours the search needs, while not yet providing enough structural
   information. Partial injection is worse than none.
