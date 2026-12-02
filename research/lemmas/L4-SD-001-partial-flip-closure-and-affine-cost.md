# L4-SD-001 — Partial-flip closure and the affine assembly cost law

- **Type:** Lemma
- **Route:** SD (Round 4)
- **Owner:** route-sd
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved (elementary; complete proof below, nothing imported)
- **Provenance:** [ORIGINAL] the *subset*/E-set part; the total-gain identity for the
  full symmetric difference is L-MA-001(b) and is **not** re-claimed here
- **Review:** unreviewed (self-checked at runtime by `sd_x --esd` assertions)
- **Dependencies:** D4-SD-001, D-MA-001, L-MA-001

## Statement

Notation of D4-SD-001. Let `S, T ⊆ 2^Γ` be E-sets (`Γ` the set of AB-cycles of one
fixed decomposition of `D = P1 △ P2`).

1. **(closure)** For every `S`, `Φ(S)` is 2-regular on `V`: a disjoint union of
   cycles covering `V`. Its edge multiset is exactly
   `(A ∪ Sh) \ ⋃_{γ∈S} A(γ) ∪ ⋃_{γ∈S} B(γ)`, with no repeated edge.
2. **(affine cost law)** `c(Φ(S)) = c(P1) + Σ_{γ∈S} g(γ)`.
3. **(group structure)** `Φ(S ⊕ T) = Φ(S) △ Φ(T) △ E1` in the sense that
   `Φ(S ⊕ T) = E1 △ (⋃_{γ∈S} A(γ)∪B(γ)) △ (⋃_{γ∈T} A(γ)∪B(γ))`; equivalently
   applying `S` twice is the identity on `Φ`, so `{Φ(S)}` is a `GF(2)`-affine image
   of `2^Γ` and `|{Φ(S)}| ≤ 2^{ncyc}`.
4. **(assembly optimum is modular)** `argmin_S c(Φ(S)) = {γ : g(γ) < 0}` (up to
   zero-gain cycles), and `min_S c(Φ(S)) = c(P1) + Σ_γ min(0, g(γ))`.

## Proof

*Fact used (D4-SD-001, Fact D1).* For every `v`, `d_A(v) = d_B(v)`. Moreover, in a
fixed decomposition, every vertex `v` is incident with the same number of A-edges
and B-edges *of each cycle through it*: the walk alternates, so if it enters `v` on
an A-edge it leaves on a B-edge. Hence, for a cycle `γ` and `v ∈ γ`:
`|{e ∈ A(γ) : v ∈ e}| = |{e ∈ B(γ) : v ∈ e}| ∈ {0,1,2}` for `v` appearing once or
twice on `γ`.

(1) Start from `A ∪ Sh`; every `v` has degree 2. Flipping cycle `γ` deletes the
`A(γ)`-edges and inserts the `B(γ)`-edges. At each `v`, the number of deleted
incidences equals the number of inserted incidences (Fact), so the degree stays 2
at every step, hence after any subset. No edge is inserted twice: `B(γ) ∩ B(γ') = ∅`
for `γ ≠ γ'` (edge-disjointness of the decomposition), and `B ∩ (A ∪ Sh) = ∅` by
definition of `B`. Symmetrically no edge is deleted twice. Hence simple 2-regularity.

(2) Apply (1) edge by edge: the cost changes by `c(B(γ)) − c(A(γ)) = g(γ)` for each
`γ ∈ S`, and the deletions/insertions are disjoint across cycles, so the changes add.

(3) `Φ(S ⊕ T)`: an edge is deleted iff it is in `A(γ)` for an odd number of the two
sets, i.e. iff it is deleted by exactly one of `Φ(S)`, `Φ(T)` relative to `E1`. Both
`Φ(S)` and `Φ(T)` are `E1` with a set of A-edges swapped for the matching B-edges,
so the symmetric difference of the two swapped sets is the swap set of `S ⊕ T`.
Hence applying `S` twice returns `E1` (each `A`-edge restored, each `B`-edge
removed), which is the identity on `Φ`.

(4) By (2), `c(Φ(S))` is an affine function of the indicator vector `1_S` with
coefficients `g(γ)` and constant `c(P1)`. A separable affine function is minimised
coordinate-wise, so `1_S(γ) = 1` iff `g(γ) < 0` (ties arbitrary). ∎

## What this does and does not say

* It **does** justify the EAX "E-set" machinery as an exact `GF(2)`-affine family and
  gives an `O(ncyc)` formula for the assembly cost — the reason the whole crossover
  is `O(n)` and not `O(n²)`.
* It **does not** say anything about the tour cost: by (4) the assembly-optimal E-set
  is `S* = {g < 0}`, but the offspring is `R(Φ(S*))`, and `ρ(S*,R)` is unconstrained
  by this lemma. In the measured population (E4-SD-001) `S*` produces *worse* tours
  than `∅` because `ρ` exceeds `|Σ_{S*} g|`. This is the precise sense in which
  "minimise the intermediate solution" is the wrong objective, and it is why EAX
  implementations choose E-sets to keep `κ(S)` small (few subtours) instead.
* Consequence for the programme: the *gain* side of recombination is provably tiny
  for near-identical parents — `Σ_γ min(0,g(γ))` is `O(|A| · mean gain)`, and for two
  LKH elites on pr2392 (270 differing edges) it is 145, i.e. **380 ppm**. Any
  recombination mechanism must therefore be justified on the `ρ` side, not the `g`
  side. E4-SD-001 measures `ρ`.

## Verification

`sd_x.c` asserts (2) at runtime for every child (`SDX_ASSERT=1`): `inter == cA +
Σ_{selected} g` — 0 mismatches over ≥ 500 children on pr2392/fl1400/d1291, and
`Φ(all)` reproduces `c(P2)` exactly. An independent Python re-implementation
(route notebook, 2026-12-02) reproduced `ncyc`, `Σ g = c(P2) − c(P1)` and the
single-cycle flip cost to the unit on pr2392.
