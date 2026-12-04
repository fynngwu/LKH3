# K6-B9-010 — EPS / constant-heat-capacity tempering and selective tempering

- **Domain:** statistical physics / extended-ensemble optimisation
- **Route:** B9
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** research-frontier
- **Modules:** GLOBAL, BUDGET
- **Scores:** gain=1 match=2 scope=2 overhead=3 difficulty=3 maturity=2 novelty=2 cheap=1 → priority=5
- **Sources:** none fetched. No source for this technique was fetched in this session, so **no algorithm detail, licence or number is written**; the entry is its standard textbook description as [LIT-UNVERIFIED] in the domain report §9 only.

## 1. Origin problem and history
*[LIT-UNVERIFIED]* "Entropic sampling" / constant-heat-capacity tempering (the EPS ensemble of Trebst, Huse & Troyer, 2004) replaces a temperature ladder with a single parameter c by sampling a modified density g(E) ∝ e^{−c|E−E_0|}, so that the walker spends time at all energies between E_0 and the tail. Selective tempering (Dellago et al., 2001) tempers only a chosen region of the state space. Neither was fetched; this record claims nothing about them beyond their existence.

## 2. Core mechanism and data structure
A single scalar c and a reference energy E_0 replacing a ladder; the acceptance ratio uses the difference in |E−E_0|. Data: the current energy and c.

## 3. Why it wins
Cannot be stated without a source; in its own field the claim is efficiency of sampling coverage. For TSP there is no measured claim.

## 4. Complexity
O(1) per acceptance decision; the cost is the number of accepted moves.

## 5. Implementations
None verified. Not cited.

## 6. Preconditions and known limitations
Needs a density of states estimate and a smooth energy; TSP integer costs and plateaus break both. The parameter c is itself an acceptance-rule parameter, which is the closed surface.

## 7. TSP sub-problem match
GLOBAL/BUDGET weakly; no module computes it cleanly.

## 8. Transfer: whole algorithm or mechanism only
analogy-only.

## 9. Target instance families
None chosen.

## 10. Integration with LKH or our stack
Would require patching acceptance; not proposed.

## 11. Expected gain and its source
No prediction is made (unverifiable premise).

## 12. Expected cost
Unknown; not estimated without a source.

## 13. Minimal falsifiable experiment
No experiment is proposed while the source is unfetched. If a successor fetches the primary reference and records licence + algorithm, the cheapest test is an outer-loop comparison at 10 s on u1k/c1k against LKH default.

## 14. Prior TSP attempts
None found in this session; searched "EPS ensemble", "selective tempering" via arXiv API — no hits were retrieved in the queries run.

## 15. Risks and kill criteria
**Screened out**: no fetched source means the record cannot carry [LIT]/[DOMAIN] tags, and the mechanism is an acceptance-rule parameter (closed surface). Kill unless a successor fetches the primary reference and shows a *budget-organising* (not acceptance-rule) mechanism.
