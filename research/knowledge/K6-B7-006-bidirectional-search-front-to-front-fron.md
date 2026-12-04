# K6-B7-006 — Bidirectional search (front-to-front / front-to-back, termination condition)

- **Domain:** robotics / path planning (search)
- **Route:** B7
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** textbook
- **Modules:** SUBSOLVE
- **Scores:** gain=2 match=1 scope=2 overhead=2 difficulty=2 maturity=4 novelty=2 cheap=4 → priority=8
- **Sources:** https://en.wikipedia.org/wiki/Bidirectional_search (fetched). Supported: two simultaneous searches meeting in the middle, O(b^{d/2}) each in the tree model; "it is only necessary to be able to find, given any node n, the set of parent nodes of n"; the '(u,v,D)' notation; front-to-front heuristics are "excessively computationally demanding". Not a primary source; no numbers taken from it.

## 1. Origin problem and history
Bidirectional Dijkstra/A* runs a forward search from the start and a backward search from the goal, alternating by key, and stops when the frontiers meet under a valid termination rule.

## 2. Core mechanism and data structure
Two OPEN sets; expand the side with the smaller top key; stop at the first meeting whose combined cost is ≤ the other side's top key; front-to-front uses min over the opposite frontier.

## 3. Why it wins
Splits the exponential frontier; total work ~ 2·b^{d/2} instead of b^d.

## 4. Complexity
[LIT] O(|E|) per side, memory O(|V|) per side.

## 5. Implementations
Every search library; nothing to vendor for TSP.

## 6. Preconditions and known limitations
Needs a start and a goal. The TSP has neither — the 'terminus' is the tour itself.

## 7. TSP sub-problem match
The only TSP-shape with two fronts is meeting in the middle of a *path* construction (Held–Karp halves a tour in the middle; the DP state is (subset, endpoint)), which is exponential and belongs to B3.

## 8. Transfer: whole algorithm or mechanism only
analogy-only.

## 9. Target instance families
None usefully.

## 10. Integration with LKH or our stack
None.

## 11. Expected gain and its source
n/a.

## 12. Expected cost
n/a.

## 13. Minimal falsifiable experiment
Screened out; no experiment.

## 14. Prior TSP attempts
Held–Karp's middle-meeting variant is the classical bidirectional TSP object ([LIT] Held–Karp Wikipedia page fetched: 'analogous to a bidirectional search starting at 1 and meeting at midpoint e'); it is a constant-factor DP improvement, not a search mechanism.

## 15. Risks and kill criteria
No goal node; drops out.

## 16. Probe
Screened out.
