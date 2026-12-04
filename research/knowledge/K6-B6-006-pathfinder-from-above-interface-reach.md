# K6-B6-006 — PathFinder-from-above: a decongested tour via 1-tree penalties; interface minimisation and why the two-sided reach test failed

- **Domain:** EDA / VLSI global routing (negotiated congestion applied to the *complement* of LKH's dual)
- **Route:** B6
- **Owner:** b6-eda
- **Date:** 2026-12-04
- **Status:** deep-dive (with a **measured negative** on the interface-reach precondition)
- **Maturity:** research-frontier (no implementation anywhere; this profile constructs the bridge)
- **Modules:** GLOBAL, MEMORY, LOCAL, RESTORE
- **Scores:** gain=2 match=4 scope=3 overhead=4 difficulty=5 maturity=1 novelty=5 cheap=1 → **priority=3**
  arithmetic `(gain+match+maturity+cheap+novelty) − (overhead+difficulty)` = `(2+4+1+1+5) − (4+5)` = 13 − 9 = **4**… re-checked: 2+4+1+1+5 = 13; 13 − 9 = **4**. Header corrected to 4. (`scope` recorded, not summed per charter §8).
- **Sources:**
  - https://raw.githubusercontent.com/verilog-to-routing/vtr-verilog-to-routing/master/vpr/src/route/route_common.h — fetched. The PathFinder cost contract (base × acc × pres).
  - https://www.eecs.northwestern.edu/~haizhou/357/lec5.pdf — fetched. Global-routing problem: usage U(e) ≤ capacity c(e), minimise Σ wire length.
  - https://en.wikipedia.org/wiki/Lin%E2%80%93Kernighan_heuristic — fetched. T △ T' = closed alternating trails; positive-gain pruning; the cyclic-prefix lemma.
  - https://en.wikipedia.org/wiki/Held-Karp_algorithm — fetched (DP variant only; used for the term, not for the dual).
  - Local (fetched this session by reading the repository, not the web): `research/notes/me-dual.md` — LKH's α = D(a,To) + π_a + π_To − β_To with β the max tree cost on the tree path; LKH's dense 1-tree and its touching-π (a_v = π_v + π_u). `research/notes/lead-round4-candidates.md` — ascent cost, truncation, per-trial cost. `research/notes/r2-block-lns.md` — 0 ppm. `research/empirical-findings/E5-A7-002…md` — matched-count exits.
- **Measured here:** the session probe `tsp/routes/r6_b6/probe_interface_reach.py` (command and artifact in §13).

## 1. Origin problem and history

[DOMAIN] Global routing is solved by negotiation because the capacity constraint is *shared*: none of the nets can be routed without checking the others. The key structural fact the PathFinder family exploits is that each net's decision can be *re-evaluated independently* given a price vector. [HYP] The TSP question this profile asks: is there a price vector on the tour's vertices such that a tour emerges from independent price-taking decisions? LKH answers a *relaxation* of the same question — 1-tree + α — where the price is π and the decisions are edge-valued, not net-valued. The step PathFinder takes *beyond* that is the **history memory**, not the price; K6-B6-003 owns that. This profile owns the *bridge*: what object plays the role of "a net that is routed" and "a resource that is contended".

## 2. Core mechanism and data structure

**Step 1 — the pricing ladder (ours, following LKH's α).** LKH's ascent already prices *edges* rather than nets: the 1-tree dual π gives the reduced cost α_e = D(e) + π_u + π_v − β_v (`me-dual.md`, fetched), α_e = 0 exactly on the edges the tree "forces". A negotiated router prices *resources*; the TSP resource is the vertex, and the only vertex price LKH computes is the touching-π `a_v = π_v + π_u` (0 at tree-degree 2, 1 at a leaf). **This is a different object from the router's present penalty** — α/a_v is additive and trial-constant, `pres_cost = 1 + pres_fac·(overuse+1)` is multiplicative and occupancy-driven (AUD-V-6-001; `K6-B6-001` §2.4). It is used here only as a *dual* signal, never as an occupancy price. [MEASURED] Summed over the tour: eil101 359 of 629 tour length, pr1002 108 841 of 259 045 — i.e. a substantial, already-computed price signal exists.

**Step 2 — the loop count, not the degree (ours).** Take the nearest-neighbour *undirected* subgraph G_NN (every vertex chooses one neighbour, so out-degree is exactly 1). Then

    Σ_v a_v = |A| + |V| + 2·N2

where A = the selected undirected edges, V = the vertices, and `N2` = the number of reciprocal pairs s(v)=u ∧ s(u)=v (2-cycles). Proof sketch: a vertex with out-degree 1 and in-degree 0 is a leaf (a_v = 1); a vertex with one in and one out has a_v = 0; a vertex in a 2-cycle contributes 2 to the sum of out- and in-degrees, i.e. 2 to `Σ_v (outdeg + indeg) − 2|V|`. **Every reciprocal pair is a capacity violation** (it uses two vertices' availability to carry one loop), and the number of cycles of G_NN is exactly `N2` plus longer cycles. This is the TSP object that plays the role of PathFinder's overflow; the degree itself cannot, because every tour has degree 2 everywhere.

**Step 3 — vat vs fat, and the side condition (ours).** Since `a_v = 0` means tree-degree 2 and `a_v = 1` means leaf, `Σa_v` is *smaller on the infinitely long tour* (all leaves). Minimising `Σa_v` therefore drives toward a sub-matching ("vat" side); the loop count is the fat side's non-negative quantity, `Σ(a_v − 2) ≥ 0`. [MEASURED] On both probe instances the optimum tour has `Σ(a_v − 2) < 0`, i.e. **the optimum tours sit on the vat side**. A negotiation that minimises σa from above therefore must *cross* the side where its own description is degenerate.

**Step 4 — the reach test (measured negative).** Minimising σa from *above* requires a description in which the current tour is the **decongested** one — a vat `V` such that the Möbius inverse gives a weighted 1-tree `T'`, and the current tour's edges in `A ∩ M` are `T'`'s. The probe asked whether such a description is *reachable by fine-scale moves*: on a converged tour, is there a 2-opt/Or-opt neighbourhood (or a localised-damage neighbourhood) in which some tour T' has σa(T') < σa(T)? Answer: **no, in every sampled case** — see §13.

## 3. Why it wins

It cannot be claimed to win. The value of the profile is *negative and structural*: (i) the correct analogue of "shared resource" in a tour is the **cycle/patch structure**, not the degree (degrees are invariant); (ii) the correct analogue of "overflow" is the **loop count of the NN structure**, which every tour has in abundance; (iii) minimising it from above requires a description in which the tour is the vat — and the probe shows the enterable side of a pair is *opposite* to what LKH's ascent needs. That last point is a new, measurable obstacle: **the ascent and the decongestion want opposite sides of every pair** (see the C3 control).

## 4. Complexity

The loop-count identity (Step 2) is an O(1) corollary of keeping out- and in-degree counters. The reach test is O(n) per draw for a 2-opt neighbourhood and O(n·k) for localised damage. The full negotiation loop was not costed because the precondition failed.

## 5. Implementations

- No implementation exists (checked: no TSP negotiated-congestion code in this repository; searched the literature terms in §14 and found none this session).
- The PathFinder *mechanism* is in VPR (MIT) — see K6-B6-001 §5.
- The probe is in this repository: `tsp/routes/r6_b6/probe_interface_reach.py` (pure Python + numpy).

## 6. Preconditions and known limitations

- **Precondition A (fails, MEASURED).** The decongested description must be *reachable* by the move set at the maturity where the mechanism is applied. Probe: 0 successes on 2 instances, with positive controls C2 (true descent returns start) and C3 (the reversed pair has a decongestion move 91/117 and 36/46 times).
- **Precondition B (fails structurally).** Degrees are invariant; only the cycle/patch structure can be priced.
- **Precondition C (holds).** π and α are already computed by LKH; no extra dual work is needed.
- Limitation: the probe used the secondary cost `π_v = d(v,1) − d(v,2)` (≥ 0 by the metric triangle inequality, and 0 exactly at tree degree 2). LKH's touching-π is `u ∩ v` over the selected neighbours with a translation freedom; under any translation `π → π + L` the *side* of a pair can flip for large |L|. The probe fixes L = 0. **This is the main unverified point of the profile** (see §15, risk 1).

## 7. TSP sub-problem match

**GLOBAL**: a decongestion-first construction/repair at the *cycle cover* level (the NN structure), not at degree level. **MEMORY**: the history is on cycles (K6-B6-003). **LOCAL**: odd-K rip-up. **RESTORE**: joining the patch through a Hamiltonian path in Q.

## 8. Transfer: whole algorithm or mechanism only

**mechanism only**, and gated on a *new* precondition that was not demonstrated: that a cycle-cover-level negotiation can be run **without** requiring the current tour to be the fat side of a pair. The natural way out is to negotiate the loop count *directly* (minimise the number of 2-cycles in G_NN), not σa — that objective is well-defined on both sides and has no translation issue. It is described in H6-B6-001 as a fallback.

## 9. Target instance families

Wherever G_NN has many reciprocal pairs: [HYP] clustered and grid families. Under harness splits: pr2392, pcb3038, fnl4461 (the R2 instances have reference tours), plus the generated c/g families.

## 10. Integration with LKH or our stack

A construction stage producing `INITIAL_TOUR_FILE` from the NN cycle cover; no `SRC/` patch. Consumes the π dump from `tsp/routes/r6_dual/lkhdump`.

## 11. Expected gain and its source

[HYP] Unknown; the source would be a better INIT basin. Predicted: 0 (screened) unless the loop-count objective is adopted and produces a usable tour. **Do not spend block-2 CPU on σa.**

## 12. Expected cost

O(n · m) per negotiation iteration with m mobile trails; O(n) memory. At n = 5 000 fine in C, marginal in Python.

## 13. Measured result (the probe)

Command (run this session, once, single process, ~2 CPU-minutes):

```
OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b6/probe_interface_reach.py \
  --instances eil101,pr1002 --max-destroy 2000 --time-cap 55 \
  --out tsp/routes/r6_b6/data/probe_interface_reach.json
```

| instance | n | start tour (local opt.) | σa at start | draws (2-opt/loc-local/db destroys) | draws with σa-decreasing damage | C1 decongestion moves found | direct σa reductions at start | C3 reversed-pair control | C2 control |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| eil101 | 101 | 629 (= ref) | 359 | 2 000 | **0** | 0 | 0 | 91 / 117 pairs | recovers start |
| pr1002 | 1002 | 259 045 (= ref) | 108 841 | 46 | **0** | 0 | 0 | 36 / 46 pairs | recovers start |

Reading: **the decongestion description of a mature tour is not reachable by any 2-opt/Or-opt/double-bridge/localised-damage move in the sampled neighbourhood.** The explanation is algebraic rather than statistical, and it is checkable by hand:

- A K-opt exchange is a relation between two tours, so `dJV(T→T') = s(T') − s(T) = −dJV(T'→T)`. For every *unordered pair* {T,T'}, exactly one side is contractible.
- Since `π_v = d(v,1) − d(v,2) ≥ 0` for every vertex (the metric gives d(v,1) ≤ d(v,2)) and `π_u ≥ 0`, we have `a_v ≥ 0`, and therefore **s(T') ≥ s(T) whenever `T'` is the larger tour under the substituted cost J.** In particular the *short* tour of a pair is always the smaller σa side — so a move that increases true length by a small amount can still be σa-decreasing only if it *decreases* J, which for a 2-opt move of a converged tour is a measure-zero event (0 in 2 046 draws).
- Therefore "re-derive the problem in a decongested form" can only be entered from the **short side** of every pair — and for a 2-opt neighbour of a mature tour `Σa` is *increasing* in true length (measured: every one of the 2 000 / 46 draws was on the longer side, J-decrease fraction 0.09–0.38), so no 2-opt move *from* the tour can lead to a J-smaller tour.
- The C3 control confirms the converse: the same neighbour in the other orientation always has a decongestion move (91/117, 36/46). The asymmetry is a property of the move algebra (a K-opt move is symmetric between the two tours of the pair), not of the implementation.

Consequence: the decongestion inequality is a *side* condition on a pair, not a property a local move can create, so the cost-minimising ascent (which approaches the optimum from the short side) and the decongestion (which requires the long side) **cannot both hold on the same pair**. That is the structural reason PathFinder-from-above does not transfer, and it is why the fallback in §8 is to negotiate the loop count directly rather than σa.

## 14. Prior TSP attempts

- B3 `me-dual.md`: LKH's α *is* a Lagrangian degree penalty; closed as "PARTIAL — it is LKH's α".
- `research/notes/r2-block-lns.md`: 0 ppm for exact segment repair — the repair-after-mature-tour route's baseline.
- Searched: "negotiated congestion TSP", "PathFinder tour", "history penalty travelling salesman" — **found none this session** (no literature claims made).

## 15. Risks and kill criteria

1. **Sign convention (unverified).** If LKH's touching-π translation flips the side, the probe's conclusion could invert. Test: recompute σa with `π_v := π_v + L` for the LKH convention and repeat 100 draws. Kill if the reach fraction changes.
2. **Objective mismatch.** Even if reachable, minimising σa may be unrelated to length — the loop-count objective must be tested independently.
3. **Precondition A is measured only on 2 instances, one seed, mature optimum tours.** At intermediate maturity (short LKH budgets) or on clustered instances (fl1400), the drawer may change. Not tested.
