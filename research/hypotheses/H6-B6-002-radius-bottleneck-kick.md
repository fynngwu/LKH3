# H6-B6-002 — A bottleneck-radius rip-up kick (EDA destroy discipline) beats a double bridge at matched move count on clustered dev instances

- **Type:** transfer hypothesis
- **Route:** B6
- **Owner:** b6-eda
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B6-002, K6-B6-003
- **Target module(s):** PERTURB, RESTORE, LOCAL
- **Regime:** dev split, n = 1 000–4 500, clustered and structured; local-search wrapper around mature tours
- **Priority:** 20 (K6-B6-002; the EDA discipline; arithmetic in that profile)

## Statement

Replacing a uniform double bridge with a *radius-r, bottleneck-first* destroy (rip every tour edge within radius r of the tour's most forced edge, then rejoin by an odd-trail redirect and run the same descent) lowers P(return to the same local optimum) below the double-bridge value 0.124 of E5-A7-002 at matched move count on ≥ 2 of 3 dev instances with ≥ 200 paired kicks, and improves the best tour found over 1 000 kicks by ≥ 0.3 %.

## Mechanism

The EDA discipline (K6-B6-002) is: destroy the *bottleneck* (the region where the resource is over-used), with a *radius* that takes the whole conflict clique, and repair with a *free* reroute. R2's block LNS violated the second half (fixed outside neighbours ⇒ its repair can only produce *even* trails, K6-B6-001 §2.4) and used the objective itself as the bottleneck statistic (longest windows). The proposed metric is *forcedness*: edges with α_e = 0 are the ones the 1-tree demands; a chain of forced edges is where the tour is *pinned*, so it is where a destroy can pay off. The invariant: an odd-trail redirect keeps the tour feasible and must change an odd alternating trail, which no fixed-outside operator can do.

E5-A7-002 is the matched-count control the charter requires; this hypothesis proposes a *different destroy*, not a different acceptance.

## Prediction (pre-registered)

- Metric: P(return) per operator and mean best-of-N after N = 1 000 kicks.
- Direction: P(return) < 0.124 (double bridge at γ = 1, E5-A7-002) on clustered instances; ≥ 0.124 (no claim) on uniform.
- Comparison unit: paired seeds (same start tour, same descent budget), ≥ 200 kicks per instance.
- Magnitude: P(return) −0.05 to −0.10 absolute; best-of-N improvement 0.3–1.5 %.

## Falsification condition

P(return) of the radius kick is ≥ 0.124 on ≥ 2 of 3 instances, or the best-of-1 000 tours do not improve on the double-bridge arm on any instance.

## Known blockers from Rounds 1–5

- **`research/notes/r2-block-lns.md` — 0 ppm on 9 571 + 2 525 windows.** Mechanism-level difference: R2's operator is *even-trail only* (fixed outside neighbours), so it is a complete operator on a *closed* subgroup of exchanges; the radius kick produces *odd* trails by construction. E4-RE-001's stronger statement (the fixed-outside predicate is vacuous over > 40 000 windows, k = 8–16) says R2's operator cannot even fire at these sizes — which is a reason to expect the odd-trail operator to behave differently, not a reason to expect a win.
- **`E5-A7-002` — P(return) 0.553 (zero-gain) vs 0.124 (double bridge).** The control. The hypothesis must beat 0.124, not 0.553.
- `research/notes/r1-anytime-scheduling.md` (stall-triggered restart, closed): the radius kick is not a restart policy and does not change budgets.
- `E5-A7-003`/`T5-A7-001` (single local-optimum cost level, barriers): on small symmetric instances there is only one optimum cost, so only migration, not improvement, is observable at n ≤ 9 — the experiment must run at n ≥ 1 000 where gaps exist.

## Minimal experiment

| item | value |
|---|---|
| instances | eil101, pr1002, pr2392 |
| control | double bridge, matched move count, same descent (2-opt + Or-opt) |
| budget | ≤ 40 CPU-minutes, no LKH run |
| seeds | 200 paired kicks per instance |
| success threshold | P(return) < 0.124 on ≥ 2 of 3 instances |
| cost estimate | 20–40 CPU-minutes, Python |
| artifact path | `tsp/routes/r6_b6/radius_kick.py`, `tsp/routes/r6_b6/data/radius_kick.json` |

**Cheapest decisive precursor (10 min):** measure P(return) for the *existing* operator set on the same instances with the same descent, to confirm 0.124 is reproducible at n ≥ 1 000 (E5-A7-002 measured n ≤ 9). If the double-bridge P(return) at n ≥ 1 000 is near 1.0, the comparison is uninformative and the hypothesis must wait for a larger-n control.

## Expected payoff if true

A better kick for the ILS outer loop = fewer trials wasted per unit of progress. It composes with H6-B6-003 (which selects the kick) and would give block 2 a cheap, local, LKH-free improvement path.

## Kill criteria

1. Double-bridge P(return) at n ≥ 1 000 is ≥ 0.9 (operator too weak at scale) → the control is broken, not the hypothesis.
2. Radius kick's P(return) ≥ 0.124 on all 3 instances.
3. The best-of-1 000 shows no difference in either direction (operator equivalence), which would confirm the EDA discipline adds nothing once the repair is free.

## Dependencies and links

- Competes with H6-B6-003 (it is the consumer of the history table).
- Needs α dumps (`tsp/routes/r6_dual/lkhdump`) for the forcedness statistic; without them, use the edge-length statistic as a fallback.
- S2 rows: PERTURB × destroy-discipline; LOCAL × restart.
