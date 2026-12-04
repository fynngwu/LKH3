# B6 — EDA / VLSI physical design

- **Route:** B6
- **Owner:** b6-eda
- **Date:** 2026-12-04
- **Technique profiles:** K6-B6-001 … K6-B6-014 (14)
- **Hypotheses:** H6-B6-001, H6-B6-002, H6-B6-003
- **Probes run:** one. `OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b6/probe_interface_reach.py --instances eil101,pr1002 --max-destroy 2000 --time-cap 55` → `tsp/routes/r6_b6/data/probe_interface_reach.json` (≈ 75 s single process, no LKH; result in §3.2). Two earlier exploratory runs of the same script (eil101 only, and eil101+pr1002 with a different destroy mix) were superseded; only the artifact above is cited.

## 0. Scope and boundary

Covers: negotiated congestion (present + history + rip-up/reroute + schedule), rip-up radius and net ordering, congestion maps as error indicators, analytical placement and its rising density weight, legalisation, FM/KL partitioning and terminal propagation, global-routing graph models, maze routing, buffer insertion, RMST/wirelength surrogates, SA placement. **Deliberately left to other routes:** FM/KL as a *partitioning algorithm* (B2), A*/maze routing as a *search algorithm* (B7), multilevel frameworks (B2), electrostatics/continuum mathematics (B4), SAT-based DRC and dynamic activity scores (B8). **Out of reach this block:** the PathFinder 1995 paper itself (no reachable authoritative page), the FastRoute/TritonRoute internals in OpenROAD (source paths 404), every closed-source tool, and any benchmark number (none was quoted).

## 1. Why this field matters for the TSP

EDA is the one field whose core problems are *large dense discrete optimisation with an explicit cost model* whose objective is **compliance**: a router minimises wire length only after the resource constraints hold, and the contest rules say so explicitly (overflow first, wire length as tie-break; by 2019, violations weighted 500× the wire length ([ISPD 2007](https://www.ispd.cc/contests/07/contest.html), [ISPD 2019](https://www.ispd.cc/contests/19/metrics_and_ranking.pdf), fetched)). Claim 1: *the TSP's degree-2 constraint is compliance that every tour trivially satisfies, so the EDA objective structure has no content at the degree level* — this is why every naive transfer in this route dies (K6-B6-001 §6, K6-B6-006 §6).

Claim 2: *the content appears one level down, in the cycle cover.* A router's violation is "a resource over its capacity"; a tour has one structural analogue — a reciprocal pair (2-cycle) in the nearest-neighbour structure, because `Σ_v a_v = |A| + |V| + 2·N2` in any 1-out structure (derived in K6-B6-006 §2 from LKH's π definitions in `me-dual.md`). This identity is the only place where EDA's capacity language maps onto something a tour can *have too much of*.

Claim 3: *the EDA destroy-and-repair discipline differs from the programme's Round-2 operator in the move subgroup, not in the parameters.* A K-opt exchange decomposes into closed alternating trails ([LK](https://en.wikipedia.org/wiki/Lin%E2%80%93Kernighan_heuristic), fetched); a fixed-outside window DP can only produce *even* trails; EDA's reroute is free, so it can produce the *odd* one. R2's 0 ppm over 9 571 + 2 525 windows (`research/notes/r2-block-lns.md`) and E4-RE-001's vacuity over > 40 000 windows at k = 8–16 are therefore statements about an operator that is *structurally unable* to break the tour, not about the size of the window.

Claim 4: *the history term is the only mechanism with no LKH counterpart, and even it collapses into the existing dual unless it is made trial-conditional.* VPR's `acc_cost` accumulates only on over-used resources and is never reset ([source](https://raw.githubusercontent.com/verilog-to-routing/vtr-verilog-to-routing/master/vpr/src/route/route_common.cpp), fetched); LKH's ascent computes the analogous per-vertex price π once, before search (`research/notes/me-dual.md`). The untested part is the *persistence across trials*, not the price.

## 2. Technique inventory

| ID | technique | mechanism in one line | maturity | modules | priority | status |
|---|---|---|---|---|---|---|
| K6-B6-001 | negotiated congestion (PathFinder) | cost = base × acc × pres; rip and reroute nets under a rising present penalty | production | GLOBAL, LOCAL, MEMORY, PERTURB, RESTORE | 13 | deep-dive |
| K6-B6-002 | rip-up radius + net ordering | destroy the bottleneck region with its whole user set, free reroute, static order | production | PERTURB, RESTORE, LOCAL, BUDGET | 20 | deep-dive |
| K6-B6-003 | history MEMORY | persistent per-vertex accumulator, updated only on violations, used to target kicks | production | MEMORY, PERTURB, RESTART | 19 | deep-dive |
| K6-B6-004 | analytical placement, rising λ | relax density into the objective, raise the weight, legalise | production | COMPRESS, COARSE, LOCAL, RESTORE | 6 | screened-out-flavour |
| K6-B6-005 | FM partitioning | gain buckets, single-vertex moves, best-prefix pass, balance | textbook | DECOMP, LOCAL, CLASSIFY | 11 | profiled |
| K6-B6-006 | PathFinder-from-above | decongested tour via 1-tree penalties; **measured negative** on reachability | research-frontier | GLOBAL, MEMORY, LOCAL, RESTORE | 4 | deep-dive (negative) |
| K6-B6-007 | maze routing (Lee / weighted) | BFS flood fill as the complete repair kernel | textbook | RESTORE, SUBSOLVE, LOCAL | 10 | profiled |
| K6-B6-008 | buffer insertion DP | Pareto (RAT, cap) frontier at a tree node | production | SUBSOLVE, MERGE, GLOBAL | 5 | profiled |
| K6-B6-009 | RMST / FLUTE surrogates | cheap per-net wire-length estimate | production | CLASSIFY, CAND, BUDGET | 10 | profiled |
| K6-B6-010 | congestion maps | regional over-supply as an a-posteriori indicator; minsum vs minimax compliance | production | CLASSIFY, MEMORY, BUDGET | 12 | profiled |
| K6-B6-011 | legalisation (spread-then-snap, MCF) | repair displacement after a global optimisation | production | RESTORE, LOCAL, SUBSOLVE | 0 | screened-out |
| K6-B6-012 | Abacus row legaliser | cluster-stack sweep, exact in-row ordering | production | LOCAL, RESTORE | 6 | screened-out |
| K6-B6-013 | SA placement | Metropolis acceptance over placement moves with a cooling ratio | textbook | GLOBAL, PERTURB, LOCAL | 7 | profiled |
| K6-B6-014 | terminal propagation | propagate outside connections into the partition objective | production | DECOMP, CLASSIFY | 11 | screened-out (R2/E4-RE-001) |

Priority arithmetic per charter §8 in each header: `(gain+match+maturity+cheap+novelty) − (overhead+difficulty)`; `scope` is recorded but not summed (the charter formula lists it in the axis set but not in the sum — implementing the formula literally gives the numbers above).

## 3. Deep dives

### 3.1 Negotiated congestion: the five components, mapped one by one

PathFinder is (i) a shared-resource usage count, (ii) a present-congestion penalty, (iii) a **history** penalty, (iv) rip-up of the violating users, (v) a convergence-controlled schedule. The production form is exact and small ([route_common.h](https://raw.githubusercontent.com/verilog-to-routing/vtr-verilog-to-routing/master/vpr/src/route/route_common.h) and [.cpp](https://raw.githubusercontent.com/verilog-to-routing/vtr-verilog-to-routing/master/vpr/src/route/route_common.cpp), fetched): `occ` (usage), `overuse = occ − capacity`, **`pres_cost = 1 + pres_fac·(overuse + 1)` applied when `overuse ≥ 0`** (the `+1` is part of the shipped formula, not a typo), `acc_cost += overuse·acc_fac` on over-used resources only, `cost = base_cost · acc_cost · pres_cost` (multiplicative), and `pres_fac` multiplied each iteration and capped ([route.cpp](https://raw.githubusercontent.com/verilog-to-routing/vtr-verilog-to-routing/master/vpr/src/route/route.cpp), fetched).

| # | router component | TSP analogue | does LKH already implement it? |
|---|---|---|---|
| i | usage count of a resource | vertex use = 2 for every tour → **vacuous**; at the cycle-cover level, the number of 2-cycles in G_NN is a genuine count (identity in K6-B6-006 §2) | no; LKH has no cycle-cover count |
| ii | present penalty (`1 + pres_fac·(overuse+1)`, multiplicative, changes *during* a run) | on a tour `overuse = 0` at every vertex for every tour, so the factor equals the constant `1 + pres_fac` everywhere and is **move-inert**; the only price LKH pays is α = D + π + π − β, an **additive, trial-constant** edge cost — a **different object** (form, argument, unit, timing) | **partly, in role only**: α is computed once by `Ascent` (`me-dual.md` lines 107–146); it is *not* the present penalty |
| iii | history penalty | the same α, accumulated across trials into a per-vertex table, only on the vertices the dual calls violated | **no** — this is the only genuine gap (K6-B6-003) |
| iv | rip-up of violating nets | rip an *odd* alternating trail (the mobile part) and reroute through an even trail | LKH's k-opt finds odd trails; its window operators (R2) cannot |
| v | rising schedule | increasing penalty is the *inverse* direction of LKH's ascent (which relaxes π over iterations of subgradient, not hardens a constraint) | ascent has a schedule (truncatable via `R4_ASCENT_FRAC`), not a negotiation schedule |

The one-sentence answer to the brief's question 1: **PathFinder's Penalising version has no TSP work to do, because every tour exactly meets every vertex capacity — with the `+1` the present factor is the same constant `1 + pres_fac` at every vertex of every tour, so it cannot change any candidate or acceptance decision; the Violating version (price paid at solution *acceptance*) has no accepted tour to charge; and the history term has no TSP counterpart in LKH, which is where the only testable idea lives (H6-B6-003).**

**Correction (AUD-V-6-001, 2026-12-04).** An earlier version of this section said LKH's α "already IS the present price". That was wrong and the table's `partly` was the correct wording. α and the present penalty are different objects: α is an **additive** reduced cost, computed **once** before search and **constant during a trial**; `pres_cost` is a **multiplicative** factor on `base_cost`, driven by **current occupancy** and changing **during** a run. The formula in this section now carries the `+1`. The vacuity result and the history-term conclusion are unchanged — indeed the `+1` makes the vacuity sharper (the factor is a constant `1 + pres_fac`, not 1). Details and the verbatim quotation of the offending sentence are in `K6-B6-001` §"Correction history".

### 3.2 PathFinder-from-above: the measured negative and why it is structural

The route asked whether over-used *nodes* can accumulate history and a tour emerge from rip-up/reroute. The construction (K6-B6-006): minimise `Σ_v a_v` from a decongested description, where `a_v = π_v + π_u` and `Σa_v` is smaller on the *infinitely long* tour. That degeneracy has a clean consequence: the objective is only meaningful **on one side of every pair**. The probe tested the reachability of the decongested side by fine moves.

| instance | n | σa at the (optimal) tour | draws | σa-decreasing damage found | reversed-pair control (C3) |
|---|---:|---:|---:|---:|---|
| eil101 | 101 | 359 (length 629) | 2 000 | **0** | 91 of 117 pairs have a decongestion move |
| pr1002 | 1002 | 108 841 (length 259 045) | 46 | **0** | 36 of 46 pairs |

Both controls behaved (C2: the true-objective descent returns the start tour). The negative is algebraic: a K-opt exchange is symmetric in its two tours, so exactly one side of each pair is contractible; since `a_v ≥ 0`, the contractible side is the J-larger side, and for a 2-opt neighbour of a converged tour J grows with true length. **The ascent approaches from the short side and the decongestion is only enterable from the long side; they cannot both hold on the same pair.** This is the route's decisive finding for the negotiated-congestion question and is recorded in K6-B6-006 §13, H6-B6-001.

### 3.3 Rip-up radius and net ordering vs Round-2 LNS

R2 cut *tour-order windows* with *fixed outside neighbours* and re-optimised exactly, 0 ppm. EDA cuts *nets touching a bottleneck region* and re-routes them *freely*. The radius is the mechanism that says "take the whole conflict clique": on a router a violation is a property of a region, and every net crossing it must be re-decided; on a tour a violation (to be invented) must similarly be a property of a *region of tour space*, and every edge in the region must be re-decided — which is exactly a K-opt move with K ≥ 4, not a segment DP. Of the four differences (order, radius, targeting, acceptance) the operative one is **targeting by a statistic that is not the objective** (R2's weak rule used the objective: longest windows). Concretely testable as H6-B6-002 with the E5-A7-002 control (P(return) < 0.124).

### 3.4 History memory: the one idea with no counterpart, and its cheapest form

VPR's history lives on *resources*, grows only on violations, and survives restarts ([route.cpp], fetched). The TSP resource is the vertex; the violation proxy must be tour-conditional to be news. Predicted cost: O(n) per trial, < 1 % of an 8–13 ms trial at n ≈ 2.4k (`research/notes/lead-round4-candidates.md`). Predicted gain: 0.3–1.5 % on clustered instances. The decisive control is the **π-only arm**: if static π targeting is as good, the mechanism is the existing dual and the hypothesis is refuted as new (H6-B6-003). This is the most testable idea of the route because it is cheap, it composes with every kick operator, and B8's activity-score line is the same experiment under a different name.

### 3.5 Interference-range engines vs the tour-length (minsum) form

The routing worldview on the edge set (with 1-tree-added edges) is *compliant* with LKH: `W = ΣD − 2Σπ` (`me-dual.md`), so the same state gives both the tour length and the ascent's descriptor. The **minimax** (bottleneck) objective is *not* compliant: changing one edge invalidates the whole tree's β values, and the routers' tie-break *is* max overflow ([ISPD 2007 page], fetched). Conclusion: EDA maps onto LKH's minsum form, which is the dual LKH already has — a negative for minimax-tour transfers (`K6-B6-010` §6).

### 3.6 Partition-objective surrogates: could a cheap estimate rank partitions better than an exact solve?

The report brief's question 5 (is there a cheap surrogate for tour cost that ranks partitions better than the true cost does?). EDA answers it structurally: a partitioner is trusted in proportion to how well its *cut* correlates with the *placed wire length*; when the correlation breaks (routability fails), flows stop trusting the cut and switch to *congestion*. The programme's nearest evidence is that cut-like local estimators are blind to the FIX-stage loss (`X5-A3-002`) and that the partition *dominates* the loss (`E5-AUX-001`). The only untested opening is a *global* surrogate — one computed on the partition's boundary structure rather than per-block. Candidate: the sum of squared block radii (a "moment" of the partition), or the count of tour edges crossing the block boundary weighted by their length. Test design is in K6-B6-009 §13 (20 partitions × 3 instances, Spearman against exact FIX loss, ρ > 0.6 threshold); cost ≈ 1 CPU-hour, Python only. **Deferred to B10/S1** because the hard part is the feature ladder, not the surrogate. Prediction: a *boundary-weighted* surrogate beats edge count; the moment surrogate does not. Falsified if every surrogate's ρ ≤ the edge-count ρ of `X5-A5-003`.

### 3.7 Placement's quadratic-then-legalise pattern: does the continuous-relax-then-repair pattern survive on a tour?

The brief's question 6. The pattern is: (1) relax a combinatorial constraint into a smooth penalty, (2) optimise continuously, (3) repair the relaxation's violations discretely. On a tour, step (1) has exactly one natural form — a relaxation of tour order — and step (3) has *no* analogue, because a permutation is always feasible: there is nothing to repair once the continuous solution is rounded. The pattern therefore collapses to "relax, solve, round", and the rounding is where the hardness goes. LKH already runs this pattern: its ascent is the continuous part (1)+(2) on the 1-tree relaxation, and its candidate sets are the rounding. The programme's measurement on that pattern is that the ascent's payback is instance-dependent and it loses badly at short budgets on clustered instances (`research/notes/lead-round4-candidates.md`, Findings 2–6). **Verdict: the pattern survives as a *description* of LKH's own two-phase structure, and the only untested knob in it is the *ratio* between the continuous and discrete phases — which the two-phase escalation experiment already covered (Finding 3).** No new mechanism.

## 4. Prior TSP work

| line | status in this programme | what B6 adds |
|---|---|---|
| exact segment / window LNS | **CLOSED** — 0 ppm, `research/notes/r2-block-lns.md`; vacuous at k = 8–16, `E4-RE-001` | structural reason: a fixed-outside operator can only produce even trails (K6-B6-001 §2.4) |
| matched-count exit operators | **CLOSED** (negative for zero-gain exits) — `E5-A7-002` | used as the mandatory control; a *destroy* change is not an acceptance change |
| Lagrangian degree penalties | **PARTIAL** — LKH's α, `research/notes/me-dual.md` | PathFinder's history is the only non-dual content; measured: σa-from-above is unreachable |
| anytime scheduling / stall restart | **CLOSED** — `research/notes/r1-anytime-scheduling.md` | history across trials is not a restart |
| coarse reordering / multilevel | **CLOSED** — `E5-A5-001`, `E5-A8-003` | analytical placement adds nothing (K6-B6-004) |
| SA over TSP | never tested in this programme | K6-B6-013; deferred (needs LKH runs) |
| negotiated congestion on TSP | searched: no published work found this session | H6-B6-001 (loop count) |

## 5. Cross-links to Rounds 1–5

- `E5-A7-002` (P(return) 0.553 vs 0.124) is the control for H6-B6-002. **Contradiction check:** E5-A7-002 says a cost-neutral structural change is a worse exit than a cost-raising kick. Our radius kick *does* raise cost (it removes tour edges), so it is on the kick side of that divide — the hypothesis is not a re-proposal.
- `research/notes/r2-block-lns.md` (0 ppm): B6 explains it structurally (even-trail only) rather than as a parameter problem, which is a *mechanism-level* argument, the only kind the charter accepts for reopening.
- `research/notes/me-dual.md` — supplies the π/α definitions this route uses; B6's contribution is to *name* α as a present-price analogue and to show its accumulation is absent.
- `E4-RE-002` (the OPT Δ LKH gap is 3–6 small alternating cycles) matches the odd-trail picture: a single radius-r disruption can supply only a few of these, which caps K6-B6-002's expected gain.
- `research/notes/lead-round4-candidates.md` — the ascent's cost/benefit measurements bound the value of any "improve the dual" idea; B6's history table works *after* the ascent, so it is not competing for the same seconds.
- **Contradiction stated explicitly:** Round 3/4 treated LKH's ascent as the TSP instance of penalty iteration; B6 asserts that the *history* half is missing and that the ascent's objective (σa) is side-degenerate. Both can be true.

## 6. Top-3 nominations

1. **History MEMORY for perturbation targeting (K6-B6-003 → H6-B6-003).** Cheapest decisive experiment (O(n) per trial, < 1 % overhead), the only mechanism with no LKH counterpart, the control (π-only) is already built into the design, and it shares its experiment with B8. Expected 0.3–1.5 % on clustered dev instances.
2. **Radius/bottleneck rip-up kick (K6-B6-002 → H6-B6-002).** The EDA answer to "which part of the solution to destroy", tested against the programme's own matched-count control (P(return) < 0.124), no LKH run needed, 20–40 CPU-minutes. Its structural justification (odd vs even trails) is the route's cleanest statement of what R2 got wrong.
3. **Loop-count negotiation (K6-B6-006 → H6-B6-001).** The honest successor to the measured negative: negotiate `N2`, not `Σa`, because `N2` has no side. Cheaper than #2 in CPU but riskier in outcome; it is the only proposal that would *open* the negotiated-congestion line rather than re-use its destroyed half.

Not nominated: SA acceptance (K6-B6-013) needs LKH runs outside this block; analytical placement (K6-B6-004) and legalisation (K6-B6-011/012) are screened by precondition failure and prior negatives; FM/terminal propagation (K6-B6-005/014) belong to B2 or are closed by R2/E4-RE-001.

## 7. Rejected candidates

| technique | reason |
|---|---|
| analytical placement (K6-B6-004) | needs coordinates; any tour-order relaxation reintroduces subtour elimination; LKH's ascent already is that relaxation |
| buffer insertion / Pareto frontiers (K6-B6-008) | tree topology assumption fails on a cycle; adds nothing to LKH's move bookkeeping |
| maze routing (K6-B6-007) | the "grid" is the complete graph; the expansion is a shortest path that α-ordering already prunes |
| RMST/FLUTE as an operator (K6-B6-009) | only an estimator; evaluated as a DECOMP surrogate, flagged to B10/S1 |
| congestion maps (K6-B6-010) | the map is a snapshot of a supply that does not exist; kept as a feature idea, not a mechanism |
| legalisation / Abacus / MCF (K6-B6-011/012) | no infeasible configuration to repair; displacement-preserving repair is R2's 0 ppm |
| terminal propagation (K6-B6-014) | its tour analogue *is* R2's operator; closed by `r2-block-lns.md` and `E4-RE-001` |
| FM/KL buckets (K6-B6-005) | LKH's gain lists and do-not-look queue already have the bucket mechanics; the *partition* is B2's |
| clock-tree synthesis | structural, not combinatorial; no tour analogue |
| ECO / incremental design changes | too close to the closed `E5` incremental-effort line (`LinKernighan.c` reactivation is B7's) |
| DRC as a constraint system | B8's boundary |

## 8. Sources fetched

| URL | what it supported |
|---|---|
| https://www.ispd.cc/contests/07/contest.html | ISPD 2007 routing contest: capacity graph, overflow-first objective, max-overflow tie-break |
| https://www.ispd.cc/contests/08/ispd08rc.html + https://www.ispd.cc/contests/08/3d.pdf | 3-D routing graph format, per-edge capacity, "congestion to avoid" |
| https://www.ispd.cc/contests/06/contest.html | placement-contest objective structure (bin grid 120×120, density/legality/HPWL scripts) |
| https://www.ispd.cc/contests/13/ISPD_2013_Evaluation_Metrics.pdf | contest evolution (sizing, not used for a claim) |
| https://www.ispd.cc/contests/16/ISPD_2016_Contest_CFP.pdf | routability ranked before wire length |
| https://www.ispd.cc/contests/19/metrics_and_ranking.pdf | violation-weighted score (500× violations vs 0.5× WL) |
| https://www.ispd.cc/contests/12/Evaluation_Metric.pdf | (companion, same era) |
| https://www.eecs.northwestern.edu/~haizhou/357/lec5.pdf | global-routing formulation U(e) ≤ c(e), usage/overflow |
| https://www.eecs.northwestern.edu/~haizhou/357/lec6.pdf | Lee algorithm properties; rip-up/reroute; net ordering |
| https://www.eecs.northwestern.edu/~haizhou/357/lec4.pdf | placement cost function with overlap penalty, SA schedule |
| https://www.eecs.northwestern.edu/~haizhou/357/lec3.pdf | SA floorplanning schedule `T_i = r^i T_0`, acceptance algorithm |
| https://en.wikipedia.org/wiki/Fiduccia%E2%80%93Mattheyses_algorithm | FM: linear time, single moves, buckets |
| https://en.wikipedia.org/wiki/Kernighan%E2%80%93Lin_algorithm | KL: D values, best-prefix pass |
| https://en.wikipedia.org/wiki/Routing_(electronic_design_automation) | router taxonomy, multi-pass iterative-improvement scheme, Steiner NP-completeness |
| https://en.wikipedia.org/wiki/Placement_(electronic_design_automation) | HPWL not differentiable, analytic vs combinatorial, congestion definition, TimberWolf/Capo |
| https://en.wikipedia.org/wiki/Physical_design_(electronics) | ASIC flow stages |
| https://en.wikipedia.org/wiki/Electronic_design_automation | (overview; no claim used) |
| https://en.wikipedia.org/wiki/Simulated_annealing | acceptance, schedule, generator/basin note |
| https://en.wikipedia.org/wiki/Lin%E2%80%93Kernighan_heuristic | alternating-trail decomposition, LK quality, positive-gain pruning |
| https://en.wikipedia.org/wiki/Held-Karp_algorithm | DP variant O(n²2ⁿ) (term only) |
| https://en.wikipedia.org/wiki/Rectilinear_minimum_spanning_tree | RMST, octant-neighbour property, EDA use |
| https://en.wikipedia.org/wiki/OpenROAD_Project | OpenROAD permissive BSD licence statement |
| https://raw.githubusercontent.com/verilog-to-routing/vtr-verilog-to-routing/master/vpr/src/route/route_common.h | exact PathFinder cost formula |
| https://raw.githubusercontent.com/verilog-to-routing/vtr-verilog-to-routing/master/vpr/src/route/route_common.cpp | exact history accumulation |
| https://raw.githubusercontent.com/verilog-to-routing/vtr-verilog-to-routing/master/vpr/src/route/route.cpp | penalty schedule, restart behaviour |
| https://raw.githubusercontent.com/verilog-to-routing/vtr-verilog-to-routing/master/LICENSE.md | VTR licence: MIT (2012 VTR Developers) |
| https://vtr.readthedocs.io/en/latest/vpr/index.html + /vpr/basic_flow/ + /vpr/graphics/ | VPR is an open academic FPGA CAD tool; analytical placement default; congestion heat map |
| https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD/master/README.md | flow stages (global/detailed placement, routing, CTS) |
| https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD/master/LICENSE | OpenROAD licence: BSD-3-Clause |
| https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD-flow-scripts/master/README.md | ORFS BSD-3 for scripts; per-tool licences elsewhere |
| https://raw.githubusercontent.com/berkeley-abc/abc/master/copyright.txt | ABC licence: Regents of UC permissive |
| https://raw.githubusercontent.com/berkeley-abc/abc/master/README.md | ABC identity and build |
| https://raw.githubusercontent.com/limbo018/DREAMPlace/master/LICENSE | DREAMPlace licence: BSD-3 |
| https://raw.githubusercontent.com/limbo018/DREAMPlace/master/README.md + /requirements.txt | DREAMPlace: CPU+GPU, ISPD 2005 benchmarks, RePlAce/NTUPlace references |
| https://yibolin.com/publications/papers/PLACE_DAC2019_Lin.pdf | Eq. (1) density weight λ rising; Poisson/electric analogy; Abacus legalisation |
| https://raw.githubusercontent.com/lsils/mockturtle/master/README.md | (checked for partitioning; no claim used) |

## 9. Unverified background

`[LIT-UNVERIFIED]` — standard references quoted from memory; **no numbers, no page numbers, and nothing below is cited as evidence**:

- McMurchie & Ebeling, "PathFinder: A Negotiation-Based Performance-Driven Router for FPGAs", FPGA 1995 — the origin of the present/history penalty iteration. **No reachable authoritative page was found this session.** Everything this route says about PathFinder is sourced from VPR code and the ISPD/lecture materials instead; the `h_f`/`p_f` notation is from memory.
- Ebeling, McMurchie, Hauck, Burns, "Placement and Routing for FPGAs" (FPL 1995).
- cRouter (TCAD 2007) and FastRoute (ASP-DAC 2007 / TCAD 2008) — the negotiation mechanics differ in details (history model, maze vs pattern) that this route did not verify; OpenROAD's `src/grt` was unreachable.
- Chu & Wong, "FLUTE: Fast lookup table based rectilinear Steiner minimal tree algorithm" (TCAD 2008) — accuracy and table size not verified.
- van Ginneken, "Buffer placement in distributed RC-tree networks for minimal Elmore delay" (ISCAS 1990); Lillis–Cheng–Lin (TCAD 1996); Chu–Wong (1997) buffering.
- Spindler, Schlichtmann, Johannes, "Abacus" (ASPDAC 2008).
- Dutt & Deng, "VLSI circuit partitioning by cluster-removal using iterative improvement" / terminal propagation (DAC 1996-era); Dunlop & Kernighan placement.
- Kahng, Lienig, Markov, Hu, *VLSI Physical Design: From Graph Partitioning to Timing Closure* (Springer) — general reference; the Wikipedia placement page cites it (pp. 10–15) for the analytic-vs-combinatorial history.
- Sanchis, "Multiple-way network partitioning" (TCAD 1989).
- Lee 1961 (IRE Trans. EC), Hadlock 1977, Mikami–Tabuchi 1968 — maze routing lineage; only the lecture materials were read.
- Sechen & Sangiovanni-Vincentelli, "TimberWolf3.2" (DAC 1986); Kirkpatrick, Gelatt, Vecchi (Science 1983) — the SA wiki page cites these; no LKH-level comparison was verified.
- Hanan 1966 (rectilinear Steiner); Hwang 1976 ratio bound — not verified, not used.
