# K6-B1-005 — Θ-graphs and half-Θ-graphs (cone spanners) as a degree-bounded candidate generator

- **Domain:** computational geometry (cone-based spanners)
- **Route:** B1
- **Owner:** b1-geometry
- **Date:** 2026-12-04
- **Status:** deep-dive (shares the measurement of K6-B1-004; treated as a full record because the Θ construction is the only spanner with a *stated* constant usable at k = 5–7)
- **Maturity:** textbook
- **Modules:** CAND
- **Scores:** gain=1 match=3 scope=3 overhead=2 difficulty=3 maturity=3 novelty=3 cheap=5 → priority=1+3+3+5+3−2−3=+10
- **Sources:**
  - https://en.wikipedia.org/wiki/Theta_graph — cone ray convention, ≤ k·n edges, k ≥ 7 spanner with stretch 1/(1−2 sin(π/k)) under the bisector projection, Θ_3…Θ_6 connectivity results, half-Θ_6 is a 2-spanner, O(n log n) sweep construction.
  - https://en.wikipedia.org/wiki/Yao_graph — contrast: Yao selects the nearest in the cone, Θ the nearest projection.
  - Local: `tsp/routes/r6_b1/probe_recall.py` → `data/recall.json` (Θ5 measured on u1k, c1k, g1k).

## 1. Origin problem and history
Cone graphs were introduced for Euclidean MSTs (Yao) and for sparse spanners with
provable stretch (Clarkson, Keil; per the Θ article's attribution). [LIT] They
displaced apsp-on-the-complete-graph in MST/shortest-path work because the graph is
sparse (≤ k edges per node) and the stretch is a closed formula. [LIT]

## 2. Core mechanism and data structure
For each node p, split the plane into k equal cones of angle 2π/k. In cone C_i,
choose the point r minimising the orthogonal projection onto C_i's bisector
(evaluated from p). Add segment pr. [LIT] The "half-Θ" variant uses only the even
(or only the odd) cones — Θ_k is the union of the two half-graphs. [LIT]
Implementation: one k-d tree; for each node a k-NN query of size ~3k, then a
per-neighbour `floor(ang / (2π/k))` bucket and a first-hit test — exactly the
`yao_edges(xy, k, rotated)` function in the probe (which implements the
*bisector-projection* rule when `rotated=True` and the plain one otherwise; the
probe's two variants correspond to the two halves of Θ).

## 3. Why it wins
Invariant: with the projection rule, an edge pr in cone C bounds the length of any
path that leaves through C; inductively the stretch is 1/(1 − 2 sin(π/k)) for the
fan. [LIT] The redundancy removed is quadratic in the degree: every node needs at
most k out-edges to keep global stretch, rather than all its neighbours.

## 4. Complexity
O(n log n) by sweep [LIT]; the probe's kd-query version costs O(n·k log n) and was
part of ~50 s across three n = 1k instances [MEASURED]. Space 2·k·n int32 = 8 MB at
n = 50k, k = 5.

## 5. Implementations
CGAL cone-based spanners (named by the source); licence not read. [LIT-UNVERIFIED]

## 6. Preconditions and known limitations
- Cones are **rotation-dependent** (fixed fan per node); for k = 5 the stretch
  formula is not the k ≥ 7 one; Θ_5 is a spanner but with a different proof. [LIT]
- Ties in cone boundaries are resolved arbitrarily → grid/degenerate instances are
  sensitive to which side of a boundary a point falls on.
- Rounding: EUC_2D distance ≠ ‖·‖.

## 7. TSP sub-problem match
**CAND**. Measured tour-cost recall on the three dev instances: Θ5 = 0.995 (u1k),
0.867 (c1k), 0.999 (g1k) at 3.4k–4.1k edges, i.e. **at ≈ the same size as
Delaunay, it is never better than Delaunay and is 10 points worse on clustered
data**. [MEASURED]

## 8. Transfer: mechanism
`mechanism`; the spanner theorem does not transfer. The construction is already
implementable in 40 lines; its disqualifying fact is measured, not theoretical.

## 9. Target instance families
Uniform: Θ5 ≈ Delaunay (0.995 vs 0.981). Clustered: loses to Delaunay by 0.10.
Grid: all equal.

## 10. Integration with LKH or our stack
Would replace/augment `CANDIDATE_SET_TYPE`; LKH has DELAUNAY already and it
dominates on every measured axis. No reason to integrate.

## 11. Expected gain and its source
`[HYP]` None predicted above noise; the only scenario is that Θ's *fixed degree*
beats Delaunay's variable one (max degree ~30 on clustered data) in LKH's
`MAX_CANDIDATES` handling. Predicted effect < 0.1 %, falsified by any paired
measurement above 0.1 %.

## 12. Expected cost
Build ≈ Delaunay's (0.1 s at 5k, prior-record measurement); memory 2kn ints (arithmetic).

## 13. Minimal falsifiable experiment
Already covered by the block probe (§5 of K6-B1-004). If a downstream block wants
the downstream check: `CANDIDATE_SET_TYPE` tri-state {ALPHA, DELAUNAY, theta5-file}
on c5k, 5 seeds, 60 s. Pre-registered: theta5 must beat DELAUNAY by ≥ 0.2 % or it is
dropped.

## 14. Prior TSP attempts
`notes/mb-geom.md` L-MB-001-F: Yao/k-skeletons do not contain optimal tours for
n > 2K+2. [DOMAIN] This profile adds the *quantitative* statement (0.87 recall on
clustered data). No prior Θ deployment found; searched "Theta graph", "cone
spanner", "Yao" in the programme notes — only the mb-geom note.

## 15. Risks and kill criteria
1. **Dominated by Delaunay** on all three families — observed. Stop unless the
   `MAX_CANDIDATES` cap scenario in §11 is the actual target.
2. **Cone-boundary sensitivity** on grid data makes it non-deterministic under
   coordinate perturbation.
3. **Sweep implementation cost** if ported to C naively at 50k.
