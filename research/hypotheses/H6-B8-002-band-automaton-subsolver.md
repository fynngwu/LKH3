# H6-B8-002 — Band automaton over candidate-pool port sets: an exact "does any tour lie within B of the incumbent" subsolver is cheap enough to run per incumbent and finds tours a 3-opt scan misses

- **Type:** transfer hypothesis
- **Route:** B8
- **Owner:** b8-sat2
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B8-010 (band automaton), K6-B8-014 (hash-consed dominance), K6-B8-002 (template clause as the B = 0 limit)
- **Target module(s):** SUBSOLVE, BUDGET
- **Regime:** Euclidean TSPLIB integer costs, n = 1 000–5 000, incumbent within a few thousand ppm of the best 1-tree bound; band B = 1–2 % of c(T)
- **Priority:** gain3+match4+maturity3+cheap3+novelty4 = 17; overhead 2 + difficulty 3 = 5; 17 − 5 = **12**

## Statement
On pr1002, c1k, g1k, for the incumbent at 25 % budget, a band automaton that enumerates
k-opt reconnections (k ≤ 3) over port sets drawn from the union of each vertex's `k_c = 5`
nearest candidates, with a band `B = 2 %`, finds at least one tour with
`c(T) < c(T*)` that a **complete, exact 3-opt scan** (all patterns, verified against
enumeration at n ≤ 9) does **not** find, in ≥ 1 of 3 instances AND in ≥ 10 % of examined
incumbents **if** the scan finds such tours at all. Concretely, the DP must not be
*dominated* by the scan at equal wall time; target: quality at 60 s ≥ scan-at-60 s
+ 0.02 %.

## Mechanism
The 3-opt scan evaluates every port triple independently and keeps the best move; it
cannot see that a *sequence* of two moves reuses the same ports and only becomes
profitable together (the memory/automaton argument). The band automaton treats the
reconnection as a shortest path with a resource counter, so it can return the *cheapest
tour reachable with these ports*, not the cheapest single move. The potential function is
the band: every state carries `excess = c(partial) − (cost of the incumbent edges it
replaced)`, and dominance (K6-B8-014) prunes states with the same committed edge set and
higher excess. Falsifiable part: whether such combined moves exist at these instances
within k ≤ 3.

## Prediction (pre-registered)
- Metric: mean tour cost at a fixed 60 s wall budget, paired per instance/seed, 3 seeds.
- Direction: DP-enhanced runs ≤ scan-only runs − 0.02 % on ≥ 2 of 3 instances.
- Secondary: fraction of incumbents where the automaton returns a tour in the band
  `[c(T*)+1, c(T*)+B]` while the scan returns none (expected > 0; if 0 the hypothesis is
  dead on arrival).

## Falsification condition
(a) The fraction in the secondary metric is 0 on all three instances; or (b) the DP
variant is worse than scan-only at equal wall time on ≥ 2 of 3; or (c) per-incumbent cost
> 50 ms at n = 1 000 (the budget for the subsolver is not there).

## Known blockers from Rounds 1–5
- `r2-block-lns.md`: exact window/segment re-opt on mature tours yields **0 ppm**. This is
  **not the same line**: windows are contiguous segments solved exactly; the band
  automaton solves *non-contiguous* reconnection at a port set, and it runs at a
  **near-mature incumbent** (25 % budget), which is the regime `r2` did not target.
- `X5-A5-002` (integrity alarm H): `mathtools.three_opt` misses 10–18 % of the
  distance-3 neighbourhood — any comparison must use an enumeration-complete scan, or the
  "DP finds what the scan misses" claim is an artefact of the broken scan.
- `E5-A7-003`: single cost level → at an optimal incumbent the band is empty; the target
  regime is necessarily *before* maturity.
- `X5-A6-001`/`E5-A8-003`: contraction is not a complete exchange. The automaton does not
  contract; it matches. Not the same object.

## Minimal experiment
| item | value |
|---|---|
| instances | pr1002, c1k, g1k |
| control | complete exact 3-opt scan at the same incumbents, same time budget |
| budget | 60 s per run, 3 seeds → 3 × 3 × 2 arms × 60 s = 18 CPU-min |
| seeds | 1, 2, 3 |
| success threshold | ≥ 0.02 % mean improvement on ≥ 2 of 3 instances |
| cost estimate | ~20 CPU-min plus implementation (~2 h) of the automaton + complete scan |
| artifact path | `tsp/routes/r6_b8/band/` |

## Expected payoff if true
An exact subsolver that can certify "band empty" is a *certificate of local isolation*
(sound for k ≤ 3 at the port set), which would make plateau hypotheses testable at
scale for the first time; and the improvement, if it exists, is a cheap move-type
addition.

## Kill criteria
1. Secondary metric 0 (no tour in the band that the scan misses).
2. Cost > 50 ms per incumbent at n = 1 000.
3. The automaton's wins are entirely reproduced by a 3-opt scan with the same port
   restriction (then it is a slower scan).

## Dependencies and links
Competes with H6-B8-001 for the same dev budget; provides the *hard* half (certificate)
that H6-B8-001's soft statistic cannot. Needs no S1 feature. S2 matrix rows:
`SUBSOLVE × program-optimisation`, `BUDGET × EXACT`.
