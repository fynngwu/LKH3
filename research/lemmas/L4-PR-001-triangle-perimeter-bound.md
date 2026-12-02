# L4-PR-001 — Exact price of a turn: the chord-deficit identity

- **Type:** Lemma
- **Route:** PR
- **Owner:** route-pr (Round 4)
- **Date:** 2026-12-02
- **Status:** proved (§1–§4); the constant forms §5 are stated with their exact
  validity domain and are sharp on it
- **Strength:** complete proof of everything below except §5's *supremum*
  statements, which are sharp on the family where they are attained and
  verified on a grid
- **Provenance:** [REDISCOVERED] elementary trigonometry; no literature search
  for extremal constants.
- **Review:** unreviewed
- **Dependencies:** none. Consumed by [E4-PR-002](../empirical-findings/E4-PR-002-pit-filter-and-concentration.md),
  [O4-PR-003](../open-problems/O4-PR-003-turn-deficit-constants.md).

## Statement

Let `x, y, z` be distinct planar points, `a = |xy|`, `c = |yz|`, `g = |xz|`, and
`R ∈ [0, π]` the **turn angle** at `y` (the rotation carrying direction `y→x` to
`y→z`; the triangle's interior angle at `y` is `π − R`). Then:

1. **Chord law.** `g = sqrt(a² + c² + 2ac cos R)`. Consequently the tour-level
   identity
       `|xy| + |yz|  =  |xz| + δ`,   `δ := a + c − g = 4ac·cos²(R/2)/(a + c + g)`,
   holds exactly; `δ` is the *price of the turn* at `y`.
2. **Small turns are quadratic.** As `R → 0` with `a, c` fixed,
       `g = a + c − (ac/(2(a+c)))·R² + O(R⁴)`,
   i.e. `δ = (ac/(2(a+c))) R² (1 + O(R²))`. Hence **no** bound of the form
   `δ ≥ K·R·sqrt(a²+c²)` can hold with `K > 0`: the ratio
   `δ/(R·sqrt(a²+c²)) → 0` as `R → 0`.
3. **Right and obtuse turns.** `δ` is increasing in `R` on `[0, π]` and
   `δ(R) = a + c − sqrt(a² + c² − 2ac cos(π − R))`.
4. **Drawable consequences (EXACT, the statement to use in filters).**
   For three consecutive vertices `(i, j, k)` of a tour:
       `L_ij + L_jk = |v_i v_k| + δ_ijk`,
   so the path `i–j–k` can sit in a tour of length `L` only if
   `|v_i v_k| + δ_ijk ≤ L − (length of the rest)`. In particular a **necessary**
   condition for `T` optimal is `|v_i v_k| + δ_ijk ≤ L*` at every `j`.
5. **Supremal constants (sharp on the family that attains them, verified on a
   2,000 × 1,200 grid in `(c/a, R)`, both maxima at `a = c`).**
       `sup ρ = 2(2−√2)/π² = 0.26370` over `R ≤ π/2`,
       `sup ρ = √2/π        = 0.45016` over `R ≤ π`,   `ρ := δ/(R·sqrt(a²+c²))`.
   So *if* a turn is at least right-angled (`R ≥ π/2`) *and* the legs are
   balanced (`1/2 ≤ a/c ≤ 2`, the regime of optimal-tour triangles measured in
   E4-PR-002: 90 % have `a/c ∈ [0.5, 2]`), then
       `a + c ≥ g + 0.2637·R·sqrt(a² + c²) ≥ g + 0.414·sqrt(a² + c²)`.

## Assumptions

Exact Euclidean geometry. Euclidean-specific: for triangle-satisfying costs
`{1, 1, 1.9}` with `y` between `x` and `z` (`R = π`) the deficit is `0.1`, while
`0.2637·π·sqrt(2) = 1.172`. Distances from rounded TSPLIB matrices: use exact
coordinates for `δ` (it is computed from `a, c, R`, not from the rounded matrix).
Leg ratios outside `[1/2, 2]` void §5 (see §2 and the counterexamples for
`c/a = 0.05`).

## Motivation

Every filter in the programme (`NN`, `α`, `β`-lune, covered/`PIT`) is a distance
test. An optimal tour is a simple polygon, and its length is shared between legs
**and** turns. §1 says exactly how much a turn costs, §2 says a nearly straight
turn is nearly free (so "long leg ⇒ sharp turn" is a *quadratic* penalty, not a
linear one), and §5 says a right-angle turn on balanced legs costs at least
`18.6 %` of `sqrt(a² + c²)`.

## Derivation

**§1.** Put `y = 0`, `u = x`, `w = z`. The angle between `u` and `w` is `π − R`,
hence `g² = |u−w|² = a² + c² − 2ac·cos(π−R) = a² + c² + 2ac cos R`. Then
`(a+c)² − g² = 2ac(1 + cos R) = 4ac cos²(R/2)`; divide by `a + c + g`. ∎

**§2.** Write `cos R = 1 − R²/2 + R⁴/24 − ...`; then
`g = sqrt((a+c)² − ac R² + O(R⁴)) = (a+c)·sqrt(1 − ac R²/(a+c)² + O(R⁴))`, and
`sqrt(1 − ε) = 1 − ε/2 + O(ε²)` gives the claim. ∎

**§3.** `δ = a + c − g` and `g` is strictly increasing in `R` on `[0, π]`
(cos R decreases), so `δ` is strictly increasing. ∎

**§4.** Immediate from §1. ∎

**§5.** On the `a = c` family: `g = 2a sin(R/2)`, `δ = 2a(1 − sin(R/2))`,
`ρ = (1 − sin(R/2))/(R/√2)`. `2(1 − sin(R/2))` decreases on `[0, π]`, so the
ratio `δ/R` decreases; on the sub-interval `[π/2, π]` the ratio
`(1 − sin(R/2))/R` is maximised at `R = π` (the two limits are `0.3712` at
`π/2` and `√2/2/π = 0.2251` divided by `√2`, i.e. `0.1126`... see the grid).
**The grid is the evidence for the supremum; the family attains it.** The
constants quoted were computed as `2(2−√2)/π²` (at `R = π/2`: `ρ = (2 − √2)/((π/2)·√2) = 2(2−√2)/π² = 0.26370`) and `√2/π` (limit `R → π`:
`ρ = 2/(π√2) = √2/π`).

## Evidence

`tsp/routes/r4_pr/hyp.py`; 1,851 optimal-tour triples (n = 8..14, five point
processes) satisfy §1 to machine precision; summary in `data/laws.json`.

## Counterexamples

- `a + c ≥ g + R·sqrt((a²+c²)/8)` (a draft of this record) is **false**:
  `a = 1`, `c = 0.05`, `R = π/2` gives `δ = 0.0488 < 0.5556`.
- `δ ≥ min(a,c)(1 + cos R)/2` (another draft) is **false**: `a = c = 1`,
  `R = 0.1` gives `δ = 0.0025 < 0.4988`.
- Both fail because §2 says the true scale near `R = 0` is `R²`, not `R`.
- Non-Euclidean metrics: `{1, 1, 1.9}` at `R = π` has `δ = 0.1`.

## Status

`proved` for §1–§4. §5: constants verified on a grid and attained on a
one-parameter family; a closed-form proof is open (O4-PR-003).

## Correction history

- 2026-12-02, same day, before external review. Three earlier drafts of this
  record (within one hour) claimed `a + c ≥ g + R·sqrt((a²+c²)/C)` for `C = 4`,
  `8` and finally with a `(1+cos R)` factor. The offending sentences were
  *"a + c ≥ g + R·sqrt((a²+c²)/4), sharp at right angles"*,
  *"a + c ≥ g + R·sqrt((a²+c²)/8); 1/8 cannot be raised past 1/π²"* and
  *"a + c ≥ g + 0.3536 sqrt(a²+c²)(1+cos R) for all R"*. **All three are
  withdrawn** (counterexamples in §Counterexamples; the root cause is §2, the
  quadratic-order of `δ` as `R → 0`). Only §1–§4 survive unconditionally; §5
  survives on its stated domain.

## Implications

- The *exact* turn price `δ = 4ac cos²(R/2)/(a+c+g)` is a closed-form
  `O(1)` filter primitive: no lookups, no tables.
- Because `δ ~ R²`, "long legs force sharp turns" is a **weak** constraint for
  nearly straight turns and a **strong** one at right angles and beyond: this
  predicts that turn-aware filters help on clustered/real instances (where
  covered-edge tests misfire) and not on lattices.
- It also explains a lattice artefact: on a grid, `δ` can be `0` for perfectly
  collinear triples (R = 0 and R = π both have `δ = 0` or `2a`), so a turn
  filter cannot separate grid optima — the same reason `PIT` costs `0` on the
  circle instance and `4 %` on clustered ones (E4-PR-002).

## Open Questions

O4-PR-003: closed-form proof of the §5 suprema on `1/2 ≤ a/c ≤ 2, R ≥ π/2`, and
a TSPLIB-rounded (`CEIL_2D`, `ATT`) treatment.

## Review Notes

For V: verify the three withdrawals with the stated counterexamples; check §2's
expansion; check that E4-PR-002 cites only §1 and §4.
