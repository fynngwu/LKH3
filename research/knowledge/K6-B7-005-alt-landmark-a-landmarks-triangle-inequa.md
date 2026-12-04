# K6-B7-005 — ALT / landmark (A*, Landmarks, Triangle inequality) lower bounds

- **Domain:** robotics, path planning (heuristic speed-up)
- **Route:** B7
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** CAND, BUDGET
- **Scores:** gain=3 match=2 scope=3 overhead=3 difficulty=3 maturity=4 novelty=4 cheap=4 → priority=10
- **Sources:** https://www.cs.princeton.edu/courses/archive/spr06/cos423/Handouts/EPP%20shortest%20path%20algorithms.pdf (Goldberg–Harrelson–Kaplan–Werneck, COS 423 handout on point-to-point shortest paths). Supported verbatim: the landmark lower bound `dist(v,w) ≥ max{dist(A,w) − dist(A,v), dist(v,A) − dist(w,A)}` derived from the triangle inequality, "A good landmark appears 'before' v or 'after' w", "More than one landmark: pick maximum (still feasible)", "select a constant number of landmarks (we use 16); for each landmark, precompute distance to and from every vertex". Numbers in that slide are road-network speeds and are NOT quoted here.

## 1. Origin problem and history
ALT (A* + Landmarks + Triangle inequality) replaced pure geometric heuristics on road networks; a handful of landmarks give strong, still-admissible lower bounds on any pairwise distance, which is what routing queries need.

## 2. Core mechanism and data structure
Pick k landmarks A_1..A_k; precompute d(A_i, v) and d(v, A_i) for all v (k·n floats). Query bound: h(v) = max over i of max(d(A_i,t) − d(A_i,v), d(v,A_i) − d(t,A_i)). Uses the triangle inequality twice; pick the max of the k candidates.

## 3. Why it wins
The bound is free at query time (k lookups) and exploits the fact that a landmark 'behind' the pair gives a nearly exact value; the max over landmarks is still admissible.

## 4. Complexity
Preprocessing O(k·(n+m)) Dijkstra runs; memory O(k·n); query O(k) per node pair. Mandatory precondition: non-negative weights so the triangle inequality holds.

## 5. Implementations
Vendored idea only; the handout is a lecture slide deck, no code. Grainger/GraphHopper provide implementations but were not fetched.

## 6. Preconditions and known limitations
TSP: the bound is good for a *distance matrix* query, but the TSP has no 'source–target pair' to bound. On Euclidean instances the Euclidean distance already is an (admissible, though weak) bound. On EXPLICIT non-metric matrices the triangle inequality fails and ALT lower bounds are invalid — a hard precondition failure.

## 7. TSP sub-problem match
The only place a lower bound is used in a TSP solver is the 1-tree/LP relaxation (`B3`/`B4` own it). ALT would bound `c(u,v)` values, which is exactly what `CAND` filtering already uses α/π for (E4-DU-002: LKH's α is a subpath-max, i.e. a different, already-good bound).

## 8. Transfer: whole algorithm or mechanism only
mechanism; the admissibility argument survives, the geometric usefulness does not (Euclidean distance is already admissible and tighter than a 2-landmark difference for close pairs).

## 9. Target instance families
EXPLICIT non-Euclidean matrices only, where a landmark MST/1-tree chord could tighten pair bounds; Euclidean families gain little.

## 10. Integration with LKH or our stack
No integration point without inventing one; a candidate-file post-filter that drops candidate edges (u,v) whose ALT bound exceeds a threshold would be the only interface — this is exactly E4-RK-001's candidate admission, already closed.

## 11. Expected gain and its source
[HYP] 0–50 ppm, and only on EXPLICIT instances; falsified if no dev EXPLICIT instance shows a candidate-set improvement.

## 12. Expected cost
k·n memory (k = 16 → 128 n bytes), one bound per candidate edge.

## 13. Minimal falsifiable experiment
Not worth a separate experiment: it is subsumed by the closed candidate-admission line. Cheapest decisive test would be a candidate-set comparison on 4 EXPLICIT dev instances (≈ 30 min).

## 14. Prior TSP attempts
Tried and closed: static candidate re-ranking / admission (`E4-RK-001`, `E4-AUX-001`), α-ordering negatives (`E4-DU-002`, `E4-DU-003`).

## 15. Risks and kill criteria
Screened out by prior negative (candidate admission is closed); the only surviving variant needs EXPLICIT non-metric instances the suite barely has.

## 16. Probe
Screened out, no probe.
