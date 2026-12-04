# K6-B7-003 — Conflict-Based Search as a subtour-merge primitive (high-level conflict tree + low-level constrained search)

- **Domain:** robotics, multi-agent path finding (MAPF)
- **Route:** B7
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production (MAPF solvers: libMultiRobotPlanning ships CBS, ECBS, ICBS)
- **Modules:** MERGE, SUBSOLVE, GLOBAL
- **Scores:** gain=3 match=3 scope=3 overhead=3 difficulty=3 maturity=4 novelty=5 cheap=3 → priority=3+3+4+3+5−3−3=12
- **Sources:**
  - https://raw.githubusercontent.com/whoenig/libMultiRobotPlanning/master/LICENSE — MIT License (whoenig, 2017), fetched verbatim; the repository documents CBS/ECBS/ICBS implementations (LICENSE only; solver list is `[LIT-UNVERIFIED]` memory of the repo README, not fetched).
  - https://raw.githubusercontent.com/atb033/multi_agent_path_planning/master/LICENSE — MIT License (Ashwin Bose, 2019), fetched verbatim; a Python MAPF repository with CBS and prioritised planning.
  - `tsp/routes/r6_*` — no CBS implementation in this repository.
  - **NOT fetched:** the CBS paper (Sharon, Stern, Felner, Sturtevant).  Every CBS-specific statement
    below that is not a fetched licence therefore carries `[LIT-UNVERIFIED]` and no numbers.

## 1. Origin problem and history

`[LIT-UNVERIFIED]` Conflict-Based Search (Sharon, Stern, Felner, Sturtevant; AAMAS/IJCAI 2012 and the
AI journal version 2015) solves MAPF optimally by turning the joint problem into a *constraint tree*:
each node of the high-level tree fixes a partial assignment (a set of per-agent constraints), and the
low level solves each agent independently under those constraints.  It replaced exponential joint
A* with a best-first search over *conflicts*.

## 2. Core mechanism and data structure

`[LIT-UNVERIFIED]` but standard, and stated here in the form an implementer needs:

```
High-level node N: (set of constraints C, per-agent paths {p_i}, cost = sum_i cost(p_i))
root:            C = ∅, p_i = shortest path for agent i in the free graph
expansion of N:  find the FIRST conflict of the solution — a pair (i,j) and a
                 (location, time) or (edge, time) they share
                 -> two children:
                    N1 = (C ∪ {agent i cannot be at v at t}, ...)
                    N2 = (C ∪ {agent j cannot be at v at t}, ...)
                 each child re-solves ONLY the constrained agent (low level:
                 A*/dijkstra with forbidden (v,t) or (u,v,t)), keeps other paths
                 from N.  A node without conflict is a solution.
OPEN:            min-heap keyed by the node cost (sum of path costs); first
                 conflict-free node popped is optimal (proof: a node's cost is a
                 lower bound on all its descendants, and the optimal joint
                 solution is a descendant of every node on the path to it).
Bound-quality:   node cost is admissible but in general NOT a lower bound on
                 the joint optimum (the sum of independent path costs ignores
                 future conflicts).  CBS therefore exhausts nodes in cost order
                 until the first conflict-free pop.
ECBS (Barer et al.): request the low level to return a w-suboptimal path and to
                 prune nodes whose cost > w * root cost -> w-suboptimal answer.
```

The two-level split is the *whole* idea: a conflict is a local, nameable defect; fixing it is a
local, constrained re-solve; the other agents' work is reused untouched.

## 3. Why it wins

Because the branching factor is 2 (one constraint per side) and every expanded node's cost is a lower
bound on its subtree, so the first solution popped is optimal *without ever solving the joint
problem*.  The reuse is the per-agent paths: a conflict fix re-solves one agent against its own
graph, an `O(|V| log |V|)` operation, instead of the joint product.

## 4. Complexity

`[LIT-UNVERIFIED]` worst case exponential in the number of conflicts; each node = one constrained
single-agent shortest path.  Memory: the tree (paths shared by pointer).  No numbers borrowed.

## 5. Implementations

- `whoenig/libMultiRobotPlanning` — C++, **MIT** (LICENSE fetched verbatim).
- `atb033/multi_agent_path_planning` — Python, **MIT** (LICENSE fetched verbatim).
- No TSP-side CBS implementation found; nothing to vendor directly, but the two above are readable
  references for the tree/branching code (≈ 200–400 lines each, `[LIT-UNVERIFIED]` size estimate).

## 6. Preconditions and known limitations

CBS needs (a) a **partially separable** object: the solution is a *tuple* of paths, and a conflict is a
pair of components sharing a resource at a time; (b) constraints that are **local and additive** —
"agent i may not be at v at t" restricts exactly one component and is realised exactly one way; (c)
explosion: `[LIT-UNVERIFIED]` the tree grows exponentially in the number of pairwise conflicts and CBS
is known to fail on dense instances; ECBS trades optimality for tractability.

## 7. TSP sub-problem match — the mapping that is honest

`[MEASURED]` source reading: LKH never holds a union of subtours at trial time — `Connect.c`'s
comment says it connects degree-one nodes of a minimum spanning tree, and `PatchCycles.c` patches the
M ≥ 2 cycles that a non-feasible k-opt move would create.  Subtours do exist in two places: the
**1-tree / ascent** structure (degree exceptions), and **external tours** handed to `MergeWithTour*`
(e.g. LKH's EAX or our own constructions).  A repair that stitches disjoint tours is a *merge*
problem (`MERGE`, charter §3); this record treats it as such, not as LKH-internal.

**What the B7 probe says about this (D6-B7-001, `[MEASURED]`, ORACLE-CEILING, see K6-B7-001 §16).** On the reference tour, the kick plus
a 30-move 2-opt descent raises the cost in 16/16 runs (`pr1002` +9 549 … +24 973, `fnl4461`
+1 886 … +9 183).  So a kick's cycles were *not* patched in any recorded run: the patch channel is
present in the code path but silent on this instrument, and the probe therefore gives the
cycle-patching branch **no** supporting evidence, only the absence of a refutation.  The mapping
below is written for the *repair* case (patch the cycles), because that is where the coupling is.

The CBS reading (repair case):The CBS reading (repair case):

```
"agents"        := the alternating cycles a non-feasible k-opt move would create (or, for a tour
                   merge, the tours to be stitched)
"conflict"      := an endpoint pair (a in cycle S1, b in cycle S2) that the current patch wants to
                   interleave but that is blocked (a already used, b already used, the patch would
                   close a premature cycle, or the two edges violate the alpha/backbone exclusion)
"constraint"    := "endpoint a must NOT be linked to endpoint b" (a forbidden-pair constraint)
high level      := a min-heap of partial merge assignments keyed by (cost of assigned links) + a
                   lower bound on the still-unassigned links
low level       := given a set of forbidden pairs, find the minimum-gain perfect matching / minimum
                   spanning tree over the free endpoints   (O(k^3) Hungarian, k = free endpoints)
```

**Where it breaks:** the CBS correctness argument needs (i) the per-child cost to be a lower bound on
its descendants — true here, since assigning links can only add cost; and (ii) the "first conflict-free
answer is optimal" step — this *fails* unless the low level returns an *exact* optimum for the
constrained subproblem *for the whole tuple*.  In MAPF the tuple decomposes into independent
single-agent problems; in a merge, all subtours are coupled by the matching, so the low-level problem
is a *global* one and the high-level tree degenerates into branch-and-bound over forbidden pairs.
That is a real algorithm (it is branch-and-bound with pair exclusions), but it is **not** CBS's
structure and it is **not** new (see §14: DP for TSP merging).

## 8. Transfer: analogy-only

`analogy-only` for the optimality argument; `mechanism` for one specific ingredient — the
**first-conflict branching with a 2-way split and a maintained lower bound**.  What does not transfer:
independence of components, and the guarantee that the first conflict-free pop is optimal.

## 9. Target instance families

Where subtours exist and are few: `patch`-style construction (`INITIAL_TOUR_ALGORITHM=NEAREST` /
`GREEDY` leaves many fragments, `KOENIGS`/`PATCH` variants), clustered instances where a windowed
merge joins 3–8 segments (E4-RE-002 case 1: "at most 3 simultaneous exchanges"), and grid instances
where a geometric merge has many near-ties.

## 10. Integration with LKH or our stack

Interface: `SRC/Connect.c` / `SRC/PatchCycles.c` (constraint = "these two endpoints may not be linked"), or
`MergeWithTourIPT.c` / `MergeTourWithBestTour.c` (constraint = "this tour edge may not be reused").
A CBS-style layer would wrap the merge and run the low-level matching under forbidden pairs.

## 11. Expected gain and its source

`[HYP]` Source of gain: **better merges** (fewer edges lost when stitching), paid for by a
bounded tree.  Bracket: 0–0.5 % gap reduction on patch-initialised runs at n = 1k–5k, falsified if
< 100 ppm improvement on 6 dev instances at 3 seeds.  Note the ceiling: `[MEASURED]` E5-A5-001 found
the best *coarse* (between-cluster) move is never improving at a 2-opt optimum in 10 clustered
instances, n ≤ 10 — merges matter far less once a descent has run, so this can only help
*construction*, not repair.

## 12. Expected cost

Low level: one matching per tree node, `O(k³)` for `k` free endpoints; high level: branching 2 per
conflict.  At `k ≤ 8` (the merges E4-RE-002 sees) this is microseconds; the tree is the risk.

## 13. Minimal falsifiable experiment

| item | value |
|---|---|
| design | replace LKH's patch/IPT merge by a branch-and-bound over forbidden link pairs (= the CBS *analogue*, explicitly **not** claimed to be CBS) on `patch`-initialised runs |
| instances | `c1k`, `fl1400`, `u1k`, `pr2392`, `d1291`, `pcb3038` (6 dev) |
| pre-existing evidence | the probe's `c_after_descent` column: kick + 30-move 2-opt raises the reference tour in 16/16 runs, so the patch channel was never exercised |
| control | LKH default merge, same seeds (1–3), same `TIME_LIMIT` (10 s) |
| success threshold | ≥ 100 ppm lower cost at equal budget on ≥ 4 of 6, and never worse on any |
| pre-registered stop | if the tree's node count exceeds 10 000 on ≥ 2 instances, abandon (explosion) |
| cost | ≈ 36 runs + implementation ≈ 1 day |
| artifact | `tsp/routes/r6_b7/` |

## 14. Prior TSP attempts

- **Tried and closed:** dynamic-programming merge of subtours (the classical patch/DP approach in
  LKH's `Connect`/`patch`) and GPX — these are exactly the strong baselines the brief names.
- `research/empirical-findings/E5-A5-001` (coarse reordering never improves a 2-opt optimum) and
  `E5-A5-003` (exact nulls for the coarse residual) bound any merge-side gain after a descent.
- `E4-RE-002` shows the OPT−LKH gap is a bundle of 3–6 small-gain cycles, i.e. simultaneously coupled
  — the one place a *conflict-tree* (as opposed to a single merge) could pay.
- Searched "conflict-based search TSP", "CBS subtour merging": found none.  `[LIT-UNVERIFIED]` entry in
  the domain report.

## 15. Risks and kill criteria

1. **Explosion** — the tree factorises the coupled matching into many conflicts; kill at > 10 000 nodes.
2. **No gain on the coupled cases** — if the 3–6-cycle bundle (E4-RE-002 case 1) is not reducible to
   pairwise conflicts, the tree finds it only by luck.
3. **Dominated by GPX** — if GPX at the same budget is within noise, the line closes; record it.

## 16. Probe

No new probe (the block's single probe went to K6-B7-001), but the probe's `c_after_descent` column is
re-used above only to show that the patch channel was *not* exercised on 16/16 runs — the probe was
not built to measure patching, so it neither supports nor refutes the mapping.  The decisive test
still needs the implementation of §13.
