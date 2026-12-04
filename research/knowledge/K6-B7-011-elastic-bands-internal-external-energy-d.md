# K6-B7-011 — Elastic bands: internal/external energy deformation of an existing path

- **Domain:** robotics (online path deformation)
- **Route:** B7
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** LOCAL, RESTORE
- **Scores:** gain=2 match=2 scope=2 overhead=2 difficulty=2 maturity=3 novelty=3 cheap=4 → priority=8
- **Sources:** Searched: `ri.cmu.edu/pub_files/pub1/quinlan_s_1993_1/...pdf` (404, fetched), `raw.githubusercontent.com/Quinlan/Khatib-Bands/master/README.md` (404, fetched). **No authoritative source for elastic bands was retrieved this session.** All statements about the method are `[LIT-UNVERIFIED]` (Quinlan & Khatib, *Elastic Bands*, ICRA 1993) and carry no numbers.

## 1. Origin problem and history
[LIT-UNVERIFIED] Elastic bands (Quinlan & Khatib, 1993) treat an existing path as a rubber band under internal (tension/smoothness) and external (obstacle) forces; the band is relaxed by local force updates so a path from a global planner stays feasible and smooth as the robot moves.

## 2. Core mechanism and data structure
[LIT-UNVERIFIED] The band is a chain of bubbles along the path; each bubble feels forces that push it away from obstacles (normal to the path) and that pull it straight (tension); iterating to equilibrium deforms the path's shape without changing its endpoints or topology.

## 3. Why it wins
[LIT-UNVERIFIED] Deformation is local and continuous; the expensive global replanning is avoided.

## 4. Complexity
[LIT-UNVERIFIED] O(length of band) per relaxation sweep.

## 5. Implementations
Not retrieved.

## 6. Preconditions and known limitations
Requires a notion of *shape* independent of *length* (the band moves points normal to the path). On a tour, moving a vertex perpendicular to the tour leaves the tour length unchanged; the cost only changes through the two incident edges, and the optimum over a vertex's position is determined by its two tour neighbours — an elastic band would converge to the same 2-opt/Or-opt local optimum a descent already reaches.

## 7. TSP sub-problem match
`LOCAL` Gaussian smoothing of a tour (moving vertex positions) is *not* a move in tour space; it is a move in *coordinate* space and does not apply to EXPLICIT matrices.

## 8. Transfer: whole algorithm or mechanism only
analogy-only.

## 9. Target instance families
Euclidean only, and only as a pre/post-processing of a tour's shape — which no TSP solver needs (tour length is invariant under small vertex moves that keep the edge set).

## 10. Integration with LKH or our stack
None.

## 11. Expected gain and its source
0 ppm predicted; falsified if a band relaxation changes a 2-opt optimum's length on any dev instance (it cannot, since the edge set is unchanged).

## 12. Expected cost
Zero value.

## 13. Minimal falsifiable experiment
Screened out; no experiment.

## 14. Prior TSP attempts
None found in TSP.

## 15. Risks and kill criteria
Screens out: the mechanism deforms shape, and tour length does not depend on shape.

## 16. Probe
Screened out.
