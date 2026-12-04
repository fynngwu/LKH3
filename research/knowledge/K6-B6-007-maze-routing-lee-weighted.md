# K6-B6-007 — Maze routing (Lee/BFS wave propagation) and its cost-weighted form as the repair kernel

- **Domain:** EDA / VLSI routing
- **Route:** B6
- **Owner:** b6-eda
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** textbook (1961; still the base of every detailed router)
- **Modules:** RESTORE, SUBSOLVE, LOCAL
- **Scores:** gain=2 match=3 scope=3 overhead=2 difficulty=2 maturity=5 novelty=1 cheap=3 → **priority=10**
  arithmetic `(gain+match+maturity+cheap+novelty) − (overhead+difficulty)` = `(2+3+5+3+1) − (2+2)` = 14 − 4 = **10** (`scope` recorded, not summed per charter §8).
- **Sources:**
  - https://www.eecs.northwestern.edu/~haizhou/357/lec6.pdf — fetched. Lee algorithm: BFS wave propagation numbering from source; guarantees a connection if one exists and guarantees a minimum path; weaknesses: large memory for dense layouts, slow; applications: global and detailed routing.
  - https://en.wikipedia.org/wiki/Routing_(electronic_design_automation) — fetched. Maze/Lee/A*/Hadlock routers named; "The A* search algorithm is commonly used in maze and Lee routers"; detail routing proceeds "grid square by grid square".
  - https://raw.githubusercontent.com/verilog-to-routing/vtr-verilog-to-routing/master/vpr/src/route/route_common.h — fetched. The router cost is a per-node multiplicative weight, i.e. the maze expansion is over a *weighted* graph, not unit-cost.
- **Not fetched:** Lee 1961 (IRE Trans. EC), Hadlock 1977, Mikami–Tabuchi 1968 — `[LIT-UNVERIFIED]`. The A* / maze-routing search algorithm itself is B7's boundary (per the route brief); this profile covers only the *routing-specific* use.

## 1. Origin problem and history

[DOMAIN] Connect two terminals on a grid with obstacles, avoiding other wires, with the shortest route. Lee's flood-fill is the canonical answer: label the source 0, propagate through free grid points, stop at the target, backtrack ([lec6], fetched). [DOMAIN] Maze routing moved from unit-cost grids to *weighted* grids (congestion prices from PathFinder, K6-B6-001), which is the only form used in modern routers [VPR cost formula, fetched].

## 2. Core mechanism and data structure

- Grid graph; a queue (BFS for unit costs) or a priority queue (A*/Dijkstra for weighted costs).
- Labels: distance from source; for multi-pin nets, a spanning-tree expansion (grow the tree one pin at a time) or a Steiner formulation.
- Backtracking from the target to the source reconstructs the path; the path is then "painted" into the occupancy arrays.
- Complexity: O(#grid points) per connection for BFS; memory O(#grid points) for the label map ([lec6] names memory as the weakness, fetched).

## 3. Why it wins

[DOMAIN] It is *complete and optimal for one net given the others fixed* ([lec6]: guarantee to find a connection and minimum path). That is the exact property a repair step needs: given a destroy, the repair cannot fail if any repair exists.

## 4. Complexity

O(n) grid points per connection; the constant matters (cache misses dominate).

## 5. Implementations

- VPR (MIT) — weighted maze expansion (`route_common.*`).
- OpenROAD detailed routing (BSD-3 root licence fetched).
- No TSP use.

## 6. Preconditions and known limitations

Requires a *spatial grid with obstacles and capacity*. A tour has no grid: the "grid" is the complete graph on n vertices, so a maze expansion is a shortest-path computation on a dense graph — which is trivially the direct edge (distance D) unless prices make detours useful. When prices do make detours useful, the problem *is* a shortest-path problem, which LKH's K-opt does better for tours.

## 7. TSP sub-problem match

**RESTORE**: the re-connect step of a destroy-and-repair operator. On a tour, the re-connect is a *matching/patching* problem (K6-B6-001 §2.4), not a shortest path: the constraint is that the repair is a Hamiltonian path, which maze routing does not enforce.

## 8. Transfer: whole algorithm or mechanism only

**analogy-only.** What survives: "repair must be complete and cheapest given the destroyed edges" is the right specification for the even-trail completion in K6-B6-001.

## 9. Target instance families

n/a.

## 10. Integration with LKH or our stack

None directly.

## 11. Expected gain and its source

[HYP] None as an operator; a small gain is possible as a *specification* (make the odd-trail completion exact for small K, e.g. K = 4 by brute force) — but that is already inside 4-opt, which LKH runs.

## 12. Expected cost

O(n) per connection; irrelevant for the full tour.

## 13. Minimal falsifiable experiment

None needed. If the even-trail completion of K6-B6-001 is implemented, use an exact K=4 completion as the reference.

## 14. Prior TSP attempts

A* and maze search for TSP repair: **searched the terms, found none this session**. LKH's candidate sets (α-ordered 5-nearest, `me-dual.md`) already prune the expansion the way a maze-router's detour penalty would.

## 15. Risks and kill criteria

1. The grid assumption has no counterpart; any implementation would be shortest path on n² edges.
2. Weighted expansion duplicates what α-ordering already does.
3. Memory/cache profile is the opposite of what LKH's sparse structures need.
