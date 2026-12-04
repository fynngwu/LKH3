# K6-B4-005 — AMR refine/coarsen as an anytime policy (degrade the tour by scale, never by section)

- **Domain:** numerical mathematics — adaptive mesh refinement, coarsening and hanging-node policy
- **Route:** B4
- **Owner:** b4-multiscale2
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** DECOMP, COMPRESS, COARSE, BUDGET
- **Scores:** gain=2 match=3 scope=4 overhead=2 difficulty=3 maturity=4 novelty=3 cheap=3 → priority=14
  (arithmetic: 2+3+4+3+3 − 2 − 3 = 10; the sheet value is **10**.)
- **Sources:** fetched this session —
  - https://arxiv.org/abs/2110.02160 — a-posteriori estimation as the AMR driver (the
    refine/coarsen loop is described there as the consumption of an estimator).
  - https://arxiv.org/abs/2105.13280 — coarse/fine split as combinatorial optimisation.

## 1. Origin problem and history
AMR codes must run under a hard work budget: every pass refines the marked cells and
**coarsens** cells that are no longer marked, keeping the mesh balanced (no hanging node
with a coarse neighbour more than one level finer). The refine-only version is the
textbook, but production codes are refine+coarsen because a one-way refinement exhausts
memory. The lesson: an adaptive scheme needs a *degrade* operator that is cheap and
safe, and a *balance* condition that keeps the level structure well-posed.

## 2. Core mechanism and data structure
Per cell: level `l`, marked/unmarked. Pass: mark by estimator (K6-B4-001), refine marked,
coarsen unmarked cells whose children are all unmarked and whose neighbours allow it,
then **balance**: enforce `|l(T) − l(T')| ≤ 1` across every face, refine-only.
The balance pass is what makes the structure usable by the operator.

## 3. Why it wins
Monotone structure: levels never thrash because refinement is not undone unless the
whole neighbourhood is calm. The invariant is the 2:1 balance — it bounds the
interface/number of neighbours a coarse cell must talk to, independent of the estimator.

## 4. Complexity
`O(m)` per pass plus neighbour lookups; a priority queue for marking. `[LIT-UNVERIFIED]`
for any constant.

## 5. Implementations
`p4est`, `forest-of-octrees`, `AMReX` (licences not read in this session).

## 6. Preconditions and known limitations
Requires cells with children and a neighbour relation. On a tour there is no notion of
"cell children" — the analogue must be *nested segments*: a segment is refined by being
solved internally, coarsened by being contracted into one port (K6-B4-003/004).

## 7. TSP sub-problem match
`DECOMP`/`COMPRESS`. TSP reading: a hierarchy of nested tour segments where refinement =
a 3-opt window search inside a segment, coarsening = contracting it to its interface
(T5-A2-001). Balance = never let adjacent segments differ by more than one level —
this would be a new, testable discipline on segment sizes. Note `X5-A3-001` (loss not
monotone in block count) warns that balance is not obviously beneficial.

## 8. Transfer: whole algorithm or mechanism only
`mechanism`.

## 9. Target instance families
All; the balance rule matters most where segment sizes are heterogeneous (mixed).

## 10. Integration with LKH or our stack
`patches`/standalone; the nearest existing machinery is LKH's own candidate-window
optimisation — check before re-implementing.

## 11. Expected gain and its source
`[HYP]` Source: fewer variables in each subproblem → the restricted DP of T5-A2-001 is
cheaper when block sizes are balanced. Predicted ≤ 0.1 % tour gain; primary value is
runtime.

## 12. Expected cost
One hierarchy build per instance: `O(n log n)`.

## 13. Minimal falsifiable experiment
Instances: 2 mixed dev instances. Control: unbalanced nested segments. Metric: exact
restricted-optimum (T5-A2-001 DP), not solver cost. Threshold: balanced hierarchy
reaches ≥ 99.5 % of the unbalanced restricted optimum at ≤ 50 % DP nodes.

## 14. Prior TSP attempts
In-repo: `X5-A3-001` block-count/loss non-monotonicity, `D5-AUX-001` S1 vs S2 loss.
Searched arXiv ("adaptive mesh refinement", 150 hits scanned): no TSP analogue.

## 15. Risks and kill criteria
Kill if balanced restriction loses > 1 % of the restricted optimum, or if the
neighbour relation cannot be defined without making the hierarchy geometric again.
