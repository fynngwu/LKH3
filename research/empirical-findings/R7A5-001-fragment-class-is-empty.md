# E7-A5-001 — On a converged tour the fragment class contains nothing better (0/45 cells), and the pipeline is shown to work

- **Type:** Empirical Finding
- **Route:** R7A5
- **Owner:** route A5 (Lead-measured)
- **Date:** 2026-12-07
- **Status:** numerically-supported (45 ceiling cells + 45 positive-control cells,
  exact DP, all tours independently verified)
- **Strength:** numerical (exact per cell: the DP optimum is the class optimum)
- **Provenance:** [ORIGINAL measurement]; confirms and explains `E5-A5-001` and
  `R2`'s 0 ppm at a larger scale and with three fragment sources.
- **Review:** unreviewed
- **Dependencies:** D7-A1-001, ALG7-A5-001, E7-A1-001

## Statement

Cut an LKH-3.0.6 tour (10 s, seed 1) at `m ∈ {4, 8, 12}` fragments by three rules
and solve the fragment order + orientation **exactly**:

* `inc` — contiguous balanced blocks of the incumbent;
* `rand` — the same `m` and size histogram, random cut positions (3 draws);
* `disp` — cut at the `m` longest edges of the incumbent.

Then `OPT(𝔉) = c(T)` in **45 of 45** ceiling cells (5 instances × 3 sources ×
3 sizes, `rand` ×3 draws): gain **0 ppm**, `changed = 0`, on eil101, u1k, c1k,
g1k, pr1002. The class defined by *any* of the three sources is empty of a cheaper
tour.

**Positive control (the same machinery, a class that provably contains a better
tour).** Apply a double bridge to the incumbent (`+31 000 … +164 000 ppm` damage),
then cut the *damaged* tour at its `k` longest edges, so the four bridge edges are
cut points and the original tour is in the class. Exact DP recovery of the damage:

| k (cut edges) | cells recovering 1.000 | cells measured |
|---|---:|---:|
| 4 | 12 | 15 |
| 6 | 15 | 15 |
| 8 | 15 | 15 |

The three `k = 4` misses (c1k trials 0,1; pr1002 trial 0; recovery 0.664, 0.708,
0.000) are cells where a bridge edge was *not* among the 4 longest edges, so the
original tour was genuinely outside the class — the DP was right to miss it.

## Assumptions

Converged LKH tours at 10 s (u1k, c1k, g1k, pr1002 all converged: 3/3 seeds give
the identical tour; eil101 has several optima at 629). Distances are the official
TSPLIB types. `m = 12` is the largest size affordable at seconds scale
(ALG7-A5-001).

## Motivation

The round's hypothesis is that stable local structure can be compressed and the
coarse problem solved well. The compression algebra is exact (D7-A1-001), so the
only question is whether the class contains a better tour. This record answers it
for the natural sources and, crucially, shows the answer is not an artefact of a
broken instrument.

## Evidence

```
OMP_NUM_THREADS=1 taskset -c 18 .venv/bin/python -m tsp.routes.r7_a9.dp_ceiling
```
writes `tsp/runs/r7_a9/results/dp_ceiling.md` and `.csv` (45 rows; every row
re-verified: the expanded arrangement passes `harness.check_tour` and its length
equals the DP value). Aggregates printed by that command:

| source | m=4 | m=8 | m=12 |
|---|---|---|---|
| inc | 0.00 ppm (0/5) | 0.00 ppm (0/5) | 0.00 ppm (0/5) |
| rand | 0.00 ppm (0/15) | 0.00 ppm (0/15) | 0.00 ppm (0/15) |
| disp | 0.00 ppm (0/5) | 0.00 ppm (0/5) | 0.00 ppm (0/5) |

Positive control: the snippet in
`tsp/runs/r7_a9/results/positive_control.txt` (double bridge, `k` longest-edge
cuts, exact DP).

## Interpretation (and what it does *not* say)

Reordering contiguous blocks with orientation is exactly the "coarse reordering"
move class that `E5-A5-001` closed at n ≤ 10 and that `R2` measured at 0 ppm on
windows. This record extends that to `n = 101…1002`, three sources, exact DP,
and gives the reason: LKH's 5-opt local optimality already dominates the whole
class. It says nothing about fragment systems built from *other* information
(consensus across diverse solutions, E7-A3-001) at regimes where the incumbent is
not converged; E7-A9-001 measures the equal-budget consequence.
