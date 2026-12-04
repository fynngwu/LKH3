# H6-B2-003 — Tree-count (Kirchhoff) certificate of the candidate ball: fewer wasted trials after it fires

- **Type:** transfer hypothesis
- **Route:** B2
- **Owner:** b2-graph
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B2-004 (tree moment + Kyng–Song sampling), K6-B2-001 (candidate graph), K6-B2-002 (connectivity certificate)
- **Target module(s):** GLOBAL, RESTART, BUDGET
- **Regime:** uniform Euclidean and grid, n = 1 000–5 000, integer distances, LKH 60–180 s budgets
- **Priority:** gain 3 + match 3 + maturity 3 + cheap 4 + novelty 4 = 17; overhead 3 + difficulty 3 = 6; **17 − 6 = 11**

## Statement
In LKH runs at a fixed budget, the fraction of *post-certificate* trials that fail to improve the incumbent is at least **3×** the pre-certificate failure fraction, where the certificate is "$\hat p = 0$" for $s = \lceil 8\log^2 n\rceil$ Kyng–Song-weighted random spanning trees of $W_c$ avoiding the swap-in set $H = W_c \setminus E(T)$ (K6-B2-004 §2b). Paired, same run: the run is chopped at the first trial where the certificate holds, using only the trial log (no optimum).

## Mechanism
The certificate says the candidate graph has no tree structure that avoids the tour's non-tour edges, so any cheaper tour inside the candidate ball must use a substantially different edge set — a regime where chained LK makes many non-improving trials before finding one. The potential function is $\hat p$; the measurable is the failure fraction. The gain, if any, is *less wasted budget* (early restart/kick), not better tours. [HYP]

## Prediction (pre-registered)
- Metric: $\rho_\text{fail}^{(\text{post})}/\rho_\text{fail}^{(\text{pre})}$, with "failure" = a trial that ends without a better incumbent (from the `R4_TRIAL_FILE` log of the instrumented binary).
- Direction: ratio ≥ 3 on ≥ 2 of 3 instances; control: a shuffled certificate (same number of fires at random trial indices) gives a ratio in [0.8, 1.25].
- Magnitude bracket: 2×–10×.
- Comparison unit: per (instance, seed), paired.

## Falsification condition
Ratio < 1.5 on 2 of 3 instances, or the shuffled control gives a ratio ≥ 2 (then the certificate is a proxy for elapsed time, not for ball emptiness).

## Known blockers from Rounds 1–5
- `E5-A4-001` / `L5-A4-001` — 1-tree lock/ban certificates are sound but vacuous at maturity. *Mechanism difference*: they certify *edges that cannot be on the tour* from the dual bound; this certifies *a property of the whole candidate ball* from a second moment. Also, the vacuity came from testing at `c(T) = OPT` only; this hypothesis tests at near-maturity and *predicts no improvement*, only trial efficiency.
- `X5-A5-003` — spectral quantities worse than edge count; *different object* (per-edge leverage and a sampling certificate vs a Dirichlet energy of an incidence difference).
- `E5-A5-001` — coarse reordering never improves a 2-opt optimum; not involved.

## Minimal experiment
| item | value |
|---|---|
| instances | `d1291`, `pr1002`, `att532` |
| control | certificate fired at shuffled trial indices (same count) |
| budget | 3 × 2 seeds × 60 s LKH runs, plus ≤ 0.2 s per certificate computation |
| seeds | 2 |
| success threshold | ratio ≥ 3 (real) and ≤ 1.25 (control) on ≥ 2 of 3 |
| cost estimate | ~6 CPU-min of LKH + ≤ 1 CPU-min of certificates |
| artifact path | `tsp/routes/r6_b2/ball_certificate/` |

## Expected payoff if true
A restart trigger that is not a perturbation heuristic: "stop chaining once the candidate ball is certified empty". It could save 20–50 % of the trials in the tail of each run — the "less wasted budget" source.

## Kill criteria
1. Ratio < 1.5.
2. The control ratio tracks the real one (certificate fires at random times regardless of state).
3. `hat_p = 0` also holds at the *start* of the run (then the certificate is always satisfied and carries no information; this is likely on very sparse candidate graphs and is the first thing to check).

## Dependencies and links
Needs K6-B2-004's stage-1 checks (Foster identity, control $\hat p > 0$). Competes with H6-B2-001 for CPU. S2 row: `GLOBAL/RESTART × graph-algorithms`.
