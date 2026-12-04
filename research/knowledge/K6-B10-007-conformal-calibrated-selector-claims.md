# K6-B10-007 — Conformal prediction for calibrated claims about a selector

- **Domain:** distribution-free uncertainty quantification (conformal prediction)
- **Route:** B10
- **Owner:** b10-mlselect
- **Date:** 2026-12-04
- **Status:** deep-dive (design)
- **Maturity:** research-frontier (in AutoML) / textbook (the guarantee)
- **Modules:** SELECT, CLASSIFY
- **Scores:** gain=2 match=3 scope=5 overhead=1 difficulty=2 maturity=4 novelty=3 cheap=4 → priority=13
  (gain 2 + match 3 + maturity 4 + cheap 4 + novelty 3 = 16; − overhead 1 − difficulty 2 = 13)
- **Sources:**
  - `https://arxiv.org/abs/2107.07511` — abstract: "statistically rigorous uncertainty sets/intervals
    … valid in a distribution-free sense: they possess explicit, non-asymptotic guarantees even
    without distributional assumptions or model assumptions"; works with "any pre-trained model";
    "guaranteed to contain the ground truth with a user-specified probability, such as 90%";
    extensions listed include "distribution shift, time-series, outliers, models that abstain".
  - `https://raw.githubusercontent.com/scikit-learn-contrib/MAPIE/master/LICENSE` — MAPIE
    (a conformal-prediction library) BSD-3-Clause (LICENSE fetched; the README fetch returned 404,
    so project scope is from the licence file's copyright line only).
  - `research/algorithm_eval_protocol.md` §C (paired bootstrap CI + sign test) — what we report today,
    and the contrast: a bootstrap CI is about the *mean over instances*, conformal is about the
    *single new instance*.

## 1. Origin problem and history

ML deployments needed intervals whose coverage holds out of distribution. Conformal prediction
(split-conformal in its simplest form) achieves finite-sample marginal coverage given exchangeable
calibration data. It is now a standard component of AutoML runtimes and of "model abstains"
interfaces; the fetched abstract explicitly lists abstention as an extension.

## 2. Core mechanism and data structure

Split conformal for a selector's *saving* prediction:

1. Fit `f(x)` (e.g. predicted ppm saving of the selected entry vs the best fixed one) on a proper
   training split of dev instances.
2. On a held-out calibration split of `m` instances, compute scores `s_j = |f(x_j) − δ_j|`.
3. For level `1 − α`, `q = s_(⌈(m+1)(1−α)⌉)` (the empirical quantile).
4. The prediction interval for a new instance is `[f(x) − q, f(x) + q]`, with marginal coverage
   ≥ `1 − α` under exchangeability.
5. **Abstain rule**: if the lower end `f(x) − q ≤ 0`, the selector predicts no saving — run the best
   fixed entry. The abstention is *calibrated*, not heuristic.

The object is the calibration list of residuals; the invariant is exchangeability of (instance,
residual). **This is where TSP instances break it**: our dev suite is deliberately heterogeneous
(clustered/uniform/grid), and a new instance from a different family is not exchangeable with the
calibration set.

## 3. Why it wins

It converts "the selector is better on average (bootstrap CI)" into "for *this* instance, the
predicted saving is ≥ 0 with 90 % confidence" — the claim the programme actually needs when
choosing what to run on a single unseen instance (including the frozen test set, where no
selection is allowed but a *claim* with a distribution-free error rate is). It also makes the
selector's abstentions auditable.

## 4. Complexity

Calibration is a sort of `m` residuals — `O(m log m)`, trivial. Inference `O(F)` per instance. The
cost is the *calibration data*: `m` = number of dev instances × budgets × seeds already run.

## 5. Implementations

MAPIE (BSD-3-Clause, fetched licence) implements split/Jackknife+ and "Classwise"/"Precision"
variants; scikit-learn (BSD, `COPYING` fetched) has conformal wrappers in recent versions as
`[LIT-UNVERIFIED]`. A 20-line numpy implementation suffices for split conformal, and avoids a
dependency for a block-1 result.

## 6. Preconditions and known limitations

1. **Exchangeability**: violated across families. Mitigations: calibrate *per family* (needs ≥ 10
   instances per family — we do not have that on dev), or use the distribution-shift extensions
   (fetched abstract lists them) at the cost of a bounded inflation.
2. **Calibration set size**: with `m = 10` the only α with a non-trivial quantile is large; the
   guarantee is weak (`m = 10` ⇒ `⌈11·0.9⌉ = 10`-th residual).
3. **Labels are solver runs**: `δ_j` itself has seed noise `σ`, so the conformal interval contains
   `σ` noise by construction — the interval will be *honestly* wide, which is the point.

## 7. TSP sub-problem match

`SELECT` (abstention) and `CLASSIFY` (the calibration object is per class).

## 8. Transfer: whole algorithm or mechanism only

`mechanism`: the calibration + abstention rule, and the discipline of reporting a *coverage* number
next to every selector claim.

## 9. Target instance families

Only within a family with ≥ 10 calibration instances (S1's synthetic generator can provide that:
12 families × 3 seeds, per the S1 brief — the only place where a real calibration set can be built).

## 10. Integration with LKH or our stack

`tsp/libsel/conformal.py`: takes a `results.csv` = (instance, family, budget, δ_j), returns
quantile per (family, α). The selector wrapper in `K6-B10-006` calls `abstain()` before launching
the solver.

## 11. Expected gain and its source

`[HYP]` Gain in honest reporting rather than in ppm: the selector's effective saving is *larger* than
the naive one whenever negatives are abstained; the predicted effect is to remove the 10–40 % of
instances where the model's saving is negative. Falsified if the abstention rate at 90 % coverage is
> 70 % (nothing to select) or the coverage on held-out families is < 70 % (exchangeability broken).

## 12. Expected cost

Calibration: minutes. Storage: one CSV.

## 13. Minimal falsifiable experiment

| item | value |
|---|---|
| data | S1 synthetic families (≥ 3 seeds each) + dev instances with ≥ 2-seed library cells |
| control | uncalibrated point prediction, and the best fixed entry |
| measure | empirical coverage on the held-out family; abstention rate; realised saving with abstention |
| threshold | coverage ≥ 0.85 at nominal 0.90 **on a same-family holdout**; if coverage < 0.70 → the exchangeability claim fails |
| cost estimate | ≤ 10 CPU-minutes once library data exists |
| artifact | `tsp/routes/r6_b10/data/conformal_cov.json` |

## 14. Prior TSP attempts

Searched `research/` for "conformal", "coverage", "calibration": none. The programme reports
bootstrap CIs and sign tests (protocol §C) but no per-instance coverage claim. This is a genuine
gap, and the one place where the block-1 "calibrated claims" language has a formal object.

## 15. Risks and kill criteria

1. Family heterogeneity makes coverage meaningless → report per-family only, or drop.
2. The interval is so wide (dominated by `σ`) that abstention is always chosen → conformal tells us
   the library is too close to call (a valid, if negative, result).
3. The frozen test set must never be used for calibration or α tuning — only dev/val.
