# D-ME-002 — Joint forced rooted 1-tree bound at one price

- **Type:** Definition
- **Route:** M-E
- **Owner:** dual-lab
- **Date:** 2026-12-02
- **Status:** proof-attempt
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] rooted 1-tree relaxation with mandatory edges; no priority claim. See [source note](../notes/me-round3-sources.md).
- **Review:** unreviewed
- **Dependencies:** [D-ME-001](D-ME-001.md) for fixed-root/singleton conventions.

## Statement

In a complete undirected simple graph on `n≥3` vertices fix a root `v`, write
`W=V\{v}` and partition the edges into `E₀=E(W)` and `Eᵥ=δ(v)`. Given a fixed
price vector `π`, use finite weights `w_{ij}=c_{ij}+π_i+π_j` and offset
`P=2Σ_i π_i`. A rooted 1-tree is a union of a spanning tree on `W` and two
**distinct** edges from `Eᵥ`. Write `B(F)` for those rooted 1-trees containing
`F`. For any set `F⊆E`, define

`L(F) = min_{B∈B(F)} w(B) − P`, `Δ(F) = L(F) − L(∅)`.

An empty minimum is `+∞`; `L(∅)` is finite. Call `F` **admissible** iff `B(F)`
is nonempty. Use `L(∅)+Σ_{e∈F} Δ({e})` as the common-price singleton-sum
control, not a sum of independently reoptimized gains.

## Assumptions

Exact finite real costs and prices; no nonnegativity or metric assumption.
Undirected edges counted once. The allowed edges are the complete graph, not
a candidate list; all force-set membership is in the completed object.

## Motivation

Separate joint membership (one minimum over a family) from a heuristic list
of move edges. A single α or sensitivity cannot measure shared exchanges.

## Derivation

Admissibility is equivalent to `F∩E₀` being a forest and `|F∩Eᵥ|≤2`: both
conditions are necessary; in the complete graph any forest can connect its
remaining components and the root part can fill its remaining slots. The two
choices are disjoint, so the minimum is the sum of the two minima minus `P`.
Given an admissible `F`, the tree part can be computed by paying the forced
forest cost and contracting its components, then finding an MST of the
quotient (discard loops, retain parallel edges or their minimum for each
pair). Spanning trees containing the forest correspond to quotient trees by
contracting; lifting a quotient tree connects the forest, with exactly
`|W|−1` edges. The root part pays the forced root weights and the cheapest
`2−|F∩Eᵥ|` as-yet unforced distinct root edges. None of this requires unsigned
weights. A Hamilton cycle containing `F` is feasible in `B(F)` and the price
term cancels on it, so `L(F)` is a lower bound on its original cost. The reverse
extension implication is false: on `K5`, three forced interior star edges
make a forest but force tour degree at least three.

## Evidence

[E-ME-002](../empirical-findings/E-ME-002-exact-joint-forcing-controls.md) checks
admissibility and values by enumerating bases and tours independently.

## Counterexamples

[X-ME-002](../counterexamples/X-ME-002-joint-forcing-boundary-witnesses.md) gives
finite examples separating joint and singleton-sum tests and showing why
arbitrary candidates and transient membership are out of scope.

## Status

Definition and complete elementary well-definedness argument, 2026-12-02;
pending V under `proof-attempt`.

## Dependencies

[D-ME-001](D-ME-001.md) fixes the price sign and 1-tree convention;
[T-ME-001](../theorems/T-ME-001.md) is the singleton feasibility argument.

## Implications

With a valid incumbent cost `U`, `L(F)>U` rejects completions required to
contain **all** of `F`; it does not reject every edge in `F` individually.

## Open Questions

For genuinely committed force sets in an exact branching state, which branch
representations retain stable mandatory edges cheaply enough to use this query?

## Review Notes

Pending V: check `+∞`, the contraction correspondence, and membership scope.
