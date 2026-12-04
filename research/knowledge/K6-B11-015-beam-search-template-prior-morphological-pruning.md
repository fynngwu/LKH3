# K6-B11-015 — Beam search with an alignment prior / morphological pruning over partial tours

- **Domain:** signal and image processing (morphological pruning), sequence analysis (beam with priors)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** textbook
- **Modules:** GLOBAL
- **Scores:** gain=1 match=2 scope=4 overhead=3 difficulty=2 maturity=4 novelty=1 cheap=2 → priority = 1+2+4+2+1 −3 −2 = **+5**
- **Sources fetched this session:** none for beam search or morphology. `## 9` holds the background as `[LIT-UNVERIFIED]`.

## 0. Boundary note

Beam search *as a search algorithm* belongs to B12 (route BRIEF: "Beam search as a search algorithm → B12 (you own sequence-alignment-flavoured beam search)"). This record keeps only the B11-flavoured part — a beam whose ranking function is an *alignment score against a template tour* or whose pruning is morphological — and screens it, so that B12 can cite the screen instead of rediscovering it.

## 1. Origin problem and history

*Evidence in this section: [LIT-UNVERIFIED].* Beam search keeps the `k` best partial hypotheses at each step; sequence analysis uses it with score priors (e.g. alignment scores to a template). Morphological pruning removes thin branches below a size threshold. Unverified this session.

## 2. Core mechanism and data structure

*Evidence in this section: ours.*
Partial tour = a path over a visited set `S` ending at `p`; extension = choose the next city; pruning = keep the `k` best by a score. For an alignment-flavoured beam the score is `−cost(path) + λ·(alignment score of the path against the template order)`. For a morphological beam the pruning removes extensions whose local "thickness" (distance to the second-nearest unvisited city) is below a threshold.

## 3. Why it wins

*Evidence in this section: [HYP].* It does not, for a structural reason worth stating once: **beam search is admissible only if the partial state is a sufficient summary of the future.** For TSP the state is `(S, p)`, exponential; a beam keeps a few `(S, p)` and discards the rest with no bound, so the quality gap versus a good heuristic is unbounded and uncontrolled. The template-prior variant is worse: it directs the beam toward the template, which is exactly the neighbourhood an alignment-guided construction would already produce. The morphological threshold is a hyperparameter with no TSP meaning.

## 4. Complexity

*Evidence in this section: [LIT-UNVERIFIED].* `O(n·k·c)` with candidate lists; memory `O(k·n)`.

## 5. Implementations

*Evidence in this section: —* Not fetched.

## 6. Preconditions and known limitations

*Evidence in this section: ours.* The visited-set state is exponential; any beam is a heuristic with an uncontrolled gap. The GLOBAL module for TSP is owned by metaheuristics with measured performance (LKH, EAX); a beam must beat them at equal budget, and B12 owns that comparison.

## 7. TSP sub-problem match

`GLOBAL` (B12's). Not `SUBSOLVE` (the state space is not a subproblem).

## 8. Transfer: whole algorithm or mechanism only

`analogy-only`.

## 9. Unverified background

*Not fetched; no numbers.*
- `[LIT-UNVERIFIED]` Beam search is truncated best-first search with a width parameter.
- `[LIT-UNVERIFIED]` Morphological pruning removes components below a minimum size after opening.

## 10. Integration with LKH or our stack

None proposed.

## 11. Expected gain and its source

*Evidence in this section: [HYP].* Predicted **0 %** against LKH/EAX at equal budget; screened out. Even the best case (a template-guided beam) is a construction, dominated by chained LK starts (K6-B3-005).

## 12. Expected cost

*Evidence in this section: [HYP].* `O(n·k·c)` per construction.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP].* Not run. If B12 revives beam search, the B11-flavoured control it should include: a beam with the template prior vs the template tour itself, both followed by the same descent, on `g1k` and `c1k`.

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED].* Beam search for TSP exists in the ML literature (construction networks with beam decoding); not fetched. The programme's GLOBAL baseline is LKH; no beam line in the records.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria.*
1. Uncontrolled gap versus LKH at equal budget ⇒ screened out.
2. Template prior collapses the beam onto an order available for free.
3. Overlap with B12 ⇒ defer rather than duplicate.
