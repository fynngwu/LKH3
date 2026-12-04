# B7 — Robotics, path planning and autonomous navigation

- **Route:** B7
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Technique profiles:** K6-B7-001 … K6-B7-016 (16; deep dives 001, 002, 003, 004, 007, 009, 013)
- **Hypotheses:** H6-B7-001, H6-B7-002, H6-B7-003
- **Probes run:** one — `OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b7/probe_kick_locality.py --insts pr1002,fnl4461 --seeds 8 --kmax 30 --seg 300` → `tsp/routes/r6_b7/data/probe_kick_locality.tsv` (14 s, one process, 2 instances; results in `D6` form inside K6-B7-001 §16)

## 0. Scope and boundary

Covers: **reuse of search state across problem changes** (D*, D* Lite, LPA*, AD*), **anytime search
with a bound** (ARA*, AD*), **conflict-based repair** (CBS), **symmetry pruning on regular graphs**
(JPS), **sampling-based planning** (PRM*, RRT*, BIT*, informed RRT*), **abstraction / analytic
expansion** (Hybrid A*, state lattices), **receding horizon** (MPC, rolling-window LNS), **path
deformation** (elastic bands, potential fields), **hierarchical planning** (HTN/TAMP) and one
constraint-reasoning import (STNs).

Left to other routes, by brief: contraction hierarchies (B2), shortest-path *primitives* as such
(B1/B3 — B7 owns only reuse/anytime/conflict), trajectory-optimisation numerics (B4: trust region,
SCP), MAPF's combinatorial core (B2/B3), MCTS (B12).

Out of reach this block: no LKH runs; the only computation is one 14 s standalone probe. The
incremental-search hypothesis has **no implementation** yet — its decisive experiment is a patch, and
the probe only measures the precondition.

## 1. Why this field matters for the TSP

**1.1 The shared computational shape is not "hard" — it is "the world changes a little, the answer
must be repaired".** D* Lite assumes a fixed goal and non-negative, consistent heuristics
(`[LIT]` D* Lite: "The heuristics need to be nonnegative and consistent … obey the triangle
inequality"), but its engine is a *bookkeeping* discipline — `rhs/g`, locally inconsistent states,
a queue that contains exactly them — with no assumption about the graph's structure
(`[LIT]`: "no restrictions on the graph except that it needs to be able to determine the successors
and predecessors"). LKH's trial loop is a world-change loop: each trial replaces part of the tour and
re-descends. Testable claim: a trial that changes O(1) edges should require O(1)-plus-a-dirty-region
work, and the probe (D6-B7-001) shows **the dirty region is not O(1) under any chain/position model we
could write** — 0.42 n–1.0 n after kick + 30 accepted moves. The bookkeeping exists; the *graph* it
was designed for does not.

**1.2 Robotics' real export is the split between an abstraction used for pruning and a cost used for
correctness.** Hybrid A* searches a grid but scores a continuous path, and is explicit that the merge
loses optimality (`[LIT]`). JPS prunes by *exact* symmetry, which exists only on lattices — the paper
says so ("Regular in nature, this domain typically features a high degree of path symmetry") and its
author warns the speedups come from the symmetry present in a benchmark set. Testable claim: on
Euclidean TSP no *exact* state symmetry exists, so all pruning must be *approximate* (candidate sets,
α-ordering) — which is the programme's closed line (E4-RK-001, E4-DU-002).

**1.3 Robotics' export that survived into our plan is the queue discipline: re-use what is still
consistent, re-test only what can have become inconsistent.** LPA*'s Theorem 6 ("does not expand any
vertices whose g-values were equal to their respective start distances before") and AD*'s INCONS list
are the two statements that matter. Testable claim: LKH's existing data structures (segment list,
don't-look list, hash of visited tours) are already an LPA*-shaped state, and the only missing piece is
that the state is re-derived from the incumbent instead of persisted across trials.

**1.4 Where our field and theirs diverge in a way no transfer can fix: the objective is a single
scalar, not a trajectory.** A path planner's answer is defined by a *goal condition*; a tour solver's
by *global optimality over a permutation*. MPC's theory (recursive feasibility via terminal
constraints) and ARA*'s ε bound both need that goal/terminal object. On tour space there is no goal, so
neither theorem— only their scheduling shells — transfers.

## 2. Technique inventory

| ID | technique | mechanism in one line | maturity | modules | prio | status |
|---|---|---|---|---|---|---|
| K6-B7-001 | D* Lite / LPA* / AD* bookkeeping across kicks | rhs/g consistency, queue = inconsistent set, km for a moving start | production | RESTORE, MEMORY, LOCAL, PERTURB, BUDGET | 13 | deep-dive |
| K6-B7-002 | ARA*/AD* ε-bounded anytime | INCONS + ε-decreasing re-expansions | production | BUDGET, GLOBAL, RESTART, MEMORY | 11 | deep-dive |
| K6-B7-003 | CBS as merge/patch primitive | conflict tree, 2-way branching, low-level constrained solve | production | MERGE, SUBSOLVE, GLOBAL | 12 | deep-dive |
| K6-B7-004 | Hybrid A* analytic shot | exact solve on the relaxed part, validate against the world | production | LOCAL, SUBSOLVE, RESTORE, MERGE | 15 | deep-dive |
| K6-B7-005 | ALT / landmarks | triangle-inequality lower bounds from k landmarks | production | CAND, BUDGET | 10 | profiled |
| K6-B7-006 | Bidirectional search | two fronts meet under a termination rule | textbook | SUBSOLVE | 8 | screened-out |
| K6-B7-007 | Jump Point Search | exact lattice-symmetry pruning | production | CAND, LOCAL | 9 | deep-dive |
| K6-B7-008 | PRM*/RRT* | shrinking-radius roadmap, asymptotic optimality | production | CAND, INIT | 9 | profiled |
| K6-B7-009 | BIT* | batch + heuristic-ordered lazy edge queue | frontier | CAND, BUDGET, SUBSOLVE | 10 | deep-dive |
| K6-B7-010 | State lattices / primitives | feasibility by construction; abstraction ≠ objective | production | SUBSOLVE, LOCAL | 9 | profiled |
| K6-B7-011 | Elastic bands | deform path shape under internal/external forces | production | LOCAL, RESTORE | 8 | profiled |
| K6-B7-012 | Potential fields | gradient descent on a potential | production | LOCAL, INIT | 8 | profiled |
| K6-B7-013 | Receding horizon / MPC window | optimise a window, commit a prefix, re-plan | production | BUDGET, LOCAL, DECOMP | 12 | deep-dive |
| K6-B7-014 | HTN / TAMP | commitment hierarchy constrains lower search | frontier | DECOMP, COARSE | 4 | screened-out |
| K6-B7-015 | Simple Temporal Networks | difference constraints, compositional consistency | textbook | SUBSOLVE | 3 | screened-out |
| K6-B7-016 | D* (Stentz, original) | RAISE/LOWER replanning | production | RESTORE, MEMORY | 6 | profiled |

## 3. Deep dives — the reasoning that is not in the records

**3.1 What the probe actually settles, and what it does not.** The brief's question was "can an
incremental search structure make a trial cost proportional to the changed region?". The probe answers
the *precondition* (what is the changed region) and finds it large under two independent models: a
position-interval model (the new edges' insertion diameter reaches 0.89 n / 0.94 n) and a
chain-boundary model (0.42 n–1.0 n). The reason is structural, not sampling: a 4-opt kick is computed
on the *incumbent*, but the descent afterwards follows 2-opt moves whose candidate sets are geometric;
after 10–30 such moves the four old pieces have been re-spliced many times, so their boundaries are
smeared across the tour. A D* Lite proof is a proof about *unchanged* states; on tour space almost no
state is unchanged. The probe's anti-result is also the reason the *positive* half (node tests cut
2.5–6.2× by restricting to the dirty set) is real but fragile: the restricted campaign matched the cold
campaign's quality on `pr1002` 8/8 but only `fnl4461` 4/8.

**3.2 Why the D* Lite theorem cannot be *repaired* by renaming nodes.** One could try "node = a
position in the tour order, edge = a tour edge". Then a 2-opt move renames O(n) positions (a reversal),
worsening the locality. One could try "node = a city, edge = a candidate pair" and let `g(v)` be
"cheapest way to insert v"; then a kick changes 8 such entries — but the *objective* is not a sum over
city potentials (LKH's `Cost` is `ΣC(t,Suc t) − π_t − π_{Suc t}`, `[MEASURED]` LinKernighan.c), so
an insertion-cost DP does not bound the tour cost. Every renaming we tried buys local updates at the
price of an objective that no longer matches the tour. That is the precise sense in which "a tour has
no goal node" matters.

**3.3 ARA*/AD*: the schedule half already exists in our stack, the bound half cannot.** Round 4's
two-phase escalation (cheap QUADRANT then refined ALPHA with `INITIAL_TOUR_FILE`) *is* a decreasing-ε
schedule, discovered empirically. What is missing is the *anchor* that would make the schedule
principled — and on TSP the anchor can only be the LP/1-tree bound, which is a global bound, not a
bound on the remaining search. ARA*'s ε multiplies a heuristic that *approximates the remaining cost*;
on tour space the remaining cost of a partial tour is unknowable below the 1-tree bound, so "within ε
of optimal" becomes "within ε of the LP optimum", i.e. a statement about *feasibility of improvement*,
not about the algorithm. That is why K6-B7-002 lands on "BUDGET rule, not theorem", and why H6-B7-002's
prediction is 50 ppm at 10 s — deliberately below the noise threshold of most of the suite.

**3.4 CBS: the optimality argument does not survive the coupling, the branching does.** MAPF's CBS
works because a constraint restricts *one* agent, so the high-level cost is a lower bound and the
first conflict-free pop is optimal. A tour patch constrains the coincidence of two endpoint
pairings in a single global matching; the low-level problem does not decompose, and the first
conflict-free merge is not necessarily optimal. What is left is branch-and-bound over forbidden pairs —
a known TSP structure (DP merge, `Connect.c`+`PatchCycles.c`). The probe was built to check whether
patch events are common; after 30-move descents they were not observed on 16/16 runs (`c_after` above
the reference in every run, so a kick never repaired its cycles downward). CBS therefore has no
supporting evidence from our own instrument; it is listed for S2 matrix completeness, not nominated.

**3.5 Receding horizon: a window is not a horizon unless it has content.** MPC's value comes from the
fact that the *commit* interacts with a *future*; a tour window's "future" is only the two boundary
edges. Since the probe shows the improvable set after a kick is 9–14 nodes located at piece ends, a
rolling window has almost nothing to solve except at the four cut points. That collapses K6-B7-013 into
K6-B7-004 (shot at the boundaries) — the horizon idea is subsumed, not refuted.

**3.6 The field's most transferable *negative*.** The JPS author's caveat — speedups only where
symmetry exists, "when there is very little symmetry to exploit however we expect that our gains will
be more modest" — is the clearest statement in this domain of a pattern the programme has hit four
times: the gain of pruning depends on a structure the instances must *possess*, not on the cleverness
of the pruner. For B7 the structures that exist are: candidate sparsity (already exploited by α),
2-opt optimality (already exploited by the descent), and the *incumbent's* edge set (exploited by the
`InBestTour` mask). The fourth candidate — search history — is H6-B7-001.

## 4. Prior TSP work

- **Tried and closed in this programme:** anytime budget scheduling and stall-triggered restarts
  (`research/notes/r1-anytime-scheduling.md`, negative); exact-window LNS (`PRIOR_COVERAGE`);
  candidate admission/ordering (`E4-RK-001`, `E4-AUX-001`, `E4-DU-002`); coarse reordering
  (`E5-A5-001`, `E5-A5-003`); multilevel coarsening (`E5-A8-002`, `E5-A8-003`).
- **Tried and helped (as instruments, not as wins):** the two-phase escalation (round-4 Finding 3) and
  Delaunay candidate construction (R1 F3) — both are *schedules of existing constructions*.
- **Never tried (this route's list):** persisting the end-of-trial don't-look state across trials
  (H6-B7-001); a lower-bound-anchored budget rule (H6-B7-002); exact boundary windows anchored on a
  kick's cut points (H6-B7-003); CBS-style conflict branching for patching/merging (K6-B7-003, no
  evidence from our instrument); BIT*-style lazy edge queues (K6-B7-009, screened on overlap with the
  closed candidate-ordering line).
- From the literature: no fetched source reports D*/LPA*/ARA*/CBS applied to the TSP. This is a
  *negative search* recorded in each profile's §14, not a claim of absence.

## 5. Cross-links to Rounds 1–5

- **Correction to the inherited premise.** `BRIEF.md` and the Round-4 handoff say LKH reactivates *all*
  nodes every trial (`LinKernighan.c:60-70`). `[MEASURED]` source reading agrees with
  `research/notes/lead-round6.md`: the loop is guarded by
  `KickType == 0 || Kicks == 0 || Trial == 1 || !InBestTour(t1,t1->Pred) || !InBestTour(t1,t1->Suc)`
  with `InBestTour(a,b) ≡ (a->BestSuc==b || b->BestSuc==a)` (`LKH.h:29`). LKH already has a
  best-tour mask; the untested lever is persisting the *search-history* state. The probe adds a
  measurement the Lead did not have: on `pr1002`/`fnl4461` reference tours the mask leaves only
  0.60 %/0.13 % of nodes active, so on these instances the mask is near-total — which weakens, not
  strengthens, the prospect for a better mask (H6-B7-001 predicts a gain only at large n / short budget).
- **Contradicts/qualifies** `E5-A7-002`'s implication in one direction: the probe's kick + 30-move
  descent never re-entered a *better* point in 16/16 runs, so the "repair then recover" story has no
  support on this instrument; H6-B7-003 is therefore weakened to a node-test claim, not a quality claim.
- **Confirms** `E4-RE-002`'s picture: gaps are not one repair move but a bundle; the probe's dirty
  region (4 pieces, thousands of nodes) is the *bookkeeping* face of the same fact.
- `E4-LS-001` remains the ceiling on every BUDGET hypothesis here: ≤ n trials, 2–30 improvements.
- The probe also produced an **integrity discrepancy outside B7's scope**: `data/raw/tsplib/tours/d1291.tour`
  is a band tour (all edges 25 units, 50 801 total) while the coordinates imply edges of 1 272/2 038
  and a 50 801 optimum; `check_tour_0based` accepts it. `d1291` was excluded from the probe and is
  flagged to the Lead — any round-4/5 cell that used this file for structure claims should be re-checked.

## 6. Top-3 nominations

1. **Persisting the end-of-trial don't-look state (K6-B7-001 → H6-B7-001), priority 13.** The cheapest decisive
   experiment in the route: a one-flag patch + counter, 72 runs, ≈ 25–45 CPU-min. Expected gain: 20–60 % fewer
   node examinations per trial; the *quality* payoff is conditional on the large-n/short-budget regime
   (R1 P3's warning). Worth CPU because it is the only untested lever in the round that attacks the
   per-trial cost of LKH itself rather than a decision rule inside it, and because the probe already
   showed its pathology (the mask is near-total, so the gain must come from *not re-deriving* rather
   than from a better mask).
2. **Kick-anchored exact boundary windows (K6-B7-004/013 → H6-B7-003), priority 15.** Cheapest prototype:
   reuse the probe harness, add a ≤ 12-node exact window at the 4 cut points, 32 seeds, ≤ 20 CPU-min.
   Expected gain: 0–100 ppm quality plus the recovery of the 4/8 quality loss the dirty-restricted
   campaign suffered — i.e. it is the natural *companion* to nomination 1.
3. **Lower-bound-anchored budget rule (K6-B7-002 → H6-B7-002), priority 11.** Zero solver CPU if done as
   offline trace replay; it decides whether the anytime ladder can be principled (and its falsifier —
   E5-A7-002-shaped cost-preserving exits — is cheap to check). Worth CPU because it closes a line
   that has already been opened twice (R1, round-4 escalation) without a rule.

Not nominated: CBS (K6-B7-003) — no evidence from our instrument and its optimality argument fails;
BIT* (K6-B7-009) — mechanism overlaps the closed candidate-ordering line; JPS (K6-B7-007) — exact
symmetry does not exist on Euclidean instances.

## 7. Rejected candidates

| candidate | reason (one of: cost, precondition failure, prior negative) |
|---|---|
| HTN / TAMP (K6-B7-014) | prior negative: E5-A5-001 (coarse layer never improving), E5-A8-002 (no tour-analogue of a mesh split) |
| Simple Temporal Networks (K6-B7-015) | mechanism-equivalent: LKH's segment list already realises the STP closure at O(1) per update |
| Potential fields (K6-B7-012) | mechanism-equivalent to the closed α/π decision machinery (E4-DU-002/003) |
| Elastic bands (K6-B7-011) | precondition failure: tour length does not depend on path *shape* |
| State lattices (K6-B7-010) | precondition failure: TSP feasibility is global, not local; the abstraction/optimality split is B3's Held–Karp |
| Bidirectional search (K6-B7-006) | precondition failure: no start/goal; the TSP analogue is Held–Karp's midpoint, a constant-factor DP |
| JPS (K6-B7-007) | precondition failure: needs exact lattice symmetry; author's own caveat |
| PRM* (K6-B7-008) | prior negative: R1 P3 (sparse candidate graphs already at parity) |
| ALT (K6-B7-005) | prior negative: candidate admission/ordering closed |
| BIT* (K6-B7-009) | overlaps candidate ordering (closed); the distinct part (lazy queue) needs a `BestMove` patch, i.e. a decision rule |
| D* original (K6-B7-016) | dominated by its LPA* re-derivation (K6-B7-001) |

Rejected *on evidence quality* rather than mechanism: the MPC/ALNS and elastic-band literature could
not be fetched this session (§9); those profiles carry `[LIT-UNVERIFIED]` mechanism statements and no
numbers, so their rejections rest on the TSP-side argument alone.

## 8. Sources fetched

Literature (fetched this session; what each supported is in the profile headers):

- https://cdn.aaai.org/AAAI/2002/AAAI02-072.pdf — D* Lite (AAAI-02). rhs/g, consistency, keys, Theorems 1/6/7, heuristic requirement, "no restrictions on the graph", km.
- http://www.cs.cmu.edu/~ggordon/likhachev-etal.anytime-dstar.pdf — Anytime Dynamic A* (AAAI 2005). ARA* pseudocode, ε-bound sentence, AD* UpdateState, "increase ε or replan from scratch".
- https://arxiv.org/pdf/1404.2334 — Informed RRT* (arXiv). Asymptotic optimality context, informed subset `X_fb`, Thread 1 convergence.
- https://arxiv.org/pdf/1405.5848 — BIT* (arXiv). Edge/vertex queues, batch pruning, radius update, "extension of LPA*".
- http://users.cecs.anu.edu.au/~dharabor/data/papers/harabor-grastien-aaai11.pdf — JPS (AAAI 2011). Path symmetry definition, forced neighbours, Lemma 1/Theorem 1.
- http://users.cecs.anu.edu.au/~dharabor/data/papers/harabor-grastien-icaps14.pdf — Improving JPS. Scan cost dominates.
- https://harablog.wordpress.com/2011/09/07/jump-point-search/ — author's caveat on symmetry dependence.
- https://ai.stanford.edu/~ddolgov/papers/dolgov_gpp_stair08.pdf — Hybrid A* (Dolgov et al.). Continuous state in cells, loss of optimality, two admissible heuristics, Reeds–Shepp shot with collision validation, CG refinement, potential-field failure in narrow passages.
- https://www.cs.princeton.edu/courses/archive/spr06/cos423/Handouts/EPP%20shortest%20path%20algorithms.pdf — Goldberg–Harrelson–Kaplan–Werneck handout. ALT landmark bounds via the triangle inequality; k landmarks; max over landmarks.
- https://en.wikipedia.org/wiki/Bidirectional_search — two-front search, termination, front-to-front cost.
- https://en.wikipedia.org/wiki/Jump_point_search — JPS history and uniformity restriction.
- https://en.wikipedia.org/wiki/A*_search_algorithm — admissibility/consistency definition, "A* with a consistent heuristic never processes a node more than once".
- https://en.wikipedia.org/wiki/Held%E2%80%93Karp_algorithm — Held–Karp Θ(2ⁿn²)/Θ(n2ⁿ); midpoint variant "analogous to a bidirectional search".

Repositories and licences (fetched verbatim):

- https://raw.githubusercontent.com/moveit/moveit/master/LICENSE.txt — MoveIt, "BSD 3-Clause License" (copyright line: Willow Garage, 2008-2013). Supports only the ecosystem note and the "could we vendor a robotics planner?" answer.
- https://raw.githubusercontent.com/ompl/ompl/main/LICENSE — OMPL "3-clause BSD license", Rice University.
- https://raw.githubusercontent.com/ethz-adrl/towr/master/LICENSE — towr BSD 3-Clause.
- https://raw.githubusercontent.com/whoenig/libMultiRobotPlanning/master/LICENSE — MIT (whoenig 2017).
- https://raw.githubusercontent.com/atb033/multi_agent_path_planning/master/LICENSE — MIT (Ashwin Bose 2019).
- https://raw.githubusercontent.com/karlkurzer/path_planner/master/README.md — Hybrid A* open implementation (72 headings/cell, two heuristics, Dubins shot).
- https://raw.githubusercontent.com/karlkurzer/path_planner/master/src/algorithm.cpp — Dubins/Reeds–Shepp state spaces; `dubinsShot` discards the shot on first collision.
- https://github.com/karlkurzer/path_planner — repository page (licence file **not** found; `.../LICENSE` and `.../license` both 404).
- https://raw.githubusercontent.com/caelan/pybullet-planning/master/README.md — TAMP utilities repo (README only; method not read).
- https://raw.githubusercontent.com/ros-navigation/navigation2/main/LICENSE — nav2 multi-licence file (LGPL-2.1-or-later, Apache-2.0, BSD-3-Clause listed).
- https://raw.githubusercontent.com/ros-navigation/navigation2/main/nav2_dwb_controller/dwb_core/package.xml — DWB package licence `BSD-3-Clause`.
- https://raw.githubusercontent.com/moveit/moveit_task_constructor/master/LICENSE.txt — BSD 3-Clause.

Internal (`[MEASURED]` source reading, not literature): `vendor/lkh3-official/SRC/LinKernighan.c`, `FindTour.c`, `StoreTour.c`, `Activate.c`, `Excludable.c`, `ChooseInitialTour.c`, `Connect.c`, `PatchCycles.c`, `CreateCandidateSet.c`, `StatusReport.c`, `Hashing.c`, and `SRC/INCLUDE/LKH.h`; `tsp/harness.py` line 525; `research/notes/lead-round6.md`.

## 9. Unverified background

Every item here is `[LIT-UNVERIFIED]`, carries no numbers, and must be fetched before citation:

- CBS: Sharon, Stern, Felner, Sturtevant, "Conflict-based search for optimal multi-agent pathfinding"
  (AAMAS 2012 / Artificial Intelligence 2015) — the fetch attempts (AAAI OCS, ScienceDirect) returned
  HTML 403/404. The two-level structure, the 2-way conflict branching, the admissibility-not-bound
  caveat and its exponential worst case are from memory.
- ECBS (Barer et al.) — w-suboptimal CBS variant and its concentration claim: not fetched.
- Karaman & Frazzoli, "Sampling-based algorithms for optimal motion planning" (IJRR 2011) — the
  PRM*/RRT* radius `r(n) = γ (log n / n)^{1/d}` and asymptotic-optimality conditions: not fetched
  (only the Informed RRT* paper, which cites them, was fetched).
- ARA* original (Likhachev, Gordon, Thrun, NIPS 2003) and Anytime A* (Hansen & Zhou, 2007) — not
  fetched; only the ARA* pseudocode reproduced inside the AD* paper was used.
- LPA* journal version (Koenig, Likhachev, Furcy, AI 2004) and D* (Stentz, ICRA 1994) — not fetched;
  D* described only as the fetched D* Lite text describes it.
- Khatib, "Real-Time Obstacle Avoidance for Manipulators and Mobile Robots" (1986) — not fetched.
- Quinlan & Khatib, "Elastic Bands" (ICRA 1993) — not fetched (CMU URLs 404).
- Mayne, Rawlings, Rao, Scokaert (Automatica 2000) — not fetched. MPC terminal-constraint statements.
- Ropke & Pisinger (ALNS, Transportation Science 2006) / Shaw (1998) — not fetched; the
  time-based/rolling destroy operators are described from memory.
- Dechter, Meiri & Pearl, "Temporal constraint networks" (AI 1991) — not fetched.
- Erol, Hendler, Nau (HTN) or Ghallab–Nau–Traverso — not fetched.
- Hutchinson–Poonamallee or Dolgov–Thrun ("Path Planning for Autonomous Vehicles in Unknown
  Semi-structured Environments", IJRR 2010) — referenced by the fetched README with a DOI string, not
  fetched by us.
- Ball & Gill, "RRTX" (2013) — an asymptotically-optimal incremental RRT that would be the *right*
  incremental-search analogue for a changing world; **not fetched and not profiled**, flagged for block 2.
- CONCORDE (Applegate et al.) as a source of cheap-cut tour simplification — not fetched.

A second warning for successors: **the fetched pages' own benchmark numbers are not quoted anywhere in
this route** (Hybrid A* node counts, JPS speedups, BIT*/RRT* timings, landmark query times). They are
different domains with different machines and would be exactly the "borrowed benchmark number" the
charter forbids.
