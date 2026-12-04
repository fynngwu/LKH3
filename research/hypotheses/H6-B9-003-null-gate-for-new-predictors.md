# H6-B9-003 — Any Round-6 physics-inspired predictor admitted to block 2 must beat the tie-and-stop-aware record null and a trial-index-conditioned AUC; statistics that fail are noise

- **Type:** transfer hypothesis (a protocol with a pre-registered admission rule)
- **Route:** B9
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B9-005 (null protocol), K6-B9-004 (DG branch label), K6-B9-012 (spectral detector), K6-B9-014 (regime label)
- **Target module(s):** MEMORY, BUDGET
- **Regime:** existing TRACE_LEVEL=2 logs and tour dumps (u1k 8×T=1000, c1k 16×T=2000, pr2392 16×T=2392 as in E-MF-003); no new LKH runs
- **Priority:** gain=3 match=5 maturity=4 cheap=5 novelty=3 overhead=1 difficulty=2 → 3+5+4+5+3−1−2 = **17**

## Statement
For each candidate predictor x_t of the next trial's improvement, the predictor is admitted to block 2 only if (i) its p-value under T-MF-001's bag-replay record null is < 0.01, **and** (ii) its AUC *conditioned on the trial index* is > 0.55 on held-out seeds, **and** (iii) a tie-preserving permutation null gives the same sign. The hypothesis is that at most one of the Round-6 B9 predictors passes (the prediction is 0 or 1 of 3).

## Mechanism
The programme's own failures were null failures, not effect-size failures: the pooled-hazard law (`E-MF-002`), the age win (`C-MF-003` → `E-MF-008`), and the overlap-as-diversity reading (`C-MF-002` disposition). A predictor that is a function of time (like age) or of the tie class (like any score computed on integer costs) will look significant under a shuffle null and vanish under the bag-replay + conditioning pair. Concretely: (a) conditioning on the trial index removes the time proxy — the single largest confound in the programme's history; (b) the bag replay conditions on the *observed tie structure at each t*, which is what a cost-based score exploits; (c) held-out seeds prevent the in-sample AUC inflation that `C-MF-003` suffered.

## Prediction (pre-registered)
Metric per predictor: p_replay, AUC_cond(held-out, controlling t), sign agreement under permutation. Direction: most fail. Magnitude bracket: 0–1 of 3 admitted.

## Falsification condition
All three candidate predictors pass all three gates. That would mean the null protocol is too weak (a null that admits everything is useless) and the gates must be tightened by an independent auditor before any block-2 CPU is spent.

## Known blockers from Rounds 1–5
- **T-MF-001** is a theorem about record order and was written for one statistic family; applying it to a new statistic requires that statistic's tie class be known exactly — a fact that is easy to get wrong. The protocol therefore uses a *second* null (tie-preserving permutation) as a cross-check.
- **E-MF-008** shows that a comparison between nested models must be on the same held-out unit; the gates use the same even/odd seed split.
- **E5-A5-001** (coarse structure empty at 2-opt optima) implies the DG branch label (the strongest candidate predictor here) may have zero variance at long budgets; the protocol must therefore run at the budget where the label has variance, else "inconclusive" is reported, not "refuted".

## Minimal experiment
| item | value |
|---|---|
| instances | none new; existing logs |
| control | bag replay (T-MF-001) + tie-preserving permutation |
| budget | existing artifacts |
| seeds | existing even/odd split |
| success threshold | see Statement and Falsification |
| cost estimate | ≤ 5 CPU-min; memory O(T) |
| artifact path | `tsp/routes/r6_b9/null/` |

## Expected payoff if true
It gives block 2 a *gate* instead of a narrative: a new statistic either clears the null or is archived in `negative_results/`. Its value is negative-looking but cheap — it is the cheapest way to stop the programme from re-running the M-F history with a new feature name (DG label, spectral elbow, family size).

## Kill criteria
1. All candidates pass (the gates are too weak) → tighten and re-run; do not proceed.
2. No candidate has a computable tie class on the existing logs → the protocol is not applicable offline; escalate to a logged experiment with exact scores dumped per trial.
3. The protocol cannot distinguish the DG branch label from the trial index (AUC_cond ≈ 0.5 with p_replay < 0.01) → the label is a time proxy; record as a negative result for K6-B9-004.

## Dependencies and links
Gates H6-B9-001 (family size as a predictor of success), H6-B9-002 (P₀ as a diagnostic), and the external PERTURB hypotheses H6-B6-002/H6-B6-003; consumes T-MF-001, E-MF-008; feeds S2's admission column.
