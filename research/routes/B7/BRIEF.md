# B7 — route brief (Round 6, CDM)

**Read first, in this order:** `AGENTS.md` → `research/ROUND6_CHARTER.md` →
`research/domains/PRIOR_COVERAGE.md` → `research/RESEARCH_STATE_ROUND6.md` →
`research/templates/{TECHNIQUE_PROFILE,DOMAIN_REPORT,TRANSFER_HYPOTHESIS}.md`.

**Write scope:** `research/domains/B7-*.md`,
`research/knowledge/K6-B7-*.md`, `research/hypotheses/H6-B7-*.md`,
`research/routes/B7/`, `tsp/routes/r6_b7/`. Nothing else. Do not commit.

**Deliverables:** (1) domain report 150–300 lines; (2) 10–14 technique profiles,
all 15 sections, ≥4 deep dives; (3) 2–3 transfer hypotheses; (4) `REPORT.md` +
`HANDOFF.md`; (5) append your rows to `research/knowledge/INDEX.md` and
`research/hypotheses/INDEX.md`.

**Domain:** robotics, path planning and autonomous navigation

## Seeds (not a ceiling — add what you find)

- A*, Dijkstra, bidirectional search, ALT (landmark) heuristics, contraction hierarchies for speedup
- Anytime search: ARA*, Anytime Repairing A*, anytime dynamic programming, suboptimality bounds
- Incremental search: D* Lite, LPA*, Lifelong Planning A*, D* — reuse of previous search results
- Jump Point Search, symmetry breaking in uniform-cost grids
- Sampling-based planning: PRM, PRM*, RRT, RRT*, asymptotically optimal sampling, informed RRT*, BIT*
- Lattice planners, motion primitives, state-lattice search, Hybrid A*
- Trajectory optimisation: CHOMP, STOMP, TrajOpt, sequential convex programming
- Elastic bands, potential fields, vector field histograms
- Model predictive control / receding-horizon optimisation; rolling-horizon decomposition
- Hierarchical planning (HTN, task-and-motion planning), options
- Multi-agent path finding: conflict-based search (CBS), prioritised planning, MAPF lower bounds
- Visibility graphs, cell decomposition, roadmap sparsification

## Questions that must be answered somewhere in your report

1. **D* Lite / LPA*** reuse a search tree when the world changes locally. LKH re-descends from scratch every trial (8–13 ms at n=2.4k) even though a double-bridge changes 4 edges. Can an incremental search structure (with consistent/inconsistent node bookkeeping) make a trial cost proportional to the changed region? This is the highest-value engineering transfer in the round if it works.
2. **Anytime search with a suboptimality bound**: ARA* returns a solution within ε of optimal at any time and tightens ε. Does the TSP analogue (an incumbent plus a bound on how far it can be from the best reachable tour) exist, and can it drive `BUDGET`?
3. **Conflict-based search** repairs a multi-agent solution by branching on conflicts. Merging subtours is a conflict-resolution problem: is CBS's two-level structure (high-level conflict tree, low-level constrained search) a better `MERGE` than patching/GPX?
4. **Receding-horizon / MPC**: optimise a window, commit the first part, re-plan. LKH's tour is global; is a rolling-horizon local search over a *tour window* different from the closed exact-window experiments (0 ppm)?
5. What is the TSP analogue of a **heuristic function**? `h(n)` in A* is a lower bound to go; is there a cheap admissible estimate of "cost still to be added if I keep this partial tour", and does it prune anything?
6. Sampling-based planners trade completeness for speed with a *coverage* guarantee. Does a PRM*-style sparsification of the candidate graph preserve near-optimal tours at O(n) edges?

## Boundary — these belong to another route, do not duplicate

- A*/Dijkstra as a shortest-path primitive → B1/B3 as needed; you own the *reuse*, *anytime* and *conflict* mechanisms.
- Contraction hierarchies → B2.
- Trajectory optimisation's numerical core (trust region, SCP) → B4.
- MAPF's combinatorial core (matching, flow) → B2/B3.
- MCTS → B12.

## Prior-coverage hooks (read the linked records before claiming novelty)

- Round 4 `research/notes/lead-round4-candidates.md` — per-trial cost and the "persistent don't-look bits / perturbation-local repair" bet, listed as the highest-value **untested** lever. Read it before proposing anything about trial cost; it already contains the argument.
- `F4-LS-001/002/003` — elapsed-trial fraction, repeat detection, last-improvement fraction: measured features at seed-noise level.
- `E5-A7-002` — zero-gain exits are worse than double bridges; any "reuse the previous tour" scheme must beat that.
- `E4-RE-002` — the difference structure that an incremental structure would have to represent.
- R1 (`research/notes/r1-anytime-scheduling.md`) — anytime scheduling measurements; stall-triggered restarts were negative.
- LKH's `LinKernighan.c:60-70` reactivates **all** nodes every trial (Round-4 handoff) — the concrete target for incremental don't-look bits.

## Optional probe

At most one ≤2-minute single-process probe on ≤3 dev instances, only if it
changes a ranking. No LKH timing runs. Record command + artifact or write "no
probe".
