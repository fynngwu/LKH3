# H6-B2-001 — A community-hierarchy partition chooser beats the geometric partition on the exact `CONTIG` DP loss

- **Type:** transfer hypothesis
- **Route:** B2
- **Owner:** b2-graph
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B2-006 (modularity/Leiden), K6-B2-009 (local audit), K6-B2-003 (exactness gate), K6-B2-001 (committed graph)
- **Target module(s):** DECOMP, COARSE
- **Regime:** clustered and grid families, n = 1 000–5 000, integer Euclidean/manhattan distances, exact `CONTIG` DP at block size ~50–100
- **Priority:** gain 3 + match 4 + maturity 5 + cheap 4 + novelty 2 = 18; overhead 2 + difficulty 2 = 4; **18 − 4 = 14**

## Statement
On the dev instances, at least one resolution $\gamma$ of a Leiden/Louvain hierarchy on the committed candidate graph $W_c$ (weights $1/c_e$) yields a partition whose exact `CONTIG` DP loss is **strictly lower** than the best loss over the Round-5 geometric partitions of the same block count, on ≥ 2 of 3 dev instances. (Loss convention: `opt(P) − opt(full)`, exact `tsp/mathtools/coarsen.py`; see `L5-A3-001`.)

## Mechanism
Round 5 established the *target* but not the *chooser*: partition dominates compression loss (`E5-AUX-001`), local loss estimators are blind (`X5-A3-002`), and loss is not monotone in block count (`X5-A3-001`). Those negatives are about *pricing* a partition from lock data. Modularity prices nothing; it generates partitions from the graph's own structure, so it cannot be blind in the same way — its failure mode (resolution limit, one giant cluster) is a *visible* property of the partition itself. The test therefore does not re-run the closed line but supplies the missing generator, with the exact DP as the referee. [HYP]

## Prediction (pre-registered)
- Metric: `loss(partition) = opt_P − opt_full`, exact integer.
- Direction: `min_γ loss(community(γ)) < loss(geometric)` on ≥ 2 of 3 instances.
- Magnitude bracket: loss reduction 10–40 % (bracket, not a forecast).
- Comparison unit: paired per instance; partitions of equal block count; seeds for the detector fixed at 1..5 and the best seed reported *and* the mean seed reported.

## Falsification condition
No $\gamma$ and no seed gives a partition with loss strictly below the geometric partition's on 2 of 3 instances; or every $\gamma$ returns a single cluster or clusters larger than the maximum admissible block (then the generator has no output and the hypothesis is void on this suite).

## Known blockers from Rounds 1–5
- `X5-A3-002` — local estimators blind. *Not the same line*: no estimator is used; the exact DP is the referee.
- `X5-A3-001` — loss not monotone in block count. *Not contradicted*: we compare at fixed block count.
- `X5-A6-001` — contraction is not an exchange. *Bypassed*: we do not contract; we propose partitions for a DP that already exists and is exact on S1.
- `E5-A8-003` — multilevel coarsening as a solver is closed. *Different object*: the hierarchy is a generator, never a solver (see K6-B2-011, screened out for exactly this).
- R4 boundary-repair rejection (`research/notes/r4-large-n.md`): *not involved*, no repair stage.

## Minimal experiment
| item | value |
|---|---|
| instances | `d1291`, `pr1002`, `att532` (dev; all have reference tours) plus 2 clustered generated instances at n=1000 if available |
| control | geometric partition (kd + hilbert) at equal block count, same DP |
| budget | no LKH run; exact DP at block size ≤ 12 interior ports ≤ 2 (the verified regime of `T5-A2-001`) |
| seeds | 5 detector seeds × 4 γ levels |
| success threshold | loss strictly lower on ≥ 2 of 3 |
| cost estimate | ≤ 30 CPU-min, < 1 GB |
| artifact path | `tsp/routes/r6_b2/partition_chooser/` |

## Expected payoff if true
Unblocks the highest-value open line of PRIOR_COVERAGE ("partition selection"). With the exact block DP already built, a working chooser is the only missing component between the programme and an exact-in-blocks construction at n ≥ 1k.

## Kill criteria
1. One cluster at every γ (generator empty).
2. Loss equal or worse on 2 of 3 instances.
3. The chosen partitions are *identical up to relabelling* to the geometric ones (then the generator is a costly restatement of geometry).

## Dependencies and links
Competes with K6-B2-009/015 vetoes (both need this experiment's referee). Needs S1 features only for the family split. S2 matrix row: `DECOMP × network-science`.
