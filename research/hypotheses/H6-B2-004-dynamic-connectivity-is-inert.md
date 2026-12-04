# H6-B2-004 — 2-opt connectivity is already certified in practice: LKH's per-trial bookkeeping is not connectivity, and a connectivity certificate therefore cannot collapse trial cost

- **Type:** transfer hypothesis (pre-registered *negative*: the mechanism survives, the gain does not)
- **Route:** B2
- **Owner:** b2-graph
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B2-002 (dynamic certificate), K6-B2-001 (probe: 0 bridges at k=2)
- **Target module(s):** LOCAL, BUDGET
- **Regime:** uniform/grid Euclidean, n = 1 000–5 000, default candidate settings
- **Priority:** gain 1 + match 2 + maturity 4 + cheap 4 + novelty 3 = 14; overhead 2 + difficulty 4 = 6; **14 − 6 = 8**

## Statement
The share of accepted 2-opt moves in LKH trial logs that would cut a bridge of the committed candidate graph is **exactly zero** at `k=2`, so a dynamic-connectivity certificate (which answers "does this move keep the graph connected?") removes **no** rejected move; the per-trial time share attributable to connectivity checking is therefore 0 %, and the proposed certificate (K6-B2-002) cannot contribute more than 5 % to trial throughput at n=1k–5k.

## Mechanism
K6-B2-001 measured that at `k=2` the tour-added candidate graph of three dev instances is 2-connected and bridge-free. If the graph has no bridges, no two-edge cut of the *tour* can disconnect the *candidate graph*, so the connectivity question never has a "no" answer, and a certificate that answers it exactly is computationally redundant with a constant "yes". The gain advertised for dynamic connectivity (collapse LKH's 8–13 ms/trial) was premised on connectivity being part of that cost; the record's fallback claim is then about *which* part of the per-trial cost is structural at all. [MEASURED for the bridge count; HYP for the inference]

## Prediction (pre-registered)
- Metric: (a) `bridge_cut_share` = fraction of accepted moves that cut a graph bridge (expected 0); (b) `trial_time_share(connectivity)` — estimated by timing a replay of the trial log with and without segment bookkeeping (instrumented build, or profiling).
- Direction: (a) = 0 on all three dev instances; (b) < 5 %.
- Comparison unit: per (instance, seed).

## Falsification condition
(a) > 0 on any dev instance, or (b) ≥ 15 %. Both would *revive* K6-B2-002 as a positive line.

## Known blockers from Rounds 1–5
- `X5-A9-001` — the coarse space has no move space of its own; the certificate is *fine-level* bookkeeping, not a coarse search, so not the same line.
- `E5-A5-001` — coarse reordering never improves a 2-opt optimum: not involved (no coarse object).
- The brief's premise (8–13 ms/trial at n=2.4k) is the number whose *composition* this hypothesis tests.

## Minimal experiment
| item | value |
|---|---|
| instances | `d1291`, `pr1002`, `att532` |
| control | the same statistic on `k=1` candidates, where the adversarial graph has 475 components and bridges must exist |
| budget | replay of existing `R4_TRIAL_FILE` logs; ≤ 2 CPU-min, no new LKH runs |
| seeds | logs from 1 seed per instance |
| success threshold | (a) 0 at k=2 and > 0 at k=1; (b) < 5 % |
| cost estimate | ≤ 5 CPU-min |
| artifact path | `tsp/routes/r6_b2/connectivity_share/` |

## Expected payoff if true
It closes the "dynamic graph maintenance of a tour" line from PRIOR_COVERAGE (currently OPEN) with a measured zero, and it redirects the next block's attention from connectivity to rotation-set maintenance — the only remaining unfalsified component of the 8–13 ms. A negative that names the next target is worth as much as a small positive.

## Kill criteria
1. (b) ≥ 15 % — the line is live; promote K6-B2-002 back to `nominated`.
2. The trial logs are not reconstructible (accepted moves not logged) — then the experiment needs an instrumented run and must be re-scoped.
3. `k=2` graphs show bridges on clustered instances (then the zero is a uniform-geometry artefact).

## Dependencies and links
Feeds S2's negative-table; competes with nothing (it costs ≤ 5 CPU-min). S2 row: `LOCAL × graph-algorithms`, predicted sign negative.
