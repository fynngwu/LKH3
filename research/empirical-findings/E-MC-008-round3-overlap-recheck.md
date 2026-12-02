# E-MC-008 — Independent exact overlap and archive checks

- **Type:** Empirical Finding
- **Route:** M-C
- **Owner:** agent-7 (MC Round 3)
- **Date:** 2026-12-02
- **Status:** numerically-supported (integer counts and rational summaries)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] independent replication and archival readback; no novelty claim
- **Review:** unreviewed (fresh implementation, not an AUD-V review)
- **Dependencies:** E-MC-006 historical table; L-MC-002, L-MC-003 (formulas to test)

## Statement

Independent enumeration reproduces all three E-MC-006 overlap variances but
reveals its quoted 3×3 deviation from edge independence was a diagonal entry,
not a between-**distinct**-edge deviation. Histograms below count all ordered
pairs of optimal tours, self-pairs included, i.e. iid under uniform OPT.

| Points | $L^*$ | $m$ | $O\mapsto$ count | $E O$ | $E O^2$ | $\operatorname{Var}(O)$ | $\max_{e\ne f}|\operatorname{Cov}(X_e,X_f)|$ |
|---|---:|---:|---|---:|---:|---:|---:|
| 3×3 | 941 | 8 | 6:40, 7:16, 9:8 | 53/8 | 359/8 | 63/64 | 3/32 |
| 4×3 shifted columns | 1292 | 4 | 9:12, 12:4 | 39/4 | 387/4 | 27/16 | 3/16 |
| 4×4 | 1600 | 6 | 8:2, 11:8, 12:12, 13:8, 16:6 | 112/9 | 476/3 | 308/81 | 2/9 |

## Assumptions

Squares have spacing 100; shifted-column brick is $(x,y)$ with
$x\in\{0,150,200,350\}$, $y\in\{0,100,200\}$. Exact nearest-integer Euclidean
cost (integer square-root calculation); this is the reconstructed brick
matching the historical summary, whose original artifact lacks coordinates.
No seeds, solver runs, or reference input. Undirected edge sets.

## Motivation

Test the two moments using an independent observable and implementation, not
another computation of the same covariance-derived expression.

## Derivation

Enumerate every cycle up to a locally constructed feasible upper bound for each
instance (941, 1300, 1600); fix rotation at 0 and keep first neighbor < last.
The DFS prunes only if incident degree-stub lower bounds exceed the remaining
budget (each remaining edge supplies two stubs, each vertex pays at least its
cheapest one or two edges as required). This is exhaustive within the bound; no
better tour can lie outside it. Compare actual set intersections on ordered
pairs with separate sums over marginal and joint inclusion counts, in exact
rational arithmetic. At $n=9$ additionally enumerate every permutation modulo
reversal. All four ordered pairs of the $n=6$ two-atom example verify the signed
indicator tables as well as the variance $4$ for $d=8$.

## Evidence

[Verifier](../../tsp/analysis/struct/mc_round3_verify.py) and [compact summary](../routes/MC/artifacts/round3-mc-exact.json):

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 10 python -B tsp/analysis/struct/mc_round3_verify.py
```

The same verifier checks seven nonuniform-spacing collinear instances by full
permutation enumeration ($n=3\ldots9$), 21 archived mislabeled E3 rows against
exact 1-D counts and $\sum p_e^2$, and recounts the active E3/E5 artifacts.
Active E3 has 111 rows, including 21 `tie_rich`; tie-rich $m$ by $n=6\ldots12$ is
$1,1,1,8,1,9,\{1,2\}$. Both recorded bands equal OPT on those 21 rows. The active
[E5 artifact](../routes/MC/artifacts/E-MC-005-avsb.json) lists 12 rows each of
uniform, clustered, and tie_rich (720 recorded runs; all 36 sampled sets reported
all optima hit, and no missed edges). It records **no grid n=9/16 LKH rows**;
[E6's artifact](../routes/MC/artifacts/E-MC-006-m3.json) reports OPT-only, not LKH.
The void E5 archive has 12 `att532` rows. This is artifact readback, **not** a
rerun or validation of the archived solver pipeline.

## Counterexamples

The old 3×3 all-entry maximum $3/16$ includes $\operatorname{Var}(X_e)$; its
true off-diagonal maximum is $3/32$. Omitting self-pairs instead yields overlap
means $44/7,9,176/15$ for the three rows, a different observable.

## Status

2026-12-02: numerically-supported exact counts, exhaustive up to $n=16$ within
feasible bounds; not a claim about larger or random geometry.

## Dependencies

E-MC-006 for the targets being audited; L-MC-002/003 for separately checked
formulas, not for the direct tour-pair counting path.

## Implications

Label ordered/diagonal conventions explicitly; distinguish archived solver
observations from a population support claim. No performance benchmark.

## Open Questions

V can independently rerun using a different enumerator and additionally check
all off-diagonal edge pairs; an independent solver artifact with explicit seeds
is required before using historical grid coverage numerically.

## Review Notes

Pending V.
