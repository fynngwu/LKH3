# K6-B1-010 — WSPD "playlist": pair-of-regions tournament bootstrapping

- **Domain:** computational geometry (WSPD pairs as merge instructions)
- **Route:** B1
- **Owner:** b1-geometry
- **Date:** 2026-12-04
- **Status:** nominated
- **Maturity:** research-frontier (the construction is textbook; its use as a line-segmentation tour construction is not)
- **Modules:** INIT, MERGE
- **Scores:** gain=3 match=4 scope=3 overhead=2 difficulty=3 maturity=2 novelty=5 cheap=4 → priority=3+4+2+4+5−2−3=+13
- **Sources:**
  - https://en.wikipedia.org/wiki/Well-separated_pair_decomposition — separation, pair count, one-edge-per-pair spanner.
  - https://en.wikipedia.org/wiki/Geometric_spanner — stretch vs. weight trade-offs.
  - Local measurement: `tsp/routes/r6_b1/data/SUMMARY.md` — gateway recall low, which is *why* the playlist must keep pairs, not edges.

## 1. Origin problem and history
The WSPD was invented to replace all-pairs enumeration; its uses are all
"iterate over pairs". Using the WSPD to decide *which tour edge to introduce next*
is not a standard use and appears not to exist in the TSP literature this route
could read — hence the high novelty score and the low maturity score.

## 2. Core mechanism and data structure
Take the WSPD, sorted by the *radius of the pair's smaller set*, descending (i.e.
from coarse to fine). Maintain a set of disjoint "regions"; initially every region
is a singleton holding its point with two free ports. For each pair (A,B) in order:
if A and B are each inside a current region, the pair instructs that the two
regions must be linked **once**; the link uses one free port in each region,
reducing their free-port counts by one. A region whose free-port count hits 0 must
be closed; the rejected side of an internal lookahead is linked to its next pair's
partner.

This is a one-pass sweep over pairs with a union–find for "which region owns p",
where the pair taken next is the one with the strongest available claim. Claim
strength (our choice, not from any source): `rad(A)+rad(B) − dist(A,B)`, i.e. how
emphatic the pair is relative to its own scale.

The output is a pairing of n points (a permutation if the ports are handled
correctly, otherwise a small set of cycles completed greedily). No length guarantee
is claimed: the construction is a *starting point* whose only stated property is
that each link is the best available geometric claim at the moment it is made.

## 3. Why it wins
Invariant: at every step, every open region corresponds to a **contiguous interval
of all remaining points in its own line**, so any two adjacent regions form one
merged interval. That is line continuity in combination with the pairing order
property: every point (or cluster) in the pair-list appears between its neighbours.
The redundancy removed is the trial: no LKH iterations are needed to reach a
topologically valid pairing.

## 4. Complexity
WSPD build O(n log n) [LIT]; the sweep is O(number of pairs) with a union-find for
"which region contains point p", i.e. O(n α(n) + #pairs). Memory O(n + #pairs).
This is the cheapest INIT considered by B1 — it should be ≪ 1 s at 50k in C.

## 5. Implementations
No implementation found: searched the programme (`grep -r spline tsp/ research/`)
and found none; no external implementation read this session. The WSPD-playlist is
new code.

## 6. Preconditions and known limitations
- Coordinates required.
- The quality claim depends on the *scale-weighted* pair ordering; a plain lexicographic
  sort of pairs gives a poor tour. (Not measured; risk §15.1.)
- The final cycle-closing step needs care (regions with 1 free port).
- No guarantee of length; the construction is a *starting point*.

## 7. TSP sub-problem match
**INIT**, possibly **MERGE** if applied to merge sub-tours rather than points.

## 8. Transfer: mechanism
`whole` (init) or `mechanism`.

## 9. Target instance families
Uniform (fine); clustered (pairs will fire inside and between clusters at different
scales — the right behaviour in principle); grid (degenerate for fair split);
multi-scale (its reason to exist).

## 10. Integration with LKH or our stack
`INITIAL_TOUR_ALGORITHM = ` a custom tour file, or a standalone stage producing a
`*.tour`. No source change.

## 11. Expected gain and its source
`[HYP]` Cheaper warm start: predicted 0.2–0.8 % over LKH's greedy start at 60 s on
5k–20k mixed/multi-scale instances, falsified at < 0.1 % on u5k and c5k.

## 12. Expected cost
O(n log n) build + O(#pairs).

## 13. Minimal falsifiable experiment
Instances: u5k, c5k, m5k; control = LKH's `GREEDY` initial tour at equal budget
(60 s, 5 seeds). Pre-registered: mean tour length after 60 s must be lower by
≥ 0.15 % with a paired sign test p < 0.05. Cost: 3 × 5 × 2 × 60 s ≈ 30 CPU-min.

## 14. Prior TSP attempts
No direct prior attempt found (searched "spline", "playlist", "tour construction").
Candidate-set and tour-construction literature is covered by
`E4-RK-001`/`E4-AUX-001`, but those are about admission, not about construction.

## 15. Risks and kill criteria
1. **Ordering sensitivity**: if the scale-weighted pair ordering cannot be
   stabilised, the method becomes a hyperparameter search.
2. **LKH recovers anyway**: at 60 s any reasonable start is within 0.1 % — then
   the profile is empty at that budget.
3. **Fair-split degeneration at 50k**: build time dominated by tie handling on grids.
