# H6-B6-001 — Negotiating the loop count (not the degree) removes the side-asymmetry that killed PathFinder-from-above

- **Type:** transfer hypothesis
- **Route:** B6
- **Owner:** b6-eda
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B6-001, K6-B6-006, K6-B6-003
- **Target module(s):** GLOBAL, MEMORY, LOCAL, RESTORE
- **Regime:** dev split, n = 1 000–4 500, EUC_2D / CEIL_2D; construction stage (no LKH timing run in the first test)
- **Priority:** derived from K6-B6-006 (3) and K6-B6-001 (13): **9** (mean of the two parent priorities, rounded; see K6 headers for both arithmetic)

## Statement

Starting from the nearest-neighbour cycle cover G_NN of an instance, a negotiated-congestion loop that prices **reciprocal pairs** (2-cycles of G_NN) instead of vertex degrees reduces the number of 2-cycles monotonically and lands on a Hamiltonian path whose true length is ≤ 1.00 × (NN + 2-opt) on at least 2 of 3 dev instances at a fixed iteration count, whereas the degree-priced loop (σa) cannot land on a Hamiltonian path at all (MEASURED: it has no reachable decongestion move at maturity, K6-B6-006 §13).

## Mechanism

[MEASURED, this session] In a nearest-neighbour *undirected* structure every vertex has out-degree exactly 1, so `Σ_v a_v = |A| + |V| + 2·N2` where N2 = # 2-cycles and a_v = π_v + π_u. Every reciprocal pair is a "capacity violation" that costs exactly 1 (in units of |A| + |V|) and can be *cured* by replacing the pair with a path of ≥ 2 vertices at equal σa. The degree itself cannot be violated (every tour has degree 2 everywhere), which is why σa, as an objective, is degenerate: it is minimised on the infinitely long tour (all leaves). The loop count is the TSP analogue of a *capacity overflow that every solution has by construction*, and the negotiation is the classical "replace an over-full resource by a chain of under-full ones".

The invariant is the identity above; the potential is N2 (integer, monotone under the cure move). The 1-tree prices enter only as a ranking heuristic for *which* pair to cure first.

## Prediction (pre-registered)

- Metric: true tour length of the constructed Hamiltonian path after repairs, relative to a reference construction (NN + 2-opt) at the same edge count.
- Direction: construction ≤ reference; number of 2-cycles ≤ half of the start.
- Magnitude: length ratio ∈ [0.90, 1.00] on clustered instances; [1.00, 1.05] on uniform (predicted *worse* — a 2-cycle cure in a uniform instance moves points away from their NN).
- Comparison unit: per-instance, 3 instances, 1 seed (deterministic construction).

## Falsification condition

The negotiated loop does not reduce the 2-cycle count below 0.5·N2 on any of the 3 instances, **or** every Hamiltonian candidate after repair has length > 1.00 × (NN + 2-opt) on all 3.

## Known blockers from Rounds 1–5

- `research/notes/r2-block-lns.md` (0 ppm): the *repair-after-mature-tour* version is closed. **Not this line**: this is a *construction* (GLOBAL), not a repair, and it never touches a mature tour.
- `E5-A7-002`: a zero-gain structural exit is worse than a double bridge (P(return) 0.553 vs 0.124). Relevant because the 2-cycle cure is a *cost-neutral* structural change on the cover; the hypothesis therefore does **not** claim an exit, only a construction. Any use as a kick inherits E5-A7-002's failure and must be tested separately.
- `E5-A5-001` (coarse reordering empty): not applicable — this is a cover-level construct, not a reordering.
- K6-B6-006 (MEASURED): the σa-from-above route is dead at maturity. This hypothesis is the *fallback* named there.

## Minimal experiment

| item | value |
|---|---|
| instances | eil101, pr1002, pr2392 (dev) |
| control | NN + 2-opt to a local optimum, same edge count |
| budget | no LKH run; ≤ 30 CPU-minutes |
| seeds | 1 (deterministic) |
| success threshold | 2 of 3 instances at length ratio ≤ 1.00 and N2 ≤ 0.5·N2_start |
| cost estimate | < 5 min, O(n) memory per instance |
| artifact path | `tsp/routes/r6_b6/negotiate_cycles.py`, `tsp/routes/r6_b6/data/negotiate_cycles.json` |

## Expected payoff if true

A new INIT construction that is cheap (O(n log n)) and that would give LKH a warm start with a smaller gap on clustered instances (the regime where `lead-round4-candidates.md` shows the ascent loses badly at short budgets). If false, it closes the "PathFinder → TSP" line with a measured reason and frees block 2 from it.

## Kill criteria

1. N2 does not fall by ≥ 2× on any instance in 50 iterations → the cure move is not powerful enough at this scale.
2. The best Hamiltonian after repair is worse than NN+2-opt on all 3 by > 1 % → the cure is systematically misguided.
3. The loop does not converge (N2 oscillates) at any schedule → the negotiation is unstable on a cover.

## Dependencies and links

- S1 features: N2 density per distance scale (to see whether the cure is geometric).
- Competes with: H6-B6-003 (both rest on a cover-level statistic).
- S2 matrix rows: GLOBAL × penalty-iteration; RESTORE × rip-up.
