# K6-B7-014 — HTN / task-and-motion planning: hierarchical decomposition with a commitment hierarchy

- **Domain:** AI planning / robotics
- **Route:** B7
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** research-frontier
- **Modules:** DECOMP, COARSE
- **Scores:** gain=2 match=2 scope=3 overhead=3 difficulty=4 maturity=2 novelty=3 cheap=3 → priority=4
- **Sources:** https://raw.githubusercontent.com/caelan/pybullet-planning/master/README.md (fetched; 'a repository of PyBullet utility functions … task and motion planning (TAMP)' — README only, no method read) and https://raw.githubusercontent.com/moveit/moveit/master/LICENSE.txt (BSD-3-Clause, fetched) / https://raw.githubusercontent.com/moveit/moveit_task_constructor/master/LICENSE.txt (BSD-3-Clause, fetched). **No HTN paper was fetched**; HTN statements are `[LIT-UNVERIFIED]`, no numbers.

## 1. Origin problem and history
[LIT-UNVERIFIED] HTN planning decomposes abstract tasks into subtasks until primitive actions remain; task-and-motion planning interleaves symbolic task planning with geometric motion validity, because the symbolic abstraction can propose infeasible geometric plans.

## 2. Core mechanism and data structure
A hierarchy of methods: task → subtasks → … → actions; the plan is the leaf sequence; geometric checks happen at leaves (or as a lazy validity check).

## 3. Why it wins
Why it wins in robotics: it prunes by commitment (a task's subtasks constrain the geometric search) instead of by search over all motions.

## 4. Complexity
[LIT-UNVERIFIED] exponential in the worst case; efficient on realised hierarchies.

## 5. Implementations
`pybullet-planning` (TAMP utilities; licence not fetched) and MoveIt Task Constructor (BSD-3, fetched).

## 6. Preconditions and known limitations
Needs a *task decomposition* that is semantically meaningful (a kitchen task decomposes into pick/place). The TSP has no such decomposition: any 'subtask' is an arbitrary subset of cities, and E5-A5-001 shows the coarse (between-cluster) layer is never improving at a 2-opt optimum.

## 7. TSP sub-problem match
`COMPRESS`/`COARSE` — already explored by Round 5 (E5-A8-002: 'progressive mesh split has no tour analogue'; E5-A8-003: 'multilevel coarsening is a restricted S1 objective'), i.e. the empirical answer is that no tour hierarchy has the meaning HTN needs.

## 8. Transfer: whole algorithm or mechanism only
analogy-only.

## 9. Target instance families
Clustered instances, where a 'cluster' hierarchy is natural — but E5-A5-001 closes exactly that.

## 10. Integration with LKH or our stack
None.

## 11. Expected gain and its source
0 ppm predicted; the closed Round-5 results are the prediction.

## 12. Expected cost
n/a.

## 13. Minimal falsifiable experiment
No experiment.

## 14. Prior TSP attempts
Closed: E5-A5-001, E5-A5-003, E5-A8-002, E5-A8-003.

## 15. Risks and kill criteria
Screened out.

## 16. Probe
Screened out.
