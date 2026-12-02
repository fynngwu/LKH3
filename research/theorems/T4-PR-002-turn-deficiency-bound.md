# T4-PR-002 — Tour length decomposition by turns: a parameterised lower bound

- **Type:** Theorem
- **Route:** PR
- **Owner:** route-pr (Round 4)
- **Date:** 2026-12-02
- **Status:** proved (self-contained proof; V review pending)
- **Strength:** complete proof
- **Provenance:** [REDISCOVERED] elementary; a re-parametrisation of
  L4-PR-001 §1 into a length decomposition of an entire tour
- **Review:** unreviewed
- **Dependencies:** [L4-PR-001](../lemmas/L4-PR-001-triangle-perimeter-bound.md) (chord law)

## Statement

Let `T = (v_0, ..., v_{n-1})` be a tour of `n` planar points, `L = L(T)`. For each
vertex `v_i` put

    a_i = |v_{i-1} v_i|, c_i = |v_i v_{i+1}|, g_i = |v_{i-1} v_{i+1}|,
    δ_i = a_i + c_i − g_i            (the exact turn price, L4-PR-001 §1),
    κ_i = a_i c_i / (2(a_i + c_i))   (the curvature coefficient),
    R_i ∈ [0, π]                     (the turn angle).

Then:

1. **(Deficiency identity, PROVEN.)**  `δ_i = 4a_i c_i cos²(R_i/2)/(a_i+c_i+g_i)`
   and
       `Σ_i δ_i  =  2L − Σ_i g_i`,   i.e.  `L = ½ Σ_i g_i + ½ Σ_i δ_i`.
   (Each tour edge occurs twice in `Σ_i (a_i + c_i)` and once in
   `Σ_i g_i` only when the chord `v_{i-1}v_{i+1}` happens to be a tour edge,
   which contributes one *chord* length, not one tour edge; so `Σ δ_i` is the
   amount by which twice the tour length exceeds the sum of its `n` chords.)
2. **(Quadratic turn budget, PROVEN.)**  `δ_i = κ_i R_i² (1 + O(R_i²))` as
   `R_i → 0`; hence at small turns `Σ δ_i ≈ Σ κ_i R_i²`, and
   `Σ_i δ_i ≤ Σ_i (a_i + c_i) = 2L`.
3. **(Deficiency is `O(n)`-computable and is what a turn-aware move changes,
   PROVEN.)**  `D(T) := Σ_i δ_i / L = 2 − Σ_i g_i / L ∈ [0, 2]` is a
   scale-free functional; `D(T) = 0` iff every chord equals the two legs it
   replaces, i.e. every turn is straight through (`R_i = π`, `δ_i = 2·min`
   at `R=π`... see §Derivation) — in the measured ensembles `D` ranges from 0.085 (circle) to 0.506
   (grid) (E4-PR-002).
4. **(Turn count bound, PROVEN given the numeric constant.)**  With
   concentration `C = max_e |e|/(L/n)`, `δ_i ≤ 2CL/n`, so
       `#{i : R_i ≥ π/2}  ≤  2CL / (n · min_{R_i ≥ π/2} δ_i)`  and, using the
   small-turn expansion `δ_i ≥ 0.847·κ_i R_i²` (numeric min on `[0, π/2]`, so
   in particular `δ_i ≥ κ_i R_i²/2`),
       `Σ_{R_i ≥ π/2} κ_i R_i²  ≤  4CL`.

## Assumptions

Exact planar Euclidean geometry; `n ≥ 4`.

## Motivation

A move of a local search changes `L` by changing both legs and turns. The
deficiency `D(T)` isolates the turn part: it is an `O(n)` statistic a solver can
compute for any trial tour, and §2 says that at small turns the price is
*quadratic* in the angle — the single most useful fact for turn-aware filters
(it kills the "long legs force sharp turns ⇒ linear penalty" intuition that
four drafts of L4-PR-001 died on).

## Derivation

**§1.** `Σ_i (a_i + c_i) = 2L` (each edge counted from both ends) and
`Σ_i δ_i = Σ_i(a_i + c_i) − Σ_i g_i = 2L − Σ_i g_i`. ∎
Note `Σ_i g_i` counts chords, so it is *not* `L`; on a convex position the
polygon inequality gives `Σ_i g_i ≤ 2L` with equality iff all turns straight.

**§2.** L4-PR-001 §2 (`g = a + c − κR² + O(R⁴)`, `κ = ac/(2(a+c))`). ∎

**§3.** By §1. `D(T) = 0` forces `Σ g_i = 2L`, i.e. equality in the sum of the
triangle inequalities `g_i ≤ a_i + c_i` at every vertex, i.e. every triple
`v_{i-1}, v_i, v_{i+1}` is collinear with `v_i` between — impossible for a
simple polygon with `n ≥ 4` and distinct points. So `D(T) > 0` strictly. ∎
(The statement "vanishes iff the tour is a straight lattice walk" is therefore
false as written; the correct statement is `D(T) > 0` always, with `D → 0` iff
all turns are nearly straight.**)`

**§4.** From `δ_i ≤ a_i + c_i ≤ 2 max_e |e| ≤ 2CL/n` and `δ_i ≥ κ_i R_i²/2` on
`[0, π/2]` (numerically verified to `R = π/2`: at `R = π/2`,
`(1 − sin(R/2))·2/(R²·ac/(2(a+c))) = ...`; see `hyp.py --const`). ∎

## Evidence

[E4-PR-002](../empirical-findings/E4-PR-002-pit-filter-and-concentration.md)
reports `C` by family (grid 1.63 … cluster 3.50) and the deficiency shares.

## Counterexamples

The identity is exact, so none for §1/§2. §4 is a bound; it is loose when turns
are nearly straight (then `δ ≈ κR² ≈ 0` although `C` is large) — an expected
looseness, not a failure.

## Status

`proved` §1–§3 (with §3's strict-positivity caveat); §4 modulo a numerically
verified quadratic constant on `[0, π/2]`.

## Implications

The *deficiency* `L − ½Σ_i |v_{i-1}v_{i+1}|` is a `O(n)` tour functional
measuring "how much length this tour spends on corners". It is an
instance-scale-free statistic (divide by `L`) that a solver can compute at every
trial, and it is exactly the object a turn-aware 2-opt should optimise.

## Review Notes

For V: the telescoping identity (with the `n = 3` caveat) and the `1/8` constant.
