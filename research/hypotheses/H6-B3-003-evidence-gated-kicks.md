# H6-B3-003 — Evidence-gated kicks (Concorde's "cheap witness before expensive separator" transposed to LKH's kick) reduce trials-to-target by ≥ 0.5 % at equal wall time on clustered/grid families

- **Type:** transfer hypothesis
- **Route:** B3
- **Owner:** b3-or2
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B3-001, K6-B3-003
- **Target module(s):** BUDGET, PERTURB
- **Regime:** clustered (c1k) and grid (g1k) and uniform (u1k) dev instances, n = 1k,
  2 s and 10 s budget ladders; Euclidean.
- **Priority:** gain=3 match=3 maturity=4 cheap=3 novelty=3 − overhead=2 − difficulty=3 = **11**
  (K6-B3-001-level scores, with `maturity` reduced from 5 to 4 because no LKH-side
  implementation exists.)

> **Evidence tag key.** `[HYP]` = this hypothesis (with its falsification
> condition); `[MEASURED]` = our probe (E6-B3-PROBE, §3.1 of the domain report);
> `[LIT]`/`[DOMAIN]` = fetched source (profile K6 IDs carry the citations).

## Statement

Inserting a cheap witness test between LKH trials — one that decides whether a kick should
start from the incumbent's most "loose" region (the dual toehold of H6-B3-001, or the
degree-3 vertices of the trial's final 1-tree) — and gating the kick start on it, reduces
cost-at-budget by ≥ 0.5 % versus the same binary with an ungated kick, on at least 4 of 6
(instance, 2 s / 10 s) cells, paired over 5 seeds.

## Mechanism

LKH's kick (`KickType` double-bridge on a random segment) is uniform with respect to the
incumbent's structure. Concorde never spends an expensive separator unless a cheap test
says the LP is not yet tight. Transposed: never spend a kick's descent on a region the
dual has already declared satisfied, when a cheap O(n) test exists. The potential gain is
*less wasted budget*; the risk is loss of the broad diversification that makes kicks work
(Round 5's A7: zero-gain exits are worse than kicks, E5-A7-002), so the gate must choose
*where*, not *whether*.

## Prediction (pre-registered)

Metric: anytime cost at fixed wall budget, paired per (instance, budget, seed).
Direction: gated − control ≤ −0.5 % on ≥ 4 of 6 cells; never worse by > 0.5 % on more than
1 cell.

## Falsification condition

|difference| < 0.1 % on ≥ 5 of 6 cells, or the gate fires on < 2 % or > 60 % of trials
(a gate that does not discriminate cannot be causal).

## Known blockers from Rounds 1–5

- `research/notes/r1-anytime-scheduling.md`: anytime **budget scheduling** and
  **stall-triggered restarts** are closed. This gate is not a budget rule and not a restart
  rule; it changes the *start point* of the existing kick, while keeping the kick count.
  That is the mechanism-level difference the charter asks for.
- `E5-A7-002`: a matched-move-count *zero-gain change* migrated worse than a random kick.
  The gate does not replace the kick by a zero-gain move; it relocates the kick.
- LKH already has the best-tour mask at trial start (lead-round6 note). The gate is an
  *additional* signal computed from the dual, not the incumbent mask; if the two coincide
  on > 95 % of trials the hypothesis is dead (measure first).

## Minimal experiment

| item | value |
|---|---|
| instances | u1k, c1k, g1k (dev) |
| control | same binary, `PULSE_GATE=0` (kick at random position as today) |
| budget | 2 s and 10 s |
| seeds | 5 |
| success threshold | as in Prediction |
| cost estimate | 6 cells × 2 configs × 5 seeds × 10 s ≈ 10 CPU-min |
| artifact path | `tsp/routes/r6_b3/gated_kick/` (patch + run script, to write) |

## Expected payoff if true

0.5–1.5 % at equal wall on structured families (where the search balance is dominated by
kick placement); at equal quality it means a few % fewer trials.

## Kill criteria

1. Gate criterion identical to the existing best-tour mask on > 95 % of trials.
2. On a 3-cell pilot the gated and ungated runs differ by < 0.1 % (before the full grid).
3. The gate's O(n) computation per trial exceeds 0.5 % of the per-trial cost
   (trial 8–13 ms at n≈2.4k per the Round-4 handoff).

## Dependencies and links

Depends on: H6-B3-001 (the toehold locator) for one of its two gate signals.
Competes with: H6-B3-002 (pool) for budget in block 2.
S2 rows: BUDGET, PERTURB.
