# K6-B1-013 — Stratified / relative-neighbourhood (RNG, Gabriel, β-skeleton) filters — screened-out with new measurements

- **Domain:** computational geometry (proximity graphs)
- **Route:** B1
- **Owner:** b1-geometry
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** textbook
- **Modules:** CAND, CLASSIFY
- **Scores:** gain=0 match=2 scope=3 overhead=1 difficulty=2 maturity=4 novelty=1 cheap=5 → priority=0+2+4+5+1−1−2=+9
- **Sources:**
  - https://en.wikipedia.org/wiki/Delaunay_triangulation — Gabriel-lens family context (empty-circle edges are exactly Delaunay).
  - https://en.wikipedia.org/wiki/Alpha_shape — generalised-disk characterisation of which edges are "α-shape edges"; α = 0 gives the hull.
  - Local: `research/counterexamples/X-MC-001-*.md`, `X4-GE-001-*.md`, `features/F4-GE-001-*.md` (read this session).

## 1. Origin problem and history
RNG and Gabriel graphs are the classical "mutual-nearest-by-radius" proximity
graphs: an edge is kept if no third point lies in the lune of diameter |pq| (RNG)
or the ball of diameter pq (Gabriel). They were the first proposed subgraphs of the
complete graph to replace all-pairs neighbour search. [LIT] They are subgraphs of DT.

## 2. Core mechanism
For each edge (p,q) test membership of points in the lens; the lens-empty condition
is β-lune emptiness at β = 2 (RNG) or β = 1 (Gabriel) in the *double-disk* convention
(see `D4-GE-001`). Complexity O(n log n) with a DT + neighbourhood search.

## 3. Why it wins (in their field)
Invariant: every deleted edge has a shorter "cover edge" or a shorter two-edge path;
this gives the degree and connectivity properties that make them useful as
Euclidean MST supersets. [LIT-UNVERIFIED] It does not give any tour property.

## 4. Complexity
O(n log n) given the DT; per-edge lens test O(deg).

## 5. Implementations
Several; none read this session.

## 6. Preconditions and known limitations
- The tour-content claim is **false** — proved by this programme (§14).
- Ties/cocircular degeneracies require an exact predicate.

## 7. TSP sub-problem match
**CAND** only; and the programme has already measured the conditional tour-rate
gain at +0.258 for the best of the family (`F4-GE-001`).

## 8. Transfer: mechanism
`screened-out`.

## 9. Target instance families
n/a.

## 10. Integration
None.

## 11. Expected gain
`[HYP]` None: the family cannot generate a candidate list that contains the
optimum for any β ∈ [1,2] (PROVEN, `X4-GE-001`).

## 12. Expected cost
Cheap but not free: `F4-GE-001` measured ~10² ns/edge.

## 13. Minimal falsifiable experiment
None needed; already refuted. Recorded so the family is not re-derived.

## 14. Prior TSP attempts
- `X-MC-001`: optimal edge absent from weak-DT, Gabriel, RNG, β = 1.5.
- `X4-GE-001`: **PROVEN** no β ∈ [1,2] single-edge lune filter is sound.
- `F4-GE-001`: RNG lune emptiness has the largest *conditional* tour-rate signal
  (+0.258) at ~10² ns/edge but is not deployable.
- `notes/mb-geom.md` L-MB-001-B: in general position, optimal edges are Gabriel
  *up to right-angle ties* — precisely the degeneracy that X-MC-001 exploits.
This profile's new measurement (K6-B1-004, `data/recall.json`) adds the *quantitative*
family-level recall at n = 1000: Delaunay (the superset of all of these) retains
96–99.9 % of tour cost, so any subgraph of it can only be worse; Θ5, which is not a
subgraph, was 86.7 % on clustered data.

## 15. Risks and kill criteria
- **(screened-out)** Proven unsound and measured inferior to DT. Do not re-propose.
