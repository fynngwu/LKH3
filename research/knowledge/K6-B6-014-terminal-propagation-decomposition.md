# K6-B6-014 — Terminal-propagation-aware partitioning as the DECOMP primitive

- **Domain:** EDA / VLSI hierarchical partitioning
- **Route:** B6
- **Owner:** b6-eda
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production (the basis of every hierarchical placer since the 1980s)
- **Modules:** DECOMP, CLASSIFY
- **Scores:** gain=2 match=4 scope=3 overhead=2 difficulty=3 maturity=5 novelty=2 cheap=3 → **priority=11**
  arithmetic `(gain+match+maturity+cheap+novelty) − (overhead+difficulty)` = `(2+4+5+3+2) − (2+3)` = 16 − 5 = **11**
- **Sources:**
  - https://en.wikipedia.org/wiki/Placement_(electronic_design_automation) — fetched. "When IC designs grew to millions of components, placement leveraged hypergraph partitioning using nested-partitioning frameworks such as Capo"; recursive bisection is the partitioning-based placement line.
  - https://en.wikipedia.org/wiki/Physical_design_(electronics) — fetched. Partitioning is listed as a flow stage with the goal "split the circuit such that the number of connections between partitions is minimized"; floorplanning's "bad floorplan will lead to wastage of die area and routing congestion".
  - https://en.wikipedia.org/wiki/Fiduccia%E2%80%93Mattheyses_algorithm — fetched (FM as the pass used inside such frameworks).
- **Not fetched:** the terminal-propagation papers (Dutt–Deng, Tsay et al.), Dunlop–Kernighan. `[LIT-UNVERIFIED]`.

## 1. Origin problem and history

[DOMAIN] Partition-based placement splits a design into two halves recursively, placing each half in its region. A cell connected to cells already placed in *another* region must be pulled toward that region, or the partitioning loses the placement information it is supposed to encode. Terminal propagation handles that by adding fixed "terminals" on the partition boundary at the position of each cut net's external connection [LIT-UNVERIFIED for the mechanism's detailed form; the fetched pages support the *framework* role only].

## 2. Core mechanism and data structure

- Recursive bisection: partition the design, assign regions, recurse.
- Terminal propagation: for each net cut by the current partition, attach a fixed terminal at the side of the partition where the net's already-placed cells are; the partitioner then sees a hyperedge to that terminal, which pulls the movable cell toward it.
- The result is that the partition objective is *cut minimisation with propagated boundary conditions*, not raw cut.

## 3. Why it wins

[DOMAIN] Raw cut minimisation is oblivious to where the cut runs; propagation makes the cut *location-aware*, which is what turns a partitioner into a placer. The same mechanism (boundary conditions from the outside) is what any hierarchical decomposition needs to avoid splitting a cluster that the outside world wants together.

## 4. Complexity

The partitioner's cost per level (FM O(P)); the propagation is O(#cut nets).

## 5. Implementations

- Historical: Capo, PROP (not fetched).
- No modern open implementation verified this session.

## 6. Preconditions and known limitations

Requires a *hypergraph to cut and a spatial region to cut it into*. On a tour, the natural "partition" is a cut of the tour into segments — and the natural terminal is the *outside neighbour pair* of each segment. **This is exactly R2's fixed-outside window operator**, whose 0 ppm is on record (`r2-block-lns.md`). So terminal propagation on a tour is *already tested and closed*.

## 7. TSP sub-problem match

**DECOMP**, but the TSP instance of the mechanism is R2's operator: propagate the outside neighbours, re-optimise the inside exactly, accept. Closed with 0 ppm.

## 8. Transfer: whole algorithm or mechanism only

**analogy-only**, and the analogue is a closed line.

## 9. Target instance families

n/a.

## 10. Integration with LKH or our stack

Would be `tsp/mathtools/coarsen.py` FIX mode. Already available.

## 11. Expected gain and its source

[HYP] 0 (covered by `r2-block-lns.md` 0 ppm and `E5-A5-001`).

## 12. Expected cost

Already implemented (`blocklns.cpp`).

## 13. Minimal falsifiable experiment

None needed — R2 ran it: 9 571 uniform windows + 2 525 weak-cut windows, 0 improvable.

## 14. Prior TSP attempts

- `r2-block-lns.md`: the exact fixed-outside segment DP — the terminal-propagation operator on a tour. 0 ppm.
- `E4-RE-001`: the fixed-outside predicate is *vacuous* on LKH-class tours (> 40 000 windows, 0 improvable, across k = 8–16) — which is a stronger statement than R2's: the operator cannot fire at all at these sizes.

## 15. Risks and kill criteria

1. Closed by R2/E4-RE-001. Do not reopen.
2. The only way to reopen is a *different* terminal set (e.g. terminals that are not the two outside neighbours), which is a different operator (K-opt).

**Status: screened-out** on prior evidence (recorded with the closing IDs).
