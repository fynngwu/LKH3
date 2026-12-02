# D4-SD-001 — AB-cycle assembly, E-set, subtour count, repair overhead

- **Type:** Definition
- **Route:** SD (solver design, Round 4)
- **Owner:** route-sd
- **Date:** 2026-12-02
- **Status:** definition (no truth value)
- **Strength:** n/a
- **Provenance:** [ORIGINAL] names for the objects used by L4-SD-001/002, X4-SD-001 and `tsp/routes/r4_sd/src/sd_x.c`
- **Review:** —
- **Dependencies:** D-MA-001 (alternating-cycle decomposition), L-MA-001 (gain identity)

## Motivation

Edge-assembly crossover (EAX, Nagata–Kobayashi) is described in the literature in
implementation terms. Rounds 1–3 of this programme found no formal object to reason
about "recombination" with, which is why MF-08 has stayed at HYPOTHESIS. These
definitions fix the objects so that the gain law (L4-SD-001) and the bound
(L4-SD-002) can be stated and so that an implementation can be checked against
them (the assertions `SDX_ASSERT` in `sd_x.c` do exactly that at runtime).

## A. Difference graph and AB-cycles

Let `P1`, `P2` be tours (undirected Hamiltonian cycles) on `V`, `n = |V| ≥ 4`, with
edge sets `E1`, `E2`, and let `c : E(K_n) → Z≥0` be symmetric.

- `Sh := E1 ∩ E2` (**shared edges**).
- `A := E1 \ Sh`, `B := E2 \ Sh` (**parent-specific edges**).
- The **difference graph** `D := (V, A ⊎ B)`.
- For `v ∈ V` let `d_A(v)`, `d_B(v)` be its degrees in `A`, `B`.

**Fact D1 (degrees).** `d_A(v) = d_B(v) = 2 − |{e ∈ Sh : v ∈ e}| ∈ {0,1,2}` for all `v`.
Hence `D` is even-degree and `A`, `B` each induce a perfect "half-edge" pairing.

An **AB-cycle** is a closed walk in `D` whose edges alternate `A, B, A, B, …`. By
Fact D1 every edge of `D` lies in exactly one AB-cycle of a decomposition, and a
vertex with `d_A(v) = 2` appears in exactly two AB-cycles (possibly twice in one).
`ncyc(P1,P2)` is the number of AB-cycles; it depends on the pairing chosen at
degree-4 vertices, exactly as in D-MA-001(C) (decomposition dependence).

*Measurement (pr2392, two LKH local optima differing in 270 of 2392 edges):
`ncyc = 20–30`, `Σ_{cycles} g = c(P2) − c(P1)` exactly.*

## B. E-set and partial flip (assembly)

For an AB-cycle `γ` put `A(γ) = γ ∩ A`, `B(γ) = γ ∩ B` and

    g(γ) := c(B(γ)) − c(A(γ))          (the **cycle gain**).

An **E-set** is a subset `S` of the AB-cycles. The **partial flip** of `S` applied to
`P1` is the edge set

    Φ(S) := (A ∪ Sh) \ ⋃_{γ∈S} A(γ)  ∪  ⋃_{γ∈S} B(γ).

`Φ(S)` is the *assembly* (the "intermediate solution" of EAX). Note `Φ(∅) = E1` and
`Φ(all cycles) = E2`; in general `Φ(S)` is a set of vertex-disjoint cycles covering
`V`, not a tour.

## C. Subtour count and repair

- `κ(S)` := number of connected components (cycles) of `Φ(S)`. `Φ(S)` is a tour iff
  `κ(S) = 1`.
- A **repair** is any algorithm that turns `Φ(S)` into a tour by repeated 2-opt
  merges; a merge of two cycles removes one edge from each and adds two edges.
  For a merge of cycles `C, C'` write `δ(a,a';b,b') := c(a,b') + c(b,a') − c(a,a') − c(b,b')`
  for edges `(a,a') ∈ C`, `(b,b') ∈ C'` (this is the *cross* reconnection; the
  parallel reconnection splits, it does not merge — see X4-SD-002).
- `δ_min := min over all cycle pairs and all edge pairs of δ` (over the complete
  distance matrix, not over a candidate set — this distinction is the point of
  L4-SD-002(b)).
- The **repair overhead** of the offspring produced from `S` by repair `R` is

      ρ(S,R) := c(R(Φ(S))) − c(Φ(S)) ,

  and the **offspring cost law** is `c(R(Φ(S))) = c(P1) + Σ_{γ∈S} g(γ) + ρ(S,R)`.

## D. Why the standard EAX accept rule needs these

EAX keeps an offspring when it beats a population member. In this notation the
offspring is *net improving* over its first parent iff

    Σ_{γ∈S} g(γ) + ρ(S,R) < 0 .

The assembly-only objective `min_S c(Φ(S))` optimises the first term and ignores
the second; L4-SD-001 shows the first term is minimised by `S* = {γ : g(γ) < 0}`
and §E4-SD-001 measures `ρ` to be 3–5× larger than `|Σ g|` for LKH-elite parents.

## E. Candidate restriction (what the implementation actually does)

`CR` is a candidate map, `CR(v) ⊆ V`, `|CR(v)| = k` (here the `k`-nearest
neighbours). The **candidate-restricted repair** only considers merges whose added
edges lie in `CR`, i.e. `a ∈ CR(b')` or `b ∈ CR(a')`. L4-SD-002(b) proves that
bounds computed from candidate-restricted quantities are *not* admissible.
