# K6-B4-006 — Domain decomposition (Schwarz, coarse spaces, FETI/BDDC) read as a tour-restriction scheme

- **Domain:** numerical mathematics — domain decomposition
- **Route:** B4
- **Owner:** b4-multiscale2
- **Date:** 2026-12-04
- **Status:** profiled, partly screened-out
- **Maturity:** production
- **Modules:** DECOMP, COARSE, SUBSOLVE, RESTORE
- **Scores:** gain=1 match=3 scope=3 overhead=3 difficulty=3 maturity=4 novelty=3 cheap=3 → priority=8
  (arithmetic: 1+3+4+3+3 − 3 − 3 = 8.)
- **Sources:** fetched this session —
  - https://arxiv.org/abs/1605.09148 etc. were **not** used; the only fetched source
    used here is https://arxiv.org/abs/1703.10240 (coarse-space quality measure, for
    §3) and https://arxiv.org/abs/2105.13280 (partitioning hardness, §6).

## 1. Origin problem and history
DD methods split a PDE domain into subdomains, solve each with artificial interface
conditions (Schwarz), and iterate with a **coarse space** that propagates information
globally in one solve. FETI/BDDC are the dual/primal variants used in production
structural codes. The key results: without a coarse space, DD methods scale badly
(number of iterations grows with subdomain count); with one, they do not.

## 2. Core mechanism and data structure
Subdomains, interface DOFs, local solves, the coarse (primal or dual) problem on the
interface; the iteration updates interface values from neighbouring subdomains
(additive = parallel sum; multiplicative = sequential).

## 3. Why it wins
The coarse space carries exactly those modes whose support crosses many subdomains; it
is a *low-rank* correction to the interface operator. Quality is measured by a
two-level condition number (`[LIT]` 1703.10240 for the analogous AMG measure).

## 4. Complexity
Local solves + one coarse solve per iteration; the coarse problem is the bottleneck.

## 5. Implementations
PETSc `PCASM/PCBJACOBI`, `FETI` in deal.II, BDDC in several codes (licences not read).

## 6. Preconditions and known limitations
Requires subdomains whose interface is small. **On a tour the interface is not small**:
every vertex of a block can touch any vertex of another (E5-A8-003's own diagnosis). The
natural tour restriction to subdomains is the S1 space (T5-A2-001), and its exact
interface object is a `p × p` matrix per block, not a short vector — so the DD coarse
space is not low-rank for us. This is the main screening reason.

## 7. TSP sub-problem match
`DECOMP`/`RESTORE`: a "local solve" is an exact DP on one block (T5-A2-001); the
"interface" is the port set. Multiplicative Schwarz = sequentially re-solving adjacent
blocks with updated ports — an implementation of LKH's non-sequential moves with an
exact subproblem solver.

## 8. Transfer: whole algorithm or mechanism only
`mechanism` only: the discipline "local exact solves + one interface state per block".

## 9. Target instance families
Boundary-rich / clustered.

## 10. Integration with LKH or our stack
No integration proposed this block: the exact block DP is the A2 route's territory and
`E5-A8-003` already showed the scalar interface loses.

## 11. Expected gain and its source
`[HYP]` Small (block DP re-optimisation is exact-window LNS, closed at 0 ppm in R2).
Predicted 0; recorded so that nobody re-proposes Schwarz as new.

## 12. Expected cost
`O(2^k)` DP per pass; prohibitive for k > 12.

## 13. Minimal falsifiable experiment
None proposed (screened-out on cost and on the closed exact-window-LNS line). Cheapest
decisive check if ever needed: the T5-A2-001 DP value vs the incumbent on 2-opt optima
of dev instances, which `E5-A8-003` already implies is ≥ 0 for the FIX objective.

## 14. Prior TSP attempts
Exact window/segment local optimisation on mature LKH tours: **0 ppm** (R2,
`research/notes/r2-block-lns.md`); `E5-AUX-001` partition dominates loss; `X5-A3-001`
loss not monotone in block count. Searched arXiv ("domain decomposition"): no TSP use.

## 15. Risks and kill criteria
Kill (screened): interface size is `p × p`; the coarse space is not low-rank; exact
subproblem solving is the closed exact-LNS line.
