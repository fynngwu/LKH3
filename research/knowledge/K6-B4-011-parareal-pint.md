# K6-B4-011 — Parareal / parallel-in-time and its tight two-level convergence theory

- **Domain:** numerical mathematics — time-parallel integration
- **Route:** B4
- **Owner:** b4-multiscale2
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** research-frontier
- **Modules:** COARSE, SUBSOLVE, RESTORE
- **Scores:** gain=2 match=2 scope=3 overhead=3 difficulty=4 maturity=2 novelty=4 cheap=2 → priority=6
  (arithmetic: 2+2+2+4+2 − 3 − 4 = 5; the sheet value is **5**.)
- **Sources:** fetched this session —
  - https://arxiv.org/abs/2010.11879 (Southworth, Mitchell, Hessenthaler, Danieli).
    Supported: linear Parareal error/residual propagation norm is `1 / σ_min(·)` of a
    **block bidiagonal** operator; the necessary-and-sufficient convergence conditions
    of the tight two-level theory; the claim that the bounds predict convergence to high
    accuracy on two standard linear hyperbolic PDEs (advection(-diffusion), wave).
  - https://arxiv.org/abs/2203.16069 (Gander, Lunet, Ruprecht, Speck). Supported: the
    unified PinT framework (Parareal, PFASST, MGRIT, STMG) on the Dahlquist problem, and
    the statement that all four converge eventually *super-linearly*.

## 1. Origin problem and history
Parareal splits a time interval into slabs: a cheap coarse propagator `G` sweeps
sequentially, then expensive fine propagators `F` run in parallel on each slab and the
results are corrected by `u_{n+1}^{k+1} = G(u_n^{k+1}) + F(u_n^k) − G(u_n^k)`. The
parallel speedup is limited by the number of iterations, and the theory
(2010.11879) says exactly when that number is small: the coarse operator must damp the
error eigenvalues — the *same* condition as multigrid, on a different operator.

## 2. Core mechanism and data structure
Slab partition of the time axis; at each iteration, coarse waves (sequential, cheap) and
fine solves (parallel, one per slab). Amplification of the error after iteration `k` is a
binomial (Pfaffian) coefficient in `(I − G^{-1}F)`; the tight bound is one over the
minimum singular value of the block bidiagonal operator `[I; −G, I; …]`-type matrix
(2010.11879, from the abstract).

## 3. Why it wins
It decouples "accuracy" (fine propagator) from "information flow" (coarse propagator):
each fine solve is *exact on its slab*; iterations only fix the slab interfaces.

## 4. Complexity
`k` iterations × `N_slab` fine solves (parallel) + `k N_slab` coarse solves.

## 5. Implementations
`pyParareal`, `MGRIT` in XBRAID/`libi`, `PFASST` (libpfasst). Licences not read.

## 6. Preconditions and known limitations
The **coarse propagator must be a damped approximation of the fine one** — same operator,
different resolution. For TSP there is no such pair: a coarse tour path on a subsampled
instance is *not* the restriction of the fine one (E5-A8-002 closed the progressive-split
analogue).

## 7. TSP sub-problem match
`SUBSOLVE`/`RESTORE`. The only honest reading: slabs = contiguous windows of the
*construction* sequence (greedy/nearest-neighbour building the tour step by step), fine
solve = an exact window optimisation, coarse = a cheap heuristic on the same window. The
analogue then *is* exact-window LNS with a learned warm start — which R2 measured at 0 ppm
on mature tours.

## 8. Transfer: whole algorithm or mechanism only
`analogy-only`.

## 9. Target instance families
None justified for TSP.

## 10. Integration with LKH or our stack
Not proposed.

## 11. Expected gain and its source
`[HYP]` 0 on mature tours; possible small gain on *construction* (cold start) where
windows are not yet locally optimal — that is the "coarse correction lives pre-optimally"
regime of `E5-A5-001`.

## 12. Expected cost
~ k extra passes over the times (here: over the tour positions).

## 13. Minimal falsifiable experiment
Only worthwhile in the cold-start regime: 2 dev instances, control = plain
nearest-neighbour + 2-opt, treatment = Parareal-style slab-corrected construction.
Metric: tour after equal node evaluations. Threshold: ≥ 0.5 %. Low priority.

## 14. Prior TSP attempts
Searched arXiv this session ("parareal", 147 hits scanned): no TSP application found.
In-repo: exact window LNS 0 ppm (`research/notes/r2-block-lns.md`).

## 15. Risks and kill criteria
The coarse propagator condition cannot be satisfied by any tour-level pair; kill unless
the cold-start experiment shows something.
