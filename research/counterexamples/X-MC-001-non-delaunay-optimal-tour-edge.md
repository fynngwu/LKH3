# X-MC-001 — A near-optimal/most-optimal tour is not contained in the Delaunay, Gabriel or RNG graph

- **Type:** Counterexample
- **Route:** M-C (geometry-adjacent; overlaps M-B)
- **Owner:** struct-stats
- **Date:** 2026-12-01
- **Status:** proved (explicit instance, exhaustive verification)
- **Strength:** proved
- **Provenance:** [LITERATURE: classical, source to locate] (the *existence* of
  optimal tours with non-Delaunay edges is classical folklore for Euclidean TSP;
  we could not verify a specific published source in this session) + [ORIGINAL]
  (the empirical violation rates below and the concrete coordinates)
- **Review:** unreviewed here — Lead reports the verifier independently PASSED
  the counterexample; cross-link the audit record when available.
- **Dependencies:** exact Delaunay graph criterion (this repo's
  `counterexamples.py`), Held–Karp exact solver (`hk.c`).

## Statement

There exist points in the Euclidean plane whose (unique) optimal TSP tour
contains an edge that is not an edge of the Delaunay graph, and consequently not
of the Gabriel graph or the relative neighbourhood graph (β-skeletons for
β ≥ 1). Explicitly, for the integer-coordinate instance

```
P = [(101,281),(584,801),(461,702),(800,643),(819,950),(218,433),(226,415),(2,692)]
```

the unique optimal cycle (up to orientation) is `0-7-2-1-4-3-5-6` with length
**2448** (verified by exhaustive enumeration of all 7! orderings), and its edge
`(3,5)` (length 619) is in none of: Delaunay graph, Gabriel graph (β=1),
β=1.5 skeleton, RNG (β=2). Witness point 1 lies inside the RNG lens of (3,5):
d(3,1)=268, d(5,1)=519 < 619; also d(3,6)=618, d(5,6)=20 (near-tie).

## Assumptions

Euclidean plane, TSPLIB EUC_2D integer rounding (nint) distances; Delaunay graph
means the union over all Delaunay triangulations, decided by the exact
"∃ empty circle through e" linear-feasibility criterion (handles collinear and
cocircular degeneracy); non-degenerate statement does not require general
position. Tours are undirected/unoriented.

## Motivation

Refutes the natural candidate-filter claims `optimal ⊆ DT`, `optimal ⊆ RNG`
(Euclidean TSP). Any candidate set derived only from these graphs can miss
optimal-tour edges; quantifies how often.

## Derivation

(1) DP/backtracking gives the optimal cost 2448 and shows the optimum is unique.
(2) For every third point w, the circumcircle of (3,5,w) contains another point →
no empty circle through (3,5) → not Delaunay. (3) Since RNG ⊆ β=1.5 ⊆ Gabriel ⊆
Delaunay, non-Delaunay implies the rest. Machine-checked by
`counterexamples.py` (Delaunay implementation validated 20/20 vs LKH's
`delaunay()` on random n=20–60).

## Evidence

- Code: `tsp/analysis/struct/counterexamples.py` (`part_delaunay`,
  `delaunay_graph`); exact solver `hk.c` (validated vs brute force).
- Artifact: `/tmp/r3/counterexamples_delaunay.json` (8 examples; this record uses
  example 1 from the log). Rate experiment: 300 random integer instances
  (coords uniform in [0,1000]^2) per n; P(optimal tour has ≥1 non-Delaunay
  edge) = 0.017, 0.080, 0.070, 0.077, 0.113 for n = 8,9,10,11,12; mean #non-DT
  edges per tour = 0.017 … 0.117. Whenever non-Delaunay, also non-Gabriel,
  non-β1.5, non-RNG (consistent with graph inclusion chain).
- Command: `.venv/bin/python tsp/analysis/struct/counterexamples.py delaunay`.

## Counterexamples

This record IS the counterexample. Related negative result: for *near-optimal*
tours at larger n, non-Delaunay edges also appear — measured in E-MC-001's data
(DT membership to be reported with the LKH dumps; partial in `/tmp/r3/dump/`).

## Status

proved (explicit instance, exhaustive check), 2026-12-01.

## Dependencies

Exact Delaunay criterion; `hk.c` exactly validated; program's honesty rule 4
(Euclidean vs general symmetric TSP separated).

## Implications

- Candidate filters built on DT/Gabriel/RNG are heuristics (not necessary
  conditions) even in Euclidean TSP; their miss rate is small (≈1–12% of
  instances at n≤12) but nonzero and grows with n in the tested range.
- A geometric *necessary* condition must be weaker than DT; finding the tight
  one is an M-B/open problem (see O-MC candidate).
- For M-C estimators: a probability model of edges based only on DT/Gabriel
  features assigns probability 0 to some optimal-tour edges → model must include
  a non-geometric component or a slack term.

## Open Questions

1. What is the maximal-rank/weakest graph that does contain every optimal-tour
   edge (e.g. k-skeleton with k depending on n)? (M-B)
2. Rate of non-Delaunay optimal edges as n→∞ for random uniform points.
3. Are the violating edges always "near-ties" (small optimality margin)? Test
   with second-best tour-length gap.

## Review Notes

Lead reports verifier independently PASSED the 8-point counterexample; this
record itself is unreviewed by V (no AUD-nnn linked yet).
