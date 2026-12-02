# ALG4-AT-001 — Shapley-guided coalition evolution (attribution as a search objective)

- **Type:** Algorithm (proposed; **not run** in Round 4 — benchmark cap)
- **Route:** AT
- **Owner:** at
- **Date:** 2026-12-02
- **Status:** HYPOTHESIS (design only; no equal-budget result)
- **Provenance:** [ORIGINAL] built on D4-AT-001 + E4-AT-001
- **Review:** unreviewed
- **Dependencies:** D4-AT-001, T4-AT-001, E4-AT-001, ALG4-DU-001

## Motivation (measured, E4-AT-001)

At 2 s on dev the additive main-effects model explains only 29.5 % of the
between-configuration variance, and the between-configuration SD is 1321 ppm while
the reproducibility floor per cell is ~140 ppm. Two consequences for any automatic
algorithm search over components:

1. one-factor-at-a-time hill climbing cannot work — the loss surface is 71 %
   interaction;
2. a plain evolutionary search over the 2^m space spends most of its budget
   re-measuring coalitions whose effects the attribution has already priced.

## Algorithm

State: a population `P ⊆ 2^N` of coalitions, each scored on a *fixed paired* cell
set `X` (same instances, same seeds), so that all comparisons are paired and
interleaved. Budget: `Q` game evaluations per generation.

1. **Initialise** `P` with `∅`, `N`, and `m` single-component coalitions
   (`m+2` evaluations).
2. **Attribute.** Estimate `φ_i` (and, at `m ≤ 8`, compute it exactly from the
   generation's coalitions if they cover the lattice; otherwise stratified
   sampling, T4-AT-001 Cor. 3). Cost is charged to the generation.
3. **Select.** Keep the top `k` coalitions by `v`.
4. **Mutate with attribution weights.** For each survivor, produce one child by
   toggling a single component `i` sampled with probability
   `p_i ∝ |φ_i| / c_i`, where `c_i` is the *research cost* of changing component
   `i` (number of runs, or an a-priori engineering weight). Toggling a component
   with `|φ_i| ≈ 0` is a wasted evaluation and is avoided by construction.
5. **Crossover.** Children also take the union or intersection (at random) of two
   survivors — this is the only operator that can exploit the interaction
   structure that step 4 cannot see.
6. **Stop** after `G` generations or when `v(N)` is within the reproducibility
   floor of the best coalition for two consecutive generations.

## Why this is the honest translation of the attribution into an objective

* `Σ_i φ_i = v(N) − v(∅)` is a *difference of two game values*, so any linear
  weighting `Σ w_i φ_i` is itself just a re-weighted `v` — it is not a new
  objective for a single configuration. What attribution buys is **allocation**:
  `|φ_i|/c_i` says where the next evaluation (and the next mechanism) should go,
  and the residual `v − v̂_additive` says whether the search must be combinatorial
  (it is, here: 71 %).
* Because the mutation weights are re-estimated from the same paired cells that
  score the population, the estimator noise does not inflate the search: a noisy
  `φ_i` only perturbs a sampling probability, and the paired scoring keeps the
  acceptance test clean.

## Pre-registered prediction (for whoever runs it)

On dev at 2 s with `Q = 64` evaluations per generation, `G = 3` generations reach a
coalition with `v ≥ v(N)` and within 300 ppm of the best coalition found by the
exhaustive 2^6 factorial (measured best: CAND+MOVE+PATCH, 82 ppm gap) while using
≤ 40 % of the 384 runs the exhaustive design needs. Falsified if 3 generations
(192 runs) do not beat the default coalition by ≥ 1000 ppm on the paired cells, or
if the best coalition exceeds 1000 ppm gap.

## Why it was not run here

The 60 min benchmark cap was consumed by the two attribution passes (21 min
exhaustive at 2 s, 22 min sampled at 10 s) plus calibration. Running three
generations would need ~200 further runs (~7 min at 2 s); that is the first thing
to do in the next block.
