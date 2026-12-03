# E5-A6-002 — Alternating-cycle dependency-graph census: no giant component, tiny treewidth

- **Type:** Empirical Finding
- **Route:** A6
- **Owner:** A6 (Round 5)
- **Date:** 2026-12-03
- **Status:** numerically-supported
- **Strength:** numerical (90 exact instances, n = 8..12, exact optima)
- **Provenance:** [REDISCOVERED]
- **Review:** unreviewed
- **Dependencies:** ALG5-A6-001, T5-A6-001, `tsp/mathtools/coarsen.py` (`opt_ports`)

## Statement

For the pair (nearest-neighbour tour `NN`, exact optimum `OPT`) on 90
instances with `n ∈ {8..12}` (3 instance families x 6 seeds x 5 sizes), the
alternating-cycle dependency graph `G_dep` is **degenerate almost always**:

| quantity | distribution |
|---|---|
| number of alternating cycles | 0: 10 (NN = OPT), **1: 68**, 2: 12 (never > 2) |
| number of components of `G_dep` | 0: 10, **1: 76**, 2: 4 |
| giant-component fraction | 0.0: 10, 0.5: 4, **1.0: 76** |
| treewidth `w` | **0: 82**, 1: 8 (never > 1) |
| number of cut vertices | **0: 90** (never any) |
| cases where NN is already optimal | 12 / 90 |

**Answer to the BRIEF's question.** Neither "one giant component dominates"
in the interesting sense nor "many small components let us decompose": the
difference is a **single alternating cycle (76 %)** or no cycle at all
(11 %).  A single cycle means the exchange is one alternating structure, for
which the dependency graph has treewidth 0 and no decomposition is possible
or needed — the exact search is the *whole* cycle, not a product of pieces.
Genuine two-component cases occur in only 4 / 90 instances (all at n >= 9),
and in those the components are vertex-disjoint alternating cycles exactly
like the K8 fixture.

## Assumptions

Distances: one family per convention — Euclidean rounded half-up (TSPLIB
`EUC_2D`), Manhattan, and clustered Euclidean — all integer, used as given.
Exact optima via the ports DP (`coarsen.opt_ports`, exact for n <= 16) and
verified against full enumeration at n = 8..9 for the seed-0 instances.
The incumbent is a **nearest-neighbour tour without improvement**, chosen
deliberately weak so the difference is non-trivial; with a 2-opt incumbent,
30 / 36 instances at n = 8..11 equal the optimum and the census is vacuous.

## Motivation

The census decides the practical value of ALG5-A6-001 (C): if components were
usually many and small, exact decomposition at scale would be attractive.

## Derivation

`G_dep` has one vertex per alternating cycle and an edge per shared union
vertex.  With `m <= 2` cycles in 90 / 90 instances, `w <= 1` and no cut
vertices is forced.  The measurement is therefore about the *size* of the
cycles, which is reported in `cycle_sizes` (max cycle length 10 at n = 12).

## Evidence

```
.venv/bin/python tsp/routes/r5_a6/census.py
```

writes `research/routes/A6/data/census.json` (90 rows) and
`census-summary.json`.  Selftest: 6 checks (opt_ports vs enumeration at
n = 8, 9; DP tour reconstruction at n = 10; 2-opt tour validity; K8 census = 2
components / tw 0).  Per-n cycle-count histogram (cycles: 0 / 1 / 2):

| n | 0 | 1 | 2 |
|---|---|---|---|
| 8 | 4 | 14 | 0 |
| 9 | 2 | 14 | 2 |
| 10 | 1 | 15 | 2 |
| 11 | 2 | 13 | 3 |
| 12 | 1 | 12 | 5 |

## Counterexamples

The K8 fixture (E5-A6-001) is the clean two-component case and *is*
decomposable — but decomposition there does **not** help: both components have
positive gain and the answer is their union, i.e. the giant case in disguise.
This is a warning: `components > 1` does not imply "decompose and solve each".

## Status

numerically-supported (2026-12-03); scoped to integer metric instances
n = 8..12 and to the NN-vs-OPT pair.  No claim for LKH-vs-OPT pairs at larger
n (not measured).

## Dependencies

ALG5-A6-001 C (the assembly); E5-A6-001 (the K8 control).

## Implications

* **Negative for the decomposition plan**: at n <= 12 the dependency graph
  gives no leverage; the exact search is a single alternating cycle, i.e. the
  problem is the *cycle itself*, not a tree of cycles.
* Positive for the parameters: `w <= 1` and `k = 1` cycle, so ALG5-A6-001 (C)
  reduces to "evaluate the one cycle" — cheap but also exactly what EAX and
  LKH's `Gain23` already do.
* **Novelty boundary.** LKH's `PatchCycles` handles `M >= 2` cycles and
  `Gain23` exactly two; both therefore already cover 100 % of the measured
  structure.  EAX's multi-cycle assembly likewise.  The census says A6 has
  found **no structure these do not already reach** at n <= 12: the measured
  regime is inside their competence.

## Open Questions

Does the single-cycle dominance persist for LKH-vs-OPT on real instances at
n = 50..200 (where LKH is not optimal)?  If the difference there is also one
cycle, then multi-cycle assembly has no headroom on that population either.

## Review Notes

(unreviewed)
