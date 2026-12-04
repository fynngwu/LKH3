# K6-B9-007 — Simulated annealing and threshold accepting as schedules

- **Domain:** statistical physics / stochastic optimisation
- **Route:** B9
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production (textbook)
- **Modules:** GLOBAL, RESTART
- **Scores:** gain=1 match=2 scope=2 overhead=2 difficulty=1 maturity=5 novelty=1 cheap=5 → priority=9
- **Sources:** none fetched for this technique specifically in this session (the standard references are in §9 of the domain report as [LIT-UNVERIFIED]). The only fetched evidence adjacent to it is <https://arxiv.org/abs/1508.05647> §I, which states that simulated annealing is far less efficient than PA and PT for rough landscapes in its own field.

## 1. Origin problem and history
*[LIT-UNVERIFIED]* Kirkpatrick–Gelatt–Vecchi (1983) and Černý (1985) introduced the Metropolis rule with a cooling schedule as a combinatorial optimiser, applied to layout and TSP respectively. Dueck–Scheuer threshold accepting (1990) replaces the exponential acceptance with a deterministic threshold. None of these was fetched this session; no number is quoted.

## 2. Core mechanism and data structure
Accept a worsening move of Δ > 0 with probability e^{−Δ/T} (SA) or deterministically if Δ ≤ T (TA); cool T on a schedule T_k = T_0 g^k with g the cooling rate; record the best. Data structure: the incumbent tour plus the best tour. On TSP, the move set is 2-opt/Or-opt and the tour is LKH's tour.

## 3. Why it wins
*[HYP]* The mechanism is the acceptance of worse states to cross barriers; on a landscape whose barriers LKH's kicks already cross cheaply (probe: a single double bridge crosses out of a local optimum with probability 1) the acceptance rule adds no barrier-crossing power. In its own field, SA is reported as *far less efficient* than PA/PT for rough landscapes `[LIT]` 1508.05647 §I — the field's own verdict is that the acceptance schedule is the wrong object; the population is the right one.

## 4. Complexity
O(1) per move decision on top of the move evaluation. The schedule length (an extra factor on the number of moves) is the cost.

## 5. Implementations
None cited for TSP.

## 6. Preconditions and known limitations
Needs a move set where worsening moves are common and cheap; LKH's trials are expensive (8–13 ms at n≈2.4k per the programme's PRIOR_COVERAGE §B12) so the schedule would have tens of thousands of moves at best. On plateau-dominated integer costs (probe: constant-offset null gives every move Δ = 0) the acceptance rule is inert.

## 7. TSP sub-problem match
GLOBAL, RESTART; and weakly: it is an acceptance rule, which is inside LKH's trial, a closed surface.

## 8. Transfer: whole algorithm or mechanism only
**analogy-only.** The one structural idea is the *schedule* (a time-varying threshold); LKH already has one inside its trial (`REQ`, `α`).

## 9. Target instance families
n ≤ 500 only if ever; not competitive at 1k–5k.

## 10. Integration with LKH or our stack
Would require patching `SRC/` acceptance; not proposed.

## 11. Expected gain and its source
*[HYP]* Negative. Predicted ≤ 0 on all dev instances at equal budget.

## 12. Expected cost
Per-move eval dominates; schedule multiplies move count.

## 13. Minimal falsifiable experiment
| item | value |
|---|---|
| instances | u1k, c1k |
| control | LKH default |
| treatment | 2-opt SA at matched wall time |
| budget | 10 s |
| seeds | 5 |
| success threshold | SA strictly better on ≥ 2/2  — expected to fail |
| cost | ≤ 10 CPU-min |
| artifact | `tsp/routes/r6_b9/sa/` |

## 14. Prior TSP attempts
SA on TSP is textbook (see §9 of the domain report, [LIT-UNVERIFIED]); Round 1–5 did not test SA as an outer loop. **Not the same line as the closed acceptance-rule work:** those changed LKH's internal acceptance; this would change the whole outer optimiser. Screened as low-value rather than closed.

## 15. Risks and kill criteria
1. Slower per move than LKH's trial by orders of magnitude → loses on cost.
2. Plateau ⇒ acceptance inert → loses on mechanism.
3. Re-implements the closed internal rule → duplicate.
