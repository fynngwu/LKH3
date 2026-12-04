# K6-B6-002 — Rip-up radius, net ordering and bulk-move Granularity (EDA destroy-and-repair discipline)

- **Domain:** EDA / VLSI and PCB routing
- **Route:** B6
- **Owner:** b6-eda
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production (flow-level discipline, not a named algorithm in most tools; textbooks are the reference)
- **Modules:** PERTURB, RESTORE, LOCAL, BUDGET
- **Scores:** gain=4 match=5 scope=4 overhead=1 difficulty=2 maturity=4 novelty=4 cheap=4 → **priority=20**
  arithmetic `(4+5+4+4+4) − (1+2)` = 21 − 3 = **20** (`scope` recorded, not summed per charter §8)
- **Sources:**
  - https://www.eecs.northwestern.edu/~haizhou/357/lec6.pdf — fetched. Rip-up and re-routing procedure: "Identify bottleneck regions, rip off some already routed nets; route the blocked connections, and re-route the ripped-up connections"; repeat. Net ordering options listed: ascending pin count within the bounding box, ascending/descending length, timing criticality; examples show one net "preventing" another's route and a mutually-intervening case.
  - https://en.wikipedia.org/wiki/Routing_(electronic_design_automation) — fetched. Sequential rip-up chooses "a sequence in which the nets are to be routed"; the multi-pass variant changes the *weight order* between passes rather than the sequence.
  - https://raw.githubusercontent.com/verilog-to-routing/vtr-verilog-to-routing/master/vpr/src/route/route.cpp — fetched. In VPR, rip-up-and-reroute is over *net bounding boxes* ("num_net_bounding_boxes_updated", "handle_bb_updated_nets") with a global `pres_fac`, i.e. the destroy unit is a whole net's routing tree and the repair is a fresh maze route for that net only.
  - https://www.ispd.cc/contests/19/metrics_and_ranking.pdf — fetched. By the 2018/2019 detailed-routing era the scoring function is a *weighted sum of violation counts* (short violations, spacing violations, min-area violations each weighted 500) — violation-weighted repair is the production objective, i.e. "which violations to rip" is a pricing decision, not a first-in-first-out one.
- **Not fetched:** the standard EDA textbook rip-up-radius guidance (Sherwani; Kahng-Lienig-Markov-Hu) is `[LIT-UNVERIFIED]`; no page numbers.

## 1. Origin problem and history

[DOMAIN] Sequential routers must commit nets to wires one at a time. The first net routed wins the resources it takes; later nets that are blocked are either left unrouted or force the earlier net to be ripped. The EDA remedy is a *repair discipline*: identify the congested region (the bottleneck), rip the nets that occupy it, route the blocked net, then re-route the ripped nets, and iterate ([lec6], fetched). [DOMAIN] The discipline has three knobs: (i) **net order** — ascending pin count, length, or criticality ([lec6]); (ii) **which nets to rip** — all nets whose route touches the bottleneck region, i.e. a *radius*, not a fixed count; (iii) **acceptance** — the multi-pass scheme changes the relative weights of violations between passes rather than accepting only improvements ([routing wiki]). [DOMAIN] In a modern router the destroy unit is a whole net's tree (VPR: "net bounding boxes updated", [route.cpp]) and the repair is a *fresh* route for that net — not a local tweak.

## 2. Core mechanism and data structure

The three knobs, stated so they can be re-implemented on a tour:

1. **Bottleneck-first selection.** Maintain per-region violation counts (overflow per routing bin; in the ISPD era, per-edge overflow). A repair round starts from the *worst* region and collects every user that touches it. The selection is *regional*, not uniform-random.
2. **Radius.** The rip set is the union of the routes of nets that intersect a region of radius r around the worst violation. r is a knob; EDA practice ties it to the size of the violation (a short "fist" is local, a long-congested strip is not).
3. **Net order.** Within the ripped set, order by a static key — pin count, length, or criticality ([lec6]) — and re-route in that order.
4. **Acceptance.** Keep the best complete solution (per-pass best), so a failed pass costs time, not quality; the multi-pass weighting replaces per-move acceptance.
5. **Scoring.** Rank solutions by weighted violation counts with wire length as a lower-rank term ([ISPD19 metrics], fetched: 500× short/spacing/min-area violations vs 0.5× wire length).

### 2.4 Translation to TSP, and why it is different from R2's block LNS

The Round-2 operator (`research/notes/r2-block-lns.md`) cut the tour into *contiguous segments of tour order* and re-optimised each segment exactly with the two outside neighbours fixed. Three structural facts make that the *opposite* of the EDA discipline:

- **Destroy unit.** EDA rips a *net* — a connected object in the *problem's* space (a hyperedge). R2 ripped a *contiguous tour segment* — a connected object in *tour order*. On a Euclidean instance a tour segment is a geometrically coherent patch, so R2's destroy is structurally *aligned with the objective*; EDA's is aligned with the *constraint graph*. When the objective is already local, an objective-aligned destroy is the weakest possible.
- **What the repair can change.** R2 fixed both outside neighbours and searched all internal orders (`m!`). EDA's reroute is *unbounded* in cost and *free* to move the net entirely. R2's exact DP is therefore a *complete* operator on a *restricted* move class; the restriction is "the two wrapper edges never change together", and the measured 0 ppm says the restriction is exactly the part that matters ([E5-A5-001] closure is the coarse version of the same idea).
- **Targeting.** R2 used uniform cuts and a weak cut rule ("most expensive windows first"). EDA targets the *bottleneck* with a *radius*: a violation pulls in its whole neighbourhood of users. The counterpart on a tour is not "the window with the largest length" but "the region of tour space where the tour is *forced*" — under LKH's own α, forced edges are exactly the edges with α = 0 (`research/notes/me-dual.md`, fetched this session: α = D(a,To) + π_a + π_To − Beta(To); α = 0 at tree forcing). [HYP] A radius-1 neighbourhood of a forced-edge chain in tour order is the closest TSP analogue of "a bottleneck region with its users".

**The operative difference.** Of the four candidates (order, radius, targeting, acceptance) the one with no prior coverage in this programme is **targeting by a bottleneck statistic that is not the objective** (R2's weak rule used the objective: longest windows). Round 5's `E5-A7-002` control (a zero-gain structural exit is worse than a double bridge at matched move count: P(return) 0.553 vs 0.124) already says that *what* you destroy decides everything at matched count; the EDA contribution is *which* region to destroy.

## 3. Why it wins

[DOMAIN] The repair is *correct-by-construction*: routing is a feasibility problem first (all nets must be routed) and an optimisation second (wire length). Rip-up/reroute is the only way to make progress once a route is infeasible, and it is cheap per net. [HYP] The reason the discipline transfers is narrower: the *radius* makes one repair round touch a whole "conflict clique" at once. On a tour, a K-opt move is exactly such a clique (K6-B6-003 §2): cutting a K-opt move into single-edge changes is infeasible, and R2's window operator was structurally the *even-trail* half of a K-opt move (see §2.4 / K6-B6-001 §2.4), so it could never break the odd part. EDA's radius is what says "take the odd part too".

## 4. Complexity

O(dominated by rerouting) — one repair round = |rip set| × reroute cost. On a tour, rerouting a net = selecting an odd trail (O(n) with the NN structure) and completing it with an even trail (O(n) with a greedy join — K6-B6-001 §2.4). Per round O(|rip|·n); memory O(n + |rip|·trail length). The cheap-to-expensive knob is r; a first pass at r = 1 tour-edge radius is linear.

## 5. Implementations

- VPR (MIT, VTR `LICENSE.md` fetched) — rip-up loop over net bounding boxes with global `pres_fac` [route.cpp, fetched].
- OpenROAD (BSD-3, `LICENSE` fetched) — "Global Routing — create routing guides", "Detailed Routing — Legalize routes" [README fetched]; the rip/reroute internals were not reachable this session.
- The ISPD contest evaluators score what a repair round is trying to minimise ([ISPD07], [ISPD19], fetched).
- Nothing to vendor for TSP; this is a discipline, not code.

## 6. Preconditions and known limitations

Requires: (a) a *violation* statistic that can be localised; (b) a reroute that is cheap per user; (c) an acceptance that keeps the best-so-far.
On TSP: (a) is the weak point — a tour has no infeasibility, so the "violation" must be invented (forced edges, long edges, α > 0 edges). An invented violation can be anti-correlated with what the optimum needs. (b) holds on a sparse edge structure. (c) is standard.
The known failure mode from R2 is (a): R2 chose "longest window" as the violation and got 0 ppm, which is consistent with the violation statistic being the operative knob.

## 7. TSP sub-problem match

- **PERTURB**: selecting the destroy set (radius around the bottleneck).
- **RESTORE**: odd-trail rip + even-trail completion (K6-B6-001 §2.4).
- **BUDGET**: radius scheduling (small r early, larger later) — the EDA analogue of "increase the rip radius when progress stalls".
- **LOCAL**: reroute = one K-opt move on the chosen vertices.

## 8. Transfer: whole algorithm or mechanism only

**mechanism only.** The whole flow (routing graph, capacities) has no TSP counterpart. What survives: radius-based destroy, bottleneck-first targeting, static ordering within the rip set, best-of-pass acceptance.

## 9. Target instance families

Radius-by-tour-order is geometric; it matters most where the tour order and geometry disagree — [HYP] clustered and mixed families (many inter-cluster long edges, so the tour's forced chains are long). n range: O(n) per round, so n ≤ 20k is fine with a biting-rule candidate list.

## 10. Integration with LKH or our stack

A `PERTURB` operator inside a wrapper: run LKH to a local optimum, then perform radius-r rip/reroute rounds on the tour, and feed back as `INITIAL_TOUR_FILE`; or, as a k-opt kernel in a `SRC/` patch. The cheapest interface is a standalone stage reading `data/raw/tsplib/tours/*.tour` and `research/notes/me-dual.md`-style α dumps.

## 11. Expected gain and its source

[HYP] The gain is *quality per kick*, not per trial: replace LKH's random double bridge with a radius-r bottleneck kick. Predicted: at matched move count and matched descent budget, the fraction of kicks that leave the current basin increases relative to double bridge on clustered instances; if that fraction does not move, quality will not either (E5-A7-002 is the control). Magnitude: unknown, 0 to 3 % of final gap.
**Physical source:** fewer wasted kicks (budget), not a better local search.

## 12. Expected cost

One round at r=1: O(n) statistic scan + O(#rip · n) reroute. At n = 5 000 in Python, ≤ 50 ms per round; in C, < 1 ms. Preprocessing: none.

## 13. Minimal falsifiable experiment

- **Instances:** eil101, pr1002, pr2392. **Control:** E5-A7-002 double bridge at the same move count, same descent.
- **Metric:** (i) probability the kick returns to the *same* local optimum P(return); (ii) mean objective improvement after `n` kicks, measured on the optimum-tour start (`data/raw/tsplib/tours/*`) and on an LKH 10 s tour.
- **Threshold:** P(return) < 0.124 (the E5-A7-002 double-bridge value for this move family) on ≥ 2 of 3 instances with ≥ 200 paired kicks (seeds paired as in E5-A7-002).
- **Cost:** ~20 CPU-minutes; no LKH run.
- **Artifact:** `tsp/routes/r6_b6/kick_ablation.json`.

## 14. Prior TSP attempts

- R2 exact block LNS: 0 ppm on 9 571 uniform-cut windows and 2 525 weak-cut windows (`research/notes/r2-block-lns.md`, fetched). **Not the same line**: R2 destroys by tour-order windows and repairs exactly with fixed outside neighbours; this profile destroys by a *bottleneck statistic* and repairs by an *odd-trail* reroute that is free to change the outside edges. The mechanism-level difference is the *odd* part of the move, which R2's operator cannot produce (see K6-B6-001 §2.4).
- `E5-A5-001`: coarse reordering is empty at 2-opt optima. Not the same line: this is a fine-scale destroy.
- `E5-A7-002`: matched-move-count exit comparison; used *as* the control here.
- `E4-RE-002`: the OPT Δ LKH gap is a bundle of 3–6 small alternating cycles — consistent with the odd-trail picture, and it says a *single* radius-r disruption can at most supply a few of them.

## 15. Risks and kill criteria

1. The violation statistic (forced-edge radius) is anti-correlated with the needed destroy: P(return) stays ≥ double bridge's. Kill.
2. The reroute never produces a feasible tour that is better than the destroyed one on mature tours (the R2 repeat). Kill after 2 instances.
3. The radius that works is r = n (whole tour), which is a full restart — then the mechanism is not local and is not worth the special casing.
