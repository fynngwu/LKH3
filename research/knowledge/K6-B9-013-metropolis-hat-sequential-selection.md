# K6-B9-013 — Metropolis-hat / sequential K-pop version selection

- **Domain:** probability / sequential testing and selection
- **Route:** B9
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** research-frontier
- **Modules:** BUDGET, SELECT
- **Scores:** gain=1 match=2 scope=2 overhead=3 difficulty=3 maturity=2 novelty=2 cheap=2 → priority=6
- **Sources:** none fetched in this session; the technique appears only as [LIT-UNVERIFIED] in the domain report §9 and no algorithm detail is asserted.

## 1. Origin problem and history
*[LIT-UNVERIFIED]* A statistical-physics method for comparing a set of periodic solutions/versions of a simulation by running them in a K-population and accepting a "version move" with a Metropolis rule at paired checkpoints, so the comparison itself is stochastic. Not fetched.

## 2. Core mechanism and data structure
K populations, one per candidate method version; periodic pairwise version proposals accepted with the Metropolis ratio on the current best; a paired comparison at every checkpoint. Data: K incumbents + RNG.

## 3. Why it wins
In its field it is a comparison protocol. On TSP the "versions" would be LKH configurations — which is exactly the algorithm-selection problem owned by B10 and S2, with a library that does not yet exist (RESEARCH_STATE_ROUND6 §4 item 4). Without the library the record has no object.

## 4. Complexity
K× budget; negligible bookkeeping.

## 5. Implementations
None verified or cited.

## 6. Preconditions and known limitations
Requires that the *top-level* choice (which version) dominate the *bottom-level* noise (which seed); at 10–60 s budgets the seed noise dominates the programme's measured differences, so the Metropolis acceptance between versions is driven by noise.

## 7. TSP sub-problem match
SELECT, BUDGET.

## 8. Transfer: whole algorithm or mechanism only
analogy-only.

## 9. Target instance families
None chosen here.

## 10. Integration with LKH or our stack
Would be a wrapper over a version library; no library.

## 11. Expected gain and its source
No prediction is made while the object (the version library) does not exist.

## 12. Expected cost
Not estimated.

## 13. Minimal falsifiable experiment
None at this block; the precondition is S2's library.

## 14. Prior TSP attempts
None; the programme has closed *learnt* selection signals (`E4-RK-001`) but not a stochastic selection protocol, and B10 owns selection.

## 15. Risks and kill criteria
**Screened out**: (a) it duplicates B10/S2's selection surface; (b) no version library exists, so the decisive experiment cannot be written; (c) the acceptance is driven by seed noise at the programme's budgets. Revive only if S2 builds the library and shows that version differences exceed seed noise at 10 s.
