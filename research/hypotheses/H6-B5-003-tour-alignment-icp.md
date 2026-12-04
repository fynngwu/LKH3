# H6-B5-003 — An ICP-style tour-alignment loop finds an improving recombination on ≥ 6 of 10 pairs of equal-budget tours

- **Type:** transfer hypothesis
- **Route:** B5
- **Owner:** b5-graphics
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B5-004, K6-B5-005
- **Target module(s):** `MERGE`, `RESTORE`, `PERTURB`
- **Regime:** same-budget pairs of tours on Euclidean dev instances (`fl1400`, `d1291`, `d1655`);
  any budget that yields 3–6 aligned regions (`E4-RE-002`) — i.e. mid budgets, not waste budgets
- **Priority:** gain=4 + match=4 + maturity=3 + cheap=4 + novelty=4 − overhead=1 − difficulty=2 = **+16**

## Statement

Given two tours `T` (incumbent) and `U` (a second tour of the same instance at the same budget,
different seed), an alignment loop with ≤ 4 sweeps — each sweep computes the landmark set
`{i : repl(i) = c(i, nn_U(i)) + c(succ_T(i), nn_U(i)) − c(i, succ_T(i))}` over the top 12, applies
the best of the induced insertion/reversal moves, re-scores and repeats — returns, on **≥ 6 of 10
pairs**, a tour strictly better than `min(c(T), c(U))`, with median improvement ≥ 10 units on
`fl1400` and `d1291`.

## Mechanism

`repl(i)` measures *where the two tours disagree about `i`'s continuation*; `nn_U(i)` (nearest
vertex that `U` assigns after a vertex with a similar continuation) is a correspondence, and the
insertion is a transform. The loop's cheapness is structural: each step costs one tour update of
length `|arc|` (K6-B5-004 §2), so 4 sweeps × 12 landmarks = 48 updates, no pairwise evaluation.
The invariant: `repl(i) > 0` says inserting `nn_U(i)` between `i` and `succ_T(i)` is cheaper than
the edge it replaces, i.e. the *insertion itself* pays; the full move's gain differs from `repl(i)`
by the cost of the second new edge `c(succ_T(i), nn_U(i))` and by whatever the arc between
`nn_U(i)` and its own predecessor loses or gains — so `repl(i) > 0` is only a *certificate that a
move exists at `i`*, and the loop prices it by one tour update before accepting it.
On `E4-RE-002`'s 3–6 aligned cycles, the disagreements are concentrated, so the top landmarks hit
all cycles within a few sweeps.

## Prediction (pre-registered)

| metric | direction | bracket | unit |
|---|---|---|---|
| pairs strictly improved over `min(T,U)` | higher | 6–9 of 10 | per instance-pair set |
| median improvement over `min(T,U)` | positive | 10–200 units | tour cost units, per instance |
| sweeps to first improvement | — | ≤ 2 | diagnostic |
| moves per sweep with `repl > 0` | — | 1–12 | diagnostic |

Pairs are (instance, pair-index), 10 pairs per instance, seeds recorded. Do not edit after running.

## Falsification condition

Any of: (a) ≤ 4 of 10 pairs improve on both `fl1400` and `d1291`; (b) the loop's best tour equals
`min(T,U)` on ≥ 8 of 10 pairs; (c) the gain, when it exists, is divisible by an LKH-3 lookahead the
second tour already has — testable: run a 2-opt descent from `T` and check ≥ 80 % of the loop's
moves are also 2-opt moves (if so, the loop is a slow 2-opt).

## Known blockers from Rounds 1–5

- `E4-RE-002`: the difference between good tours is 3–6 small cycles — the mechanism's prediction,
  and also its ceiling: if the cycles have non-positive gains the loop cannot improve, so the
  hypothesis is only about pairs with a genuine recombination opportunity.
- `E4-QV-002`: blind-gain choice matches Q-aware choice on 2-opt neighbours — a hint that the
  insertion gain need not be evaluated exactly; a warning that the loop must beat *blind* 2-opt.
- Round-4 destroy-and-repair LNS (`research/notes/r2-block-lns.md`, 0 ppm): a warning; this
  hypothesis's loop is not a random destroy — it uses `U`'s edges as the target region — and the
  distinction must be re-verified by the equal-update 2-opt control in (c).

## Minimal experiment

| item | value |
|---|---|
| instances | `fl1400`, `d1291` (dev only) |
| pairs | 10 pairs per instance: two LKH tours from the same configuration with seeds 1–2 and one budget (choose the budget at which the pair gap is 0.1–1 %; record it) |
| control | `min(T,U)`; second control: 2-opt descent from `T` with the same number of moves (equal-budget control, not wall time) |
| budget | 200 tour updates per pair (≈ 4 sweeps × 12 landmarks × 4) — a *matched* update budget for the control |
| seeds | the loops are deterministic (top-12, stable tie order) |
| success threshold | ≥ 6/10 pairs improved over `min(T,U)` and > 0 improvement over the equal-update 2-opt control |
| cost estimate | ≤ 30 CPU-min including tour generation (tour runs are ≤ 10 s each, 40 runs → ≈ 7 min) |
| artifact path | `tsp/routes/r6_b5/align_probe.py` + JSON under `tsp/routes/r6_b5/data/` (git-ignored) |

## Expected payoff if true

A recombination primitive that costs `O(|B|)` per move and needs no LK trials: in a portfolio, it is
the only operator that has a *proof* of direction (`repl(i) > 0`) before the update. It also
serves as a `PERTURB` kernel for the trial-tournament bottleneck (`E4-LS-001`).

## Kill criteria

1. ≥ 8/10 pairs give identical results → the loop has no move space (median `repl(i) = 0`).
2. All improvements are plain 2-opt moves from `T` (control (c) fires) → the loop is a slow 2-opt.
3. Sustained over 10 μs per move longer than 2-opt on the same pair set at matched updates → not
   economically viable in a trial-limited solver.

## Dependencies and links

- Competes with: none in this route. Composes with: `H6-B5-001` (the gate partition could seed
  where the loop looks); `H6-B5-002` (shares the exact-search harness).
- S1 features needed: `nn_ratio` (for the pair-gap regime), cluster count.
- Matrix rows: `MERGE × registration`, `PERTURB × registration`.
- Implementation sketch: K6-B5-004 §2; the correspondence search is in the route's plan, not yet
  written.
