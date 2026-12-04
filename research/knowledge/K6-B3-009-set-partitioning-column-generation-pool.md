# K6-B3-009 — Set-partitioning / column generation as a certified path pool

- **Domain:** operations research (Dantzig–Wolfe, column generation, branch-and-price)
- **Route:** B3
- **Owner:** b3-or2
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production (for VRPTW; research for TSP itself)
- **Modules:** CAND, MERGE
- **Scores:** gain=3 match=3 scope=3 overhead=4 difficulty=5 maturity=4 novelty=4 cheap=1 → priority=6
  (3+3+4+1+4−4−5 = 6)
- **Sources:** none fetched this session for the column-generation mechanism itself
  (Desrosiers–Lübbecke, Baldacci et al. are [LIT-UNVERIFIED]). The OR-tools routing code
  fetched this session (`https://raw.githubusercontent.com/google/or-tools/stable/ortools/constraint_solver/routing_insertion_lns.cc`
  and `routing_filters.h`/`.cc`) supports only the *recombination* half (see §2 and §5);
  licence: Apache 2.0 (`https://raw.githubusercontent.com/google/or-tools/stable/LICENSE`,
  read).

> **Evidence tag key (applies to this file).** `[DOMAIN]` = read from the fetched origin
> source tree / fetched repository (named inline); `[LIT]` = a fetched page supports it;
> `[HYP]` = our conjecture with a falsification condition; `[MEASURED]` = our run, with
> command and artefact; `[LIT-UNVERIFIED]` = standard knowledge quoted from memory, no
> numbers. Sections 1–15 are the charter's 15 mandatory fields.

## 1. Origin problem and history

Set partitioning over elementary routes, solved by column generation, is the standard exact
method for vehicle routing with many side constraints; for the pure TSP it gives the same
LP as the subtour LP under a different column decomposition (paths + covering rows), and
the pricing problem is a shortest path with resource/reduced-cost constraints
[LIT-UNVERIFIED]. The relevant *heuristic* contribution is the recombination pool: generate
many good disjoint path columns, then solve a small set-covering over them. OR-tools'
routing solver packages this as ruin-and-recreate operators over a `next`-variable model:
`FilteredHeuristicCloseNodesLNSOperator` removes a node and its neighbour, then calls a
heuristic `BuildSolutionFromRoutes` on a partially removed solution
(`routing_insertion_lns.cc:302-420`); `BasePathFilter::Accept` validates the reinsertion by
walking only the touched paths (`routing_filters.cc:726-790`).

## 2. Core mechanism and data structure

[LIT-UNVERIFIED, textbook] Covering LP `min Σ c_P x_P, Σ_{P∋v} x_P ≥ 1, x ≥ 0` with columns
restricted to paths. At each iteration: solve the restricted LP, get vertex duals y_v ≥ 0,
price by solving `min_P c_P − Σ_{v∈P} y_v` (a resource-constrained shortest path), add the
most negative column(s). The dual certificate: every edge (u,v) with `c_uv > y_u + y_v`
cannot be in any improving *column*, but — crucially — that is about columns, not tours, and
the covering relaxation is weaker than the tour polytope.

Data: columns as vertex sequences with their cost and a bitset of coverage; duals as
float vector; a pool keyed by column bitset.

[DOMAIN, OR-tools, fetched] The recombination side: `BasePathFilter::Accept(delta,
deltadelta, objective_min, objective_max)` (signature at `routing_filters.h:974`) only
re-validates paths *touched* by the change, using precomputed ranks; `PathEnergyCostChecker`
maintains an incremental accepted cost. Detection of a "neighbourhood" change (LNS) is
`lns_detected_` when a Next var in the delta is unbounded.

## 3. Why it wins (in its origin field)

In routing, the column pool is where *historical* good paths persist, and the pricing duals
tell exactly which new path could pay. The recombination is cheap because only touched
paths are recomputed.

## 4. Complexity

[LIT-UNVERIFIED] Restricted LP: one LP per iteration over the pool; pricing: O(pool ×
path length) for evaluation, the hard part is the constrained shortest path. For TSP with
a k-candidate graph and no side constraints, the elementary path pricing is NP-hard
(resource-constrained path) and only pseudo-polynomial DP applies.

## 5. Implementations

- OR-tools routing (fetched: `routing_insertion_lns.cc`, `routing_filters.{h,cc}`;
  Apache 2.0; production). Provides the recombination + incremental filter, *not* the LP
  column generation.
- Concorde `FMATCH/fmatch` (fractional 2-matchings; README lists it) — LP-side, not
  column generation.
- No TSP-specific column-generation code fetched.

## 6. Preconditions and known limitations

- Needs an LP solver with column generation at n = 1k–10k: memory and time heavy on this
  host (1–3 GB free).
- The covering LP's duals are *weaker* than the subtour LP's; a fixing certificate from them
  is vacuous even earlier than the 1-tree one measured in K6-B3-015.
- Columns from one incumbent do not compose: the programme already measured that exact
  recombination of segment-level pieces on a mature tour gives 0 ppm
  (`research/notes/r2-block-lns.md`).

## 7. TSP sub-problem match

`CAND` (edges that appear in negative-reduced-cost columns) and `MERGE` (recombine columns
into a tour). The brief's question is exactly whether a dual-certified edge set is better
than a distance rank. Given the closed candidate-ranking line (`E4-RK-001`) and the measured
weakness of the bound, the honest answer at this point is: the certificate would certify a
*weaker* object (columns, not tours) than the 1-tree certificate that is already vacuous.

## 8. Transfer

`mechanism`, but the surviving half is the *recombination with incremental validation*
(OR-tools' `BasePathFilter`), not the column generation. That half is closed for us:
destroy-and-repair on mature tours measured 0 ppm.

## 9. Target families

Clustered instances where good disjoint path columns exist and cover the instance with few
columns; uniform instances where the optimal tour's paths interleave.

## 10. Integration

As a stage producing a `CandidateFile` from column edges, plus a set-covering re-solve in
numpy (pool ≤ few hundred columns → trivial). Interface: existing `CandidateFile`.

## 11. Expected gain

[HYP] 0–0.5 % tour cost; falsified if recombining the pool at a fixed trial budget yields
< 0.1 % on 6 dev instances (the predicted outcome, given r2-block-lns 0 ppm).

## 12. Expected cost

Pricing DP per column: O(n·k·L) with L path length cap; LP re-solve per iteration; at 10k
the pool grows to thousands. High.

## 13. Minimal falsifiable experiment

Offline, no LP: take an LKH incumbent, enumerate the best `m = 200` disjoint path columns by
cost (greedy), solve the set-covering over them with scipy `milp` at n = 1k, and see
whether the covering optimum is below the incumbent. Cost ≈ 30 min. If not below, the pool
adds nothing.

## 14. Prior TSP attempts

`research/notes/r2-block-lns.md` (0 ppm exact recombination on mature tours), `E4-RK-001`
(candidate ranking closed). PRIOR_COVERAGE lists "column generation / set partitioning:
OPEN — never tested" for this programme; this profile closes the *generator* idea on the
strength of those two records plus the bound-weakness argument, but does not run the LP.

## 15. Risks and kill criteria

1. Bound weaker than 1-tree → certificate vacuous. 2. Pool columns do not compose (0 ppm).
3. LP memory/time at n ≥ 5k on this host.
Kill: the §13 pilot showing the covering optimum ≥ incumbent cost (expected).
