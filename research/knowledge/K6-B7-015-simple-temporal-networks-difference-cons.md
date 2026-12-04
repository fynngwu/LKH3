# K6-B7-015 — Simple Temporal Networks: difference constraints for tour-segment consistency

- **Domain:** constraint reasoning / scheduling (temporal reasoning)
- **Route:** B7
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** textbook
- **Modules:** SUBSOLVE
- **Scores:** gain=1 match=1 scope=2 overhead=2 difficulty=3 maturity=3 novelty=1 cheap=3 → priority=3
- **Sources:** No fetched source (`en.wikipedia.org/wiki/Landmark-based_navigation` and several PDF attempts were 404). STN facts are `[LIT-UNVERIFIED]` (Dechter, Meiri & Pearl, *Temporal constraint networks*, AI 1991): difference constraints `x_j − x_i ≤ c`, shortest-path closure gives consistency, and a path is consistent iff every subpath is. No numbers.

## 1. Origin problem and history
[LIT-UNVERIFIED] Temporal constraint networks encode `x_j − x_i ≤ c` constraints; consistency is the absence of a negative cycle, checked by a shortest-path closure, and the closure is what makes one query answer all queries.

## 2. Core mechanism and data structure
Floyd–Warshall / Bellman–Ford closure; the all-pairs table of `d(i,j)` is the solution.

## 3. Why it wins
Why it wins: consistency is *compositional* — if all pairs are consistent, every subproblem is.

## 4. Complexity
`O(n³)` closure, `O(n²)` memory.

## 5. Implementations
Numerous; none fetched.

## 6. Preconditions and known limitations
The compositional property is the useful part, and the TSP already has an exact version of it: the all-pairs `d(i,j)` table of a segment is the STP closure. LKH's segment list is the sparse, O(1)-update version of the same table.

## 7. TSP sub-problem match
`SUBSOLVE`: nothing that LKH's segment bookkeeping does not already do (D-MA-001 in the programme's records).

## 8. Transfer: whole algorithm or mechanism only
analogy-only.

## 9. Target instance families
None distinct.

## 10. Integration with LKH or our stack
None.

## 11. Expected gain and its source
0 ppm.

## 12. Expected cost
n/a.

## 13. Minimal falsifiable experiment
No experiment.

## 14. Prior TSP attempts
Segment-list bookkeeping in LKH (`Segment.h`, `Between`, `Join`) is the TSP realisation.

## 15. Risks and kill criteria
Screened out as mechanism-equivalent.

## 16. Probe
Screened out.
