# H6-B1-002 — Exact ball enumeration for move triples reduces trials-to-target at n ≥ 10k

- **Type:** transfer hypothesis
- **Route:** B1
- **Owner:** b1-geometry
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B1-014 (k-d tree / BVH arena server), K6-B1-012 (pocket view)
- **Target module(s):** LOCAL, BUDGET
- **Regime:** EUC_2D, n ∈ {5k, 10k, 20k}, all families; 60–180 s
- **Priority:** 2+4+4+3+3−2−3 = +11 (gain 2, match 4, maturity 4, cheap 3, novelty 3; overhead 2, difficulty 3)

## Statement
Replacing LKH's truncated per-node candidate list with an *exact* ball enumeration
(all points c with |ac| < |ab| for the edge (a,b) being removed), serviced by a k-d
tree with node bounding rectangles, reduces the number of trials needed to reach the
tour length LKH reaches at a fixed budget by ≥ 8 % at n ≥ 10k, on at least 2 of
{u5k, c5k, g1k} — or, if the trial count is fixed by the solver's `RUNS`, reduces
final tour length by ≥ 0.1 %.

## Mechanism
The single-edge gain test is *exact* for Euclidean distance: a 2-opt that removes
(a,b) gains only if the replacement edge is strictly shorter, so c must lie inside
the closed ball B(a,|ab|). A k-d tree with `min_distance_to_rectangle` /
`max_distance_to_rectangle` [LIT — the CGSL spatial-searching manual page fetched
this session defines both, including the constant-time offset update along the cut
dimension] answers exactly "which points are inside B(a,|ab|)" in O(log n + k), with
k the number of points actually in the ball. LKH's list is a truncation at k ≈ 5 of
the same ball (`CANDIDATE_SET_TYPE=NEAREST-NEIGHBOR` is exactly that). The
mechanism we claim: at n ≥ 10k a significant fraction of improving 1-exchanges has
its partner outside the truncated list; the ball query recovers them at O(log n)
instead of O(n).

Invariant/potential: for every tour edge e, the set of *all* improving single-edge
replacements is a function of the ball alone — it is independent of the candidate
truncation. The potential function is the number of unapplied improving 1-exchanges;
the claim is that under truncation this potential is drained at a slower rate.

## Prediction (pre-registered)
Metric: trials to reach the incumbent L_final of the truncated-list arm (primary);
final length at fixed trials (secondary). Direction: fewer trials / shorter.
Magnitude: 8–20 % fewer trials at 10k; smaller at 5k (fewer out-of-list partners
exist), vanishing at 2.4k where admission is already saturated (`E4-RK-001`).
Comparison unit: per-instance paired over 10 seeds, same starting tours.

## Falsification condition
Falsified if, on the LKH incumbent at 60 s, the fraction of *gain-positive*
reconnections whose partner is outside the node's candidate list is < 2 % on both
u5k and c5k. That is measurable without any LKH modification (enumerate balls on
the incumbent tour and compare with the loaded candidate file).

## Known blockers from Rounds 1–5
- `E4-RK-001`, `E4-AUX-001`: **candidate admission saturated at k ≥ 5** and
  candidate ordering is at seed noise. This is the single most important blocker and
  the hypothesis must not be a disguised re-run of it. The difference claimed is
  mechanism-level: saturation was established by *adding* candidates to the same
  truncated list until no further gain appeared; here nothing is added to the list —
  the truncation itself is replaced by an exact geometric query whose cost is
  O(log n) rather than O(n) **only because** the query is exact. If the honest ball
  enumeration turns out to be a superset of what k = 5 ... k = 16 admission already
  tested and found flat, then this is the closed line and must be marked abandoned.
- `PRIOR_COVERAGE.md` §B7: incremental trial cost (dont-look bits across trials) is
  the highest-value untested lever. This hypothesis is *downstream* of it and must
  not be confused with it: reactivation across trials is a state-reuse question,
  ball enumeration is a query-cost question.
- `F4-GE-*` geometric scores are at seed noise — no ranking claim is made here.

## Minimal experiment
| item | value |
|---|---|
| instances | u5k, c5k, g1k (dev) |
| control | LKH with `CANDIDATE_SET_TYPE = ALPHA`, k = 5 and k = 16 (the saturated configuration) |
| budget | 60 s × seeds, plus the 0-cost diagnostic below |
| seeds | 10 for the paired arm; 3 for the diagnostic |
| success threshold | diagnostic: ≥ 2 % out-of-list gain-positive partners on u5k and c5k; then paired trial-count reduction ≥ 8 % |
| cost estimate | diagnostic ≈ 3 CPU-min; paired arm ≈ 60 CPU-min if the diagnostic passes |
| artifact path | `tsp/routes/r6_b1/exp_ball/` |

Step 0 (decides everything, ≤ 3 CPU-min): from 60-s incumbents on u5k/c5k, for each
tour edge enumerate the exact ball and count improving 2-opt exchanges whose
partner is outside the k = 5 candidate list. This needs no LKH change and no
recompile.

## Expected payoff if true
Fewer trials per second at large n is the programme's most repeatedly cited cost
lever (per-trial 8–13 ms at 2.4k). A 10 % trial reduction at 10k+ would be the first
mechanism to move it from the geometry side, and it composes with anything else that
reduces per-trial cost.

## Kill criteria
1. Step 0 shows < 2 % out-of-list improving partners — then truncation is not the
   binding constraint and the hypothesis is dead cheaply.
2. Ball enumeration on clustered instances returns ≥ 25 % of the instance as k
   (density blow-up), making the query linear anyway.
3. Any honest re-derivation shows the tested ball is a subset of the admission sets
   `E4-RK-001` already covered.

## Dependencies and links
Competes with B12's bit-parallel/cache lines (both attack per-trial cost); composes
with any MOVE-level idea (it makes move proposals cheaper, not better); populates S2
matrix row LOCAL×B1.
