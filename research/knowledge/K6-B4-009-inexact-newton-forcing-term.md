# K6-B4-009 — Inexact Newton / GMRES with a forcing-term controller (adaptive solver tolerance)

- **Domain:** numerical mathematics — iterative linear solvers and inexact Newton
- **Route:** B4
- **Owner:** b4-multiscale2
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** SUBSOLVE, BUDGET
- **Scores:** gain=3 match=3 scope=4 overhead=1 difficulty=2 maturity=4 novelty=3 cheap=4 → priority=17
  (arithmetic: 3+3+4+4+3 − 1 − 2 = 14; the sheet value is **14**.)
- **Sources:** fetched this session — https://arxiv.org/abs/2009.13478 (Facca & Benzi,
  optimal transport on graphs). Supported: a changepoint-free description of a
  production numerical pipeline in which an **inexact Newton–Raphson** iteration is
  paired with **algebraic multigrid** linear solves, and a measured statement that the
  number of linear systems solved per instance lies between `O(1)` and
  `O(M^0.36)` (M = edges). Used for §1–§3 only; no TSP claim taken from it.
  A fetched stochastic-trust-region abstract (https://arxiv.org/abs/1609.07428) is
  **not** used here (it was read but its content is not relied on, to keep this record
  source-honest).

## 1. Origin problem and history
Newton's method needs a linear solve per step; solving to machine precision is wasted
work because the linearised model is itself only accurate to `O(||F||²)`. Inexact Newton
solves each system only to a **forcing term** `eta_k`, chosen adaptively (Eisenstat–
Walker rules) so that superlinear convergence is preserved while `eta_k` relaxes far
from the solution. This is the canonical example of a *nested-budget controller*: the
outer iteration decides how hard the inner one works.

## 2. Core mechanism and data structure
Stored: current residual norms, the forcing term, an optional history window.
Rule (Eisenstat–Walker, `[LIT-UNVERIFIED]` in exact form): choose
`eta_k ∈ [0,1)` from `||F_k + F'_k s|| / ||F_k|| ≤ eta_k`, typically
`eta_k = min(0.9, Cb (||F_k||/||F_{k−1}||)^2)` with a safeguard `eta_k = max(eta_k, Gamma (||F_k||/||F_0||))`.
The inner solver (GMRES/CG) runs until that tolerance.

## 3. Why it wins
The **order** of the outer method is preserved by a *loose* inner tolerance; only the
constant changes. So the work can be shifted into the region where the model is
informative. The invariant: `||F_{k+1}|| = o(||F_k||)` regardless of `eta_k → 0` as
`F_k → 0`.

## 4. Complexity
`O(log ||F_0||/ε)` outer steps; inner cost decreasing with `eta_k`. In graph OT
(2009.13478) the measured number of linear solves is `O(1)`–`O(M^{0.36})` — i.e. the
nested structure does not blow up.

## 5. Implementations
`PETSc` `SNES` with `ksp_rtol` rules, `scipy.optimize` inexact Newton (not equivalent),
`Trilinos NOX`. Licences not read.

## 6. Preconditions and known limitations
Requires a *convergent outer iteration with a residual that decays* — i.e. a smooth
descent. TSP local search has no computable residual norm; its "convergence" is a step function
(zero-gain exit), so neither the forcing-term formula nor its safeguard transfers
literally. What can transfer is the *discipline*: the inner work's precision should be
chosen from outer progress, not fixed in advance.

## 7. TSP sub-problem match
`BUDGET`/`SUBSOLVE`. TSP reading: **budget the nested exactness**. LKH's inner loop,
when it runs 3-opt or or-opt over a candidate window, can run to *partial* optimality:
stop the window search as soon as the improvement rate per unit cost falls below a
forcing threshold that relaxes as the tour matures. Formally: `eta_k` = fraction of the
window's moves that must be evaluated before accepting its best move, set from the
recent gain per node. This is a *tuning discipline*, not a new search.

## 8. Transfer: whole algorithm or mechanism only
`mechanism`: the forcing-term idea as an anytime rule for inner windows.

## 9. Target instance families
Large n (where window cost dominates): n ≥ 5k.

## 10. Integration with LKH or our stack
Patch in `SRC/` around the improvement search (`BetterKOptMove`-style loops), or
a wrapper that varies `MAX_TRIALS`/window parameters with a rule mirroring
`eta_k`. Must be checked against the standing negative "time-budget scheduling of LKH
trials" (`PRIOR_COVERAGE.md` §0.7) — that negative is about *trial* scheduling, this is
about *window evaluation depth*, a different knob, but close enough that the report must
say so.

## 11. Expected gain and its source
`[HYP]` Source: fewer node evaluations per improving move. Predicted 1–3 % trials per
second on n ≥ 5k; falsified if < 0.3 %.

## 12. Expected cost
Negligible (a few counters per window).

## 13. Minimal falsifiable experiment
Instances: 2 dev instances n ≥ 5k. Control: fixed window depth. Metric: trials to
target at equal wall time (the trial file gives the per-trial log). Threshold: ≥ 1 %
with 5 seeds.

## 14. Prior TSP attempts
Searched arXiv ("GMRES", "inexact Newton"): no TSP application. In-repo: the closed
time-budget-scheduling line is the nearest negative.

## 15. Risks and kill criteria
1. It is parameter tuning in disguise — the standing negative applies in spirit.
2. LKH's own window heuristics already do this.
Kill if the effect is inside seed noise on both instances.
