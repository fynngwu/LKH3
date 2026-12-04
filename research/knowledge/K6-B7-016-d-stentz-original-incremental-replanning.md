# K6-B7-016 — D* (Stentz) original: incremental replanning for partially known environments

- **Domain:** robotics
- **Route:** B7
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** RESTORE, MEMORY
- **Scores:** gain=2 match=2 scope=2 overhead=2 difficulty=3 maturity=3 novelty=2 cheap=3 → priority=6
- **Sources:** https://cdn.aaai.org/AAAI/2002/AAAI02-072.pdf (fetched; D* Lite paper). Supported verbatim: 'Focussed Dynamic A* (D*) (Stentz 1995) is a clever heuristic search method that achieves a speedup of one to two orders of magnitude … D* has been extensively used on real robots, including outdoor HMMWVs (Stentz & Hebert 1995)'; 'it has not been extended by other researchers'; D* Lite 'implements the same navigation strategy as Stentz' Focussed Dynamic A* but is algorithmically different'. The D* paper itself was not fetched (two CMU URLs 404).

## 1. Origin problem and history
D* maintains a path while the robot moves and the map changes; it is the fielded ancestor of D* Lite.

## 2. Core mechanism and data structure
Process states in a priority order and propagate changed costs along RAISE/LOWER (its own local consistency repair); D* Lite is the simpler re-derivation from LPA* with 'one tie-breaking criterion' and the km trick.

## 3. Why it wins
Same as D* Lite: reuse of the unchanged part of the search tree.

## 4. Complexity
[LIT] 'up to two orders of magnitude more efficient than planning from scratch with A*' (as a qualitative claim from the fetched D* Lite text; not quoted as a number for our setting).

## 5. Implementations
Several; none fetched.

## 6. Preconditions and known limitations
Same preconditions as D* Lite, and D*'s nested if-statements make it harder to analyse ([LIT] D* Lite: 'does not need nested if-statements with complex conditions that occupy up to three lines each').

## 7. TSP sub-problem match
No — strictly dominated by the D* Lite / LPA* formulation in K6-B7-001.

## 8. Transfer: whole algorithm or mechanism only
mechanism, subsumed.

## 9. Target instance families
—

## 10. Integration with LKH or our stack
Use K6-B7-001's mapping.

## 11. Expected gain and its source
0 ppm over D* Lite's numbers.

## 12. Expected cost
—

## 13. Minimal falsifiable experiment
No experiment; implement LPA* instead.

## 14. Prior TSP attempts
None found for TSP.

## 15. Risks and kill criteria
Do not implement D*; its LPA* formulation is strictly cleaner.

## 16. Probe
No probe.
