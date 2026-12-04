# H6-B10-002 — Configuring one LKH setting on dev beats training a selector on the same budget

- **Type:** transfer hypothesis (substitution: configurator instead of selector)
- **Route:** B10
- **Owner:** b10-mlselect
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B10-004, K6-B10-005, K6-B10-012, K6-B10-001
- **Target module(s):** BUDGET, SELECT
- **Regime:** dev instances n 2392–5000, budgets 10 s and 60 s, Euclidean, EAX absent
- **Priority:** gain=3 match=5 maturity=5 cheap=4 novelty=3 − overhead=2 − difficulty=2 = **16**

## Statement

A single configuration found by a racing configurator (SMAC-style RF surrogate + aggressive racing,
or TPE fallback) on 4 dev instances at a 10 s budget beats the LKH default (`p1_default` /
`p3_default`) by ≥ 300 ppm on ≥ 3 of 4 dev instances at 10 s and 60 s, **and** matches or beats the
LOIO gain of a ≤ 10-feature selector trained on the same run budget.

## Mechanism

The Round-1 grid shows that configuration, not solver identity, carries the spread: at `u5k` 60 s the
gap between `p3_delau_ip0` and the best tag is 1 019 ppm, while the whole EAX-vs-LKH comparison at
10 s on pr2392 is 1 241 ppm in EAX's disfavour. A configurator buys the config axis with one run loop;
a selector first needs a *library* with a gap, then a model, then calibration — three structures for
one product. When the per-instance LOIO gap is ≤ 200 ppm (H6-B10-001), configuring dominates
selection on cost-effectiveness.

## Prediction (pre-registered)

Metric: paired `cost_at_budget` at 10 s and 60 s, 3 seeds, per instance; comparison unit =
(instance, budget, seed). Direction: configured − default ≤ −300 ppm on ≥ 3 of 4 instances; the
configured setting is within the seed noise of the best r1sched tag on the same instance.

## Falsification condition

The configured setting is worse than default on ≥ 3 of 4 instances, or better than the best existing
r1sched tag by < 50 ppm (i.e. the configurator finds nothing the manual grid did not).

## Known blockers from Rounds 1–5

- Five rounds of hand-designed changes lost to LKH default: this hypothesis targets *tuning that
  default*, not replacing it, so it is not the same line.
- `r1sched` budget invalidity at 1 s (`n_trials = 0`, `tle = 1`, `preproc_s` 15.89 s at u5k) — the
  experiment must use ≥ 10 s budgets; the `u5k` 60 s cells are the only existing multi-tag 60 s data.

## Minimal experiment

| item | value |
|---|---|
| instances | pr2392, pcb3038, fnl4461, u5k (dev) |
| control | LKH-3.0.6 default config, same seeds/budgets |
| budget | 10 s (primary) and 60 s (secondary), wall; configurator budget 100 evaluations |
| seeds | 3 |
| success threshold | ≥ 300 ppm better than default on ≥ 3 of 4, and ≥ 50 ppm better than the best existing r1sched tag |
| cost estimate | ≤ 1.5 CPU-hours (configurator + confirmation) |
| artifact path | `tsp/routes/r6_b10/data/config_vs_select.json` |

## Expected payoff if true

The cheapest possible equal-budget win in the programme's history: no `SRC/` change, no new
algorithm, just a different `.par` file chosen by a configurator. It would also give the eval protocol
the "best fixed config selected on dev, confirmed on val" baseline it already demands but which does
not exist in the repository.

## Kill criteria

1. The configured setting does not transfer to `val` (overfitting to 4 instances).
2. Seed noise at 3 seeds exceeds the configuration effect.
3. Budget semantics invalid at the tested budget.

## Dependencies and links

- Needs: SMAC3 or hyperopt (both permissive, licences fetched); the adapter in K6-B10-004 §10.
- Competes with: H6-B10-001 (if the selector gap were large, selecting would beat configuring).
- Composes with: `K6-B10-016` (design which instances the configurator is validated on).
