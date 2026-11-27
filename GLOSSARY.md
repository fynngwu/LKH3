# Glossary

Vocabulary for this project. Definitions only — no implementation choices.
Where LKH-3's own terminology differs from the algorithmic literature, both are
given, with the LKH term marked *(LKH)*.

## Problem side

**Instance** — a complete specification of one optimisation problem: nodes,
distances or coordinates, and (for routing problems) capacity, demands, time
windows. Always stored in its published format; never re-serialised.

**Task family** — one of the three problem classes studied: **TSP**,
**CVRP**, **VRPTW**.

**TSP (Travelling Salesman Problem)** — find one cycle through all nodes of
minimum total length. No depot, no capacity, one route.

**CVRP (Capacitated Vehicle Routing Problem)** — one depot, `K` capacity
`Q`, each customer `i` has demand `q_i`; find a set of routes from the depot
that visits every customer exactly once, each route's load `<= Q`, minimising
total distance. `K` is not fixed: the instance file's `VEHICLES` line is an
*upper bound* on the number of routes.

**VRPTW** — CVRP plus, for every customer, a service time and a time window
`[e_i, l_i]`; a route is feasible iff it can be scheduled so that service
starts inside each window and the vehicle returns to the depot by its closing
time. **Distance is the objective; time is only a constraint** — a subtlety
that makes VRPTW costs comparable to CVRP costs only within their own family.

**Objective** — total travelled distance (all three families). LKH-3 prints it
in fixed-point units of `1/Precision` (default `Precision = 100`).

**Feasibility** — a solution satisfies all hard constraints. LKH-3 treats
CVRP/VRPTW constraints as **soft**: it searches over routes that may violate
capacity or time windows and minimises a weighted violation.

**Penalty / excess** *(LKH)* — the total weighted constraint violation of the
current tour. Feasible iff zero. LKH-3 prints its objective as
`Cost = <penalty>_<cost>`.

**Best-known solution (BKS)** — the best published solution for an instance
with a documented provenance. Two kinds matter here: **optimum** (proven
optimal, TSPLIB) and **best known** (best found, Uchoa/Homberger).

**Optimality gap** — `(our cost - BKS) / BKS`, as a percentage. Only
meaningful when our solution is feasible; an infeasible solution has no gap.

## Search side (LKH vocabulary)

**Candidate edge** — an edge `(i, j)` that local search is allowed to
consider. LKH builds a **candidate set** of at most `MAX_CANDIDATES` edges per
node, by α-nearness. Non-candidate edges are essentially unreachable for the
move generator, so *candidate quality bounds solution quality*.

**α-nearness** — the price by which edge `(i, j)` exceeds its minimum
1-tree lower-bound contribution; small α means "plausibly optimal". Computed
by the ascent procedure.

**Ascent** *(LKH)* — the subgradient optimisation of node penalties (`Pi`) used
to compute α-values. It is **preprocessing**: it runs once before any trial.

**Trial** — one run of local search from a perturbed tour. `MAX_TRIALS`
bounds trials per `RUN`; default is `Dimension`.

**Run** *(LKH)* — a restart that re-initialises the search **from the best
tour found so far**. `RUNS` counts these. A `RUN` is *not* a fresh random
restart; it is a restart-from-incumbent.

**Kick** — a random perturbation applied to the tour at the start of a trial,
of size `KICKS` (default 1). Perturbation is how the search escapes local
optima.

**Move / k-opt move** — replacing `k` tour edges to obtain a shorter tour.
LKH's core primitive `MOVE_TYPE` (default 5) is a sequential 5-opt search.

**Patching** — LKH's repair of the tour breaks produced by a k-opt move so a
single cycle is restored (rather than using a `k`-opt move that happens to
remain a tour).

**Improvement / trial acceptance** — a trial's result is kept only if its
`(penalty, cost)` lexicographically improves the best so far.

## Experimental vocabulary

**Budget** — the resource limit of a run: wall-clock **time limit** (`TIME_LIMIT`,
checked between trials, so a run can overshoot) and/or work limit
(`RUNS × MAX_TRIALS`). LKH has **no target-cost stopping rule**.

**Seed** — LKH's `SEED`. LKH is deterministic given `(instance, seed,
parameters)`, which is what makes paired comparisons possible.

**Paired comparison** — two configurations evaluated on the same
`(instance, seed, budget)` cells so that per-cell differences cancel instance
and seed noise.

**Profiles** — `dev` (used for tuning and exploration), `val` (model and
configuration selection), `test` (**frozen**: touched only for final reporting).

**Oracle experiment** — an experiment that injects information obtainable only
by solving a related problem exactly (e.g. candidate edges from a
known-optimal solution). It measures an **upper bound on achievable gain** and
must never be reported as an algorithm result.

**Random-control** — the same injection experiment with edges drawn at random
but size-matched, so that the oracle's advantage is attributable to edge
*quality*, not to set size or search perturbation.

**Injection ratio** — the fraction of a node's candidate set replaced by
injected edges.

**Zero-overhead / exact-instrumentation** — an instrumented build whose search
trajectory is bit-identical to the unmodified build, so its timing can be
attributed to modules. Verified by comparing final costs and trial counts.

**Trajectory-preserving** — a change that leaves the sequence of accepted
tours, and therefore the final objective, unchanged. c4v4's penalty cache aims
for this; a *speedup without trajectory change* is the cheapest kind of
improvement because it needs no quality re-validation.

**Candidate coverage** — the fraction of a reference solution's edges that are
present in the candidate sets. Distinct from:

**Candidate purity** — the fraction of candidate edges that belong to the
reference solution. LKH's default sets here show coverage ≈99–100% with purity
≈40%: nearly every needed edge is present, but most listed edges are not needed.

**No-op injection** — a candidate-injection experiment whose edges never reach
the search, so every arm reports the same objective regardless of content. It
looks like a negative result and is not one. Detected by injecting a
deliberately pathological edge set and confirming the trajectory *does* change.

**Ascent** *(LKH)* — also the dominant preprocessing cost for large TSP
instances (79–95% of wall time above n≈1000 in Phase 1).

**Constraint-bound search** — search where feasibility, not distance, drives
the work. In CVRP/VRPTW, evaluating a tentative move's feasibility re-scans the
touched routes, and that evaluation is 64–83% of local-search time.
