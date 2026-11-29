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
`Q`, each customer `i` has demand `q_i`; find routes from the depot that visit
every customer exactly once, each route's load `<= Q`, minimising total
distance. LKH-3 fixes `K` for the whole search (see **Fleet**).

**VRPTW** — CVRP plus, for every customer, a service time and a time window
`[e_i, l_i]`; a route is feasible iff it can be scheduled so that service
starts inside each window and the vehicle returns to the depot by its closing
time. **Distance is the objective; time is only a constraint**.

**Fleet** *(LKH: `Salesmen` / `VEHICLES`)* — the number of routes. LKH-3 fixes
it before search (`MTSP2TSP` turns the problem into a single tour of
`n + K - 1` nodes) and defaults to the **minimum fleet**
`ceil(total demand / capacity)`. The parameter file overrides the instance.

**Capacity slack** — `K * Q - total customer demand`, in capacity units. The
harness requests the smallest fleet whose slack is at least 5 % of `K * Q`;
every routing cell records the fleet it used.

**Objective** — total travelled distance (all three families). LKH-3 prints it
in fixed-point units of `1/Precision` (default `Precision = 100`).

**Feasibility** — a solution satisfies all hard constraints. LKH-3 treats
CVRP/VRPTW constraints as **soft**: it searches over routes that may violate
capacity or time windows and minimises a weighted violation.

**Penalty / excess** *(LKH)* — the total constraint violation of the current
tour, as a **sum of demand overflows** for CVRP (one unit per unit of overload,
per route). Feasible iff zero. Printed as `Cost = <penalty>_<cost>`.

**Best-known solution (BKS)** — the best published solution for an instance
with a documented provenance: **optimum** (TSPLIB) or **best known**
(Uchoa/Homberger).

**Optimality gap** — `(our cost - BKS) / BKS`, as a percentage. Only
meaningful when our solution is feasible.

## Search side (LKH vocabulary)

**Candidate edge** — an edge `(i, j)` that local search is allowed to
consider; LKH keeps at most `MAX_CANDIDATES` per node.

**α-nearness** — the price by which edge `(i, j)` exceeds its minimum
1-tree lower-bound contribution; small α means "plausibly optimal".

**Ascent** *(LKH)* — the subgradient optimisation of node penalties (`Pi`) that
produces α-values. **Preprocessing**: it runs once before any trial, and is the
dominant cost of large TSP runs.

**Minimum 1-tree** — the lower-bound structure the ascent iterates on: a
minimum spanning tree plus one extra edge. `Minimum1TreeCost` is the function
that computes it, and is ~70 % of total time on the large TSP instances here.

**Trial** — one run of local search from a perturbed tour. `MAX_TRIALS` bounds
trials per `RUN`; default is `Dimension`.

**Run** *(LKH)* — a restart from the best tour found so far. `RUNS` counts
these.

**Kick** — the random perturbation applied at the start of a trial.

**Improvement / trial acceptance** — a trial's result is kept only if its
`(penalty, cost)` lexicographically improves the best so far.

## Experimental vocabulary

**Budget** — wall-clock `TIME_LIMIT` (checked between trials, so a run can
overshoot) and/or work (`RUNS × MAX_TRIALS`).

**Seed** — LKH's `SEED`. LKH is deterministic given `(instance, seed,
parameters)`, which is what makes paired comparisons possible.

**Paired comparison** — two configurations evaluated on the same
`(instance, seed, budget)` cells.

**Profiles** — `dev` (tuning and exploration), `val` (selection), `test`
(**frozen**: only for final reporting).

**Oracle experiment** — an experiment that injects information obtainable only
by solving a related problem exactly. It bounds what a mechanism could buy and
is never reported as an algorithm result.

**Trajectory-preserving** — a change that leaves the sequence of accepted tours
unchanged. Measured here as bit-identical `(penalty, cost)` across builds at
equal parameters.

**Candidate coverage vs purity** — the fraction of a reference solution's edges
present in the candidate sets, versus the fraction of candidate edges that
belong to it. LKH's default sets show coverage ≈99–100 % with purity ≈40 %.

**Constraint contract** *(this project)* — the set of routes a tentative move
must re-check to decide feasibility, and the work needed to decide it.
LKH's CVRP contract re-scans the whole tour per call; an incremental contract
would walk only the touched routes.

**Route scan / walked units** — one pass over one route / one visit to one
customer during a penalty evaluation. Counted by the instrumented build.

**Early exit** — a penalty evaluation that returns before completing its scan
because the partial violation already exceeds the bound. Distribution-valued,
and **zero** on the CVRP instances measured here when `MTSP_MIN_SIZE` is 1.

**Instrumentation factor** — wall-time ratio instrumented/origin build on the
same cell and machine state (1.03x at n=101, 1.06x at n=513). Counts are exact;
shares are only read from times scaled by this factor.

**Measurement epoch** — a stretch of a run during which no binary or
experiment code changed and the machine's load was characterised. Records are
compared only within an epoch; cells measured while code changed are
**quarantined** and never analysed.
