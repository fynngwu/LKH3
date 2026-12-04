# K6-B5-012 — Hierarchical (multi-level) simplification as the block family for CONTIG

- **Domain:** 3-D modelling (multi-level meshes, hierarchical LOD)
- **Route:** B5
- **Owner:** b5-graphics
- **Date:** 2026-12-04
- **Status:** screened-out (closed by `E5-A8-003` and the `CONTIG` line)
- **Maturity:** production
- **Modules:** `DECOMP`, `COARSE`
- **Scores:** gain=1 match=2 scope=3 overhead=1 difficulty=3 maturity=4 novelty=1 cheap=4 → priority=+10
  (1+2+3+4+1−1−3)
- **Sources:**
  - https://en.wikipedia.org/wiki/Level_of_detail_(computer_graphics) — "Hierarchical LOD … group
    different objects together … rendering one lets the renderer skip that node's descendants"
    — the cluster-tree idea that a multi-level scheme for TSPs would copy.
  - https://en.wikipedia.org/wiki/Octree — the octree as the canonical multi-level partition and
    the recursive binning; the TSP-analogue of "skip a whole subtree" is "free a whole block".

## 1. Origin problem and history

Multi-level simplification builds a chain `M_0 ⊃ M_1 ⊃ … ` of progressively coarser meshes and
recursion alternates solving at a coarse level and refining locally. For TSP the programme
built exactly this as `COARSE`: contract path blocks to supernodes, solve, expand.

## 2. Core mechanism and data structure

Cluster tree (octree or hierarchy of collapses): block `B` at level `l` is the union of its
children at `l−1`; the representative is a centroid. "Free block" = treat `B` as a supernode with
two ports.

## 3. Why it wins (and why it cannot here)

It wins by *skipping* whole subtrees; `E5-A8-003` proves that the free-block objective at a level
is a *restriction* of the `S1` objective (block-contiguous tours at the fine level), so a
coarse move is a move inside the same compressed space — it cannot reach tours outside it.
`E5-A5-001` measured 0/17 improvements of a 2-opt optimum by coarse reordering. The tree itself
("free a whole block") is exactly the `S1` restriction.

## 4. Complexity

Build `O(n log n)`; a level solve is the `T5-A2-001` DP over `k` blocks.

## 5. Implementations

Multi-level meshes are standard in `vcglib` (GPL-3.0, licence fetched) and `libigl` (MPL-2.0);
for TSP the programme has its own `tsp/mathtools/coarsen.py` (S1/S2 exact solvers).

## 6. Preconditions and known limitations

Requires a "free the block" operation whose loss is acceptable: the loss is the S1 loss, which
`E5-AUX-001` bounds below (mean 92.7 at `k = 3`). The loss is dominated by the partition, not the
level — which is why K6-B5-001/009 attack the partition rather than the hierarchy.

## 7. TSP sub-problem match

`DECOMP`/`COARSE` — closed by design.

## 8. Transfer: `analogy-only`

The "hierarchy of block families" is already the K6-B5-001/002 object, but as a *candidate
family* (gates), not as a coarsening of the tour. Do not confuse them.

## 9. Target instance families

Cluster trees are natural for clustered instances (the blocks would follow the clusters); the
loss argument is instance-independent, so the closure holds across families.

## 10. Integration with LKH or our stack

`tsp/mathtools/coarsen.py` already exists; the route refuses to extend it.

## 11. Expected gain and its source

[HYP] None beyond a partition-quality argument: a cluster-aligned hierarchy could make the S1
loss smaller at `k = 3` by *choosing better blocks*, not by a deeper hierarchy. That is
`H6-B5-001`'s claim, not this one.

## 12. Expected cost

Build `O(n log n)`; nothing else.

## 13. Minimal falsifiable experiment

Already had: `E5-A5-001` (0/17), `E5-A8-003` (containment proof). No new experiment.

## 14. Prior TSP attempts

`E5-A5-001`, `E5-A8-003`, `T5-A2-001`, `D5-AUX-001`; `PRIOR_COVERAGE.md` assigns "level-of-detail for
search (multiscale)" to B4, and `E5-A8-003` closed the coarsening-as-search reading; this entry
is cross-referenced so no B5 agent re-opens it from the graphics side.

## 15. Risks and kill criteria

1. The most likely re-proposal is "use a mesh hierarchy to get better blocks"; if it changes only
   the partition, it is `H6-B5-001` and must be scored as such.
2. If a proposal changes the *tour space* (coarse moves), it is closed (`E5-A5-001`).
3. Octree block families are K6-B5-006 (baseline control), not a hierarchy claim.

## Cross-links

- `E5-A5-001`, `E5-A8-003`, `T5-A2-001`, `D5-AUX-001`; B4 (multiscale) owns the closed search
  version.
