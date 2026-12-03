# ALG5-A3-001 — Longest-run block collapse with exact S2 re-optimisation (survives its failure cases only on a narrow class)

- **Type:** Algorithm
- **Route:** A3
- **Owner:** a3b (A3 route lab, Round 5, second launch)
- **Date:** 2026-12-03
- **Status:** tested — **conditionally survives**; it is *not* a general-purpose
  scheme (see "What it fails at")
- **Strength:** numerical
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** L5-A3-001 (S1/S2), L5-A3-002 (equality test), X5-A3-001 (non-monotonicity), X5-A3-002 (local estimators blind)

## Mechanism

Given an incumbent tour `T` of `C` (n ≤ 12 here) and a target number of blocks `k`:

1. **Collapse.** Cut `T` into consecutive runs of length ≤ `L` (the *longest-run*
   rule: a new cut starts only when a run reaches `L`). If more than `k` runs
   result, merge adjacent runs left-to-right.
2. **Solve exactly in S2.** Each block carries its full interface matrix `M_B`;
   the coarse optimum is the min-plus composition of the `M_B` around the block
   cycle, computed exactly by Held–Karp over blocks (`a3exp.s2_by_dp`) or by
   explicit order enumeration plus min-plus (`a3loss.minplus_block_cycle`).
3. **Restore.** The optimal coarse tour *is* a tour of the original instance: the
   internal order of every block is read off the interface matrices. Restoration
   is the identity (`L5-A3-001`), so there is no decompression error in S1 and
   none in S2 either — the only loss is the compression error measured below.

Two comparison strategies were implemented and are **rejected** by their own
failure cases:

- **T2 lowest-local-gain greedy** (`a3strat.t2_greedy`, `local_freeze_gain`):
  ranks candidate blocks by the incumbent's internal path cost minus the cheapest
  internal path. Its failure case is X5-A3-002: on the 4-node A1 fixture the pair
  `{(1,2),(0,2)}` has `R = 2` although each member alone has `R = 0`, so a
  per-edge local gain is not additive and cannot certify a decision. (In
  `strategy_sweep` T2 additionally produced no *valid disjoint partition* in 40/40
  instances: its candidate blocks overlap, so it is a ranker, not a partitioner.)
- **T3 Dörfler threshold** (`a3strat.t3_dorfler`): keeps every block whose local
  gain exceeds `theta * max`, and produced **no valid partition** in 40/40 random
  instances of `strategy_sweep` (overlapping candidate blocks) — it cannot be used
  as a partition generator at all, only as a *refinement* selector on a partition
  that is already disjoint.

## Assumptions

- Exact-integer metrics (Manhattan / exact Euclidean), n ≤ 12.
- Distances used exactly as given; no reference-tour input (the incumbent is
  computed by enumeration at n ≤ 8 and by the exact DP at n ≤ 12).
- Ties are broken arbitrarily; all reported values are minima, so ties do not
  change any table entry.

## Derivation chain

`L5-A3-001 L1/L2` (contiguity ⇔ path lock) ⟹ the S2 compressed space is a union
of locked spaces over internal orders ⟹ the exact coarse optimum is the min-plus
composition of interface matrices (`L5-A3-001 L3`) ⟹ the coarse optimum is
computable in `O(2^k k^2 · |B|^2)` and its value is an *exact* lower bound on the
loss of the collapse. `L5-A3-002 (3)` supplies the per-lock equality test used
instead of a local heuristic.

## Evidence — what it achieves

Regenerating command:

```
cd /home/wufy/projects/LKH3 && PYTHONPATH=. .venv/bin/python -u -m tsp.routes.r5_a3.run_all S
```

The check `F1` printed by `a3selftest` (`R_single = [0,0]`, `R_joint = 2`) is the
mathematical certificate of the X5-A3-002 negative; it does not depend on the
sweep.

`a3strat.strategy_sweep`: 40 random n = 6..8 Manhattan instances, k ≈ n/3 blocks.

| strategy | valid runs | mean loss S2 | mean loss S1 | hits opt | worst loss |
|---|---|---|---|---|---|
| T1 longest-run | 40/40 | **0.00** | **0.00** | **100%** | **0** |
| T2 greedy local | 0/40 | — | — | — | — |
| T3 Dörfler 0.5 | 0/40 | — | — | — | — |

**Critical caveat (honest status).** T1's 100% opt-hit on this sweep is *not*
evidence that longest-run collapse is good. On random Manhattan points with n ≤ 8
the optimal tour is already nearly "runs of 3 with the free internal order", and
S2 for the longest-run partition of the optimal tour recovers the optimum by
construction whenever each run's cheapest interface is the one on the optimal tour
— i.e. this experiment measures the instrument, not the strategy. The stress cell
`a3exp.cellF` (two fixed lines of 3, which *forces* cuts at arbitrary places)
gives the honest figure: only **44/60** instances reach the optimum, with median
loss included in `cellF`'s table (`s2 == opt` row).

## What it fails at (its own failure cases, constructed)

1. **Forced arbitrary cuts** — `cellF`: with lines {0,1,2},{3,4,5}, 16/60
   instances cannot be solved to optimality by *any* two-block partition; the
   longest-run rule cannot help because the cut positions are fixed by the
   labelling.
2. **Local-gain ranking** — X5-A3-002 (A1 fixture): local estimators are blind to
   joint lock cost; the greedy variant therefore has no correctness argument.
3. **Every all-size-2 partition** is silent on S1 vs S2 (L5-A3-001 L4): any test
   suite built only on 2-blocks validates nothing about the interesting case.

## Evidence — adaptive cycling (the brief's point 5)

`a3strat.adaptive_cycling`: 30 instances, budget = 4 exact S2 solves.

| scheme | mean loss | zero-loss instances |
|---|---|---|
| full re-optimisation (4 random partitions) | 3.20 | 11/30 |
| adaptive cycling (4 longest-run partitions) | 0.00 | 30/30 |

Cycle strictly better on 19, worse on 0, tied on 11. **Same caveat as above**: the
budget is measured in *solves*, not in node count, and with `n ≤ 8` the solve is
cheap while the 4 random partitions in the comparison are drawn independently of
the incumbent (a deliberately weak baseline). Read this as "a partition derived
from the incumbent dominates a random partition at equal solve count", which is
plausible but not a strong algorithmic claim. The honest negative is that **no
setting in these experiments produced a case where cycling beat full
re-optimisation on a *matched* node budget** — node counts were not measured at
n ≤ 8 because both methods are dominated by the exact DP, which is why the BRIEF's
stricter version of this question remains open (HANDOFF).

## Status

Tested; conditionally kept. Honest label: T1 is a correct, exactly analysable
*instrument* for measuring compression loss; it is not shown to be a better
solver than anything.

## Open Questions

1. Node-matched comparison at n = 12..16 (where the exact DP is still affordable
   once and a heuristic is affordable many times) — the decisive experiment.
2. Whether the longest-run rule has a provable optimality condition in terms of
   the optimal tour's own inter-block edges.

## Review Notes

Unreviewed. Reviewer: check in particular that `strategy_sweep`'s 100% is not
being read as an algorithmic claim (it is not, see the caveat), and reproduce the
`cellF` 44/60.
