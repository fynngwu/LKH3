# E7-A3-001 — A K-seed consensus is degenerate exactly where it is affordable, and unaffordable exactly where it is not

- **Type:** Empirical Finding
- **Route:** R7A3 (Prototype C)
- **Owner:** route A3 (the numbers below are the Lead's census, produced from
  verified LKH tours). Route A3's own module now passes its selftest and reproduces
  the census's frozen-edge sets exactly on both diverse and converged cells; see
  the correction note at the end.
- **Date:** 2026-12-07
- **Status:** numerically-supported (7 regimes × K = 5 seeds, all tours verified)
- **Strength:** numerical
- **Provenance:** [ORIGINAL]; consistent with `E-MC-002` (10/10 identical near-optimal
  tours at u1k/c1k) and extends it with the *mechanism-level* consequence.
- **Review:** unreviewed
- **Dependencies:** D7-A1-001, E7-A1-001

## Statement

Let `K = 5` independent LKH-3.0.6 runs at budget `B` on one instance. Define the
**consensus fragment system** as the maximal runs of edges present in *all* `K`
tours, and the **frozen length fraction** as the fraction of the best member's
length inside those runs.

| instance | n | B (s) | cost min | spread ppm | mean pairwise symdiff | common edges | consensus m | largest frag | frozen length frac |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| eil101 | 101 | 10 | 629 | 0 | 11.49 % | 89 / 101 | 12 | 34 | 0.862 |
| u1k | 1000 | 10 | 2 282 108 | 0 | 0.00 % | 1000 / 1000 | **1** | 1000 | 0.999 |
| u1k | 1000 | 2 | 2 282 108 | 128 | 4.86 % | 943 / 1000 | **57** | 467 | 0.919 |
| c1k | 1000 | 10 | 1 123 516 | 0 | 0.00 % | 1000 / 1000 | **1** | 1000 | 0.999 |
| pr1002 | 1002 | 10 | 259 045 | 0 | 0.00 % | 1002 / 1002 | **1** | 1002 | 0.991 |
| u1k | 1000 | 1 | — | — | — | — | — | — | no tour at all |
| c1k | 1000 | 1 | — | — | — | — | — | — | no tour at all |

Three consequences, in order of force:

1. **At converged budgets the consensus is the tour.** `m = 1`: the "compression"
   freezes the whole tour and leaves zero degrees of freedom. This is not a
   parameter choice; five independent seeds return the *same* tour (0 % symmetric
   difference) on u1k, c1k, pr1002 and the same *cost* on eil101.
2. **Where the ensemble differs, the ensemble is not affordable.** At `B = 2 s`
   on u1k the members differ (4.86 % symmetric difference, 128 ppm spread), but
   building it costs `K·B = 10 s` to compete with a single 2 s run: the mechanism
   must be **K = 5× better** than one seed, at a budget where one seed is already
   within 128 ppm of the converged answer.
3. **The diverse regime is outside the exact solver's reach.** The consensus at
   u1k/2 s has `m = 57` fragments; the exact DP ceiling is `m ≈ 12` at seconds
   scale (ALG7-A5-001), so the coarse solve degrades to the greedy/relaxed
   variant exactly where the mechanism would have to pay off.

Additionally, at `B = 1 s` on n = 1000 LKH produces **no tour** (its
preprocessing exceeds the budget), so the low-budget regime in which diversity is
largest is not reachable by the warm-up solver at all.

## Assumptions

Seeds 1…5; LKH-3.0.6 default configuration; identical per-seed budgets; "consensus"
means `min_frac = 1.0` (present in all members). Distances are the official TSPLIB
types and every tour passed `harness.check_tour`.

## Motivation

Prototype C is the source the round hoped would make compression informative: if
stable structure is common to many good solutions, freezing it should shrink the
problem while keeping quality. The census measures the two quantities that decide
this — diversity and coverage — and shows they are anti-correlated with
affordability.

## Evidence

```
OMP_NUM_THREADS=1 taskset -c 20 .venv/bin/python -m tsp.routes.r7_a9.consensus_census
```
writes `tsp/runs/r7_a9/results/consensus_census.{md,csv}` and caches the member
tours under `tsp/runs/r7_a9/inputs/*_census_B*_s*.tour` (verified).

## Limitations

One host, one configuration, K = 5. The census does not test `min_frac < 1.0`
(a 0.8-quorum would keep more edges but would also freeze edges that are *not*
common to all members, which the equal-budget experiment in E7-A9-001 charged to
the `cons` arm and found unaffordable). Instances with a genuinely multimodal
landscape at a moderate budget (e.g. n ≈ 5000 at 2 s) are untested here.

## Correction history

2026-12-07, after commit `39c4926`: the owner line said the route's instrument "did
not complete a selftest in this round". Route A3 fixed seven defects at the end of
the round and `tsp/routes/r7_a3/consensus.py --selftest` now reports **0 failures**.
The Lead cross-checked it against the independent implementation used for this
record (`amso.cut_frozen_from_tours`) on both census cells: identical frozen-edge
sets (eil101 89 edges / m = 12 / frozen fraction 0.8617; u1k 1000 edges / m = 1 /
0.9985; symmetric difference 0). The numbers in this record were produced by the
Lead's implementation before that fix and are unchanged; what changed is that a
second independent implementation now agrees with them.

## Part 3 — recovery from a *wrong* compression: unreachable on this dev set, and structurally incompatible with the exact solver

The user's Prototype C asks for a mechanism that recovers when the compression is
wrong. Route A3's `unfreeze` is that mechanism: it refines a fragment system by
releasing a fragment's interior while keeping its two ports frozen, preserving the
incumbent tour exactly and enlarging the class the coarse solver searches. Measured
by the Lead (`tsp/routes/r7_a9/unfreeze_cell.py`):

**Where a wrong compression could exist, it does not.** A wrong freeze needs an
ensemble that is both *diverse* and *decent*. On the dev set there is no such cell:

| instance | 1 s ensemble | 2 s incumbent | 20 s reference | consensus | m0 |
|---|---|---|---:|---|---:|
| u500 | 5 identical tours | same tour | 1 643 978 | 500/500 edges | **1** |
| u300 | 5 identical tours | same tour | 1 313 614 | 300/300 edges | **1** |
| u1k, c1k | *no tour at all* at 1 s | — | — | — | — |
| eil101 | 5 tours, 3 distinct optima | 629 | 629 | 89/101 edges | 12 |

**And where it is reachable, the recovery budget is the binding constraint.**
`unfreeze` releases a fragment's *interior*, so splitting one `k`-node fragment
costs `k − 2` additional fragments. With the exact DP capped at `m ≤ 16`
(ALG7-A5-001), the released mass is at most ~14 nodes in total:

| cell | m0 | `headtail` | `budget 0.01` | `budget 0.03` | `budget 0.10` |
|---|---:|---|---|---|---|
| eil101 | 12 | m = 96 | m = 45 | m = 45 | m = 45 |
| u300 / u500 | 1 | m = n | m = n | m = n | m = n |

Every policy overshoots the exact solver on the first split. The exhaustive
regimes do not overlap: **node-granular unfreezing and exact coarse optimisation
are mutually exclusive on any fragment larger than ~14 nodes.**

**Consequences for the design.** (i) The "dynamic decompression" leg of AMSO needs
*block-granular* unfreezing with a fragment-count budget (split a fragment into
`b` sub-blocks, not into singletons), so that the pattern is "wide and shallow"
instead of "narrow and deep"; (ii) or the post-unfreeze coarse solve must be
heuristic (the `solve_relax` path), which forfeits the exactness that was the
mechanism's only advantage. Both are testable; neither was measured here. On
eil101 the un-unfrozen compression already returns the optimum (629), so no
recovery gradient exists to measure on the one instance where the machinery fits.

## Correction history (instrument)

While building this cell the Lead found and fixed a defect in its *own* reference
DP: `exact_arrangement_dp`'s `m == 1` branch indexed the distance matrix 1-based and
dropped the closing edge, so it undercounted by exactly `d(tail, head)`. It is
reachable only when a fragment system has one member — which the `cons` source does
on a fully converged ensemble — and it never reached an accepted tour, because the
loop re-measures every expansion with `harness.check_tour` before accepting it. A
regression test (`n = 8, 12`, one fragment covering the whole tour: DP == tour
length) was added to `reference.selftest`, which now reports 0 failures with that
case included.
