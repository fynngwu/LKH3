# X-TOOL-001 — Parent support raises a 2-opt bottleneck on five vertices

- **Type:** Counterexample
- **Route:** TOOL
- **Owner:** toolsmith (Round 3 recovery)
- **Date:** 2026-12-02 (Asia/Shanghai)
- **Status:** proved
- **Strength:** proved
- **Provenance:** [ORIGINAL] local synthetic test data; no claim of literature novelty. Constructed by scanning Python `Random(seed)` symmetric off-diagonal integer costs in `[10,20]` in unordered-edge lexicographic order; fixed here at `n=5`, seed 28, the checked case from seeds 0–28.
- **Review:** reviewed-by-AUD-V-004 (PASS exact finite certificate)
- **Dependencies:** [L-TOOL-001](../lemmas/L-TOOL-001-scoped-minmax.md), for the scope definitions only; exact witness below also has a hand check.

## Statement

For one metric symmetric TSP on `0..4`, take `T=02143` of cost 70 and its unique optimum `R=01342` of cost 69. Under ordinary **undirected distance-2** 2-opt, `B_all(T,R)=71`, `B_union(T,R)=72`, and `B_P(T,R)=+∞` for the sole edge-set partition of the difference. Thus neither the parent overlay nor a fixed partition gives the global bottleneck in general. Excesses over the higher endpoint are 1 and 2 in the first two scopes.

## Assumptions

Costs are raw integer distances, unordered edges counted once; no Euclidean-realizability assumption. The example concerns one fixed pair, one `K=2` graph, and one matrix. At `K=3` the direct three-edge exchange is legal in all scopes, and the counterexample evaporates.

## Motivation

Exercise scope labels on a case where both successful paths have positive, different uphill costs, and the partition-restricted search is exactly disconnected rather than capped.

## Derivation

The upper-triangular off-diagonal entries in lexicographic edge order `01,02,03,04,12,13,14,23,24,34` are `11,12,18,19,12,13,12,20,17,16`. The metric check is immediate: every off-diagonal entry is at least 11 and at most 20. The following lists all permutations of the four nonzero labels whose first label is less than their last, hence one row per undirected tour. Summing its edges gives the cost; the exchange distances and overlay membership follow from edge-set difference and containment.

| Tour | Cost | `d(T,A)` | `d(R,A)` | In `T∪R` |
|---|---:|---:|---:|---|
| 01234 | 78 | 3 | 3 | no |
| 01243 | 74 | 2 | 2 | yes |
| 01324 | 80 | 5 | 2 | no |
| 01342 | 69 | 3 | 0 | yes |
| 01423 | 78 | 3 | 3 | no |
| 01432 | 71 | 2 | 2 | no |
| 02134 | 72 | 2 | 2 | no |
| 02143 | 70 | 0 | 3 | yes |
| 02314 | 76 | 3 | 3 | no |
| 02413 | 72 | 2 | 2 | yes |
| 03124 | 79 | 3 | 3 | no |
| 03214 | 81 | 2 | 5 | no |

The full graph has no first step from `T` below 71, and `T→01432→R` attains 71. Its middle tour uses edge `23` outside `T∪R`. The supported graph has no first step below 72, and `T→02413→R` attains 72. There is no direct 2-opt arc because `d(T,R)=3`. The difference has six edges (common edges are `02,34`) with degree 4 only at 1, so there are two transition systems. Each cyclically alternating closed trail has even length at least 4, so both systems have the same sole edge-set piece. The only subset states in that graph are `T` and `R`, disconnected under 2-opt. This also proves directly that the cost-69 tour is unique and `T` is a strict 2-opt local minimum.

## Evidence

Raw bounded inputs: [matrix](../../tsp/mathtools/tests/data/refdiff-metric5.tsp), [start](../../tsp/mathtools/tests/data/refdiff-metric5-solver.tour), [reference](../../tsp/mathtools/tests/data/refdiff-metric5-ref.tour). Both endpoints are synthetic, not solver outputs. [Compact CLI report](../routes/TOOL/artifacts/round3-refdiff-metric5.json) contains 12/4/2 complete graph-state counts and the 70→71→69 and 70→72→69 feasible cost profiles. The independent oracle in [test_refdiff.py](../../tsp/mathtools/tests/test_refdiff.py) reads the matrix rows directly, enumerates all 12 canonical tours, filters by edge support, and scans integer-cost connectivity thresholds via BFS (not minimax Dijkstra or the production support generator). It also re-costs and checks each reported arc. No algorithm got the optimal value or tour as solver input. No solver ran for this fixture.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 15 .venv/bin/python \
  -m tsp.mathtools.refdiff tsp/mathtools/tests/data/refdiff-metric5.tsp \
  --solver-tour tsp/mathtools/tests/data/refdiff-metric5-solver.tour \
  --ref-tour tsp/mathtools/tests/data/refdiff-metric5-ref.tour --paths all
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 15 .venv/bin/python \
  -m unittest discover -s tsp/mathtools/tests -v
```

## Counterexamples

This is a counterexample to universal equality of the global/overlay and global/partition bottlenecks, even with a unique metric optimum as target. It does not test Euclidean-only statements, general k-opt with `K≥3`, or prevalence of the phenomenon.

## Status

Round 3 — `proved` for this finite metric witness. [AUD-V-004](../audits/AUD-V-004-round-3-fusion-and-tool.md) re-enumerated the tours and checked each threshold independently. No programme-wide generalisation.

## Dependencies

[L-TOOL-001](../lemmas/L-TOOL-001-scoped-minmax.md) for the nomenclature and nesting. [AUD-V-001 §A](../audits/AUD-V-001-round-2-baseline.md#a-k5-complement-k6-certificates-targets-padding) establishes the separate trail-walk vs edge-set-partition convention for the audited baseline; no baseline numeric assertion is used to compute this fixture.

## Implications

A solver trajectory may need non-parent edges even to attain the smallest uphill threshold in an ideal complete 2-opt graph. Excluding such edges based on parent overlap, heuristic α, or a reduced-cost ranking would not be a certified barrier calculation. There is no performance claim.

## Open Questions

Find or rule out strict `B_all<B_union<∞` for rounded Euclidean costs by repeating the exact threshold check on a predeclared bounded set of 5/6-point coordinate instances. Check separately whether such examples survive when `K=3` and no direct endpoint arc exists.

## Review Notes

[AUD-V-004](../audits/AUD-V-004-round-3-fusion-and-tool.md) passes the exact scoped table, bounds and arc checks, including the direct arc once K is raised to 3.
