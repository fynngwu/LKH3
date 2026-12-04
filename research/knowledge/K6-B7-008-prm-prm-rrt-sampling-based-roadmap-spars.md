# K6-B7-008 — PRM / PRM* / RRT* sampling-based roadmap sparsification

- **Domain:** robotics, sampling-based motion planning
- **Route:** B7
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** CAND, INIT
- **Scores:** gain=2 match=2 scope=3 overhead=3 difficulty=3 maturity=4 novelty=3 cheap=4 → priority=9
- **Sources:** https://arxiv.org/pdf/1404.2334 (Gammell, Srinivasa, Barfoot, *Informed RRT\**, arXiv 1404.2334v3; fetched). Supported verbatim: RRT* 'asymptotically find the optimal path from the initial state to every state in the planning domain'; 'Graph-based searches, such as A*, are often resolution complete and resolution optimal'; the informed subset `X_fb = {x | ||x_start − x||_2 + ||x − x_goal||_2 ≤ c_best}` contains every state that can improve the current solution; Thread 1 (obstacle-free linear convergence) under uniform sampling of the informed subset; the propeller handle for the informed subset (equation 5). NOTE: the Informd RRT* paper is a *follow-up*; RRT*/PRM*'s own proof (Karaman–Frazzoli) was not fetched.

## 1. Origin problem and history
Sampling-based planners trade completeness for dimension-independence: build a graph from samples (PRM) or a tree (RRT), then search it. RRT*/PRM* added rewiring and a shrinking connection radius so that the solution converges to the optimum with probability one as samples grow.

## 2. Core mechanism and data structure
Sample x; connect to neighbours within radius r(n); rewire neighbours whose cost through x is smaller. `[LIT-UNVERIFIED]` r(n) = γ (log n / n)^{1/d} for PRM* and the same in RRT*; the constant γ must exceed a critical value tied to the free-space geometry.

## 3. Why it wins
The shrinking radius keeps the expected number of neighbours O(log n) while the graph stays dense enough to contain near-optimal paths — a *coverage guarantee*, not a heuristic.

## 4. Complexity
`[LIT]` asymptotic optimality is about the number of samples → ∞; per-sample work is O(log n) neighbour queries; memory O(n log n) edges.

## 5. Implementations
OMPL (**3-clause BSD**, licence fetched) implements PRM/RRT*/Informed RRT*/BIT*. Vendoring is licence-clean but brings a huge dependency.

## 6. Preconditions and known limitations
The guarantee is asymptotic in samples; on a finite `n = 1000` point set there are only n samples total, so the 'denser graph' limit is the complete graph. The mechanism is meaningless for a fixed finite TSP instance unless one samples *extra* points, which changes the problem.

## 7. TSP sub-problem match
Only as a *candidate graph* heuristic: PRM*'s message 'O(log n) neighbours with a shrinking radius preserves near-optimal tours' is a hypothesis about candidate graphs. Our suite already measures DELAUNAY (≈ 1–6 neighbours/node) against ALPHA/5 (R1 F3): the Delaunay candidate set *is* the geometric instance of a small-radius graph, and R1 P3 shows it reaches the same dual bound — so the sparsification question is essentially answered by existing measurements.

## 8. Transfer: whole algorithm or mechanism only
mechanism only; the asymptotic guarantee does not transfer to a fixed instance.

## 9. Target instance families
Large n (fnl4461, u5k+) where candidate generation cost dominates (R1 F2); the geometric sparsifier already used is Delaunay.

## 10. Integration with LKH or our stack
`CAND`: a PRM*-radius-based candidate set is a variant of LKH's `CANDIDATE_SET_TYPE`; the interface exists.

## 11. Expected gain and its source
[HYP] ≤ 0 ppm at n ≤ 5k given R1 P3; falsified if an r(n)-radius candidate set beats DELAUNAY on cost-at-budget on 6 instances. The stated prediction is a *negative*.

## 12. Expected cost
Preprocessing O(n log n) for a k-d tree; memory O(n log n) edges.

## 13. Minimal falsifiable experiment
Cheapest decisive test is already done in R1 (DELAUNAY vs ALPHA at B=60, u5k): no measurable difference. Any further test is a candidate-set sweep, i.e. R1's closed line.

## 14. Prior TSP attempts
`research/notes/r1-anytime-scheduling.md` P2/P3: Delaunay (a sparse, radius-like graph) matches ALPHA's dual bound and the final cost. Closed.

## 15. Risks and kill criteria
Screens out: the promise (asymptotic coverage) does not apply to a fixed instance; the finite-instance content is the candidate graph, already measured.

## 16. Probe
Screened out by R1 measurement.

## 16. Probe
No new probe; the decisive finite-instance comparison (Delaunay vs ALPHA candidates) is already in `research/notes/r1-anytime-scheduling.md` P2/P3 (cited, not re-run).
