# L4-PF-001 — The turn price collapses in every "chord + deficiency" test, and the angle convention of L4-PR-001 §1

- **Type:** Lemma
- **Route:** PF
- **Owner:** route-pf (Round 4)
- **Date:** 2026-12-02
- **Status:** proved (items 1, 3, 4 elementary; item 2 is arithmetic + the
  convention correction of L4-PR-001 §1)
- **Strength:** complete proof
- **Provenance:** [ORIGINAL] prompted by route PR's L4-PR-001 / T4-PR-002; item 1
  is the observation that makes the assigned mechanism's literal form collapse
- **Review:** unreviewed
- **Dependencies:** [L4-PR-001](L4-PR-001-triangle-perimeter-bound.md),
  [T4-PR-002](../theorems/T4-PR-002-turn-deficiency-bound.md),
  [T4-PF-002](../theorems/T4-PF-002-sound-turn-filters-are-inert.md),
  [ALG4-PF-001](../algorithms/ALG4-PF-001-path-turn-filter.md)

## Statement

Let `i, j, k` be distinct planar points of a tour path, `a = |v_i v_j|`,
`c = |v_j v_k|`, `g = |v_i v_k|`, `δ = a + c − g`, and `θ` the angle between the
vectors `j→i` and `j→k` (the triangle's interior angle at `j`).

1. **(Collapse.)** `g + δ = a + c` identically. Consequently every predicate of
   the form `g + δ > Λ` is **identically** the two-leg-length predicate
   `a + c > Λ`: the chord `g` and with it *all* angular information cancels.
   A "chord + deficiency" filter can never be turn-aware; the angle enters only
   through `δ` alone, or through a ratio such as `δ/(a+c)`.
2. **(Convention, correcting L4-PR-001 §1.)** Put `R := π − θ`, the *bend* at
   `j`: `R = 0` iff the path goes straight through, `R = π` iff it doubles back.
   Then exactly
       `g² = a² + c² + 2ac·cos R`,   `δ = 4ac·sin²(R/2)/(a+c+g)`,
       `δ = κR²(1 + O(R²))`,         `κ = ac/(2(a+c))`.
   L4-PR-001 §1 prints `δ = 4ac·cos²(R/2)/(a+c+g)`. That is **false** in the
   `R` convention in which its own chord law and its §2 expansion hold: the two
   printed formulas of §1 are mutually inconsistent (one of them must use `θ`).
   The `sin²` form is the one consistent with §1's chord law, with §2
   (`δ ~ κ R²`) and with §3. *Route PR should append a Correction history; the
   error is cosmetic for their numbers (every δ they report was computed from
   `a + c − g`, not from the printed formula).*
3. **(The only sound threshold.)** If a tour `T'` of length `L'` contains the
   path `i–j–k`, then the remainder of `T'` is a Hamiltonian path from `k` back
   to `i`, so `L' ≥ a + c + g`. Hence `a + c + g > L_cur` is a **necessary**
   condition for the triple to be absent from every tour shorter than the
   incumbent `L_cur`: the predicate `a + c + g ≤ L_cur` is sound for any search
   that only accepts improving tours. (T4-PF-002 shows it is also inert.)
4. **(Identity scale.)** By T4-PR-002 §1, `Σ_i (g_i + δ_i) = 2L`, so the mean
   vertex contribution is **exactly** `2L/n` and the mean turn price is
   `Σδ/n = D·L/n`. A threshold `Λ = θ·2L/n` is therefore the identity's own
   scale — it asks "is this vertex's contribution above `θ` times the average?"
   No tuning is involved.

## Assumptions

Exact planar Euclidean geometry. The identity `g + δ = a + c` is pure algebra
and holds for *any* metric; items 2–3 use the Euclidean chord law and the
triangle inequality respectively.

## Motivation

The assigned mechanism — "skip a candidate pair (i,j) followed by j–k when
`|v_i v_k| + δ > Λ`" — is presented as a *geometric* filter whose O(1) test is
"exact in the tour-length algebra". Item 1 shows the test is exact but not
geometric: as written it is a test on the sum of two edge lengths, so any
implementation of the literal form is (provably) indistinguishable from a
leg-length filter. Item 2 fixes the angle convention so the turn-aware variant
(`δ > Λ`) is well defined. Item 3 identifies the only threshold that preserves
optimality; T4-PF-002 shows that threshold cannot fire.

## Derivation

**1.** `g + δ = g + (a + c − g) = a + c`. ∎

**2.** With `j` at the origin, `u = v_i`, `w = v_k`: `g² = |u−w|² =
a² + c² − 2ac·cos θ`, and `θ = π − R` gives `cos θ = −cos R`, i.e.
`g² = a² + c² + 2ac·cos R`. Then
`(a+c)² − g² = 2ac(1 − cos R) = 4ac·sin²(R/2)` and
`δ = (a+c) − g = ((a+c)² − g²)/(a+c+g) = 4ac·sin²(R/2)/(a+c+g)`. Expanding
`sin²(R/2) = R²/4 + O(R⁴)` and `a+c+g = 2(a+c) + O(R²)` gives
`δ = κR²(1+O(R²))`. ∎

**3.** `T'` minus the two edges `(i,j),(j,k)` is a Hamiltonian path from `k` to
`i` on the remaining `n − 1` vertices, whose length is at least the straight
distance `g`; hence `L' = a + c + |remainder| ≥ a + c + g`. ∎

**4.** Sum of item 1 over all vertices plus T4-PR-002 §1. ∎

## Evidence

`tsp/routes/r4_pf/convention.py` — all four combinations of (angle convention) ×
(chord law / deficit formula) on 2·10⁵ random triangles and on every vertex of
the reference tours of pr1002, a280, ch150, eil51, att532, d1291 (3,306
vertices): max absolute residual `9.3e-10` for (`+2ac cos R`, `sin²`) and
`2 507.5` for (`+2ac cos R`, `cos²`); the `−2ac cos R` chord law is off by
`7.06e6`. `tsp/routes/r4_pf/turn.py` reproduces T4-PR-002 §1 to `2.5e-9` on the
same tours (`2L − Σg − Σδ`), while the form `2L = Σg + 2Σδ` (as transcribed in
route PF's dispatch) is off by exactly `Σδ` (86 544 on pr1002) — i.e. the
dispatch's version is a factor-2 slip, the record's `L = ½Σg + ½Σδ` is right.

## Consequences for the programme

- Do not describe a `g + δ` test as geometric; to be turn-aware a filter must
  use `δ` (or `δ/(a+c)`, or `δ/κ`) alone. [PROVEN]
- The sound `a + c + g ≤ L` test is inert (T4-PF-002). [PROVEN]
- Any `θ·2L/n` threshold is a *distributional* statement about a tour
  (above-average vertex contribution), not an optimality-preserving one:
  its worst-case loss is unbounded, only a counting bound (Markov:
  `#{i : δ_i > θ·δ̄} ≤ n/θ`) survives. [PROVEN]
