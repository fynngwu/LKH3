# K6-B7-012 — Potential fields / navigation functions (repulsive + attractive gradient descent)

- **Domain:** robotics (local navigation)
- **Route:** B7
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** LOCAL, INIT
- **Scores:** gain=2 match=2 scope=3 overhead=1 difficulty=1 maturity=4 novelty=2 cheap=4 → priority=8
- **Sources:** https://ai.stanford.edu/~ddolgov/papers/dolgov_gpp_stair08.pdf (fetched). Supported verbatim the *failure mode*: 'one of the drawbacks of potential fields is that they create high-potential areas in narrow passages, thereby making those passages effectively untraversable'; the paper's fix is a 'Voronoi field' that 'rescales the field based on the geometry of the workspace'. No Khatib source retrieved (CMU URLs 404, fetched).

## 1. Origin problem and history
Potential-field navigation sums an attractive potential to the goal and repulsive potentials around obstacles and follows the negative gradient — a purely reactive local rule.

## 2. Core mechanism and data structure
u(q) = u_att(q) + Σ u_rep(q); step q ← q − α∇u. The vector-field-histogram variant aggregates recent range readings into a polar obstacle density.

## 3. Why it wins
O(1) per control step, no map, no search.

## 4. Complexity
O(1) per step; the local-minimum problem is the cost.

## 5. Implementations
Trivial; nothing to vendor.

## 6. Preconditions and known limitations
The known failure is *local minima* (quoted). On a tour, the nearest analogue is a node-potential (π) whose descent is exactly what LKH's `BestMove` already does through α/π — and E4-DU-002/E4-DU-003 already measured how much of LKH's decision quality the potentials buy.

## 7. TSP sub-problem match
`LOCAL`; nothing new.

## 8. Transfer: whole algorithm or mechanism only
analogy-only; LKH already descends a potential (π from the ascent, α from it).

## 9. Target instance families
All.

## 10. Integration with LKH or our stack
None.

## 11. Expected gain and its source
0 ppm; falsified if any potential-based move rule beats α-ordered `BestMove` at equal cost.

## 12. Expected cost
Zero.

## 13. Minimal falsifiable experiment
No experiment (subsumed by `E4-DU-002`/`E4-DU-003`).

## 14. Prior TSP attempts
Potential-based move evaluation in LKH = `BestMove` with π/α; measured in E4-DU-002/003.

## 15. Risks and kill criteria
Screens out as mechanism-equivalent to a closed line.

## 16. Probe
Screened out.
