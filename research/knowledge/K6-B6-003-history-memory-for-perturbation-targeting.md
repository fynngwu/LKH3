# K6-B6-003 — History/congestion MEMORY: a bounded, sparse most-violated-resource table for perturbation targeting

- **Domain:** EDA / VLSI routing (the memory half of negotiated congestion)
- **Route:** B6
- **Owner:** b6-eda
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production (part of every Pathfinder-style router, §5)
- **Modules:** MEMORY, PERTURB, RESTART
- **Scores:** gain=4 match=4 scope=4 overhead=1 difficulty=2 maturity=5 novelty=4 cheap=5 → **priority=19**
  arithmetic `(4+4+5+4+5) − (1+2)` = 22 − 3 = **19** (`scope` recorded, not summed per charter §8)
- **Sources:**
  - https://raw.githubusercontent.com/verilog-to-routing/vtr-verilog-to-routing/master/vpr/src/route/route_common.h — fetched. `acc_cost` documented as "Accumulated cost term from previous Pathfinder iterations"; present cost `1 + pres_fac*(overuse+1)`; product form `base * acc * pres`.
  - https://raw.githubusercontent.com/verilog-to-routing/vtr-verilog-to-routing/master/vpr/src/route/route_common.cpp — fetched. `acc_cost += overuse * acc_fac` **only** for `overuse > 0` nodes; overuse aggregates (overused node count, total overuse, worst overuse) are accumulated in the same pass.
  - https://raw.githubusercontent.com/verilog-to-routing/vtr-verilog-to-routing/master/vpr/src/route/route.cpp — fetched. `acc_fac = 0` on iteration 1; `pres_fac` geometric; on failure-to-route restart `pres_fac` is reset to `first_iter_pres_fac`, the *history* is not reset.
  - https://www.ispd.cc/contests/07/contest.html and https://www.ispd.cc/contests/19/metrics_and_ranking.pdf — fetched. The objective the memory serves: minimise overflow (2007) / violation-weighted score (2019).
- **Not fetched:** PathFinder 1995 (the `h_f` notation is from memory; the profile uses the fetched VPR names instead). The specific memory model of FastRoute/cRouter is `[LIT-UNVERIFIED]`.

## 1. Origin problem and history

[DOMAIN] In a negotiation router the same resource is re-contended after every rip-up. A net that is pushed off an edge early will come back to it on the next pass; without memory the loop oscillates ([routing wiki], fetched: multi-pass weighting exists precisely because one pass with fixed weights does not settle). [DOMAIN] The production fix is a per-resource accumulator that only grows on over-use and is never reset between passes ([route_common.cpp], fetched). It converts "this edge was contested *now*" into "this edge is *structurally* contested".

## 2. Core mechanism and data structure

Exact, from VPR (fetched):

- Array `acc_cost: float64[node]`, initialised 0. Allocated once per run.
- After iteration t: `for each node with overuse(node) > 0: acc_cost[node] += overuse * acc_fac` (else untouched).
- `cost(node) = base_cost·acc_cost(node)·pres_cost(node, pres_fac)`.
- `pres_fac` is the geometric dial; `acc_fac` is constant; neither is reset when the router restarts from a saved solution ([route.cpp]).

The TSP analogue, minimal and bounded:

- **Resource = vertex.** `H: float32[n]`, initialised 0, persists across all LKH trials (not just one trial).
- **Violation at v** — a tour has no overflow, so a proxy is required. Three candidates, all O(1) to maintain:
  - (a) *α-violation*: `alpha_v = max over the two tour edges at v of α_e`, where α_e = D(e) + π_u + π_v − β_v is LKH's own forcing sensitivity (`research/notes/me-dual.md`, lines 195–215, fetched this session). α_e = 0 means the edge is forced by the 1-tree; α_e > 0 means the edge is *not* forced. The decision this signal makes: *a vertex whose tour edges are unforced is contractible* — a 2-opt that re-routes through it is not blocked by the dual.
  - (b) *1-tree leaf indicator*: `leaf_v = [π_v = 1]` (a_v = π_v + π_u = 1 for a leaf). High π means the 1-tree wants v's degree raised; the degree penalty is exactly the resource price of node capacity 2.
  - (c) *edge length excess*: `dmax_v = (max of the two tour edge lengths at v) / median edge length`.
- **Update rule** (VPR's rule with the proxy in place of overuse): after each trial, `H[v] += γ · max(0, signal_v − ε)` for the current best tour's snapshot, `γ` constant. No decay between trials (the memory half); a soft *global* renormalisation (`H *= exp(−1/τ)` with τ ≫ number of trials) is the one deviation from VPR that must be tested explicitly.
- **Use.** Perturbation targeting: choose the kick's cut vertices by sampling from `softmax(H / T)`, or deterministically pick the top-q of `H`, instead of uniform-random double-bridge cuts. This is *selecting the destroy set* — the same consumer as K6-B6-002's radius.

**Memory budget.** One float32 per vertex: 20 kB at n = 5 000, 200 kB at n = 50 000. This satisfies the host memory constraint trivially, and the whole table fits in L2 at the dev sizes.

**The "bounded" question.** VPR's history is O(#resources) with no eviction because the routing graph is fixed. In LKH the tour changes and an edge that was contested may stop existing; the vertex table is stable (vertices never disappear), which is *better* than the edge table. Use vertices, not edges.

## 3. Why it wins

[DOMAIN] Without history, the only thing that distinguishes two equally-congested resources is the present occupancy, which is a function of the current solution; the router has no way to express "this region is in tension with nearly every alternative solution". [HYP] For TSP the same argument holds for the *dual*: the 1-tree penalties π are exactly the static tension measure, and they are *already computed once* at LKH's start. A history table is therefore **not a new signal** — it is (i) a *tour-conditional* refinement of α (which forced edges break in *this* tour) and (ii) a *per-vertex aggregation* of the same signal. [DOMAIN] One precision, so the record is not read as equating the two: π/α is a **dual** price — an additive Lagrangian multiplier over edges, frozen before the search — whereas `pres_cost = 1 + pres_fac·(overuse+1)` is an **occupancy** price, multiplicative, incremented from `overuse ≥ 0` and changing **during** a run (AUD-V-6-001; `K6-B6-001` §2.4). The identification made here is only that LKH's accumulated-over-trials question is *addressed* by π, not that it is answered in the router's form. This is the sharpest finding of the route: the TSP community's static version of PathFinder's history already exists in LKH, and the only untested delta is *tour-conditionality under LKH's own move set*.

**Invariant.** For a fixed dual π, α_e(v,u) = D(v,u) − β where β is the max tree-edge cost on the tree path; if the tour is locally optimal under allowed edges, then every *addable* edge has α_e > 0. Restricting allowed edges to α_e > 0 (LKH's mark-based local cand search) is thus equivalent to "only non-forced edges" — which is why α-ordering and the ascent are inseparable (`research/notes/lead-round4-candidates.md` Finding 4–6).

## 4. Complexity

Per trial: O(n) update over the vertices of the best tour (the max-of-two-edges and π are O(1) per vertex). Total overhead ≈ one pass over the tour per trial, i.e. **well under 1 % of a trial**, since a trial is 8–13 ms at n ≈ 2.4k (`research/notes/lead-round4-candidates.md`, fetched). Memory O(n). The sampling step is O(log n) per kick with a prefix-sum array or CDF.

## 5. Implementations

- VPR: `route_common.{h,cpp}`, `route.cpp` (MIT, VTR `LICENSE.md` fetched).
- OpenROAD `grt`: BSD-3 (root `LICENSE` fetched); internals unreachable this session.
- LKH-3: no history term; `CreateCandidateSet.c` (`Ascent`) computes π once. `research/notes/me-dual.md` lines 107–146 describe the exact code path (fetched).

## 6. Preconditions and known limitations

- Precondition: the violation signal must be *informative about which destruction is productive*. [MEASURED] The session probe shows the 2-opt/Or-opt neighbourhood around a mature tour **cannot reduce** Σa_v from its own side at all (eil101: 0/2 000 draws; pr1002: 0/46 draws), so a history table keyed on *degree deficits* would be updated only by whole-tour moves.
- Signal leakage: the probe's C3 control shows that for *every* draw in both instances, the reversed partner tour has a decongestion move (91/117 on eil101, 36/46 on pr1002) while the forward partner has none — a signal derived from σa is **side-dependent**, and LKH's as-cent is driven by the same function. A history table on a side-dependent signal inherits the side dependence.
- The LKH ascent already uses π globally; if the history table reduces to "bigger π ⇒ more likely to be kicked", the mechanism is already present and the prior negatives apply.

## 7. TSP sub-problem match

**MEMORY** primarily, plus **PERTURB** (consumer) and **RESTART** (VPR's restart resets `pres_fac` but not `acc_cost`; the TSP analogue is "keep the table across LKH restarts", which is exactly the design `E5`/Round-4 stall-triggered restart negatives did *not* test — they reset everything).

## 8. Transfer: whole algorithm or mechanism only

**mechanism** — a bounded per-vertex accumulator with a violation-proxy update. The mechanism is small enough to implement exactly; the open question is what to accumulate.

## 9. Target instance families

Uniform, clustered and mixed; the memory is cheap everywhere. Regime where it should matter: long budgets (the table has time to accumulate), mature tours (the table is tour-conditional). Under the harness splits: pr1002, pr2392, pcb3038, fnl4461.

## 10. Integration with LKH or our stack

- **Minimal:** a wrapper that runs LKH trial-by-trial (R4 instrumented build writes per-trial CSV via `R4_TRIAL_FILE`), accumulates `H` from each returned tour, and injects kick targets through `INITIAL_TOUR_FILE` — no `SRC/` change, but the kick choice is then outside LKH.
- **Direct:** a `SRC/` patch in `FindTour.c`/`LinKernighan.c` where the double bridge is chosen, replacing uniform cut positions with a CDF over `H`. This is a ~100-line patch.
- **Data needed:** π per vertex (dumped by `tsp/routes/r6_dual/lkhdump`), per-trial best tours (R4 build).

## 11. Expected gain and its source

[HYP] Predicted gain: −0.3 to −1.5 % of final cost at equal budget on clustered dev instances (pr2392, pcb3038), ≤ 0.2 % on uniform. Physical source: **fewer wasted trials** (budget), not cheaper trials. Falsified if the targeted-kick arm's anytime curve is not better than the uniform-kick arm at every checkpoint (paired seeds) on ≥ 2 of 3 instances.

## 12. Expected cost

O(n) per trial plus one O(log n) sample per kick. Storage O(n) floats. Preprocessing: none beyond reading π. **This is the cheapest mechanism in the route.**

## 13. Minimal falsifiable experiment

- **Instances:** eil101, pr2392, pr1002. **Control:** uniform double bridge (identical LKH binary, identical seed, targeting disabled), 5 paired seeds, 20 s budget.
- **Design:** same instrumented binary, `R4_TRIAL_FILE`; a `kick_target` column (uniform | H-targeted | π-targeted). The π-targeted arm is the crucial one: it isolates "the history is just π".
- **Threshold:** H-targeted arm's best-cost mean over 5 seeds is lower than uniform by ≥ 0.3 % on ≥ 2 of 3 instances **and** π-targeted is not equally good (if π-targeted matches, the mechanism is the existing dual and the hypothesis is refuted as a new mechanism).
- **Cost:** 3 instances × 3 arms × 5 seeds × 20 s ≈ 15 CPU-minutes plus preprocessing; within one probe budget if the binary is already built.
- **Artifact:** `tsp/routes/r6_b6/history_kick.jsonl`.

## 14. Prior TSP attempts

- `research/notes/lead-round4-candidates.md` — α-ordering, ascent truncation, two-phase escalation: all *before* search. Not the memory line.
- `E5-A7-002` — matched-count exit operators on small instances; measures P(return) but has no memory state. Not this line.
- `research/notes/r1-anytime-scheduling.md` (stall-triggered restart, closed negative) — restarts *discard* state; the memory idea is the opposite.
- B8 route's "dynamic activity scores" is the {clause activity, VSIDS} analogue — flagged as OPEN and *not covered* by the static-ranking negative. **This profile is the EDA reading of the same gap**; the two should share an experiment rather than run two.

## 15. Risks and kill criteria

1. H collapses into π's top-q (high correlation): kill — the mechanism is the existing dual.
2. The targeted kick increases P(return) relative to double bridge at matched count: kill (E5-A7-002's failure mode repeated with a targeted destroy).
3. Side dependence (§6, MEASURED): if the table's top-q is systematically the leaf side, the kick will always be "away from the vat", which the C3 asymmetry says has a decongestion partner but the forward side does not — a structural trap, kill unless a symmetric signal is found.
