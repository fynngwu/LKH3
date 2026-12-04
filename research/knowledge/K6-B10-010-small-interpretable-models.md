# K6-B10-010 — Small interpretable models (stumps, rule lists, shallow trees) over deep models

- **Domain:** interpretable machine learning
- **Route:** B10
- **Owner:** b10-mlselect
- **Date:** 2026-12-04
- **Status:** deep-dive (as a design rule)
- **Maturity:** production
- **Modules:** SELECT, CLASSIFY
- **Scores:** gain=2 match=4 scope=5 overhead=1 difficulty=1 maturity=5 novelty=1 cheap=5 → priority=15
  (gain 2 + match 4 + maturity 5 + cheap 5 + novelty 1 = 17; − overhead 1 − difficulty 1 = 15)
- **Sources:**
  - `https://raw.githubusercontent.com/scikit-learn/scikit-learn/main/COPYING` — BSD-3-Clause; the
    `DecisionTreeRegressor`/`Classifier` used here are in scikit-learn.
  - `https://raw.githubusercontent.com/microsoft/LightGBM/master/LICENSE` — MIT; the
    "small-model-first, boosted-model-only-if-needed" ladder can go to LightGBM under a permissive
    licence if a stump is not enough.
  - `https://raw.githubusercontent.com/automl/SMAC3/main/README.md` — SMAC's default surrogate from
    2.4.0 is scikit-learn's `RandomForestRegressor`; evidence that the *production* configurator
    already uses a small tabular model rather than a deep one.
  - `[LIT-UNVERIFIED]` Rudin's "stop explaining black-box models" argument for inherently
    interpretable models in high-stakes settings; not fetched, no numbers.

## 1. Origin problem and history

ML practice moved to large models because they fit more; interpretable models exist because a
decision must be auditable and because small `N` rewards structure, not capacity. The classical
result (textbook; `[LIT-UNVERIFIED]`) is that with `N = 10–100` labelled instances a stump or a
depth-2 tree is often within noise of a random forest, and always easier to falsify.

## 2. Core mechanism and data structure

Ladder (cheapest first):

1. **Constant**: pick the best fixed entry (gap = fixed baseline). This is the control.
2. **Stump**: one feature `f` and threshold `t` → entry A else entry B. `O(F·N log N)` by sorting.
3. **Depth-2 / 3 tree** or a **rule list of ≤ 5 rules**: grows the stump with one more split.
4. **Random forest / LightGBM** only if (3) leaves ≥ 30 % of the LOIO gap on the table *and* the
   labels are more than ~200 cells.

Storage: a few thresholds. Audit: enumerate every cell's path and print the rule that fired.

## 3. Why it wins

With `N` = 8–40 labelled cells (our whole B1 slice is 8), the variance of any model with more than a
handful of parameters exceeds the signal. A stump's every decision is inspectable, and if it fails,
it fails *informatively* (the feature is wrong), whereas a forest's failure is a silent average. The
"potential function": number of free parameters ≤ number of distinct labels/10.

## 4. Complexity

Fit `O(F·N log N)`; inference `O(depth)` = 1–2 comparisons. Zero measurable selector overhead
(`K6-B10-006`).

## 5. Implementations

`sklearn.tree.DecisionTreeClassifier(max_depth ≤ 3)` (BSD, fetched COPYING);
`sklearn.linear_model` for a logistic stump; LightGBM (MIT, fetched) or XGBoost only at step 4.
`imodels` (`[LIT-UNVERIFIED]`) for rule lists.

## 6. Preconditions and known limitations

1. Labels must be *frequent*: the branches must each have ≥ 2–3 instances, or the tree memorises.
2. Feature scale: thresholds on dim-2 features are readable; on `n`-scaled features the threshold
   does not transfer across `n`.
3. Interpretability is a *reporting* benefit, not a ppm benefit — it does not justify CPU by itself.

## 7. TSP sub-problem match

`SELECT` with `CLASSIFY` features. The model is the whole selector: no separate "AI" component.

## 8. Transfer: whole algorithm or mechanism only

`mechanism`: model capacity proportional to label count; deep models are the last rung.

## 9. Target instance families

Families with ≥ 10 labelled cells. Below that, only the stump.

## 10. Integration with LKH or our stack

`tsp/libsel/small_models.py` — fit on the cost matrix from `K6-B10-001`, emit `if f1 > t1 then A else B`,
and *serialise the rule into the report* (so a reader can check it by hand).

## 11. Expected gain and its source

`[HYP]` On the B1 slice (8 cells, 5 entries) a stump on one S1 feature recovers ≤ 1 of the 2 seed-
dependent winner flips; i.e. ~0–50 % of a 196 ppm gap = ≤ 100 ppm, below the seed-noise floor. The
prediction is **no measured gain is obtainable**, and the value is in proving it cheaply and
auditably.

## 12. Expected cost

Fit: milliseconds. The real cost is the labels (library runs).

## 13. Minimal falsifiable experiment

| item | value |
|---|---|
| instances | existing B1 cells (d1291, fl1400, nrw1379, pr2392 at 10 s × 2 seeds) + any new ≥ 10-cell library slice |
| control | best fixed entry (constant model) |
| measure | leave-one-instance-out gap of stump vs constant vs depth-2 |
| threshold | a deeper model is admitted only if it recovers ≥ 30 % more of the LOIO gap than the stump |
| cost estimate | ≤ 2 CPU-minutes (no runs needed) |
| artifact | `tsp/routes/r6_b10/data/small_models.json` |

## 14. Prior TSP attempts

Searched `research/` for "decision tree", "rule list", "stump": none. The programme's method (compare
paired, by hand, per cell) is already a depth-0 model; this record makes that explicit and keeps the
comparison honest.

## 15. Risks and kill criteria

1. `N < 10` — everything but the constant is noise.
2. Features chosen because they correlate with the *family label* → the stump encodes family, not
   solver, and fails on a new family.
3. Overfitting to the seed that produced the label → require ≥ 2 seeds before fitting anything.
