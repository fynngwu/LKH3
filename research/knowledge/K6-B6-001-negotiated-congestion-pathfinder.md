# K6-B6-001 — Negotiated congestion (PathFinder: present + history penalties with rip-up and reroute)

- **Domain:** EDA / VLSI global routing
- **Route:** B6
- **Owner:** b6-eda
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production (mechanism read from production source code, §5; the PathFinder *paper* was not fetched, so no number of its is cited)
- **Modules:** GLOBAL, LOCAL, MEMORY, PERTURB, RESTORE
- **Scores:** gain=4 match=4 scope=3 overhead=3 difficulty=3 maturity=5 novelty=3 cheap=3 → **priority=13**
  arithmetic `(gain+match+maturity+cheap+novelty) − (overhead+difficulty)` = `(4+4+5+3+3) − (3+3)` = 19 − 6 = **13**; `scope` is recorded but, per the charter §8 formula, not summed.
- **Sources:**
  - https://www.ispd.cc/contests/07/contest.html — fetched this session. ISPD 2007 global-routing contest: benchmarks are a routing graph with per-edge capacities; scoring is minimum total edge *overflow* first, wire length as tie-break. This is the origin-field *objective* the mechanism is built to fix.
  - https://www.ispd.cc/contests/08/3d.pdf — fetched. Formalises the 3-D routing graph ("capacity 1 per tile edge", per-edge capacity reductions called *congestion*, "routing problem with congestion to avoid").
  - https://www.eecs.northwestern.edu/~haizhou/357/lec5.pdf — fetched. Defines U(e_j) = Σ_i x_ij (# wires through the channel = *usage*) and the capacity constraint U(e_j) ≤ c(e_j); i.e. overflow = max(0, U − c).
  - https://www.eecs.northwestern.edu/~haizhou/357/lec6.pdf — fetched. Rip-up and re-routing: (1) identify bottleneck regions and rip off routed nets, (2) route the blocked connections, (3) reroute the ripped-up ones; net *ordering* by pin count / length / timing criticality decides the outcome.
  - https://en.wikipedia.org/wiki/Routing_(electronic_design_automation) — fetched. Names the *multi-pass iterative-improvement* variant: in each pass adjust the weights of an objective function (per-unit excess-wire and per-violation weights), change their relative order across passes, rip up and reroute each net, repeat. (This is the negotiation skeleton; the *history term* itself is not described on that page.)
  - https://en.wikipedia.org/wiki/Lin%E2%80%93Kernighan_heuristic — fetched. Supplies the alternating-trail identity this profile uses to translate moves (see §2.4): T △ T' decomposes into *closed alternating trails*, and any k-opt move is one.
  - https://raw.githubusercontent.com/verilog-to-routing/vtr-verilog-to-routing/master/vpr/src/route/route_common.h — fetched. **The exact production formula**: `acc_cost` is "Accumulated cost term from previous Pathfinder iterations"; present cost = `1 + pres_fac*(overuse+1)` when `overuse = occ - capacity >= 0` else 1; total node cost = `base_cost * acc_cost * pres_cost`. So the three terms multiply, not add.
  - https://raw.githubusercontent.com/verilog-to-routing/vtr-verilog-to-routing/master/vpr/src/route/route_common.cpp — fetched. **The history update**: for each node with `overuse > 0`, `acc_cost += overuse * acc_fac`; nodes at or under capacity are untouched (the memory is only in the *violated* resources).
  - https://raw.githubusercontent.com/verilog-to-routing/vtr-verilog-to-routing/master/vpr/src/route/route.cpp — fetched. **The schedule**: `acc_fac = 0` on iteration 1; thereafter `acc_fac` fixed; `pres_fac` starts at `initial_pres_fac`, is multiplied by `pres_fac_mult` each iteration and capped at `max_pres_fac`; after a re-start from a failed route `pres_fac` drops back to `first_iter_pres_fac`.
- **Not fetched (domain report §9):** McMurchie & Ebeling, "PathFinder: A Negotiation-Based Performance-Driven Router for FPGAs" (FPGA 1995); Ebeling et al. (FPL 1995); the ISPD 2007 contest paper; cRouter (TCAD 2007). No authoritative PDF page for the 1995 paper could be reached this session.

## 1. Origin problem and history

[DOMAIN] Global/FPGA routing must assign every net to a path in a routing graph whose edges have finite *capacity*. The ISPD contest regime makes the objective explicit: minimise total edge overflow, wire length breaks ties ([ISPD07 contest page]); the graph model is "each tile edge has a capacity; congestion = edge capacity reduced or exceeded" ([ISPD08 3d.pdf]). [DOMAIN] The oldest fix is sequential rip-up and reroute with a hand-chosen net order ([lec6]), and the next fix is a *multi-pass* scheme that re-weights violations between passes ([wikipedia routing]). [DOMAIN] The mechanism that made this a production technique is to stop treating capacity as a hard wall and instead *price* it. The production implementation is read directly from VPR source (§5): each routing resource keeps a `pres_cost` that rises with overuse and an `acc_cost` that accumulates over iteration history; the two multiply the base cost ([route_common.h], fetched). The PathFinder *paper* narrative (whose 1995 FPGA setting motivated it) was not fetched — the mechanism below is therefore sourced to code and to the contest/lecture materials, not to the paper.

## 2. Core mechanism and data structure

Re-implementable statement of the negotiation loop (the *contract*; §2 carries the fetched facts, §2.4 the inference):

1. **Resources.** Routing graph G_r = (R, E_r); each node/edge has capacity c and occupancy `occ` = number of nets using it [VPR `rr_node_route_inf.occ`, route_common.h].
2. **Per-node cost (multiplied form, exact).** `cost(node) = base_cost · acc_cost · pres_cost`, where `pres_cost = 1 + pres_fac·(overuse + 1)` if `overuse = occ − c ≥ 0`, else 1 [route_common.h `get_single_rr_cong_pres_cost`, fetched].
3. **History (exact).** After each iteration: `for each node with overuse > 0: acc_cost += overuse · acc_fac` [route_common.cpp `pathfinder_update_acc_cost_and_overuse_info`, fetched]. Nodes not in violation keep their `acc_cost` — the memory is sparse and lives only where the router kept failing.
4. **Schedule (exact).** Iteration 1 uses `acc_fac = 0`; `pres_fac` starts at `first_iter_pres_fac` (typically 0), then on iteration 2 is set to `initial_pres_fac` and after every later iteration is multiplied by `pres_fac_mult` and clipped at `max_pres_fac` [route.cpp, fetched]. So the *rising* dial is the present penalty; the history factor is constant per run.
5. **Update.** Rip up one net at a time and re-route it on the cheapest path under the *current* costs of the other nets, updating `occ`; route trees are updated incrementally (`pathfinder_update_cost_from_route_tree`) [route_common.h].
6. **Search within a route.** The router is maze (A*-style) expansion on the resource graph; the congestion multipliers are edge/node weights, so negotiation *re-weights* a shortest-path search rather than adding a new search [DOMAIN: the ISPD 2007/2008 contest benchmarks are "routing graphs with capacities" and VPR's RR graph is exactly such a graph].

### 2.4 The TSP translation (the part this route exists for)

[DOMAIN] In the router, a *net* is an object that can be ripped up and re-routed independently: nets are independent before the resources couple them. A TSP tour has no such decomposition — the whole tour is one object. The translation has to come from the move algebra:

- [LIT] T △ T' decomposes into *closed alternating trails* (Wikipedia LK, fetched). Every k-opt exchange is one closed alternating trail; two tours differ in a set of such trails.
- **TSP resource** = *vertex availability*, every vertex has capacity c(v) = 2 and usage U(v) = 2 for every tour. Overflow is therefore impossible, and the Penalising version of PathFinder (p_present > 0) has **no TSP work to do**.
- **TSP "net"** = the alternating trail. Define *odd* trails (|V_trail| odd, i.e. an odd number of tour edges removed) as the *mobile* part, and *even* trails (|V_trail| even) as the *fixed* part — see K6-B6-002 §2 for why this split is the correct analogue of "which nets get ripped".
- **The over-use quantity is the CYCLE term, not the degree term.** A trail that is present in the current yet-to-be-negotiated structure is over-using its vertices' availability. In a nearest-neighbour *undirected* subgraph G_NN every vertex has out-degree exactly 1, so near a leaf/steepest-descent local optimum the only edge that can be added without raising Σa_v is the neighbour's own selected edge s(v) = w — i.e. a 2-cycle {v,w}. **Each NN 2-cycle is exactly a capacity violation**. Replace it with a path of ≥ 2 vertices and the count drops by 1 at equal Σa_v. This is the precise TSP analogue of "channel e is over capacity".
- **The degree penalty a_v is the only price signal LKH computes, but it is NOT the router's present penalty.** They are different objects, for four precise reasons. (1) *Form*: the router's present cost is **multiplicative** on a base cost and **increments by 1 from `overuse ≥ 0`** — `pres_cost = 1 + pres_fac·(overuse + 1)` ([route_common.h], fetched); α is an **additive** reduced edge cost `α_e = D(e) + π_u + π_v − β` (`me-dual.md`). (2) *Argument*: the router's factor is a function of the resource's **current occupancy** and therefore changes **during** a run as nets are ripped and rerouted; α is computed **once** by `Ascent` before any trial and is **constant** during a trial (`me-dual.md` lines 107–146). (3) *Argument (TSP)*: even if we paid a price, a tour's occupancy is the constant 2 at every vertex for every tour, so a `1 + p·(overuse+1)` analog equals `1 + p` at **every** vertex — a **move-inert constant**, not a price that distinguishes anything (see §3 below). (4) *Unit and consumer*: α is compared per **edge** when candidates are ordered; a_v = π_v + π_u is per **vertex** (touching-π) and, in this profile, is summed over the tour as an objective. What survives the correction is only the *role*: LKH's π/α is the closest existing **dual** object, and it is static. [MEASURED] this session: eil101 Σ_v a_v over the optimum tour = 359 with tour length 629; pr1002: 108 841 / 259 045.
- **Vat vs complement.** Because a_v = 0 ⇒ tree degree 2 and a_v = 1 ⇒ leaf, Σa_v is smaller on the *infinitely long* tour (all leaves). Minimising Σa_v therefore pushes toward a **sub-matching** ("vat" side); the useful object is the *complement* ("fat" side), where Σ(a_v − 2) ≥ 0 and Σ(a_v − 2) = 2·(#NN 2-cycles), a loop count. On the optimum tours of both probe instances Σ(a_v − 2) < 0, so no fat-side description exists at all — this is the loop-count vs leaf-count asymmetry that kills the naive transfer (see H6-B6-001, K6-B6-002 §6).

## 3. Why it wins

[DOMAIN] The reason is *not* that the history term is smart; it is that negotiation removes the dependence of the outcome on net order. With sequential rip-up, the quality of the result is dominated by which nets went first ([lec6]); the multi-pass re-weighting makes every net's cost a function of the *global* usage, so a net that lost a resource is compensated by price and re-routes, rather than by luck of the order. [HYP] Our reading, not a fetched statement: `acc_cost` and `pres_cost` are two factors of the **same** product, but they answer different questions — `acc_cost` never decays, so it is the search's estimate of *where* the binding constraints are; `pres_fac` is a rising schedule that says *how* binding they are right now. The history factor is the one with no TSP counterpart; the *present* factor is the one that goes **move-inert on a tour**: since every tour has `overuse = 0` at every vertex, `pres_cost = 1 + pres_fac·(0+1) = 1 + pres_fac`, the same constant at every vertex, so the term multiplies every alternative equally and changes no acceptance or candidate decision. (The `+1` matters: without it the factor would be 1 everywhere; with it, it is a uniform `1 + pres_fac` and still inert. Either way the present *penalty* is vacuous on TSP — the vacuity argument is therefore robust to the functional form.) This distinction is what §2.4 carries into the TSP.

The TSP consequence, stated as a claim: whatever penalty the TSP analogue uses, it must be a function of *the state of the shared degrees*, i.e. of the cycles of the current structure — otherwise negotiation reduces to "re-route with the same order and the same price", which is exactly the fixed-net-order rip-up that the router literature already replaced.

## 4. Complexity

[DOMAIN] Iteration count, nets per iteration and shortest-path cost are all configuration-dependent in VPR (`acc_fac`, `pres_fac_mult`, `max_pres_fac`); the loop is O(iterations × nets × shortest-path). No runtime claim is made — the PathFinder 1995 paper was not fetched and VPR's docs give no number.
On TSP: one negotiation iteration = one shortest-path-like computation per mobile trail on the sparse degree graph; with the nearest-neighbour graph this is O(n) per trail and O(n m) for m mobile trails. The history vector is O(e) doubles = O(n) on sparse e. Re-indexing note for a consumer: a TSP tour is O(1) resources per vertex but O(n) *degree penalties*, so the analogue costs O(n) memory per iteration, not O(1).

## 5. Implementations

- **VPR inside Verilog-to-Routing** — licence: VTR `LICENSE.md` fetched this session, "The MIT License (MIT), Copyright 2012 VTR Developers", with ABC, benchmarks and some libraries excluded. PathFinder is implemented in `vpr/src/route/route_common.{h,cpp}` + `route.cpp` (fetched). **Could be vendored** for the algorithm (small number of files); we do not need the FPGA flow.
- **OpenROAD** — licence: `LICENSE` at repo root fetched, "BSD 3-Clause License, Copyright (c) 2018-2025, The OpenROAD Authors"; README lists "Global Routing — Create routing guides" and "Detailed Routing — Legalize routes, DRC-correct" as flow stages ([README](https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD/master/README.md), fetched). The FastRoute/TritonRoute *sources* were not reachable this session (`src/grt/...` paths 404) — `[LIT-UNVERIFIED]` for their internals.
- **Labyrinth** (UCSB) — named by the ISPD 2007 contest page as the academic router format; its site was unreachable this session (network error) — not verified.
- No TSP implementation exists; nothing to vendor.
- ISPD contest evaluators (2007 `grc_eval`, 2008) — benchmark-only; the 2007 links point at `sigda.org` paths that are dead this session; do not rely on them.

## 6. Preconditions and known limitations

Preconditions: (a) a shared resource with finite capacity; (b) a *decomposable* set of users that can each be re-routed independently; (c) a cost that separates base quality from violation cost; (d) a schedule that raises violation cost faster than the solution improves.
Which fail on TSP: (a) fails outright for node degree (capacity 2 is met exactly by every tour, [DOMAIN] same for every tour by definition of a tour) — this is the central negative of the route; (b) fails structurally — "nets" are not independent, they are trails of one tour, so rip-up of one trail changes the degree state of every vertex it touches; (c) survives only in the *value-connected* form (a_v is dual information, not a violation count); (d) survives but is untested. The one place where (a) does *not* fail is the loop count of the nearest-neighbour structure (see §2.4) — and there the "capacity" is a lower bound (each 2-cycle costs 1), not equality, so violation is *structural* (present in every tour) rather than *incidental* (present in some solutions), which is a different regime from anything in routing.

## 7. TSP sub-problem match

- **GLOBAL**: the whole "negotiate a consistent tour from inconsistent local choices" loop — this is the only clean whole-algorithm match, and it requires accepting a lexicographic objective (cycle count first) that is not the tour length.
- **LOCAL**: the rip-up/reroute step is exactly a K-opt move on one mobile trail (K6-B6-002).
- **MEMORY**: the history vector (K6-B6-003).
- **PERTURB/RESTORE**: rip-up = destroy, reroute = repair.
- What it would *compute* on a TSP: given the current NN structure (cycle cover of the 1-out undirected graph), the negotiation would produce a Hamiltonian path whose cycles have been priced one by one. [HYP] That is a *decongestion-first* tour construction; whether it lands near optimum is unknown (probe in §13 answered a precondition question only).

## 8. Transfer: whole algorithm or mechanism only

**mechanism only** — and even the mechanism has to be re-anchored (§2.4). What survives: the price = base + present + history decomposition; the increasing schedule; rip-up of *the* costly users rather than a uniform destroy; and the memory term. What does not: the resource graph (degrees are invariant), net independence (trails share vertices), and the notion of "overflow" (replaced by "number of degree violations of a sub-matching", which is a *count*, not a load).

## 9. Target instance families

Sparse degree structure exists in every family; negotiation is most relevant where the NN structure has many 2-cycles — [HYP] clustered and grid families, where nearest neighbours are reciprocal. n range: the shortest-path step is O(n) on the NN graph, so n is not the binding constraint; the binding constraint is the number of mobile trails.

## 10. Integration with LKH or our stack

- **Where it plugs in:** not inside LKH's trial loop. A decongestion *construction* stage that takes LKH's candidate graph (or the α-ordered 5-nearest list) and produces an `INITIAL_TOUR_FILE`; alternatively a wrapper that consumes `pi` (the 1-tree penalties) and writes a tour for `INITIAL_TOUR_FILE`.
- **Interface:** read `data/raw/tsplib/instances/*.tsp` + the candidate/α dump (`tsp/routes/r6_dual/lkhdump`, `me_lkhalpha.py` reads it), write TSPLIB tour. No `SRC/` patch needed for the first test.
- **What not to touch:** the trial loop. Firing-system changes are Round-4 territory and closed (`research/notes/lead-round4-candidates.md`).

## 11. Expected gain and its source

[HYP] If it works at all, the gain comes from *tours*, not trials: a decongestion-first construction that gives LKH a warm start with a smaller gap on clustered instances. Bracket: −15 to +15 % relative true length at the end of the construction stage (i.e. mostly a question of whether the construction is usable at all). **Physical source:** fewer search iterations to reach a good basin — the construction replaces LKH's `INIT` and its α-free early trials. Falsified if the construction's tour is > 1 % above a one-shot nearest-neighbour + 2-opt tour on 5 of 6 dev instances.

## 12. Expected cost

Per negotiation iteration on the sparse NN graph: O(n · m) with m mobile trails; memory O(n) plus the trail lists. At n = 5 000: microseconds-to-milliseconds per trail in Python, sub-millisecond in C. The history vector is amortised across all iterations. The expensive part is not the negotiation, it is the *shortest-path shortest way to turn a set of chosen edges into a tour* (the even-trail correction).

## 13. Minimal falsifiable experiment

- **Instances:** eil101, pr1002, pr2392 (dev). **Control:** random 2-cell patch joining of the same NN-cycle cover (same number of joins, no negotiation), and LKH's own `INIT` default.
- **Pre-registered threshold:** negotiated-join tour length ≤ 1.00 × (NN + 2-opt) tour on ≥ 2 of 3 instances, with the same join count.
- **Command shape:** `.venv/bin/python -m tsp.routes.r6_b6.negotiate --inst eil101 --iters 50 --hist 0.5,1,2,4`.
- **Cost:** ~10 CPU-minutes for 3 instances; no LKH run (construction only).
- **Dependency:** the precondition was tested first (§14 / H6-B6-001) and failed on the degree term, which makes this experiment's precondition questionable — run only if the loop-count objective is adopted.

## 14. Prior TSP attempts

Searched: negotiated congestion, PathFinder, penalty iteration, history term, rip-up and reroute on TSP. In this programme: LKH's own **α (Held–Karp) is the TSP instance of *static* Lagrangian degree pricing** (it is not the router's present penalty: see the four distinctions in §2.4) (`research/notes/me-dual.md`, fetched this session; `research/notes/lead-round4-candidates.md` shows it is skipped by `CANDIDATE_SET_TYPE=QUADRANT` and truncated with `R4_ASCENT_FRAC`) — therefore "Lagrangian degree penalties" is **already implemented and tuned**. In the external literature: nothing found on TSP, but nothing exhaustive was done (no systematic search was possible this session; mark as a gap).

## 15. Risks and kill criteria

1. **Degree-capacity is vacuous** (every tour meets it) — kills the Penalising version outright. Observation: no state with U(v) ≠ 2 for any v, ever.
2. **Vat-side degeneracy** (§2.4, and probe C3): any two tours in a 2-opt/Or-opt neighbourhood can have the vat description on only one side; minimising σa pushes to sub-matchings. Observation: negotiation "improves" the cycle structure while tour length explodes. [MEASURED] every one of 46 pr1002 draws had a decongestion move on one side and none on the other.
3. **Trail dependence**: ripping one trail changes the feasibility of the others, so the loop need not converge. Observation: cycle count does not decrease monotonically over 50 iterations at fixed schedule.

## Correction history

**2026-12-04 — AUD-V-6-001, item 1 (alpha vs present price).** The audit found one overstated sentence and one formatting omission. Both are corrected in place; the probe result, the vacuity argument, the history-term conclusion and the top-3 nominations are unchanged.

Offending sentence (verbatim, §2.4, replaced):

> "**The degree penalty a_v is the price signal, and it is already computed by LKH** ([MEASURED] this session, me-dual.md lines 124–146): a_v = π_v + π_u, secondary-cost penalties from the 1-tree, is what LKH calls α."

Related overstatement (verbatim, §14, replaced):

> "In this programme: LKH's own **α (Held–Karp) is the TSP instance of penalty iteration on degrees**"

Second related overstatement (verbatim, §3, replaced):

> "`acc_cost` is the multiplier of the capacity constraint for that resource and `pres_fac` is an increasing-penalty schedule on the same constraint; the two differ in that `acc_cost` never decays, so it is the search's estimate of *where* the binding constraints are, while `pres_fac` is an estimate of *how* binding they are right now."

Translation (this record's claim). The audit's statement — present congestion in shipped VTR is a multiplicative factor on occupancy excess, `pres_cost = 1 + pres_fac·(overuse+1)`, while α is an additive base edge cost held constant during a trial — is correct and is now stated as four explicit distinctions in §2.4. The §3.1 table row that said `partly` was the admissible wording; the prose around it is what overstated the identity.

(This record's router-formula line in §2 already carried the `+1`, `pres_cost = 1 + pres_fac·(overuse+1)` ([route_common.h], fetched); §3 previously paraphrased the factor without it. The domain report's §3.1 restatement of the formula had also dropped the `+1` and was corrected to match this record.)
