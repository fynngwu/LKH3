# K6-B12-009 — Traveling Tournament Problem: scheduling a *set of tours* (one per team) with side constraints — multi-tour construction as a TSP oracle

- **Domain:** sports / tournament scheduling (OR), a TSP with side constraints
- **Route:** B12
- **Owner:** b12-hpc
- **Date:** 2026-12-04
- **Status:** profiled — **unassigned field** (see §0)
- **Maturity:** production research (an active benchmark challenge); not a production solver
- **Modules:** INIT, DECOMP, MERGE (see §7; the vocabulary does not fit cleanly)
- **Scores:** gain=1 match=3 scope=2 overhead=2 difficulty=3 maturity=3 novelty=4 cheap=3 → priority=1+3+3+4+3−2−3=**9**
- **Sources:**
  - https://en.wikipedia.org/wiki/Traveling_tournament_problem — `[LIT]` the problem statement: each team plays every other twice (home and away), no consecutive repeats of an opponent, no more than three consecutive home (or road) games, a travel-distance matrix, all teams start and end at home, minimise total travel over the season; "a contest exists to find the best solutions for certain specific schedules". (Page is a stub; the contest link is cited there but **not fetched**, so no benchmark numbers are quoted.)

## 0. Unassigned field — why no route owns this

**Field: sports scheduling / round-robin tournament construction with travel costs
(TTP).** Scheduling theory appears in no brief; B3 owns OR/exact methods but not
timetabling; B12's seed list mentions VRP insertion, not multi-tour scheduling. The
underexplored idea is that TTP solutions are **n coupled tours** over the same point
set, with per-tour ordering constraints — a *tour ensemble*. The programme has only ever
optimised a single tour; nothing in the knowledge base represents a set of tours with
coupling constraints, and nothing analyses whether an ensemble of good tours has a
better extreme than any single k-opt trajectory (the "composite tour" question).

## 1. Origin problem and history

`[LIT]` Wikipedia (stub): the TTP asks for a double round-robin schedule minimising total
team travel subject to "no two consecutive games against the same opponent" and "no more
than three consecutive home or away games", starting and ending at home. It is a TSP over
each team's game sequence with side constraints. `[LIT]` There is a benchmark challenge
("a contest exists").

## 2. Core mechanism and data structure

Who cares for B12: **the ensemble**. A TTP solution is a set of `T` tours, each of which
visits every one of `n = T` cities exactly twice (home/away pattern), with a *global*
round structure (week `w` plays a perfect matching). The algorithmic device used in the
TTP literature (`[LIT-UNVERIFIED]`) is a **TSP oracle**: sub-problems with trivial home/
away patterns are called "no-repeat" problems and can be solved as independent TSPs, then
merged into a full schedule by repairing violations. Only the *coupled* part (the matching
structure) is searched by local moves (swapHomes, swapRounds, partialSwapRounds,
partialSwapTeams — `[LIT-UNVERIFIED]` names).

## 3. Why it wins (in its field)

Decomposition into independent TSPs makes the travel part (the only part with metric
structure) solvable by a mature TSP solver (Concorde/LKH are used in the TTP literature
`[LIT-UNVERIFIED]`), leaving a small combinatorial repair on the home/away structure. The
lesson: **separate the metric part (a TSP) from the discrete side constraints**, and use
the TSP solver as a subroutine on the metric part.

## 4. Complexity

A TTP instance has `n` teams and `2(n−1)` rounds; the schedule space is
`(2n−2)!`-ish with matching constraints; `n` in benchmarks is small (tens) so the side
problem is not large but the TSP part per team is n cities. On this host nothing matters
memory-wise: n ≤ 100.

## 5. Implementations

`[LIT-UNVERIFIED]`: the challenge's ACL/IB/INL preset competitor sets and
RobinX/XK instances are the standard benchmark families; no repository read. Not
vendored.

## 6. Preconditions and known limitations

1. TTP needs a **home/away structure** that TSP does not have; the transfer is the
   *decomposition idea*, not the constraints.
2. The TSP oracle must be called many times ⇒ `n` small (TTP n ≤ 40); on Euclidean
   n = 5k, calling an exact TSP oracle per team is impossible. The transfer is therefore
   to *many small coupled TSPs*, not to one large one.
3. The coupling moves (swap a round segment) have no Euclidean meaning — they can
   dismantle the geometry.

## 7. TSP sub-problem match

- `DECOMP`: the split into independent metric sub-problems + coupled structure,
- `MERGE`: repair to recombine tour pieces under constraints,
- `INIT`: a feasible ensemble as a construction seed.
No module describes "maintain a set of tours"; the vocabulary's single-tour assumption is
incomplete here (`## 7` of the charter: allowed, must be said — said).

## 8. Transfer: whole algorithm or mechanism only

**analogy-only** for TSP itself (no home/away structure). **Mechanism** transfer: the
"TSP oracle + small discrete repair" decomposition, which is exactly `MERGE` of
K6-B12-001's interesting-orders-free analogue — and it is what the programme's
`RESTORE`/path-merging modules already do with tours, without a formality.

## 9. Target instance families

Not applicable to the harness suite; would only matter for a *multi-tour* objective
(e.g. a set of near-optimal tours for a portal/warehouse with multiple vehicles — which
is the VRP family, owned by the scheduling seeds in the B12 brief but not requested).

## 10. Integration with LKH or our stack

LKH has **MTSP**/**PDP**/**CVRP** modes (`SRC/{MTSP2TSP,CVRP_InitialTour,Penalty_CVRP,PDPTW_Reduce}.c`, source listing read) — the actual multi-tour
interface exists in the vendored binary. A TTP analogue would be a wrapper, not a patch.
No interface proposed this block.

## 11. Expected gain and its source

`[HYP]` 0 ppm for single-tour TSP. The only conceivable gain is a *tour ensemble*
objective: if a downstream consumer wants k diverse good tours, `[HYP]` an ensemble
constructed by TTP-style decomposition beats k independent LKH seeds in diversity at
equal total cost — falsifiable, but out of the programme's objective.

## 12. Expected cost

Implementation of the oracle + repair: days; no memory issue at any plausible n.

## 13. Minimal falsifiable experiment

Only if an ensemble objective is adopted: 3 dev instances, k = 4 tours, LKH seeds
(control) vs decomposition+repair; pre-register Jaccard-edge-diversity improvement with
cost ratio ≤ 1.1. Cost ≈ 10 CPU-min. **Not recommended** this round.

## 14. Prior TSP attempts

Searched knowledge base for "tournament", "round-robin", "ensemble": none.
`[LIT-UNVERIFIED]` TTP papers routinely solve sub-problems with Concorde/LKH, i.e. the
transfer direction is TTP → TSP solver, not the reverse. Recorded as evidence that LKH
is already *the* oracle there, not a beneficiary.

## 15. Risks and kill criteria

1. Zero relevance to the single-tour objective — kill by default unless the programme
   adopts an ensemble objective.
2. The constraint layer (home/away) has no Euclidean analogue — kill if a transfer
   requires porting it.
3. Overlap with the VRP seed (B12 brief) — if VRP is in scope, this collapses into it.
