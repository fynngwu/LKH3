# H6-B2-002 — The candidate graph's cut structure is a graph-invariant hardness predictor for LKH

- **Type:** transfer hypothesis
- **Route:** B2
- **Owner:** b2-graph
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B2-001 (structure classifier), K6-B2-004 (tree moment / leverage), K6-B2-013 (cut tree), probe rows
- **Target module(s):** CLASSIFY, SELECT, BUDGET
- **Regime:** the harness suite at n = 1 000–5 000, uniform/clustered/grid/mixed, integer distances, fixed wall budget per instance
- **Priority:** gain 4 + match 3 + maturity 4 + cheap 5 + novelty 3 = 19; overhead 1 + difficulty 2 = 3; **19 − 3 = 16** (charter §8 formula; prioritizing for S2 — see "Dependency caution" below)

## Statement
At least one $O(n\log n)$ graph invariant of the committed candidate graph $W_c$ — (a) $\lambda_2(W_c)\cdot n$, (b) the number of bridges / the deletion distance to disconnection, (c) the sorted cut spectrum from a truncated Gomory–Hu or kernel cut, (d) the leverage-share $\sum_{e\in T}\mathrm{lev}(e)/(n-1)$ of the tour — predicts LKH's relative gap to the published optimum at a fixed budget across the harness suite better than $\log n$ alone: Spearman $\rho \ge 0.5$ on the 40-instance medium class, and it must be computable without the optimum.

## Mechanism
LKH's search is a candidate-graph search. Two instances of the same $n$ and density can differ in whether the candidate graph has to be traversed through bottlenecks: measured, the *tour-added* candidate graph on three Euclidean instances is 2-connected with 0 bridges and $\lambda_2 n \in \{11\,735, 35\,364, 70\,893\}$ — two orders of magnitude of spread on instances of *identical* construction. The claim is that this spread, not $n$, governs how many trials LKH wastes. [MEASURED for the spread; HYP for the predictive link]

## Dependency caution (read before spending CPU)
The charter forbids LKH timing runs in this block, so this hypothesis **cannot be tested in block 1**; it is ranked for block 2. Its priority above uses the same arithmetic as the other records, and the "gain 4" is conditional on a block-2 CPU grant. If S2 needs a cheaper block-1 signal, the substitution is: correlate the invariant with the *published* `nn_ratio` in `data/raw/tsplib/INDEX.json` as a weak proxy (no LKH needed) and report it as [MEASURED] with the proxy caveat.

## Prediction (pre-registered)
- Metric: for each instance, `gap = cost_at_budget / published_optimum − 1` at the harness' standard budget; and the invariant vector.
- Direction: Spearman $\rho(\text{invariant}, \text{gap}) \ge 0.5$, and out-of-sample (leave-one-family-out) $R^2$ of a 2-feature model (`invariant`, `log n`) ≥ 0.25.
- Comparison unit: per instance, both splits of the suite (dev, test), families reported separately.

## Falsification condition
$\rho < 0.3$ on the medium class, or a family-indicator alone (uniform/clustered/grid) explains everything (then the invariant is a family label in disguise, and S1's cheap features already cover it).

## Known blockers from Rounds 1–5
- `X5-A5-003` — 3-NN Laplacian energy is a *worse* predictor than edge count. *Different object and different target*: (i) graph is the committed candidate graph; (ii) quantity is $\lambda_2$ and the cut structure, not the Dirichlet energy of a tour-difference vector; (iii) target is LKH's gap, not a repair cost. The risk that this repeats it is real and is the first kill criterion.
- Round 4 ~30 geometric edge scores closed at seed noise (`research/features/F4-*`) — those are *edge* scores; this is an *instance* feature.

## Minimal experiment
| item | value |
|---|---|
| instances | 40 medium-class instances from `data/raw/tsplib/INDEX.json` (+ 10 generated for families) |
| control | family label + $\log n$ only; and the `nn_ratio` proxy already in INDEX.json |
| budget | one LKH run per instance at the harness' `budget_ladder(n)[1]`, 2 seeds |
| seeds | 2 |
| success threshold | as in "Prediction" |
| cost estimate | ~40 × 2 × 60 s ≈ 80 CPU-min; memory < 1 GB |
| artifact path | `tsp/routes/r6_b2/hardness/` |

## Expected payoff if true
Feeds `SELECT` (which solver/budget per instance) and `RESTART` (a hard-instance signal). A gap predictor with $\rho\ge0.5$ computed in $O(n\log n)$ is exactly what block 2's selector needs and what the suite currently lacks.

## Kill criteria
1. $\rho < 0.3$ on the medium class.
2. The invariant is constant within each family (family label in disguise).
3. The `nn_ratio` proxy (already published) has $\rho \ge 0.45$, i.e. the new invariant adds nothing over a number the suite already ships.

## Dependencies and links
Competes with nothing in B2; feeds S2's `CLASSIFY`/`SELECT` rows; needs S1's family labels to run the leave-one-family-out test.
