# D-MD-001 — Tour state space X_n and the 2-opt move graph G_n

- **Type:** Definition
- **Route:** M-D
- **Owner:** route-md
- **Date:** 2026-12-02
- **Status:** n/a (definition; used by D-MD-002, D-MD-003, D-MD-005, E-MD-001)
- **Strength:** proved
- **Provenance:** [REDISCOVERED] the tour space and the 2-opt neighbourhood are classical
  (Croes 1958; Lin & Kernighan 1973 — classical, source to locate). The canonical
  representative, the fixed move order and the exact edge counts stated below are
  fixed here so that every M-D number is reproducible bit-for-bit.
- **Review:** unreviewed
- **Dependencies:** none

## Statement

**Tours.** A *tour* on the label set `[n] = {0, 1, …, n-1}` is an undirected
Hamiltonian cycle, represented as a cyclic label sequence. Two sequences represent
the same tour iff one is a rotation or the reverse of the other.

**Canonical representative (`canonical_tour_tuple`).** Rotate so that label `0` is
first, then reverse if necessary so that `t[1] < t[n-1]`:

```
t ~ (0, p_1, …, p_{n-1})  with {p_1..p_{n-1}} = {1..n-1}  and  p_1 < p_{n-1}.
```

Hence the canonical **state space**

```
X_n = { (0, p_1, …, p_{n-1}) : p a permutation of 1..n-1, p_1 < p_{n-1} },
|X_n| = (n-1)! / 2 = 60, 360, 2520, 20 160, 181 440 for n = 6, 7, 8, 9, 10.
```

Canonicalisation is well defined and exhaustive; the implementation asserts that
the base-`n` integer encoding is injective on `X_n` (`enumerate_states`).

**2-opt move.** For positions `i < j` of a tour, move `(i, j)` deletes the edges
`(t[i], t[i+1])` and `(t[j], t[j+1])` and reconnects by reversing the segment
`t[i+1..j]`. Deleting the two edges and reconnecting the other way round gives the
same undirected tour, so each move is counted once.

**Move order (fixed, used for every tie-break in M-D).** Pairs `(i, j)` with
`0 <= i < j <= n-1`, `j >= i+2`, excluding `(0, n-1)` — the excluded pair is the
one whose two edges are adjacent through the wrap-around and whose "reversal" is the
whole tour. This gives `M = C(n,2) - n` moves: `M = 9, 14, 20, 27, 35` for
`n = 6..10`.

**2-opt move graph `G_n`.** Vertex set `X_n`; `S ~ S'` iff a single move takes `S`
to `S'`. `G_n` is undirected (a 2-opt move is an involution on tours) and
`M`-regular: every tour has exactly `M` distinct neighbours (no self-loops for
`n >= 5`, verified exhaustively in the engine).

## Assumptions

`n >= 5`. Costs are symmetric (`c_ij = c_ji`) and — for every geometric statement in
M-D — Euclidean. Nothing here needs the triangle inequality except where stated in
later records.

## Motivation

Every downstream M-D object (basins D-MD-002, basins-in-`G_n` connectivity, kicks
D-MD-003, barriers D-MD-005) is defined relative to this exact graph. Because the
tie-break order is fixed and the canonical form is total, all M-D computations are
deterministic functions of the instance, which is what makes the small-`n` results
exact rather than sampled.

## Derivation

`|X_n| = (n-1)!/2`: fixing label 0 at position 0 kills the `n` rotations, and
requiring `p_1 < p_{n-1}` picks one of the 2 orientations. `M = C(n,2) - n`: a move
is a pair of tour edges; the tour has `n` edges, so `C(n,2)` is the number of
edge pairs; the `n` pairs of *adjacent* edges are excluded (two of them are
`j = i+1`, the remaining `n-2` are the wrap-around pairs, of which
"`(0, n-1)`" is the representative given above — the count `n` = `2 + (n-2)`
matches the `j >= i+2` plus `(0,n-1)` exclusion exactly).

## Evidence

Implemented in `tsp/routes/md_dyn/descent.py`:
`enumerate_states`, `encode`, `build_moves`, `neighbour_arrays`,
`canonical_tour_tuple`.
Verified: `|X_n|` and `M` as tabulated for n = 6..10; `neighbour_arrays` raises if
any neighbour fails to canonicalise; the number of self-neighbours is 0
(checked at n = 6, `--selftest`). State counts and `M` are recorded per row in
`tsp/routes/md_dyn/data/descent_stats.csv` (`n_states`, `n_moves`).

## Counterexamples

None; this is a definition, and the two counts are elementary. (The one trap, the
wrap-around move `(0, n-1)`, is excluded by construction and its exclusion is
verified by the `M` count.)

## Status

Definition fixed 2026-12-02; consistent with the code and with every number in
E-MD-001 / E-MD-002.

## Dependencies

External: 2-opt neighbourhood (Croes 1958; Lin–Kernighan 1973 — classical, source to
locate). Internal: D-MD-002, D-MD-003, D-MD-005.

## Implications

* Fixes the domain of every M-D map; forbids comparisons between M-D numbers and
  local-search results that use a different (e.g. don't-look-bits, candidate-list
  restricted) neighbourhood, which is not `G_n`.
* Because `G_n` is `M`-regular with `M = C(n,2)-n`, the move graph is dense; graph
  *diameters* over `G_n` are therefore small and uninformative, which motivates the
  barrier definition D-MD-005 instead.

## Open Questions

* Is `G_n` connected for every `n >= 6`? (Plausible; not needed by any M-D result and
  not used, since connectivity of *basins* is studied directly.)
* Does the tie-break order change `K` materially? See C-MD-002 (operator dependence).

## Review Notes

*(awaiting V review)*
