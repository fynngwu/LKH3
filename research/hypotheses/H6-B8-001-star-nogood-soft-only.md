# H6-B8-001 — Star nogoods are soft: a witness-based 2-clause nogood without proof should be scored, never excluded, because star clauses are almost never true

- **Type:** transfer hypothesis
- **Route:** B8
- **Owner:** b8-sat2
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B8-002 (S4′), K6-B8-003 (activity), K6-B8-013 (certificates)
- **Target module(s):** LOCAL, MEMORY
- **Regime:** Euclidean integer instances at a **near-mature** incumbent (c(T) above the best 1-tree bound by ≥ 1); n = 1 000–5 000; budget 10–60 s
- **Priority:** gain3+match4+maturity4+cheap5+novelty3 = 19; overhead 2 + difficulty 2 = 4; 19 − 4 = **15**

## Statement
On pr1002, c1k, g1k, at an incumbent captured at 25 % of the usual budget, for each
**port pair** `{a, b} ⊂ E(T*)` let `N(a,b)` be the number of distinct tours `S` with
`c(S) < c(T*)` that contain `E(T*) \ {a, b}` — where each template `E(T*) \ {a,b}` has at most
`(deg_K(a)−1)·(deg_K(b)−1)` completions with `K` the candidate pool (≤ 3 for degree-2
ports; for n = 1 000–5 000 a capped pool of 8 completions per template keeps the count
at O(n) per template, O(n²) per incumbent; the capped count is reported as a lower bound,
which is all the sign test needs). This is the *LBD-form* statistic of K6-B8-003:
`N(a,b) = 0` is the sound template clause; `N(a,b) ≥ 1` is a soft fact.

**Pre-registered:** the rate of improving 2-opt moves at `(a, b)` from the incumbent is
**≤ 0.8×** the rate over a uniform random 10 % sample of port pairs for the top-decile
pairs by `N(a,b)`, on ≥ 2 of 3 dev instances (negative sign: a witnessed pair is *cold*).
If instead the ratio is ≥ 1.2, the statistic is used with the opposite sign (the same
experiment decides both branches). If it lies in [0.8, 1.2], the statistic is noise.

## Mechanism
In SAT, clause weight (LBD/activity) is positive: a frequently violated clause is
frequently violated *because it is nearly true*, and re-entering that region re-creates
the same conflict. In TSP the analogous near-truth is a port pair that appears in many
better tours but that the incumbent's 2-opt neighbourhood fails to exploit. The
negative-sign prediction follows from the measured landscape: at an optimal incumbent the local neighbourhood
contains no improving move for any pair (`E5-A7-003` single cost level), so the pairs
with witnesses are precisely those the descent has already passed through.

## Prediction (pre-registered)
- Metric: `rate(pair)` = fraction of port pairs (top decile by witness count vs a
  uniform random sample of 10 % of port pairs) whose 2-opt move from the incumbent has
  gain < 0. Positive and negative gains count separately.
- Direction: `rate(top) / rate(random) ≤ 0.8` (anti-correlated, use with negative sign).
- Comparison unit: paired per (instance, seed, incumbent); 3 instances × 3 seeds.
- Seeds fixed 1–3 before running.

## Falsification condition
`rate(top) / rate(random) ∈ [0.8, 1.2]` on ≥ 2 of 3 dev instances → the statistic is
noise at this granularity and the soft-score route is archived (the hard-exclusion route,
K6-B8-002 S4, is *already* known vacuous at maturity by the exhaustive probe, 0/1536, so it
does not need this experiment).

## Known blockers from Rounds 1–5
- `E4-RK-001`, `E4-AUX-001`: static re-ranking is closed. **Not the same line**: this is a
  stateful per-pair statistic computed at a given incumbent from the search's own
  witnesses, not a static candidate score.
- `E5-A7-003`: all local optima at n ≤ 9 on one cost level — at an optimal incumbent the
  statistic is *structurally* zero (Ω_θ = ∅), which is why the regime is "near-mature".
  The hard variant (`N = 0`, K6-B8-002 S4) is already known vacuous there by the probe.
- `L5-A4-001`: a hard exclusion must be a certificate. This hypothesis is explicitly a
  **soft score** and forbids hard use; `X5-A4-001` is the cautionary case.
- `F4-LS-002`: repeat detection as a restart trigger at seed noise — the closest
  measured statistic; this one is per-pair, not global.

## Minimal experiment
| item | value |
|---|---|
| instances | pr1002, c1k, g1k (dev split only) |
| control | uniform random 10 % port pairs at the same incumbent |
| budget | ≤ 1 CPU-hour total; each instance stops at 25 % of its usual length so the incumbent is near-mature |
| seeds | 3 (1, 2, 3) |
| success threshold | top-decile ratio ≤ 0.8 (or ≥ 1.2) on ≥ 2 of 3, reported with a paired bootstrap |
| cost estimate | 3 instances × 3 seeds × 20 s = 3 CPU-min plus ~10 min of analysis |
| artifact path | `tsp/routes/r6_b8/star_nogood/` (and a summary table in this record's successor) |

## Expected payoff if true
What it buys: a *usable* soft memory inside a trial (cheap: witness counting is O(#witnesses)
set tests), which is the only part of CDCL's machinery not already closed here. If the
sign is as predicted, the route's contribution is manufacturing: "learned nogood =
anti-signal at maturity". If the sign is positive, it dovetails with H6-B8-002.

## Kill criteria
1. Ratios inside [0.8, 1.2] on 2 of 3 instances (statistic is noise).
2. The top-decile pairs are all adjacent in the tour (a geometric artefact: the
   statistic is a proxy for edge length) — then it duplicates the α-order and the
   closed candidate work.
3. Any proposal to use the statistic as a hard exclusion appears anywhere in the
   implementation plan (design violation, not a data verdict).

## Dependencies and links
Competes with H6-B8-002 (fixed-order k-opt subsolver) for the same dev instances.
Needs S1 features: none (instance-agnostic). S2 matrix row: `LOCAL × SAT/MEMORY` with
sign predicted negative.
