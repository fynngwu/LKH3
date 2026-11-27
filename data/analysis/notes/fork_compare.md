# Reference vs c4v4 fork, equal trials (3 trials, seeds 1-3, serial, one worker)

Built c4v4 with its default `CUSTOM=-DCAVA_CUSTOM` (all fork features on:
CAVA_CACHE, CAVA_PENALTY, and CAVA_FLIP when ONE_LEVEL_TREE is used). Verified
`nm` shows cava symbols, so the features really are compiled in.

| instance | config | objective (feasible) | penalty | wall s |
|---|---|---|---|---|
| CVRP-X-n101-k25 | reference | infeasible all seeds | 40 / 23 / 48 | 25.5 / 47.2 / 36.9 |
| CVRP-X-n101-k25 | c4v4 | infeasible all seeds | 40 / 23 / 48 | 43.0 / 70.5 / 58.1 |
| TSP-pr2392 | reference | 378868 / 378833 / 378122 | 0 | 3.9 / 3.6 / 3.5 |
| TSP-pr2392 | c4v4 | 378868 / 378833 / 378122 | 0 | 3.5 / 3.5 / 3.4 |
| TSP-eil101 | both | 629 (optimum) | 0 | 0.0 |
| VRPTW-GH_C1_2_1 | reference | infeasible all seeds | same | 1.4 / 1.2 / 1.7 |
| VRPTW-GH_C1_2_1 | c4v4 | infeasible all seeds | same | 0.8 / 0.7 / 0.9 |

Observations (facts):
1. Objectives are **bit-identical** between the two builds on every cell. c4v4's
   penalty-cache changes are trajectory-preserving on these instances, exactly
   as its README claims for its "Pen"/"All" variants.
2. On CVRP the fork is **~1.5x slower per trial** (e.g. 43.0 s vs 25.5 s for
   seed 1), i.e. the opposite direction from its published speedup.
3. On VRPTW the fork is **faster** (0.8 s vs 1.4 s), consistent with the claim.
4. TSP is unchanged apart from noise, as expected (c4v4 targets VRP penalties).

Interpretation limits:
- These are 3-trial, single-seed-per-run cells on one machine under moderate
  external load (a qemu VM uses ~1 core continuously; noise floor measured at
  ~5% on 25-40 s runs). The CVRP gap (1.5x) is well outside that noise floor;
  the VRPTW gap (1.7x) is also outside it, but both are single-instance
  observations and should not be generalised to the fork's benchmark suite.
- c4v4's README benchmarks exclude ascent/preprocessing time. That choice
  flatters the fork on TSP-like work where preprocessing dominates (81-92% of
  runtime here), and is irrelevant for CVRP where it is ~0%.
- c4v4 is built from its own tree, which is *not* identical to the reference
  build here (the reference build is derived from it), so a small amount of the
  difference could come from differing compiler flag sets (`-flto` present in
  both) rather than from the algorithm.
