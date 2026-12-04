# H6-B4-002 — A tour-derived, multi-port two-level scheme adds ≥ 0.05 % on clustered/multi-scale dev instances, and the "coarse zero" is a property of the 2-opt move set, not a law

- **Type:** transfer hypothesis (two linked claims, one experiment)
- **Route:** B4
- **Owner:** b4-multiscale2
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B4-004 (tour-derived coarse space), K6-B4-003 (port-table prolongation), K6-B4-002 (coarse-space quality measure)
- **Target module(s):** COARSE, MERGE, SUBSOLVE
- **Regime:** dev instances, clustered and multi-scale (`c1k`, `c5k`, `m5k`), n ≥ 1k; local (not LKH) experiments at n ≤ 200 for the mechanism claims, LKH-paired arms for the gain claim
- **Priority:** gain 3 + match 4 + maturity 2 + cheap 3 + novelty 5 − overhead 2 − difficulty 4 = **11**

## Statement
(T1, mechanism) At 2-opt optima the best gain of a port-table restricted coarse move
(anchored on the tour's own longest edges) is zero for **every** tour in small clustered
instances, while at family-3 (or-opt-stable) local optima there exist tours with a negative
port-table coarse gain — i.e. the coarse zero is a **property of the 2-opt move set**.
(T2, performance) Applying the resulting two-level scheme once to an LKH tour, with
zero-gain-exit control, improves paired wall-equal cost by ≥ 0.05 % on ≥ 4 of 6 dev
instances.

## Mechanism
Restriction: cut the tour at its `k` longest edges → arcs are the coarse vertices.
Prolongation: concatenate arcs in a coarse order, each with **ports re-decided** through
the T5-A2-001 interface matrix and T5-A2-002's port state universe (2/10/76/764 states for
2/4/6/8 ports). `P ∘ R = id` on unsplit tours, so every coarse state is a tour by
construction. The scheme is a *different move set* from E5-A5-001's, which is exactly the
distinction T1 tests: E5-A5-001 measured one coarse move (reorder clusters only, internal
order fixed); the port move re-decides internal connections and is therefore **not**
contained in the S1 space whose emptiness E5-A8-003 proved.

## Prediction (pre-registered)
T1: at every 2-opt optimum, `g_port ≥ 0` (E5-A5-001 pattern reproduced); at family-3
optima, at least one optimum with `g_port < 0` and `g_port`'s share of non-negative values
significant under the E5-A5-003 binomial null (p < 0.05). Predicted *direction*: coarse
zero holds at 2-opt and breaks at family-3.
T2: median paired relative improvement 0.05–0.5 %; ≥ 0.05 % on 4/6.

## Falsification condition
T1 is falsified if `g_port ≥ 0` at **all** family-3 optima too (then the zero is a
candidate law and the whole multilevel line is closed for good); T2 is falsified if the
median gain is < 0.05 % or inside seed noise.

## Known blockers from Rounds 1–5
- `E5-A5-001`: coarse zero at 17/17 2-opt optima, p = 1.14e-12 — a coarse move reordering
  clusters **with internal orders fixed**. T1 re-measures a move that re-decides ports;
  the record itself lists "is g_coarse = 0 implied by 2-opt optimality for *any*
  partition?" as its first open question.
- `E5-A8-003`: coarse moves ⊂ S1(T); the scalar contraction's objective is a restricted
  S1 objective. The port move still lives in S1(T), so T2 can only win by reaching a
  better S1 tour through a multi-port DP, never by escaping S1.
- `E5-A8-002`: progressive splits have no tour analogue — so no hierarchy *by vertex
  splits*; the anchor must be cut edges, which is what K6-B4-004 does.
- `T5-A2-002(3)`: free-port defect — crossing a chunk twice through the same port pair is
  not representable; the T-hull is required.
- R2 exact-window LNS: 0 ppm on mature tours.

## Minimal experiment
| item | value |
|---|---|
| instances | T1: 4 clustered instances at n = 8–10 (generated, local enumeration); T2: `c1k`, `c5k`, `m5k` + three TSPLIB dev instances with clustered structure |
| control | T1: E5-A5-001's coarse move on the same instances; T2: LKH alone, same seed/budget, zero-gain-exit control |
| budget | T1 ≤ 20 CPU-min enumeration; T2 equal wall per arm |
| seeds | 5 |
| success threshold | T1: p < 0.05 for "coarse zero breaks at family-3"; T2: ≥ 0.05 % median on 4/6 |
| cost estimate | T1 ≤ 20 CPU-min, < 500 MB; T2 ≤ 60 CPU-min |
| artifact path | `tsp/routes/r6_b4/` |

## Expected payoff if true
T1 alone would convert a Round-5 observation into a **law on a move-set class** and would
tell every future route exactly what a coarse operator must do to have any content. T2, if
positive, is the only multilevel result the programme would have.

## Kill criteria
All family-3 optima also have `g_port ≥ 0` (law, stop); the port state universe needed
exceeds the DP's own cost; `R` loses information on most tours (runs ≫ k).

## Dependencies and links
Depends on T5-A2-001 / T5-A2-002 implementations; competes with K6-B4-003 as its own
prolongation; feeds S2 matrix rows COARSE × multilevel. Related to `X5-A5-001` (the
near-miss 2-opt optimum that is 3-opt improvable).
