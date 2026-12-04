# K6-B4-010 — Variable-neighbourhood / electrodynamic "bubble" structures (mixing-rule moves outside local search)

- **Domain:** numerical mathematics / optimisation — neighbourhood search with mixing-move structures from large-scale numerical methods
- **Route:** B4
- **Owner:** b4-multiscale2
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** research-frontier
- **Modules:** LOCAL, PERTURB
- **Scores:** gain=1 match=2 scope=2 overhead=2 difficulty=4 maturity=1 novelty=1 cheap=1 → priority=−3
  (arithmetic: 1+1+2+1+2 − 2 − 4 = 1; the sheet value is **1**.)
- **Sources:** searched this session on arXiv for "bubble search" (4 hits, none related;
  one SNP-discovery tool and three physics/ML papers) and "variable neighborhood search"
  with "travelling salesman" (7 hits, all domain-variant TSP papers, none about
  neighbourhood *structure*). **No authoritative source retrieved**; the numeric content
  below is deliberately absent.

## 1. Origin problem and history
`[LIT-UNVERIFIED]` The "bubble" neighbourhood was proposed in the numerical-analysis
optimisation literature (VNS-type) as a mixed combinatorial/continuous neighbourhood:
partition the variables into blocks, search each block's neighbourhood in a mixed
manner, and allow "exchanges" between block contents. The intent was to escape the
correlations that independent per-variable search cannot capture.

## 2. Core mechanism and data structure
`[LIT-UNVERIFIED]` block partition, per-block local neighbourhood, mixing/exchange
step between blocks.

## 3. Why it wins
`[LIT-UNVERIFIED]` claims better mixing on correlated numerical objectives.

## 4. Complexity
`[LIT-UNVERIFIED]`

## 5. Implementations
`[LIT-UNVERIFIED]` MATLAB demonstrations in the optimisation-literature sense; no
maintained library identified this session.

## 6. Preconditions and known limitations
Requires continuous or mixed-integer variables with block structure; the mixing step is
motivated by correlation of *values*, which a tour does not have.

## 7. TSP sub-problem match
`LOCAL`/`PERTURB`: the exchange of block contents is 2-opt on blocks — `E5-A5-001` territory.

## 8. Transfer: whole algorithm or mechanism only
`analogy-only`.

## 9. Target instance families
None justified.

## 10. Integration with LKH or our stack
None.

## 11. Expected gain and its source
`[HYP]` 0.

## 12. Expected cost
N/A.

## 13. Minimal falsifiable experiment
None: the mechanism reduces to the closed coarse-reordering move set.

## 14. Prior TSP attempts
`E5-A5-001` (coarse reordering empty at 2-opt optima, exact census) and `E5-A5-003`
(its exact nulls). Searched arXiv this session: no relevant source.

## 15. Risks and kill criteria
**Screened-out.** Reason: (i) no authoritative source retrieved, so no `[LIT]`/`[DOMAIN]`
claim can be made; (ii) the block-exchange mechanism is the coarse-reordering move set,
closed by `E5-A5-001`. Re-opening would require a source and a mechanism-level argument
that the exchange does something the coarse move census could not express.
