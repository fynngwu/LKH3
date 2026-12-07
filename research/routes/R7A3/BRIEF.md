# R7A3 — Multi-solution consensus, backbone, confidence, unfreezing

Read `research/ROUND7_CHARTER.md` (§2, §4, §6, §8). Foundation:
`tsp/routes/r7_common/tourlib.py`. Path: `tsp/routes/r7_a3/`.

## Question
Across K independent high-quality solutions of the same instance, which edges
and sub-paths are *stable*? Does the stable part define a fragment system
(`cons` source) whose constrained optimum is still good — and how do we detect
and unfreeze a wrong compression?

## Deliverable (code)
`tsp/routes/r7_a3/consensus.py` with `--selftest`:

```python
consensus_edges(tours, min_frac=0.8) -> (frozenset[edge], dict[edge, float])
consensus_paths(tours, min_frac=0.8) -> list[Fragment]   # maximal chains in the consensus subgraph
fragment_system(inst, tours, min_frac=0.8) -> list[Fragment]  # partition of 1..n; leftovers singletons
disagreement(inst, tours) -> dict        # components, size, edge count, node set
coverage(tours, frags, ref_tour) -> dict # fraction of ref_tour's edges/length inside consensus fragments
unfreeze(frags, order, orient, inst, policy) -> list[Fragment]  # wrong-compression recovery
```
Selftest (independent references): consensus of identical tours = that tour;
consensus of tours that share nothing = empty; `fragment_system` partitions V;
`coverage` of a tour against fragments cut from itself is 1.0; a *planted*
experiment — take a tour, perturb it in one region, and check that
`disagreement` localises to that region (report the hit rate over 20 draws).

## First experiment (≤ 30 CPU-min, single core, ≤ 2 concurrent LKH)
eil101 (1 s), u1k (5 s), c1k (5 s); K = 5 seeds (1…5) each via
`tsp.harness.run_lkh` into `tsp/runs/r7_a3/`. Table: K, mean pairwise symmetric
difference, `min_frac` ∈ {0.6, 0.8, 1.0}, consensus edge count, consensus length
fraction, number/size of consensus fragments, disagreement component sizes.
Then the decisive cell: expand the consensus fragment system, solve it exactly
(A5's `solve_exact` if it exists by then, else your own greedy+2-opt over
fragments, clearly labelled), and report the gain over the best seed. Include
the size-matched `rand` control (same m, same size histogram, random cuts).

## Records
`E7-A3-001` (consensus structure, measured) and `X7-A3-001` if a consensus
compression loses to its control.

## Kill criterion
If consensus fragments cover < 50 % of the best tour's length at min_frac=0.8
on all three dev instances, the `cons` source is too thin — say so, report the
coverage table, and stop.
