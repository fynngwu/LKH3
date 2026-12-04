# K6-B7-010 — State-lattice / motion-primitive search and the abstraction-vs-objective split (Hybrid A* family)

- **Domain:** robotics (kinodynamic planning)
- **Route:** B7
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** SUBSOLVE, LOCAL
- **Scores:** gain=2 match=2 scope=3 overhead=2 difficulty=3 maturity=3 novelty=3 cheap=4 → priority=9
- **Sources:** https://ai.stanford.edu/~ddolgov/papers/dolgov_gpp_stair08.pdf (fetched; see K6-B7-004). Supported: the abstraction (cell grid) exists only to merge duplicate continuous states; optimality is lost by that merging. Also https://raw.githubusercontent.com/karlkurzer/path_planner/master/README.md (72 headings/cell, 5° discretisation) — fetched.

## 1. Origin problem and history
State lattices discretise the *control/state* space into a small set of feasible motion primitives so that a graph search over them returns kinematically feasible paths by construction.

## 2. Core mechanism and data structure
Enumerate primitives (short action sequences); nodes are lattice cells; edges are primitives with exact cost. The lattice is chosen so that the discrete graph is 'best possible' (every feasible path is approximately representable).

## 3. Why it wins
Feasibility is moved from the cost function into the edge set — the search can never produce an infeasible path, so no repair pass is needed.

## 4. Complexity
Branching factor = number of primitives (small constant); nodes = lattice size.

## 5. Implementations
`karlkurzer/path_planner` (licence unknown, 404 on both licence paths, fetched); OMPL (BSD-3, fetched) for geometries.

## 6. Preconditions and known limitations
Requires a *local* feasibility notion (kinematics). TSP feasibility is global (visit all exactly once) — there is no local lattice whose paths are feasible by construction.

## 7. TSP sub-problem match
The transferable piece is the **split between abstraction (for pruning) and objective (for correctness)** and its cost: merging states loses optimality. On the TSP the analogous merge is 'two partial tours with the same endpoint set and the same endpoints are equivalent' — which is exactly the Held–Karp DP state (`B3`), and the merging is what makes DP exponential.

## 8. Transfer: whole algorithm or mechanism only
analogy-only.

## 9. Target instance families
Small-n exact work only (B3 owns it).

## 10. Integration with LKH or our stack
None for a heuristic solver.

## 11. Expected gain and its source
n/a.

## 12. Expected cost
n/a.

## 13. Minimal falsifiable experiment
Screened out; no experiment. The abstraction/optimality-loss trade is already covered by B3's exact methods.

## 14. Prior TSP attempts
Held–Karp DP is the TSP's state-merging algorithm ([LIT] Wikipedia page fetched: Θ(2^n n²) time, Θ(n 2^n) space).

## 15. Risks and kill criteria
Screens out; no local feasibility notion in TSP.

## 16. Probe
Screened out.
