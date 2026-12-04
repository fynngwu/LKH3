# K6-B4-008 — Continuation and homotopy (predictor–corrector, pseudo-arclength)

- **Domain:** numerical mathematics — continuation methods for nonlinear systems
- **Route:** B4
- **Owner:** b4-multiscale2
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** textbook
- **Modules:** PERTURB, RESTART, GLOBAL
- **Scores:** gain=2 match=2 scope=3 overhead=2 difficulty=4 maturity=3 novelty=4 cheap=1 → priority=6
  (arithmetic: 2+2+3+4+1 − 2 − 4 = 6.)
- **Sources:** searched this session on arXiv for "homotopy", "shortest path homotopy":
  no relevant TSP source retrieved. **No authoritative fetched source for this record**;
  all of §1–§4 is `[LIT-UNVERIFIED]` standard knowledge. This is a weakness of the
  record and it is stated so.

## 1. Origin problem and history
`[LIT-UNVERIFIED]` Continuation tracks a solution branch `x(λ)` of `F(x,λ)=0` from an
easy `λ=0` to the target `λ=1`, with a predictor (tangent) and a corrector (Newton),
switching to pseudo-arclength near turning points. It produced the structure of
turning points/bifurcations of parameterised systems.

## 2. Core mechanism and data structure
`[LIT-UNVERIFIED]` Augment the system with a parametrisation constraint; solve for
`(x,λ)` along the arc; store the tangent, step size, and a step-size controller that
shrinks near folds.

## 3. Why it wins
`[LIT-UNVERIFIED]` A branch is continuous, so each Newton solve starts from a good
guess — cost per step is small; and folds are *detected*, not stumbled into.

## 4. Complexity
`[LIT-UNVERIFIED]` one Newton solve per step, `O(steps × solve)`.

## 5. Implementations
`AUTO-07p`, `Trilinos LOCA`, `MatCont` (licences not read; not fetched).

## 6. Preconditions and known limitations
Requires a continuous family and a scalar parameter. The TSP's natural homotopy
`c_λ = (1−λ) c_easy + λ c` was already examined qualitatively in Round-5-adjacent work:
the optimal tours along the path are not guaranteed to be connected by local moves, and
the cost function is piecewise-linear in λ with breakpoints at equalities of tour
costs — there is no smooth branch to follow.

## 7. TSP sub-problem match
`PERTURB`/`RESTART`: choose the *next instance/incumbent* along a path of simplified
instances. The honest TSP reading is not a numerical continuation but a **sequence of
relaxations** (points on a line → points on grid → target), which is Round-5 territory
(A8's progressive splits, closed).

## 8. Transfer: whole algorithm or mechanism only
`analogy-only`. Nothing survives except the step-size controller idea ("shrink the
perturbation as you approach a local optimum"), which LKH already approximates.

## 9. Target instance families
None specifically.

## 10. Integration with LKH or our stack
None.

## 11. Expected gain and its source
`[HYP]` 0.

## 12. Expected cost
N/A.

## 13. Minimal falsifiable experiment
Not proposed: the mechanism has no measurable TSP content. The cheapest test that could
ever revive it would need a smooth surrogate objective, which is the closed
continuous-relaxation line.

## 14. Prior TSP attempts
`E5-A8-002` (progressive split has no tour analogue), `E5-A8-001` (QEM analogy fails at
the quadratic structure); arXiv searches this session returned nothing relevant.

## 15. Risks and kill criteria
Screened-out: no smooth object to continue; overlapping with the closed
progressive-split line.
