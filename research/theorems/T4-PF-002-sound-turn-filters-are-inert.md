# T4-PF-002 — Every optimality-preserving turn filter is inert at practical n

- **Type:** Theorem
- **Route:** PF
- **Owner:** route-pf (Round 4)
- **Date:** 2026-12-02
- **Status:** proved (§1–§2); §3 is the measured margin
- **Strength:** complete proof of §1, elementary
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** [L4-PF-001](../lemmas/L4-PF-001-turn-price-collapse-and-angle-convention.md),
  [T4-PR-002](T4-PR-002-turn-deficiency-bound.md),
  [E4-PR-002](../empirical-findings/E4-PR-002-pit-filter-and-concentration.md)
  (concentration `C`), [ALG4-PF-001](../algorithms/ALG4-PF-001-path-turn-filter.md)

## Statement

Let `T` be a tour on `n ≥ 4` distinct planar points with length `L`, and let
`C = max_e |e| / (L/n)` be its concentration (E4-PR-002). For every vertex,
with `a_i, c_i, g_i` as in L4-PF-001:

1. **(Hard bound.)** `a_i + c_i + g_i ≤ 3·max_e |e| ≤ 3C·L/n`.
2. **(Inertness.)** By L4-PF-001 §3 the only optimality-preserving threshold for
   a predicate on `a+c+g` is `L_cur` (the incumbent length). By §1 such a
   predicate can fire only if `3C·L/n > L`, i.e. **only if `n < 3C`**. Hence for
   every instance with `n ≥ 3C` the sound turn filter rejects nothing, whatever
   the instance, the tour or the k-opt site.
3. **(Measured margin.)** On the six reference tours below, `n/(3C)` is
   8.7 – 40.1, and the largest triple actually observed as a fraction of `L` is
   0.027 – 0.124: the sound threshold is missed by a factor 8 – 37.
4. **(Consequence.)** Every implementable turn filter is *heuristic*: to have
   teeth its threshold must be `Λ = θ·2L/n` (or `θ·D·L/n`), trading soundness
   for a firing rate. No threshold in `(3C/n·L, L)` is both sound and ever
   active; the gap is exactly the factor `n/(3C)`.

## Assumptions

Planar Euclidean geometry (triangle inequality per vertex); `C` as defined in
E4-PR-002; `n ≥ 4`.

## Motivation

The assigned mechanism asks for a filter that is "exact in the tour-length
algebra". L4-PF-001 §3 exhibits the unique threshold at which that claim is
true (`a+c+g ≤ L`). This theorem closes the direction honestly: the exact form
is provably empty, so any *active* filter must be declared heuristic with a
bounded-only-by-counting loss. It also explains the engine measurement in
E4-PF-001 (0 rejections in 3.1·10⁶ extension tests for the sound arm).

## Derivation

**1.** `g_i = |v_{i−1} v_{i+1}| ≤ max_e |e|`, likewise `a_i, c_i`; `max_e |e| =
C·L/n` by definition of `C`. ∎

**2.** Immediate from §1 and L4-PF-001 §3: the sound predicate is
`a + c + g > L_cur`, and §1 gives `a + c + g ≤ 3C·L/n`, so a firing requires
`3C·L/n > L_cur`; with `L_cur ≈ L` this needs `3C > n`. ∎

**3.** Measured (`tsp/routes/r4_pf/data/identity_check.json`,
`filter_grid.json`):

| instance | n | C | n/(3C) | max(a+c+g)/L | sound-filter fires |
|---|---:|---:|---:|---:|---|
| eil51 | 51 | 1.956 | 8.7 | 0.1241 | no |
| ch150 | 150 | 2.658 | 18.8 | 0.0615 | no |
| a280 | 280 | 2.330 | 40.1 | 0.0309 | no |
| att532 | 532 | — | — | 0.0262 | no |
| pr1002 | 1002 | 9.355 | 35.7 | 0.0269 | no |
| d1291 | 1291 | — | — | 0.0552 | no |

(Engine confirmation: 0 rejections in 109 687 + 3 006 012 level-1/2 extension
tests on pr1002 and d1291, `R4_TURN_MODE=3`, E4-PF-001.)

## Consequences

- The "sound path filter" branch of route PF's charter is closed by proof, not
  by experiment. The surviving branch is the heuristic `θ·2L/n` filter, whose
  loss is **unbounded in the worst case** and for which only the counting bound
  `#{i : δ_i > θ·δ̄} ≤ n/θ` (Markov) holds. [PROVEN]
- Because `g + δ ≡ a + c` (L4-PF-001 §1), the heuristic `θ·2L/n` form in mode 1
  is a *leg-length* filter; only the `δ` form (mode 2) carries angular
  information. [PROVEN]
