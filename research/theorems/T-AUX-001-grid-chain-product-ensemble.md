# T-AUX-001 — An exact planar product ensemble with exponentially many optimal tours

- **Type:** Theorem
- **Route:** AUX (Lead; testbed for M-B and M-C)
- **Owner:** Lead
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED] grid Hamilton cycles and two-edge splicing are standard; no literature priority claimed for this testbed
- **Review:** reviewed-by-AUD-V-003 (PASS, mathematical statement)
- **Dependencies:** D-MC-001 (uniform optimum ensemble only), E-MC-006 (motivating missing testbed, not a proof premise)

## Statement

For integer `r ≥ 1` and real `s > 0`, place the `16r` points of a symmetric
Euclidean TSP in blocks

`B_i = {(s(4i+x), s(2(i mod 2)+y)) : x,y ∈ {0,1,2,3}}`, for `0 ≤ i < r`.

Every optimum uses only edges of length `s`. Cutting and closing its adjacent
block interfaces gives a bijection from undirected optimum tours to the
product of `r` sets of undirected Hamilton cycles of the `4×4` unit grid;
each block has six choices. Thus `OPT = 16rs`, the number of optima is `6^r`,
and independent uniform choices of a block cycle sample the **true** uniform
optimum ensemble without enumerating `6^r` tours. The same optimum set holds
for TSPLIB nearest-integer `EUC_2D` when `s` is an integer at least 2. This is
not the empirical distribution of a solver.

## Assumptions

Distinct labeled points; complete graph with Euclidean edge weights (or the
separately stated round-to-nearest rule `floor(d+1/2)`). Cycles are undirected
edge sets, not rooted orderings. The edge alphabet used in the product is the
full geometric length-`s` graph, not an assumed TSP candidate filter.

## Motivation

The previous many-optimum lattice was actually collinear, and global exact
enumeration limited the replacement families (E-MC-006). This construction
provides a genuinely two-dimensional ensemble for which sampling, low-order
moments, entropy, and conditional probabilities have exact large-n controls.
It is a controlled independence null, not a claim about typical Euclidean data.

## Derivation

1. Every distinct pair has distance at least `s`, with equality exactly at
   horizontal or vertical lattice adjacency. Each non-seam connected block
   graph is a `4×4` grid. In two adjacent blocks the x-ranges differ by one
   lattice step at their closest columns, and their heights overlap at
   exactly lattice rows 2 and 3. Thus their only length-`s` edges between
   them are the two horizontal edges at these rows. Blocks at offset at
   least 2 in index have x-gap at least five units and have no such edges.
2. On either side of a seam, the vertical edge joining the two port vertices
   is incident to a corner of that block. That corner has degree two in its
   *isolated* grid, so every block Hamilton cycle must contain that port
   edge. An interior block's left and right port edges have no common vertex.
   Take any block cycles. For each interface, replace its two port edges
   (one per side) with the two seam edges. Iterating left to right joins a
   Hamilton cycle of the accumulated blocks to a cycle of the next block:
   removing one edge in each leaves two paths, which the two seam edges
   join into a cycle. An unused right port survives every earlier join.
   The resulting tour costs `16rs`, meeting the trivial per-edge lower bound.
3. Conversely each optimum uses `s`-edges only, since one strictly longer
   edge necessarily puts length above `16rs`. Each interface is a two-edge
   cut of the length-`s` graph. A spanning Hamilton cycle crosses it a positive
   even number of times, so both seam edges are in the tour. Removing them
   leaves exactly one path on each side (each vertex of one path stays on the
   same side; a side cannot have another cycle). Closing its endpoints with
   the port edge gives a cycle on that side; the port edge cannot already
   be present because then the path with these two endpoints would be that
   single edge, whereas each side has at least 16 vertices. Repeat the split
   to obtain exactly the block cycles. This procedure is the inverse of step 2.
4. The finite block count uses a deterministic exhaustive path DFS: start
   at vertex 0, extend to each unvisited grid neighbour, test the closing
   edge when every vertex has appeared, and retain exactly the orientation
   with second label smaller than last. By induction on path length every
   possible rooted unit-edge ordering is reached once. The complete
   single-block leaf list contains the six labeled cycles in the artifact.
5. The rounded ruler with integer `s≥2` gives rounded length `s` to adjacent
   pairs and at least `s+1` to all others, because `(√2−1)s>1/2`. The same
   minimum-edge-length argument therefore gives exactly the same optimum set.

For the uniform optimum law, seam edges are deterministic and omitted port
edges are deterministic. Every other grid-edge indicator depends on the
chosen cycle in one block only; different blocks are independent and can
have strong dependence internally. The **joint** entropy is `r log 6` nats;
this does not equal an unnormalised sum of marginal Bernoulli entropies.
With `c(T)≤(1+ε)OPT`, the uniform band equals the optimum law if
`ε OPT < (√2−1)s` in exact Euclidean costs, or if `ε OPT < 1` in the rounded
variant. These are sufficient, not claimed sharp, thresholds.

## Evidence

[Grid-chain generator and verifier](../notes/artifacts-round3/grid_chain.py)
(standard library only), [captured one-/two-block enumeration](../notes/artifacts-round3/grid_chain.json):
`r=1: n=16, m=6, 2,111 DFS calls`; `r=2: n=32, m=36, 719,605 DFS calls`.
The two-block DFS traverses the entire minimum-length graph directly without
assuming the decomposition. Deterministic; a single CPU, no seeds, references
or LKH. Reproduce / emit coordinates from repository root:

```sh
taskset -c 18 python3 research/notes/artifacts-round3/grid_chain.py
python3 research/notes/artifacts-round3/grid_chain.py --points 3 --scale 2
```

## Counterexamples

The result is specific to the two-edge interface. Placing aligned blocks
without offset makes four seam edges available, so the proof does not cover
that construction. Setting `s=1` under nearest-integer rounding admits diagonal
edges of rounded length 1 and invalidates the unit-grid enumeration argument.

## Status

`proved` (2026-12-02), scoped by [AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md). Seam bijection and exact/rounded optimum sets; a fixed-endpoint subset DP independently reproduced all six block edge sets.

## Dependencies

Elementary cut parity and Hamilton path splicing. D-MC-001 provides the
terminology; no result about solver-generated ensembles is assumed.

## Implications

Use as a labelled development calibration for joint-probability estimators:
correct methods should recover zero cross-block dependence, local within-block
dependence, and true support coverage from known `6^r`. A solver subject to
comparison must receive only coordinates, not the product sampler, count, or
optimum; evaluation is offline. A genuinely dependent ensemble is needed as
an additional control, not replaceable by this deliberately factorised class.

## Open Questions

At what slack does a cheapest edge outside the grid graph first change the
interface from two used seam edges? Measure a bounded few-block band exactly,
then design a dependent control by widening one interface without adding an
alternate cheap bypass.

## Review Notes

[AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md) independently accepted: Seam bijection and exact/rounded optimum sets; a fixed-endpoint subset DP independently reproduced all six block edge sets.
