# D4-DU-001 — Price systems, the α-ordering, and what a local surrogate can mean

- **Type:** Definition
- **Route:** R4-DU
- **Owner:** du lab
- **Date:** 2026-12-02
- **Status:** accepted (definitions; no proof obligations except consistency)
- **Strength:** definition
- **Provenance:** [REDISCOVERED]; notation chosen to keep LKH's `Pi` (`π`), the
  rooted 1-tree bound `L_v(π)` (D-ME-001) and the candidate-ordering object
  distinct.
- **Review:** unreviewed
- **Dependencies:** [D-ME-001](../../definitions/D-ME-001.md),
  [L-ME-003](../../lemmas/L-ME-003-dense-lkh-chosen-root-alpha.md).

## Statement

Let `K_n` complete undirected, `c` integer costs (`n ≥ 3`).

**(D1) Price field and gauge.** A price field is `π ∈ ℝ^n`.  The transformed
cost is `r^π_{ij} = c_{ij} + π_i + π_j`.  Two price fields are *gauge equivalent*
if they differ by an additive constant `λ·1`; by L4-DU-001(3) every α and every
`L_v` is exactly gauge invariant, so all statements are made on the quotient.

**(D2) Two dual programmes.** Write `H` for the Hamiltonian-cycle polytope
(SEC), `Y` for the vertex-price vector.
- **1-tree dual (LKH's ascent):** the maximum of
  `L_v(π) = min_{T v-rooted 1-tree} Σ_{T} r^π − 2Σπ` coincides with the
  Held–Karp bound.
- **Anti-1-tree / assignment dual (`y`-system):** given prices `y` and a
  Hamiltonian cycle `z` with `z(v)` the successor of `v`, define
  `Φ_z(y) = Σ_v [ r_{v,z(v)} − y_v ]`.
  *Closure function* `Φ(y) = min_{z ∈ H} Φ_z(y)` (a minimum over Hamiltonian
  cycles, not a relaxation: it uses only the assignment structure of `z`).
  `y` is *valid* iff `Φ(y) ≥ 0`.  The root `v0` is free (`y_{v0} := 0`).

**(D3) α vs. the assignment dual.** For a tree `S` under `r^π`, the holding-forest
α of L4-DU-001 and the assignment residual `r^y` are different objects: α is the
leaf weight over a *tree path maximum*, `r^y` is an *edge residual* over a
*cycle cover*.  α is a level-1 (max–plus over a tree) quantity; `r^y` is level-0
(modular).  The Round-4 question "cheaper α" is therefore really the question
"which price system can be maintained in `O(nk)` and produces a candidate
ordering?", and both systems answer it differently.

**(D4) Local (per-move) surrogate.** Fix an incumbent tour `T`, its cycle cover
`z_T`, and a kernel `p ⊂ E` of allowed edges (`|p(v)| = k` per vertex).  Let
`T' = T ⊕ Δ` be the tour obtained by applying a `k`-opt move `Δ` (a set of
`s ≥ 2` removed edges and `s` inserted edges).  A *local surrogate* is a pair
`(L, δ)` where `L: E → ℝ` is a candidate score and `δ` is a declared quantity.
`(L, δ)` is
  - **correct** on `Δ` if `L` orders `Δ`'s inserted edges exactly as the true
    score does on those edges;
  - **sound* at `Δ` if `δ(Δ) ≤ c(T') − c(T)` for every completion of every
    prefix of `Δ` (the bound is never exceeded by the realised cost change);
  - **α-agreeing** on `Δ` if `L` restricted to `Δ` equals α computed at the
    prices `π` of the parent solution.
A local surrogate *cannot* be an α certificate for the full instance: α is
defined by a global spanning tree and the full price field; a surrogate that only
reads the `O(k²)` neighbourhood of `Δ` can only claim the "correct on `Δ`"
property, and even that only relative to a *declared* score (`L4-DU-002` proves
the assignment residual is computable in `O(k)` per move once `y` exists; it is a
*residual*, not α).

## Assumptions

Integers in the code paths, reals in the statements; ties allowed and broken
arbitrarily (statements compare fixed numbers).

## Derivation / consistency

(D2)'s `Φ` is a minimum over a finite set of Hamiltonian cycles, hence attained;
validity `Φ(y) ≥ 0` is exactly feasibility of the LP dual of the assignment
relaxation restricted to Hamiltonian `z` (the degree constraints at `v`: no two
successors equal), and `Φ_z(y) = Σ r_{v,z(v)} − Σ y_v` differs from the
assignment residual by the gauge `Σ y_v` that cancels between two cycles.  See
L4-DU-002 for the exact statement and the per-move update.

## Evidence

Used by L4-DU-001, L4-DU-002, E4-DU-001..003.

## Implications

The Round-4 Lead question ("can α be obtained at quadrant cost?") decomposes into
(a) does any *cheap* price system exist whose ordering matches LKH's list
(E4-DU-001: distance rank matches *better* than the dual), and (b) is there a
sound per-move bound (L4-DU-002 / MF-04).

## Open Questions

A formulation of "α-agreeing" that is achievable at all: by T4-DU-001(3) the
tree-path maximum cannot be produced by a modular score, so α-agreement from an
`O(nk)` computation requires carrying a tree.
