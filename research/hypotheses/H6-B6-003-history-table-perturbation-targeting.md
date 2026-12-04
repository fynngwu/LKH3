# H6-B6-003 — A persistent per-vertex history table (PathFinder history) improves perturbation targeting beyond what π alone gives

- **Type:** transfer hypothesis
- **Route:** B6
- **Owner:** b6-eda
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B6-003, K6-B6-001
- **Target module(s):** MEMORY, PERTURB
- **Regime:** dev split, n = 1 000–4 500, 20 s and 60 s budgets, EUC_2D
- **Priority:** 19 (K6-B6-003)

## Statement

Choosing the double-bridge cut positions from a persistent per-vertex history table (updated after every LKH trial by the dual-violation of that trial's best tour, never reset between trials or restarts) lowers the mean best cost over 5 paired seeds by ≥ 0.3 % relative to uniform cut selection on ≥ 2 of 3 dev instances at equal budget, **and** a π-only targeting arm (same selector, history replaced by the static 1-tree penalties) does not achieve the same, so the gain is not just the existing dual.

## Mechanism

VPR's production router keeps `acc_cost`, accumulated only on over-used resources and never reset ([route_common.cpp, fetched]) — the memory is what turns "this resource is contended now" into "this resource is *structurally* contended". On TSP the static version of exactly this signal already exists: LKH's π is the 1-tree potential, and α = D + π + π − β is the edge-level version (`me-dual.md`, fetched). The *untested* part is therefore not "price the vertices" — it is "**remember which vertices kept being perturbed without producing progress**". Precision (AUD-V-6-001): π/α is a **dual** price (additive, frozen before the search), not the router's **occupancy** price (`1 + pres_fac·(overuse+1)`, multiplicative, changing during a run); the π-only arm below therefore tests an *accumulated dual*, not a re-implementation of `pres_cost`. The table is the dual of that: accumulate the violation of the *best* tour after each trial, so vertices that stay in violation across trials are those the search keeps failing to resolve. This is the one EDA mechanism with no LKH counterpart (LKH's ascent runs once, before the search).

## Prediction (pre-registered)

- Metric: best-tour cost at fixed wall budget (anytime curve at 5 checkpoints).
- Direction: H-targeted < uniform on clustered instances; |H-targeted − π-targeted| ≥ 0.2 % (the difference is the hypothesis).
- Magnitude: 0.3–1.5 % on pr2392/pcb3038; ≤ 0.2 % on eil101 (where 20 s is already enough to hit the optimum).
- Comparison unit: 5 paired seeds; paired bootstrap CI reported.

## Falsification condition

H-targeted is not better than uniform by ≥ 0.3 % on ≥ 2 of 3 instances, **or** π-targeted is as good as H-targeted on each instance where H wins (then the "memory" is the existing dual and the mechanism is already implemented — refuted as a new mechanism).

## Known blockers from Rounds 1–5

- `research/notes/lead-round4-candidates.md`: α-ordering, ascent truncation, two-phase escalation all act *before* search; none is a per-trial memory. Finding 4–6 show the ascent's value is instance-dependent and that ordering is what pays — a memory table is a *targeting* change, not an ordering change.
- `E5-A7-002`: matched-count exit comparison — a history-targeted kick is still a kick; if it does not change P(return) it will not change quality. **The P(return) measurement is therefore a mandatory precursor** for the same reason it was the main metric there.
- `research/notes/r1-anytime-scheduling.md` (closed): budget scheduling / stall restarts. Not this line: no budget change, no restart; the table persists.
- B8's "dynamic activity scores over edges/moves" is OPEN and is the SAT reading of the same gap; this hypothesis should be coordinated with B8 rather than run twice.
- `E5-A7-003`: at n ≤ 9 there is one local-optimum cost — the effect can only be measured at n ≥ 1 000.

## Minimal experiment

| item | value |
|---|---|
| instances | eil101, pr2392, pr1002 |
| control | uniform double bridge, same binary, same seed, targeting disabled |
| budget | 20 s and 60 s per (instance, arm, seed); 3 arms × 5 seeds |
| seeds | 5 paired |
| success threshold | H-targeted beats uniform by ≥ 0.3 % on ≥ 2 of 3 instances and beats π-targeted by ≥ 0.2 % |
| cost estimate | 3 × 3 × 5 × (20 + 60) s ≈ 60 CPU-minutes + preprocessing (≈ 1 min/instance) — **over this block's probe budget; belongs to a prototyping block (S3)** |
| artifact path | `tsp/routes/r6_b6/history_kick.py`, `tsp/routes/r6_b6/data/history_kick.jsonl` |

## Expected payoff if true

A per-trial MEMORY module LKH does not have: the "cheaper trial" lever is closed for scheduling, but *better-targeted trials* is the remaining trial-level lever. Also the cheapest possible entry to the SAT route's activity-score line.

## Kill criteria

1. π-targeted matches H-targeted wherever H wins (the memory adds nothing to the existing dual).
2. H-targeted increases P(return) relative to double bridge at matched count.
3. The table's top-q is stable across seeds and equals the highest-π vertices (H collapses onto π).

## Dependencies and links

- Needs the R4 instrumented binary (`R4_TRIAL_FILE`) to capture per-trial tours; or a wrapper.
- Shares its experiment with B8's dynamic activity scores.
- S2 rows: MEMORY × history; PERTURB × targeting.
- Precursor: H6-B6-002's P(return) baseline at n ≥ 1 000.
