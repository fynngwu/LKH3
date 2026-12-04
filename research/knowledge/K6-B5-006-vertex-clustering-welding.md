# K6-B5-006 — Vertex clustering and vertex welding as partition operators (3-D grid hashing)

- **Domain:** 3-D modelling / geometric processing (vertex clustering simplification, octree LOD)
- **Route:** B5
- **Owner:** b5-graphics
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** textbook
- **Modules:** `DECOMP`
- **Scores:** gain=2 match=3 scope=3 overhead=1 difficulty=1 maturity=4 novelty=2 cheap=4 → priority=+12
  (2+3+3+4+2−1−1)
- **Sources:**
  - https://en.wikipedia.org/wiki/Octree — octant subdivision, "level of detail rendering",
    and the recursive binning code (`binPointCount`, `min(binEdgeLengths)`, new division point at
    the bin centre) that vertex clustering is.
  - https://en.wikipedia.org/wiki/Quadtree — region quadtree = "partition of space into cells"
    with a bucket capacity; compressed quadtrees and Z-order.
  - https://en.wikipedia.org/wiki/Level_of_detail_(computer_graphics) — "hierarchical LOD … group
    different objects" is the clustering analogue at level 0 of a scene graph.

## 1. Origin problem and history

Vertex clustering is the simplest simplification: snap every vertex to the representative of
the grid cell it falls in and rebuild the faces; the octree page's point-decomposition pseudocode
is exactly this with a bucket cap. It is fast, robust, and *topologically blind* (a cluster can
merge distant parts of a surface). [LIT] octree/quadtree pages support the mechanism and the
"LOD" purpose. Welding (merging coincident vertices) is the degenerate, exact case.

## 2. Core mechanism and data structure

Cell structure `G_t`: dyadic cells of side `t` over the bounding box (region quadtree/octree,
implicit indices from integer coordinates). Blocks: `B(c) = {v : cell(v) = c}`; representative
= cell centroid or a cluster medoid. Hierarchy: the tree gives nested blocks automatically.

## 3. Why it wins

`O(n)` time, `O(1)` memory per vertex, parameterised by one real number (`t`) — the cheapest
possible partition generator. What it *cannot* do is respect the tour's structure, so its
compression loss (`E5-AUX-001`) is arbitrary; this is why its measured mean loss (92.7 at `k=3`)
does not improve with geometry-aware representatives.

## 4. Complexity

`O(n)` time, `O(n)` space; a hierarchy costs the same (parent links).

## 5. Implementations

Standard in every library: `vcglib` (`cnr-isti-vclab/vcglib`, GPL-3.0 licence text fetched,
https://raw.githubusercontent.com/cnr-isti-vclab/vcglib/main/LICENSE.txt), `libigl`
(MPL-2.0, https://github.com/libigl/libigl), `Open3D` (MIT,
https://github.com/isl-org/Open3D + https://raw.githubusercontent.com/isl-org/Open3D/master/LICENSE).
The partition itself is 20 lines with `numpy.floor`; no vendoring needed.

## 6. Preconditions and known limitations

Needs coordinates (EUC family). Cell origin must be fixed (anchoring at `min coords` vs `0`
changes every block); the programme must fix it in the protocol, as it fixed `k=3` for
`E5-AUX-001`.

## 7. TSP sub-problem match

`DECOMP`: a partition for the `CONTIG` DP. Its weakness is exactly the weakness measured in
`E5-AUX-001` (the partition dominates the loss and geometry-blind partitions lose).

## 8. Transfer: `whole`

The operator is small enough to reimplement whole; the *idea* (cells) transfers; the *quality*
does not.

## 9. Target instance families

Uniform and grid families; on clustered data the cells cut across clusters (the bad case for
`CONTIG`); on circle instances cells are thin rings (bad).

## 10. Integration with LKH or our stack

Baseline partition generator for the S1/S2 loss measurement; a control arm in every partition
experiment (the "cell degenerate case" that any geometry-aware partition must beat).

## 11. Expected gain and its source

[HYP] None over the measurements in `E5-AUX-001`; the value is as a *control*: a geometry-aware
partition (K6-B5-001) must beat cell partitions by ≥ 5 % in `CONTIG` loss at the same `k`;
falsified if the difference is < 2 %.

## 12. Expected cost

`O(n)`; negligible.

## 13. Minimal falsifiable experiment

Control arm for `H6-B5-001`'s partition test; not separately worth CPU.

## 14. Prior TSP attempts

`E5-AUX-001` and `X5-A3-002` already measured/used cell-like partitions at k = 3; the S1/S2 code
(`tsp/mathtools/coarsen.py`) implements them. No further attempt needed.

## 15. Risks and kill criteria

1. It is already the implicit baseline; a proposal that "uses a grid" must say what is *new*.
   Kill any such proposal without a new element.
2. Cell side `t` interacts with `k`; the loss surface `loss(t, k)` is not monotone. Kill if the
   control arm is non-monotone in `k` (then it cannot be a control).
3. Explicit/GEO excluded.

## Cross-links

- `E5-AUX-001`, `X5-A3-002`, `D5-AUX-001`; `K6-B5-001` (the geometry-aware alternative).
