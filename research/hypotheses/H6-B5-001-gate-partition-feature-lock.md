# H6-B5-001 — A witness-gated block partition plus a tour-corner feature lock lowers CONTIG compression loss by ≥ 2 % over a cell partition and a frequency lock at equal k

- **Type:** transfer hypothesis
- **Route:** B5
- **Owner:** b5-graphics
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B5-001, K6-B5-002, K6-B5-006, K6-B5-009
- **Target module(s):** `DECOMP`, `COMPRESS` (feeds the `CONTIG` exact solver `T5-A2-001`)
- **Regime:** Euclidean TSPLIB dev instances 1 000–1 655 (`fl1400` clustered, `d1291`/`d1655`
  circle), `INTEGER` distances; partition at `k = 3` blocks (the `E5-AUX-001` setting), blocks
  2 ≤ |B| ≤ 12; no LKH timing claims
- **Priority:** gain=3 + match=4 + maturity=3 + cheap=4 + novelty=3 − overhead=2 − difficulty=4 = **+11**

## Statement

On the two dev instances named below, a `CONTIG` partition built from the tandem-gate family
(K6-B5-001; blocks = maximal runs of gate-connected vertices at a scale `t` chosen so the median
block is 4–6) whose edges include a tour-corner lock (K6-B5-009: vertices below the 5 % quantile of
tour-corner angle, their two tour edges forced) has **mean S1-compression loss at least 2 % lower**
than (a) a dyadic cell partition at the same `k` (K6-B5-006 control) and (b) the same partition with
a frequency lock, where loss is `min_{τ ∈ S1} c(τ) − opt` normalised by `opt`, averaged over
3 partition-origin offsets and 2 random seeds (6 partitions per instance and arm). "S1" here is
the fixed-internal-path space of `D5-AUX-001`, solved exactly by the `T5-A2-001` ports DP.

## Mechanism

The measured facts that make the claim plausible: (i) the partition dominates the loss
(`E5-AUX-001`: 92.7 vs 71.6 at `k = 3`), (ii) local loss estimators cannot choose it
(`X5-A3-002`), so a generator must use structure, and (iii) a gate family is sound by witness
(K6-B5-001 §3). The only structure the graphics machinery supplies that corresponds to "a block
that a good tour visits contiguously" is *scale-consistency of neighbourhoods*: the tandem gate
keeps an edge iff no point sits in both lens halves, i.e. iff the edge is not "shortcut" at its own
scale. Blocks that are runs of gate edges are therefore the smallest units whose internal
adjacencies are not shortcut — exactly what a block whose internal order must be *free* (S2-like)
needs. The feature lock adds the boundary condition: a corner node's two must-keep tour edges
cannot both lie inside one block without effectively fixing that block's internal order (the
X5-A2-002 defect); forcing them either inside (block of size 2, its own interface) or across keeps
the block from paying the fixed-path loss. Invariant (potential): for a block `B`, its ports `(a,b)` and its interface matrix `M_B`
(`T5-A2-001`), `M_B(a,b) ≤ Σ_{e∈B∩T} c(e)` for every `(a,b)`, with equality exactly when the
incumbent's internal path is optimal for those ports; gate-runs are the blocks where this holds
for the incumbent's own ports.

## Prediction (pre-registered)

| metric | direction | bracket | unit |
|---|---|---|---|
| mean S1 loss at `k = 3` | lower than cell | −2 % … −20 % relative | per instance, mean over 3 origins × 2 seeds = 6 partitions |
| mean S1 loss at `k = 3` | lower than frequency lock | −2 % … −15 % relative | paired per partition |
| S2 − S1 gap (port freedom defect) | unchanged or lower | −0 … −30 % | per instance |
| block sizes | median 4–6 | — | sanity, not a success metric |

Both comparisons are paired (same instance, same seed, same `k`); reported mean and a sign test over
the 12 paired cells per comparison. Written before running; not to be edited after.

## Falsification condition

Any of: (a) mean loss reduction over the cell control < 2 % on both instances; (b) mean reduction
over the frequency lock < 2 % on both; (c) the S1 `T5-A2-001` DP infeasible (a block with `|B| < 2`
or the lock set containing an edge cut by the partition) on > 10 % of partitions; (d) the block-size
median outside 2–12 at every admissible `t` (no usable scale).

## Known blockers from Rounds 1–5

- `E5-AUX-001`: the partition dominates the loss — this hypothesis's *use*, not a blocker.
- `X5-A3-002`: local loss estimators cannot choose a partition — a blocker for any generator that
  ranks blocks by a local loss; the gate family is a structural generator, not a ranking.
- `E5-A8-001`/`D5-A8-001`: squared-norm loss models cannot produce max-like joint losses — a
  blocker for any attempt to price the gate by a QEM-style loss. We price it by *counts* and exact
  S1 loss only.
- `E5-A5-001` (0/17): coarse reordering of a 2-opt optimum cannot improve it — a warning that the
  coarse move family is closed; this hypothesis changes the partition, not the tour space.

## Minimal experiment

| item | value |
|---|---|
| instances | `fl1400`, `d1291` (dev only) |
| control | (a) dyadic cell partition, same `k`, same origin set; (b) same gate partition + frequency lock |
| budget | no LKH runs; all cost evaluations exact/dp (S1 via `T5-A2-001` ports DP, `S2` via `tsp/mathtools/coarsen.py`) |
| seeds | 2 (partition-origin seeds) |
| success threshold | mean loss −2 % vs each control on each instance (see Prediction) |
| cost estimate | ≤ 5 CPU-min if the DP is used; ≤ 60 CPU-min if any instance needs S2 brute force (do not run S2 brute force at n > 10) |
| artifact path | `tsp/routes/r6_b5/partition_probe.py` + JSON under `tsp/routes/r6_b5/data/` (git-ignored) |

## Expected payoff if true

A 5–20 % partition-loss reduction feeds the `CONTIG` branch-and-bound directly: at `k = 3` the
measured mean losses (92.7 and 71.6, `E5-AUX-001`) are on different instance families and are not
comparable across instances, but the partition is the dominant term in both. The `CONTIG` line has
needed a generator that is not a local-loss ranking (`X5-A3-002`); this is the only candidate
family in the route.

## Kill criteria

1. The gate partition at every usable `t` has block sizes > 12 or < 2 on the given instance → no
   usable scale.
2. The lock makes the number of forced edges exceed 15 % of `n` → the DP's port set collapses.
3. Two different partition-origin seeds give loss differences ≥ 5 % (the construction is unstable —
   see the tie problem in K6-B5-001 §6) → the result is not a property of the instance.

## Dependencies and links

- Compete with: nothing in this route (it is the route's own line). S2 must keep it distinct from
  the RESET line (B2/B4 coarse reordering), from `E5-A5-001` (closed).
- Compose with: `H6-B5-002` (the same gate family at other scales); S1 features: cluster count,
  median NN ratio (`nn_ratio` from `INDEX.json`).
- Matrix rows: `DECOMP × mesh-segmentation`, `COMPRESS × feature-locking`.
- Author's own prior-coverage reading: **the partition part is the most likely to fail.**
