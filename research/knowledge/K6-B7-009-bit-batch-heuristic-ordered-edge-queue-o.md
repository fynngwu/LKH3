# K6-B7-009 — BIT*: batch, heuristic-ordered edge queue over an implicit random geometric graph

- **Domain:** robotics, sampling-based planning
- **Route:** B7
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** research-frontier
- **Modules:** CAND, BUDGET, SUBSOLVE
- **Scores:** gain=3 match=3 scope=3 overhead=3 difficulty=3 maturity=3 novelty=4 cheap=3 → priority=10
- **Sources:** https://arxiv.org/pdf/1405.5848 (Gammell, Srinivasa, Barfoot, *Batch Informed Trees (BIT\*)*; fetched). Supported verbatim: 'The tree is built by processing a queue of edges, Q_E, in order of increasing estimated cost of a solution constrained to pass through the edge'; 'The cost of creating the edge queue is delayed by using a vertex expansion queue, Q_V'; 'a new batch begins when the queues are empty … the samples and spanning tree are pruned of states that cannot improve the solution'; the radius update `radius(q) := 2η(1 + 1/n)^{1/n} (λ(X_fb)/ζ_n · log q/q)^{1/n}`; 'BIT* can be viewed as an extension of LPA*'; 'By processing samples in batches, its search can be ordered'. Numbers in its figures are its own benchmark and are not quoted.

## 1. Origin problem and history
Sampling planners are anytime but their expansion order is arbitrary; graph-search planners order by a heuristic but need a fixed graph. BIT* combines both: build a graph in batches, and within a batch expand edges in heuristic order (a 'lazy' lazily-built graph).

## 2. Core mechanism and data structure
Two queues: a vertex queue ordered by g_T(v) + ĥ(v) (a lower bound on outgoing edges) and an edge queue ordered by g_T(v) + ĉ(v,x) + ĥ(x). Edges are generated only from the best vertex when it can beat the best edge; a batch ends when a solution is found and both queues are empty; pruning removes states that cannot improve; a new, denser batch is added (radius shrinks).

## 3. Why it wins
Every expansion is *justified* by a bound: no edge is evaluated unless it could improve the incumbent, and the queue order is the A* order on a graph that does not exist yet. The redundancy removed is 'evaluating edges that cannot matter'.

## 4. Complexity
Per batch O(q log q); total sample count grows geometrically; each edge processed at most once per batch (`[LIT]`: 'each edge is guaranteed to only be processed once per batch').

## 5. Implementations
OMPL (**3-clause BSD**, fetched) has BIT*; also the authors' own implementations (not fetched).

## 6. Preconditions and known limitations
Needs a heuristic lower bound on 'cost to the goal through x' — i.e. a goal. Without a goal the vertex queue degenerates to cost-to-come only.

## 7. TSP sub-problem match
The *queue discipline* transfers: a 'vertex queue' of tour nodes ordered by a lower bound on the improvement reachable through them, and an 'edge queue' (candidate edge insertions) ordered by the value of testing them. This is a **BUDGET/SUBSOLVE** policy: spend candidate examinations on the pairs the incumbent's bound says can pay. Precondition: a lower bound per node.

## 8. Transfer: whole algorithm or mechanism only
mechanism; the geometric radius rule does not transfer, the lazy two-queue ordering does.

## 9. Target instance families
Where a per-node bound exists already — i.e. after a 1-tree/ascent (all instances), but the bound is per-node only via π (node potentials).

## 10. Integration with LKH or our stack
`LOCAL`: replace the fixed candidate order in `BestMove` with a dynamic queue ordered by `c(u,v) − π_u − π_v + (best gain seen through u)`. That is a change inside `BestMove`, i.e. it touches LKH's decision rule — the exact thing Rounds 1–5 found unprofitable (candidate ordering closed: `E4-RK-001`).

## 11. Expected gain and its source
[HYP] ≤ 100 ppm and probably negative at equal budget, because the ordering information is already α. Predicted gain 0–100 ppm; falsified if a lazy edge queue at equal candidate examinations does not improve cost-at-budget.

## 12. Expected cost
One heap of candidate pairs per node; memory O(n·k). Recurring per trial.

## 13. Minimal falsifiable experiment
Not cheap to test properly: needs a patch to `BestMove` and a matched candidate-examination budget. ≈ 2 days + 72 runs.

## 14. Prior TSP attempts
Candidate re-ranking is closed (`E4-RK-001`, `E4-AUX-001`); dynamic ordering over *edges* was listed as OPEN in `PRIOR_COVERAGE` B8 but is a decision rule inside LKH, which Round 6 deliberately does not re-litigate.

## 15. Risks and kill criteria
Screens out on mechanism-level overlap with candidate ordering (closed), even though the queue discipline is structurally distinct.

## 16. Probe
No probe.
