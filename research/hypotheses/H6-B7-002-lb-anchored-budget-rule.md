# H6-B7-002 — A lower-bound-anchored (ε-style) budget rule reduces cost-at-budget by ≥ 50 ppm at 10 s on ≥ 4 of 6 instances

- **Type:** transfer hypothesis
- **Route:** B7
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B7-002, K6-B7-005
- **Target module(s):** BUDGET, RESTART
- **Regime:** n = 1k–5k, `TIME_LIMIT` 10 s / 60 s, dual informed (ALPHA or DELAUNAY with ascent)
- **Priority:** gain=3 match=2 maturity=4 cheap=4 novelty=4 overhead=3 difficulty=3 → **11**

## Statement

A budget rule that switches phase or exits when the measured gap `(cost − LB)/LB` falls below a
pre-registered threshold reduces cost-at-budget by ≥ 50 ppm at 10 s on ≥ 4 of 6 dev instances,
measured against LKH default at the same budget, at 3 seeds, without an instance losing > 100 ppm.

## Mechanism

`[LIT]` ARA*/AD* schedule ε-decreasing searches and re-use work via INCONS. The TSP quantity that plays
ε's role is not a bound but the measured gap to the LP/1-tree optimum; the mechanism transfers only as
a *scheduling* rule — spend cheap trials while the gap is large, spend dual-informed trials when it is
small, and stop when the gap is below what the remaining budget can plausibly close. The physical
source of gain is **less wasted budget** in the tail (R1 P3: 1385 trials tie 428 trials at B=60, u5k).

## Prediction (pre-registered)

- Metric: `cost_at_budget_wall`, paired by (instance, seed, budget), 6 instances × 2 budgets × 3 seeds.
- Direction and bracket: ≥ 50 ppm better on ≥ 4/6 at 10 s; [−100, +50] ppm at 60 s (expected no-op).
- Unit: one LKH run per cell, wall-honest timing.

## Falsification condition

Median improvement < 50 ppm at 10 s on ≥ 3 instances, **or** the rule's exits are empirically
cost-preserving (see blockers) — in which case the hypothesis is dead even if the numbers move slightly.

## Known blockers from Rounds 1–5

- `research/notes/r1-anytime-scheduling.md`: stall-triggered restarts **negative**; budget-aware
  scheduling frozen; DNF horizon the only defensible win. This hypothesis is not stall-triggered — it is
  lower-bound-anchored — but that is a thin mechanism-level difference and must be stated as such.
- `E5-A7-002`: **zero-gain exits are worse than double bridges** (P(same) 0.553 vs 0.124). Any exit rule
  whose trigger is "no improvement" produces exactly those exits. Therefore the rule is only admissible
  if its exit test uses the LB (a *quality* argument), not the improvement trace (a *time* argument).
- `E4-LS-001`: at most n trials, 2–30 improvements per run — an adaptive schedule has 2–30 decision
  points; below 100 ppm is at the measurement noise of the suite (R1 P3: "differences below ~0.1 % are
  not resolvable").

## Minimal experiment

| item | value |
|---|---|
| instances | `u1k`, `pr2392`, `fnl4461`, `fl1400`, `d1291`, `c1k` |
| control | LKH default, same budget and seeds; plus round-4 two-phase s=0.3 |
| budget | 10 s and 60 s |
| seeds | 3 |
| success threshold | ≥ 50 ppm median at 10 s on ≥ 4/6; no cell > 100 ppm worse |
| cost estimate | 72 runs ⇒ 25–40 CPU-min; **offline trace replay first** (0 solver CPU) |
| artifact path | `tsp/routes/r6_b7/` |

## Expected payoff if true

Small (≤ 100 ppm) quality gain at short budgets, and a *principled* stopping rule for the anytime
ladder (which is currently time-fraction based). Its real value is negative-result containment: it
converts "budget scheduling" from an open-ended tuning space into a one-rule test.

## Kill criteria

1. The gap never falls below τ before the budget (rule is a no-op) on ≥ 4/6.
2. The rule reproduces the round-4 two-phase schedule (no mechanism novelty).
3. The exits are cost-preserving (E5-A7-002 shape).

## Dependencies and links

Requires `tsp/harness.py` (or a wrapper) to parse the lower bound — `[MEASURED]` the harness parses only
`Cost.min`, `Trials.avg`, `Time.total` today. Competes with H6-B7-001 for the same dev CPU. Populates
the `BUDGET × anytime` row of the S2 matrix.
