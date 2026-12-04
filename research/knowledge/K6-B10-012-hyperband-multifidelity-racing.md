# K6-B10-012 — Hyperband / successive halving and multi-fidelity racing for budget allocation

- **Domain:** hyperparameter optimisation (low-fidelity resource allocation)
- **Route:** B10
- **Owner:** b10-mlselect
- **Date:** 2026-12-04
- **Status:** deep-dive (short; the mechanism is reused by the batching proposal)
- **Maturity:** production
- **Modules:** BUDGET, RESTART
- **Scores:** gain=2 match=4 scope=5 overhead=2 difficulty=2 maturity=5 novelty=2 cheap=4 → priority=13
  (gain 2 + match 4 + maturity 5 + cheap 4 + novelty 2 = 17; − overhead 2 − difficulty 2 = 13)
- **Sources:**
  - `https://raw.githubusercontent.com/optuna/optuna/master/README.md` — "Adopt state-of-the-art
    algorithms for sampling hyperparameters and efficiently pruning unpromising trials"; Optuna's
    pruners implement successive halving / median stopping (`[LIT-UNVERIFIED]` class names); MIT
    licence, LICENSE fetched in the same batch.
  - `https://raw.githubusercontent.com/automl/SMAC3/main/README.md` — "aggressive racing mechanism to
    efficiently decide which of two configurations performs better"; multi-fidelity supported
    natively; BSD-3-Clause (LICENSE.txt fetched in `K6-B10-004`).
  - `[LIT-UNVERIFIED]` Li et al. 2018 (Hyperband), Jamieson & Talwalkar 2016 (SHA), Jamieson & Talwalkar
    2015 (non-stochastic best arm identification). No numbers.
  - Cross-reference: `K6-B10-004` §2.4 (racing) and §6.1 (budget fidelity), `K6-B10-011` (the floor
    that makes halving decisions valid).

## 1. Origin problem and history

Full-fidelity evaluations of a configuration are expensive; most configurations can be *ranked* on a
small slice of the resource. Hyperband runs many configurations at a tiny budget, keeps the top `1/η`,
grows the budget, repeats. Successive halving is the inner loop. This is the dominant method for
Budget-constrained HPO and the reason SMAC's racing is cheap.

## 2. Core mechanism and data structure

- Outer loop: `s = log_η(R)` brackets, each with `n = ⌈(B/R)·η^s/(s+1)⌉` configurations.
- Inner loop (successive halving): evaluate `n` configs on `r` resource units; keep best
  `⌊n/η⌋`; set `r ← ηr`; repeat. Data: a list of (config, rung, score), a rung table.
- For our solver: resource = wall budget (1 s → 5 s → 25 s → 60 s ladder), score = `cost_at_budget`.

## 3. Why it wins

The ranking of configurations is assumed *monotone* in resource (a config that is better at 1 s is
often better at 60 s). If the assumption holds, the ranking information at small budgets transfers,
and the total run time is dominated by the few configs that survive. The invariant to *test* is exactly
the monotone-ranking assumption; LKH violates it when a config's programme is an *ascent*
(`INITIAL_PERIOD`) that needs more time than the low-fidelity rung: in `r1sched` at `u5k` the 1 s cells
have `n_trials = 0` and `tle = 1` (`preproc_s ≈ 15.89 s`), so every 1 s evaluation is a *constant* on
that instance.

## 4. Complexity

`O(#configs × Σ rung costs)`; with `η = 3`, 27 configs and rungs 1/3/9/27 s → 27 + 9 + 3 + 1
evaluations of the respective lengths.

## 5. Implementations

Optuna (MIT, pruners); SMAC3 (BSD-3-Clause, multi-fidelity); `hyperband` reference code
(`[LIT-UNVERIFIED]`). Any of these is an adapter away from LKH (`K6-B10-004` §10).

## 6. Preconditions and known limitations

1. **Monotone ranking in the budget** — the hypothetical kept if a cheap evaluation can rank. For LKH
   with `INITIAL_PERIOD` ≥ rung time, it fails: the low rung measures *zero* search.
2. **Noise** at low rungs is larger (fewer trials) — halving on noise (`K6-B10-011`).
3. The resource ladder must match `meta.json`'s budget field — `r1sched` mixes `1.0` and `60.0` with
   `budget` sometimes not honoured.

## 7. TSP sub-problem match

`BUDGET` (which configurations get which wall time), `RESTART` (a rung is a fresh process).

## 8. Transfer: whole algorithm or mechanism only

`whole`, cheaply, once the budget semantics are fixed; `mechanism` (halving with a fixed seed set) can
be used inside the scalarised scoring for instances.

## 9. Target instance families

`n ≥ 1k` where preprocessing does not dominate the smallest rung; this is the same constraint as the
"configuring is cheaper than learning" argument in `K6-B10-004`.

## 10. Integration with LKH or our stack

Configurator adapter (`K6-B10-004`); the ladder is expressed as SMAC/Optuna multi-fidelity or
Hyperband rungs on `budget`.

## 11. Expected gain and its source

`[HYP]` Reduces the evaluations needed to rank 19 configs to the r1sched level by ≥ 50 %, *provided*
the 1 s rung is not degenerate at the instance. Source: fewer wasted full-budget runs.

## 12. Expected cost

#configs × lowest rung + survivors × higher rungs; for 27 configs and η = 3 with a 10 s top rung,
≈ 27×1 + 9×3 + 3×9+ ≈ 80 s of solver time per instance.

## 13. Minimal falsifiable experiment

| item | value |
|---|---|
| instances | pcb3038, pr2392, fnl4461 (dev; `r1sched` 1 s cells exist with valid results) |
| control | full grid evaluation at the top rung (1 s cells already on disk; 10 s cells must be produced first) |
| measure | whether the budget-1 s ranking agrees with the 10 s ranking (Spearman / top-1 agreement) |
| threshold | if top-1 agreement < 2/3, low-fidelity halving is not admissible on LKH schedules |
| cost estimate | ≤ 30 CPU-minutes |
| artifact | `tsp/routes/r6_b10/data/rank_agreement.json` |

## 14. Prior TSP attempts

Searched "Hyperband", "successive halving", "multi-fidelity" in `research/`: none. LKH's own default
scheduling (`INITIAL_PERIOD`, `RUNS`) is a *hand-tuned* budget curve, not an adaptive allocation.

## 15. Risks and kill criteria

1. Rank disagreement between rungs (likely with `INITIAL_PERIOD` configs) → halving is invalid.
2. Low-rung noise ≥ inter-config spread → halving selects noise.
3. Segfault at high budgets → the ladder is unsafe.
