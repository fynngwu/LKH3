# K6-B6-008 — Buffer insertion / van Ginneken style optimal timing-driven candidates at a tree node

- **Domain:** EDA / VLSI timing closure
- **Route:** B6
- **Owner:** b6-eda
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production (the canonical DP for buffering; still the reference in textbooks and tools)
- **Modules:** SUBSOLVE, MERGE, GLOBAL
- **Scores:** gain=2 match=3 scope=2 overhead=3 difficulty=5 maturity=5 novelty=1 cheap=2 → **priority=5**
  arithmetic `(gain+match+maturity+cheap+novelty) − (overhead+difficulty)` = `(2+3+5+2+1) − (3+5)` = 13 − 8 = **5**
- **Sources:**
  - https://en.wikipedia.org/wiki/Physical_design_(electronics) — fetched. Lists routing, CTS, placement, PPO as ASIC physical-design stages and states that post-placement optimisation does "setup fixing, incremental timing and congestion driven placement".
  - https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD/master/README.md — fetched. Flow stage "Optimize setup/hold timing" and "Clock Tree Synthesis — Insert buffers and resize for high fanout nets".
  - https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD/master/LICENSE — fetched. BSD-3.
- **Not fetched:** van Ginneken 1990 (ICCD), Lillis–Cheng–Lin 1996 (TCAD), Chu–Wong 1997 — `[LIT-UNVERIFIED]`. Accordingly **no claim about the DP's pruning power or run time is made**.

## 1. Origin problem and history

[DOMAIN] A net with large fanout or long wire needs repeaters to meet slew/capacitance constraints; choosing where to put them and which sizes to use while meeting arrival-time constraints is a tree DP over candidate buffers. [DOMAIN] It is one of the two classic "optimal-under-simplifying-assumptions" problems in physical design (the other being the rectilinear Steiner tree); tool flows still run buffering/sizing after CTS and after placement ([OpenROAD README], fetched).

## 2. Core mechanism and data structure

- Bottom-up over the routing tree. At each node, maintain a *set of nondominated (Pareto) (required-arrival-time, load-capacitance) candidates* obtained from each child, merged at branch points, plus the option of placing a buffer or wire of each library size.
- Pruning: a candidate is dominated if it has both worse required time and worse capacitance. Implementations add dominance rules that are only valid under the DP's assumptions.
- Top-down: pick the best candidate at the source and reconstruct.

## 3. Why it wins

[DOMAIN] The Pareto frontier is *small in practice* because arrival time and capacitance trade off roughly monotonically along a wire; the DP is exact for the given library and tree topology. The gain over greedy insertion is that the *position* decision is made jointly with the size decision.

## 4. Complexity

[LIT-UNVERIFIED] textbook: O(#buffers × #sizes × #nodes × frontier size) with a lazy or segment-tree frontier; no number quoted. On this host, irrelevant — the profile is screened out for a different reason.

## 5. Implementations

- OpenROAD resizer — BSD-3 (root licence fetched), stage listed in README (fetched).
- Commercial tools.
- No TSP implementation.

## 6. Preconditions and known limitations

Requires a *fixed tree topology*, a library of discrete buffer sizes, and an objective (arrival time) that composes additively along paths. A tour is a cycle, not a tree; "inserting buffers" on a tour means inserting intermediate vertices, which is a different problem (adding points). If the topology is allowed to change, the problem is no longer the buffering problem.

## 7. TSP sub-problem match

**SUBSOLVE / MERGE**: the Pareto frontier is the *only* transferable object — a nondominated set of (cost, resource) labels at a subtree, merged at joins. On a tour this is a set of nondominated (length, degree-usage) partial paths at a degree-4 "touching" vertex — which is exactly the state space of a Held–Karp-style DP over the K-opt vertices (E4-RE-002's alternating-cycle object).

## 8. Transfer: whole algorithm or mechanism only

**analogy-only.** What survives: "store a Pareto frontier at a join, not a single best value". That is a known technique in TSP heuristics (heuristic K-opt with labels) and is already exploited by LKH's `best move` bookkeeping.

## 9. Target instance families

n/a.

## 10. Integration with LKH or our stack

None.

## 11. Expected gain and its source

[HYP] ≤ 0.1 %, and the source would be "a better join operator", which is E4-RE-002's territory (alternating-cycle repair), not a new mechanism.

## 12. Expected cost

Low per node, but the mapping to a tour is not an isomorphism, so a prototype would spend its budget on modelling.

## 13. Minimal falsifiable experiment

Not cheap because of the modelling step. The cheapest decisive test is to ask whether a *Pareto frontier* at a degree-4 vertex ever beats the single best K-opt move in a K-opt kernel — a 2-instance, 1-hour experiment that duplicates 4-opt.

## 14. Prior TSP attempts

Buffering per se: **searched, found none**. The *measure* it would need (per-vertex degree price) is LKH's α/π, and that is B3's (`me-dual.md`).

## 15. Risks and kill criteria

1. Cycle vs tree: the DP's topology assumption fails.
2. The objective (arrival time) has no tour counterpart; tour length is a scalar sum, so "inserting buffers" changes the problem class.
3. Library discreteness is what makes the DP non-trivial; TSP has no library.
