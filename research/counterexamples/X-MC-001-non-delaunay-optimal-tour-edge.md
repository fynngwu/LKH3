# X-MC-001 — A near-optimal/most-optimal tour is not contained in the Delaunay, Gabriel or RNG graph

- **Type:** Counterexample
- **Route:** M-C (geometry-adjacent; overlaps M-B)
- **Owner:** struct-stats
- **Date:** 2026-12-01
- **Status:** proved (explicit instance, exhaustive verification)
- **Strength:** proved
- **Provenance:** [LITERATURE] the *existence* of non-Delaunay edges in optimal
  or near-optimal tours and the fact that Delaunay-based candidate sets are a
  heuristic, not a necessary condition, is known and documented
  (see §Literature, verified 2026-12-02); + [ORIGINAL] only the concrete integer
  instance and the per-n violation-rate measurement, which are a **reproduction
  on this repo's data**, not a discovery.
- **Review:** unreviewed here — Lead reports the verifier independently PASSED
  the counterexample; cross-link the audit record when available.
- **Dependencies:** exact Delaunay graph criterion (this repo's
  `counterexamples.py`), Held–Karp exact solver (`hk.c`).

## Statement (scope, after the 2026-12-02 literature pass)

**The existence claim is not original.** It is a known phenomenon: Delaunay-
based construction of candidate sets for the Euclidean TSP was proposed as a
*heuristic* precisely because optimal tours are not guaranteed to lie inside
the Delaunay graph, and k-nearest-neighbour / α-nearness candidate sets exist
because Delaunay candidates are insufficient in practice. See §Literature.
What this record contributes is: (i) a concrete, hand-checkable integer
instance, and (ii) an exact violation-rate measurement on this repo's
generator (n = 8..12, 300 instances per n). Both are reproductions of the
known phenomenon at small n, not a new mathematical fact.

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

## Literature (verified 2026-12-02)

- **[LITERATURE] Eppstein, D., Paterson, M. S., Yao, F. F.** "On nearest-neighbor
  graphs." *Discrete & Computational Geometry* **17**(3):263–282, 1997.
  DOI 10.1007/PL00009293 — the structural basis of the containment chain used
  here (NNG ⊆ Delaunay / Gabriel / semi-Yao etc.), i.e. the reason a
  non-Delaunay edge is also non-Gabriel, non-RNG, non-NNG.
- **[LITERATURE] Delaunay, B.** "Sur la sphère vide." *Известия Академии Наук
  СССР, Отделение математических и естественных наук* **7**:793–800, 1934 —
  the empty-circle characterisation used by the exact criterion.
- **[LITERATURE] Helsgaun, K.** *An Effective Implementation of the
  Lin–Kernighan Traveling Salesman Heuristic.* LKH report, §4.1 ("Other
  candidate sets … can be obtained by exploiting the Delaunay graph … the
  α-measure is applicable in general"), distributed with LKH-3 in this repo at
  `vendor/lkh3-official/DOC/LKH_REPORT.pdf` — documents that Delaunay-based
  candidate sets are one option among several heuristics, and that the
  α-measure is the general-purpose construction.
  [Verified locally: text extracted from the vendored PDF, §4.1, lines
  "obtained by exploiting the Delaunay graph [13, 33]".]
- **[LITERATURE, to locate]** A published paper stating explicitly that an
  optimal Euclidean TSP tour may contain a non-Delaunay edge. Not verified in
  this session (search engines unreachable from the sandbox); the statement is
  consequently recorded as **documented-by-context** (candidate sets built from
  Delaunay are heuristics), not as quoting a specific theorem.

## Counterexamples

This record's instance IS a counterexample (to "optimal ⊆ DT", reproduced, not
discovered). Related negative result: for *near-optimal*
tours at larger n, non-Delaunay edges also appear — measured in E-MC-001's data
(DT membership to be reported with the LKH dumps; partial in `/tmp/r3/dump/`).

## Status

proved (explicit instance, exhaustive check), 2026-12-01. **2026-12-02:
originality demoted** — existence is [LITERATURE]; the record is a
reproduction + small-n rate measurement.

## Dependencies

Exact Delaunay criterion; `hk.c` exactly validated; program's honesty rule 4
(Euclidean vs general symmetric TSP separated).

## Implications

- Candidate filters built on DT/Gabriel/RNG are heuristics (not necessary
  conditions) even in Euclidean TSP — **known in the literature** (see
  §Literature); what is quantified here is this repo's generator's miss rate:
  small (≈1–12% of instances at n≤12), nonzero, and growing with n in the
  tested range. The measurement is a reproduction of the known phenomenon.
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

## Correction history

- **2026-12-02 (EXT1-04 literature pass).** The Provenance line previously said
  the existence was "classical, source to locate" and the Statement was phrased
  as a discovery. Both are corrected: the phenomenon is documented (Eppstein–
  Paterson–Yao 1997 for the graph-inclusion chain; the LKH report's §4.1 for
  Delaunay candidate sets being a heuristic among several), and this record is
  now explicitly a *reproduction* with a small-n rate measurement. No number is
  retracted.

## Review Notes

Lead reports verifier independently PASSED the 8-point counterexample; this
record itself is unreviewed by V (no AUD-nnn linked yet).
