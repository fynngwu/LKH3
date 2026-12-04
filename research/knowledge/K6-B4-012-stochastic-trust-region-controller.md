# K6-B4-012 — Trust-region control from noisy evaluations (stochastic trust region, submartingale analysis)

- **Domain:** numerical mathematics — derivative-free / stochastic optimisation
- **Route:** B4
- **Owner:** b4-multiscale2
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** research-frontier
- **Modules:** BUDGET, PERTURB, RESTART
- **Scores:** gain=4 match=3 scope=5 overhead=1 difficulty=3 maturity=3 novelty=5 cheap=4 → priority=19
  (arithmetic: 4+3+5+4+5 − 1 − 3 = 17; the sheet value is **17**.)
- **Sources:** fetched this session —
  - https://arxiv.org/abs/1609.07428 (Blanchet, Cartis, Menickelly, Scheinberg). Supported:
    a framework bounding the **expected stopping time** of a stochastic process; the
    stochastic trust-region method it analyses uses objective/gradient/Hessian values
    available only up to a **dynamically adjusted accuracy** that holds with a fixed
    probability, with *no restrictions on the variance*; the resulting bound for reaching
    `||grad f|| ≤ eps` is `O(eps^{-2})`, described by the authors as the first global
    complexity bound for a stochastic TR method.

## 1. Origin problem and history
Trust region methods decide each step from a **ratio** of achieved to predicted
reduction. In noisy settings (simulation-based objectives, ML), values and models are
inaccurate, so the classical ratio test is unreliable. The stochastic TR literature
(1609.07428) replaces the deterministic ratio test with a probabilistic one and proves
expected-complexity bounds — with the accuracy of the model *tuned at run time*, not
given.

## 2. Core mechanism and data structure
Stored: current point, radius `Delta_k`, and a dynamic accuracy level.
1. Sample the model accuracy (number of samples / precision) to satisfy a required
   probability `p` of a correct sign decision for the ratio.
2. Compute the step from the (approximate) model within `Delta_k`.
3. Ratio test: if the observed improvement is consistent with the model beyond the
   noise level, accept and possibly grow `Delta_k`; otherwise shrink.
4. The *accuracy schedule* is the controlled variable — the more accuracy, the more
   reliable the ratio, the less often the radius shrinks spuriously.

## 3. Why it wins
The complexity proof only needs the model to be *correct with probability p* at each
decision — not to be accurate in expectation. This is exactly the right shape for a
**residual-free, noisy** decision problem: TSP trial outcomes (a k-opt move's gain) are
*deterministic* but their *predictive value from local information* is noisy and
maturity-dependent. So the trust-region ratio is a measurable quantity on TSP: predicted
gain of a trial (from the lacing/α estimates LKH already computes) vs achieved gain.

## 4. Complexity
`O(eps^{-2})` expected steps to gradient accuracy (1609.07428, from the abstract). Per
step: one model build, one accuracy decision — cheap. `[LIT]` for the bound shape.

## 5. Implementations
`pySOT`/`DFO-TR` (derivative-free, *deterministic*), `DFO-LS`, `NoisyTR`. None fetched;
licences not read.

## 6. Preconditions and known limitations
(i) A ratio predictor must exist; LKH has no cost-model, only α lacing, so the predictor
must be built from the trial log (per-trial predicted gain = lacing α times the delta of
the candidate edges). (ii) The bandit comparison (`E5-A5-001` base rates) shows the *sign*
of coarse gains is informative far from optima and uninformative at them — precisely the
regime where the radius must shrink.

## 7. TSP sub-problem match
`BUDGET`+`PERTURB`. TSP reading: **radius = perturbation strength** (the number of
segments/edges a perturbing k-opt move touches), **ratio = achieved/predicted gain**,
**accuracy = number of trials averaged before deciding**. A trust-region controller would
grow the perturbation while stated gains are reliably positive and shrink it as the tour
matures — replacing LKH's fixed perturbation-size schedule with an adaptive one whose
expected number of wasted trials is bounded.

## 8. Transfer: whole algorithm or mechanism only
`mechanism` (the controller), not the solver.

## 9. Target instance families
All; most relevant at large n where trials are expensive.

## 10. Integration with LKH or our stack
Wrapper/patch around the perturbation-size choice (`SRC/Perturb.c` uses `MaxSegments` /
`Kicks`-style parameters); the controller reads the trial stream from
`R4_TRIAL_FILE` (`vendor/builds/r4-src/LKH`) offline first, then closes the loop.

## 11. Expected gain and its source
`[HYP]` Source: fewer trials wasted on perturbations whose expected gain is below the
noise floor. Predicted 1–5 % fewer trials-to-target on n ≥ 5k, falsified if < 1 % on six
dev instances.

## 12. Expected cost
Offline fit of the ratio model: minutes. Online: O(1) per trial.

## 13. Minimal falsifiable experiment
Instances: 3 dev (one n≈1k, two n≥5k). Control: LKH's default perturbation schedule,
same seeds, same wall budget. Metric: paired tours-to-target and best tour at equal
budget, 5 seeds. Threshold: ≥ 1 % median reduction in trials-to-target with sign test
p ≤ 0.05. Cost ≤ 60 CPU-min. Note the standing negative on *time-budget* scheduling of
trials (`PRIOR_COVERAGE.md` §0.7): this controller adapts the *perturbation strength*,
not the trial budget — a different knob, but the report must state that the distinction
is a mechanism-level claim that the experiment has to verify.

## 14. Prior TSP attempts
Searched arXiv this session ("trust region method", 150 hits scanned): no TSP/local-search
application found. In-repo closest: stall-triggered restarts (closed), zero-gain-exit
control `E5-A7-002`.

## 15. Risks and kill criteria
1. **No reliable predictor**: if lacing-based predicted gain has ~0 correlation with
   achieved gain on LKH trials, the ratio test is pure noise and the controller is a
   random walk. Measure the correlation first — it is the cheap decisive test.
2. LKH's own perturbation parameters may already be at the optimum of this trade-off.
3. The gain may be in a region (n ≥ 5k) where the harness has fewer seeds.
Kill if the predicted/achieved gain correlation on the trial log is below ~0.2, or if the
first paired experiment is inside seed noise.
