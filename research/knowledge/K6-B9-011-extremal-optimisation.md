# K6-B9-011 — Extremal optimisation / extremal mixtures as a perturbation generator

- **Domain:** statistical physics (deterministic extremal dynamics)
- **Route:** B9
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** PERTURB, RESTART, MEMORY
- **Scores:** gain=2 match=3 scope=3 overhead=2 difficulty=2 maturity=3 novelty=2 cheap=4 → priority=8
- **Sources:** none fetched for EO itself in this session; the standard reference is [LIT-UNVERIFIED] (domain report §9). The comparator is local and measured: `research/empirical-findings/E5-A7-002-matched-move-count-migration.md` (matched-move-count exits, read this session).

## 1. Origin problem and history
*[LIT-UNVERIFIED]* Boettcher & Percus (2000) proposed extremal optimisation: repeatedly update the *globally worst* variable (deterministic driving), and when nothing changes for a number of steps, randomise the whole configuration. It is notable for producing power-law record statistics.

## 2. Core mechanism and data structure
Per-variable "fitness" λ_i (for TSP, in an edge-selection formulation); a priority queue; at each step update the worst-fitness variable; stagnation counter triggers a full randomisation. Data: n fitnesses + a heap O(n).

## 3. Why it wins
*[HYP]* The sharp distinction from random kicks is that EO's perturbation is *targeted at the worst component*, which is a deterministic analogue of a kick that always cuts the worst edges. That is exactly the kind of claim E5-A7-002 tested for four other operators at matched move count, and it found targeted (backbone, zero-gain) exits no better than random. EO's stale-fitness/randomisation pair has no measured counterpart on TSP.

## 4. Complexity
O(log n) per step for the heap; a full run needs O(n·steps).

## 5. Implementations
No EO-for-TSP implementation was verified or cited. The EO-for-TSP formulation (variables = edges, fitness = length/degree weight) is [LIT-UNVERIFIED].

## 6. Preconditions and known limitations
EO needs a variable-level objective that is a sum of per-variable contributions — TSP's tour length is a sum over edges, so the edge formulation exists, but the tour constraint is not a per-variable constraint; projections/repairs are needed. The plateau landscape (E5-A5-001, probe) makes "worst variable" undefined whenever ties dominate.

## 7. TSP sub-problem match
PERTURB, RESTART, MEMORY (fitness table). Not CAND (the closed line).

## 8. Transfer: whole algorithm or mechanism only
**mechanism only** (targeted-worst perturbation + full randomisation on stagnation).

## 9. Target instance families
Clustered/structured where edge "badness" is geometric; not grid (ties).

## 10. Integration with LKH or our stack
A kick generator inside the ILS loop: instead of the double bridge, cut the k worst-fitness edges.

## 11. Expected gain and its source
*[HYP]* 0 to +0.3 %; the source would be kick targeting, which E5-A7-002 measured as not working at small n. The n=1000 probe [MEASURED] suggests that the small-n comparison is invalid, so the question is at least open again — but the probe also shows *any* kick escapes with probability 1, so targeting has nothing to buy.

## 12. Expected cost
O(n) per kick to maintain fitnesses; negligible.

## 13. Minimal falsifiable experiment
| item | value |
|---|---|
| instances | u1k, c1k, g1k |
| control | double bridge, same kick count |
| treatment | EO worst-edge kick, same count |
| budget | 400 kicks |
| seeds | 20 |
| success threshold | strictly better final cost in ≥ 15/20 seeds on ≥ 2/3 instances |
| cost | ≤ 40 CPU-min |
| artifact | `tsp/routes/r6_b9/eo/` |

## 14. Prior TSP attempts
E5-A7-002 measured `backbone` (Or-opt single-vertex) and `cheapest` exits at matched move count on n ≤ 9 and found no better-than-random exit; EO's worst-edge drive is a different generator but the same claim class. **Not the same line:** EO's is deterministic and global (all worst edges), and the probe invalidates the small-n evidence against all targeted exits.

## 15. Risks and kill criteria
1. Inert because every kick escapes with probability 1 (probe) → close.
2. Ties make "worst" ill-defined on grid → restrict to geometric families or close.
3. Re-encodes the closed candidate-ranking surface if fitness is used to rank candidates → must only set kick cuts, never admission.
