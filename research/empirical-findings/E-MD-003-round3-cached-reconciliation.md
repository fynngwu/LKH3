# E-MD-003 — Round 3 read-only reconciliation of archived landscape summaries

- **Type:** Empirical Finding
- **Route:** M-D
- **Owner:** route-md (Round 3)
- **Date:** 2026-12-02
- **Status:** numerically-supported
- **Strength:** numerical
- **Provenance:** [ORIGINAL] the Round 3 artifact reconciliation, not a new family sweep.
- **Review:** unreviewed
- **Dependencies:** [L-MD-001](../lemmas/L-MD-001-deterministic-descent-basins.md), [L-MD-002](../lemmas/L-MD-002-minimax-and-activation-barriers.md), [D-MD-006](../definitions/D-MD-006-kick-conventions.md), archived CSVs linked below. Reconciles the interpretations of E-MD-001/002.

## Statement

1. The cached `n=6…10` sweep has **150 instances, 300 instance/operator cells and 1,420 basins counted with operator multiplicity**. Zero cells report a disconnected basin. `K` agrees for best and first in 150/150, while optimal-basin mass differs in 49/150. The first two invariants are definition checks, not statistical hypotheses.
2. For uniform (24 seeds per `n`), exact cached `K` means are `9/8, 31/24, 7/4, 19/12, 49/24`; `K≤6` in those 120 rows per operator, not in the full suite (`collinear` reaches 128). Uniform **best** mass means are `0.967361, 0.947454, 0.834871, 0.885933, 0.838007`, with minimum cell `31/72` (`uniform_n8_s8`). Uniform **first** means are `0.894444, 0.895139, 0.700248, 0.861948, 0.746191`, with minimum cell `59/2520` (`uniform_n8_s5`). Neither a lower bound per instance nor an asymptotic conclusion follows.
3. Archived transition rows are **weakly** connected 150/150; they are best-improvement, unconditional proposal, connected-four-edge exchanges. The barrier CSV retains the **upper triangle of the directed BFS matrix** in the engine's attractor ordering, not both directions or a symmetrised BFS. Within this slice all 21,688 pairs are finite; **17,004/21,688 (78.4028%)** are direct; ten of 60 instances vary in distance and 15 vary in barrier (at `1e-12`). The only row with defined Spearman is `uniform_n10_s19`, `ρ≈0.071722`; this is neither a general null result nor evidence of constant distance. The reverse triangle and strong connectivity are not certified here.
4. The cached `β_max` matches `opt_bottleneck_out` within `1e-12` in 60/60, expected from L-MD-002 when each uses all pairs. A bounded independent threshold check for `uniform_n7_s18` gives `h≈2.979583730061`, `β≈0.110923071622`, range `≈2.333555052747`, or **4.753394%** of the range, contradicting the old per-instance `≤3%` bound.

## Assumptions

The CSVs are archived calculations from the baseline implementation; this audits recorded summaries and one independent Euclidean float check, not all underlying root arrays. Each declared instance was exhaustively populated in Round 2; seeds are a finite suite, not an asymptotic experiment. `TIE_EPS=1e-12` on stored float tour costs; no claim of exact real Euclidean arithmetic. Different operators share the same eligibility here, not necessarily paths.

## Motivation

Repair denominators and conventions without the 20-minute sweep. Treat elementary invariants as instrument controls and avoid giving old labels to different graphs.

## Derivation

Pair descent rows by instance; sum the `K_attractors` column over both ops. Derive direct-pair counts using `N₁=N(2−mean(d))` when finite recorded distances are in `{1,2}`; verify the recovered numbers are integers within float error and compare `n_pairs=C(K,2)` on every row. Code path [descent.py](../../tsp/routes/md_dyn/descent.py#L868-L921) confirms directed BFS and use of the upper triangle; its weak stats use symmetrised edges. `ρ` also requires ≥3 finite pairs and positive range in **both** variables. The one-instance check reconstructs all 360 tours' costs from stored coordinates, edges by exact undirected differences, and scans increasing sublevel thresholds with endpoint BFS rather than using archived minimax Dijkstra.

The original depth columns **are invalid**: [the baseline DP](../../tsp/routes/md_dyn/descent.py#L207-L214) visits costs in decreasing order, so when it uses `depth[target]` that lower-cost state's depth has not yet been computed. Thus all nonfixed depths are mechanically reported as one. This does not enter roots, basin connectedness, kick counts or barriers. No depth correction has been computed across the suite.

## Evidence

Artifacts, read only: [descent CSV](../../tsp/routes/md_dyn/data/descent_stats.csv), [transition CSV](../../tsp/routes/md_dyn/data/transition_stats.csv), [barrier CSV](../../tsp/routes/md_dyn/data/barrier_stats.csv), [coordinates](../../tsp/routes/md_dyn/data/instances.json), [verifier](../../tsp/routes/md_dyn/round3_checks.py).

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 11 .venv/bin/python -B tsp/routes/md_dyn/round3_checks.py cached
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 11 .venv/bin/python -B tsp/routes/md_dyn/round3_checks.py barrier
```

For `K>1` instance rows only, means of the legacy diagonal fractions are:

| n | uniform | clustered | collinear |
|---:|---:|---:|---:|
| 6 | .444444 | .500000 | .066667 |
| 7 | .565934 | — | .092720 |
| 8 | .565187 | .635274 | .106004 |
| 9 | .644991 | .695869 | .118211 |
| 10 | .643212 | .485263 | .128967 |

No interval is claimed; these are exact reaggregations of published rows up to displayed rounding. Filtering on `K>1` changes composition across sizes; it is not a causal growth test.

## Counterexamples

Uniform minimum cells refute interpreting a family mean floor as a lower bound on every instance. `uniform_n7_s18` refutes the old relative cap. Distance variation and the lone defined rank correlation prevent interpreting these data as proof of no signal. Collinear plateau zero has a separate argument in [L-MD-003](../lemmas/L-MD-003-geometric-controls-for-attractor-count.md), not just equality of root costs.

## Status

Numerically supported, 2026-12-02. Read-only census of the archived tables; one bounded independently recomputed barrier. No family sweep, no repair of historic depth columns or directed matrices.

## Dependencies

E-MD-001 and E-MD-002 provide saved outputs; L-MD-001/002 interpret invariants; D-MD-006 identifies support. The archive need not include every historical `.npy` to rerun this census.

## Implications

Retain upper-triangle distances only as a labelled legacy summary; a new graph audit should count directed ordered pairs including unreachable ones separately. Reject numerical/asymptotic extrapolation from these finite aggregates.

## Open Questions

Independently check complete directed and cost-threshold adjacency on one suitably small nontrivial instance under each named kick convention; separately fix and cross-check the depth recurrence by explicit orbit lengths on `n≤7` before regenerating any reported depth columns.

## Review Notes

Awaiting V.
