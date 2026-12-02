# E-MF-006 — Information distance vs cost distance: is the elite set an information cluster? (EXT1-06 iv, final part)

> **Round 3 disposition (2026-12-02):** Use [L-MF-001](<../lemmas/L-MF-001-occupation-entropy-and-overlap.md>) and [E-MF-008](<../empirical-findings/E-MF-008-heldout-score-and-gain-reaudit.md>) for corrected null and retained edge-set counts. The old rank results and cross-cell singleton interpretation below are withdrawn.

- **Type:** Empirical Finding
- **Route:** M-F
- **Owner:** route-mf
- **Date:** 2026-12-01
- **Status:** numerically-supported (file-pair edge defects only; old rank inference withdrawn)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] measurements on M-C's exact landscapes and M-F's LKH cells
- **Review:** unreviewed
- **Dependencies:** D-MF-004(d) (defect/information distance), E-MF-003, E-MF-004, E-MC-003, D-MD-* (exhaustive 2-opt engine)

## Statement

**Information distance** between tours (D-MF-004(d)): `d_inf(a,b) = |a Δ b|/2 =
n − |a ∩ b|` (edges of a missing from b). Two random tours have expected
`d_inf = n − 2(n−1)/n ≈ n − 2`; tours *far* apart in solution space are
`d_inf`-large.

1. **The optimal set is an information cluster, but not a point.** Where the
   optimal set is a genuine many-tour set, its members are close to each other
   relative to the null: 3×3 grid/tie_rich patch (m = 8, n = 9): mean within-OPT
   `d_inf = 2.71` = 37.6 % of the null (7.22); n = 11 patch (m = 9): 3.17 vs 9.18
   (34.5 %); clustered n = 9 (m = 4): 3.33 vs 7.22 (46.2 %). So the optima are
   a cluster of radius ≈ 3 edges — but a cluster that *spans* 2–3 different
   12-edge tours, not a single tour.
2. **LKH's delivered elites are information-collapsed.** All 9 u1k tours and all
   24 c1k tours delivered by the fixed-T runs are **edge-identical** (`d_inf = 0`
   for every pair); the 17 pr2392 tours collapse to a cluster of `d_inf` ≤ 40
   (mean 27.5) among 2392 — 1.2 % of the random-tour null. Cost distance is 0 in
   all three cells (they all reach the same cost). So at these budgets the elite
   set is a *single information state*, not a diverse population: N_eff = 1 is a
   measured fact, not an artefact (contrast E-MF-004, which shows N_eff is a
   *bounded* proxy — here the bound is active because the ensemble is singular).
3. **Cost distance and information distance are only loosely coupled at small n.**
   Over the best local optima of exhaustive n ≤ 9 landscapes (7 instances that
   have ≥ 3 attractors *and* variation in `d_inf`), Spearman(d_inf, relative
   cost distance) has median **+0.50** (5/7 positive, range −0.14 … +1.00).
   Direction: models that are farther apart in edges tend to differ more in cost,
   but the relation is weak and has literal counterexamples (uniform n = 9,
   seed 11: ρ = −0.14; clustered n = 9, seed 9: ρ = −0.03). A zero-cost tie at
   ρ computed on several instances also shows the opposite: on grid/tie_rich
   patches all m optima are at cost distance 0 while `d_inf` varies over 2–4, so
   **cost distance cannot resolve differences that information distance sees.**

## Assumptions

Edge-set representation of tours (undirected); `n ≤ 9` for the exhaustive part
(2-opt best-improvement landscapes, strictly descending, M-D's engine);
generated small instances taken from M-C's family generators (integer-quantised
coordinates) — not from LKH. LKH elites are the delivered tours of the E-MF-003
cells; cost distance 0 there, so only `d_inf` is informative.

## Motivation

EXT1-06(iv) asks whether the elite set is an *information* cluster and whether
information distance is a better coordinate than cost distance. Part 3 answers
the second half: at small n cost distance is a weak proxy for information
distance, and it is blind inside a tie class.

## Evidence

Code `tsp/routes/mf_info/src/info_distance.py` (part A: exact optimal sets and
exhaustive landscapes; part B: LKH elites from `data/tours/**`); output
`tsp/routes/mf_info/data/info_distance.json`.
Landscape rows: uniform/clustered, n ∈ {8,9}, seeds 1–12, convex/circle/grid/
tie_rich n ∈ {8,9}, seeds 1–3.

| landscape | n | seed | #2-opt attractors | distinct d_inf | Spearman(d_inf, d_cost) |
|---|---:|---:|---:|---:|---:|
| uniform | 9 | 2 | 5 | 3 | +0.59 |
| uniform | 8 | 3 | 3 | 2 | +1.00 |
| uniform | 9 | 9 | 3 | 2 | +0.50 |
| uniform | 9 | 11 | 4 | 2 | −0.14 |
| clustered | 9 | 3 | 4 | 3 | +0.77 |
| clustered | 9 | 5 | 3 | 2 | +0.50 |
| clustered | 9 | 9 | 4 | 2 | −0.03 |
| grid / tie_rich | 9 | 1–3 | 8 | 2 | undefined (all optima at d_cost = 0, d_inf ∈ {2,4}) |

## Counterexamples

Uniform n = 9 seed 11 and clustered n = 9 seed 9 are counterexamples to "farther
in edges ⇒ farther in cost" (ρ ≤ 0). Grid/tie_rich: identical cost, different
information distance.

## Status

numerically-supported 2026-12-01; scope n ≤ 9 exhaustive + 3 LKH cells at
T = 1000–2392. Any statement about n ≥ 1000 landscapes is out of scope.

## Dependencies

D-MF-004, E-MF-003, E-MF-004, E-MC-003, M-D exhaustive engine.

## Implications

* Elite-set diversity at these budgets is exactly zero in information terms:
  any recombination mechanism has nothing to recombine on the measured cells.
  This sharpens C-MF-002: its "N_eff ≪ K" is driven by actual tour identity,
  not only by the proxy's boundedness.
* Inside a tie class, cost distance is the wrong metric; `d_inf` (or the number
  of symmetric-difference components) is the only coordinate that separates the
  optima. This matches E-MF-004's "gap per uncertain edge" picture.

## Open Questions

1. Is the +0.5 median Spearman a small-n artefact? (n ≤ 9 landscapes have 2–5
   attractors; n = 10–12 would need a different local-optimum engine.)
2. Do the pr2392 tours' `d_inf ≤ 40` cluster and the 3×3 patch's `d_inf = 2–4`
   cluster sit on one scaling law `d_inf_cluster ~ n^γ`? (3×3: 2.7/9; pr2392:
   27.5/2392 ≈ 0.011 n — the small-n value is 0.3 n, so no simple proportionality.)

## Review Notes

—

## Correction history

- **2026-12-02.** “d_inf = n − 2(n−1)/n” had the wrong iid null; use `n−2n/(n−1)` (and condition on different tours when using that estimand). “the elite set is a single information state” is false in pr2392: u1k 1/9, c1k 1/24, and pr2392 16/17 distinct edge sets/files, pooled tags and no population claim. “Spearman … median +0.50” and sign claims are invalid as tie-aware rank results (double argsort breaks ties). Use [L-MF-001](<../lemmas/L-MF-001-occupation-entropy-and-overlap.md>) and [E-MF-008](<../empirical-findings/E-MF-008-heldout-score-and-gain-reaudit.md>); keep rounded exact optima and float-cost landscape descent conventions separate.
