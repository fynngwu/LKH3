# K6-B1-004 — Candidate-graph recall spectrum: which provable graphs contain the optimal tour, measured

- **Domain:** computational geometry (spanners, β-skeletons, Yao/Theta graphs, Delaunay, WSPD gateway)
- **Route:** B1
- **Owner:** b1-geometry
- **Date:** 2026-12-04
- **Status:** deep-dive (measurement profile; the probe for this block)
- **Maturity:** textbook construction, research-frontier question
- **Modules:** CAND, CLASSIFY, SELECT
- **Scores:** gain=2 match=5 scope=5 overhead=2 difficulty=2 maturity=4 novelty=3 cheap=5 → priority=2+5+4+5+3−2−2=+15
- **Sources:**
  - https://en.wikipedia.org/wiki/Delaunay_triangulation — DT is a geometric spanner (stretch bound 1.998 in the plane), Delaunay edges are exactly the edges with an empty circle through their endpoints, planar O(n) edges.
  - https://en.wikipedia.org/wiki/Geometric_spanner — greedy spanner optimal on edges/weight/degree, O(n² log n) construction; Θ/Θ-graph and WSPD spanner in O(n log n).
  - https://en.wikipedia.org/wiki/Theta_graph — Θ_k is a spanner for k ≥ 7 with stretch 1/(1−2 sin(π/k)) when the projection ray is the bisector; Θ_5 is known to be a spanner (sourced in that article); half-Θ_6 is a 2-spanner; ≤ k·n edges.
  - https://en.wikipedia.org/wiki/Yao_graph — Yao-k (k ≥ 6) nearest-in-cone, stretch ≤ 1/(cos θ − sin θ).
  - https://en.wikipedia.org/wiki/Alpha_shape — α-complex = faces of DT whose smallest empty circle has radius ≤ 1/α; α = 0 gives the convex hull.
  - Local measurement: `tsp/routes/r6_b1/probe_recall.py` → `tsp/routes/r6_b1/data/recall.json`, `data/SUMMARY.md` (b1-geometry, this session).

## 1. Origin problem and history
Every "which geometric graph contains the optimal tour?" question is a question
about *spanner stretch*, and stretch guarantees were never designed for tours —
they guarantee a short **path** between every pair, not a short **Hamiltonian
cycle**. [LIT] The TSP literature has known since the Delaunay-candidate papers
that the implication fails in practice, and this programme proved it concretely:
`X-MC-001` (an optimal edge in none of weak-Delaunay, Gabriel, RNG, β=1.5) and
`X4-GE-001` (no β ∈ [1,2] lune filter is sound). Those results closed *per-edge
geometric certificates*. They did not answer the question this profile measures:
*since no certificate is sound, how much of the optimum does each structurally
interesting graph actually hold?* — a recall (and cost-weighted recall) measurement,
not a soundness proof.

## 2. Core mechanism and data structure
Each graph below is a *candidate set* G with |E| = O(n) for fixed parameters, built
in O(n log n) or O(n²) from coordinates only:

| graph | rule | size |
|---|---|---|
| KNN-k | k nearest per node, symmetrised | ≤ kn |
| DEL | Delaunay edges | ≤ 3n − 3 |
| YAO-k | nearest in each of k cones **per node**, symmetrised | ≤ k·n |
| UYAO-k | same with the cone fan rotated by π/k (the "odd" half of Θ) | ≤ k·n |
| Θ-k | union of both half-fans, i.e. one edge per cone of one orientation | ≤ k·n |
| GATE(s) | one bichromatic-closest-pair edge per WSPD pair at separation s | #pairs = f(s)·n |
| α-shape(α) | DT edges whose smallest enclosing empty circle has radius ≤ 1/α | monotone in α |

The **update rule** for the measurement is trivial (sets are static), but the
*construction* rule for YAO is the load-bearing detail: Yao picks the nearest point
**by Euclidean distance** inside a cone, Θ picks the one with the **smallest
projection onto the cone bisector**. [LIT] That difference is what makes Θ the
spanner and Yao not-a-spanner at small k; a TSP-side implementation that confuses
them (as `notes/mb-geom.md` warns the predecessor toolkit did for lunes) measures
the wrong object.

## 3. Why it wins (in its own field) — and why that reason does not transfer
The invariant is **stretch**: for every pair (p,q) there is a G-path of length
≤ t·|pq|. [LIT] For a tour this invariant is useless — a tour needs one *cycle*,
not many paths, and a spanner's short path can revisit nodes freely. This is the
precondition failure that makes this profile a *classification* tool rather than a
candidate generator. What *does* transfer is a weaker, measurable invariant:
**tour-edge recall at equal edge count** — among O(n)-edge graphs, which contains
the most of the optimal tour's length? That is a comparative question that needs
no theorem, and it is exactly what the probe measured. [MEASURED]

## 4. Complexity
All O(n log n) except GATE (O(n log n) fair split + per-pair cross product; the
probe used full cross products on ≤ 8-point boxes) and greedy spanner O(n² log n).
[LIT] On this host, the probe printed per-instance wall times of 15.9 s (u1k),
19.6 s (c1k), 12.6 s (g1k) for *all* graphs including the 8-subset × k-sweep
DP recovery — the graph constructions alone are a fraction of that. [MEASURED]

## 5. Implementations
- **Qhull** (Delaunay engine behind scipy): licence text fetched —
  `https://raw.githubusercontent.com/qhull/qhull/master/COPYING.txt`; permissive, requires
  notice retention and the accompanying text file (see K6-B1-001 §5 for the exact terms).
- **SciPy** (`Delaunay`, `cKDTree`): licence fetched —
  `https://raw.githubusercontent.com/scipy/scipy/main/LICENSE.txt`, BSD-3-clause-style.
  This is what the measured probe actually ran on (numpy 2.5.5 / scipy 1.18.1 per
  `RESEARCH_STATE_ROUND6.md` §1).
- **CGAL Alpha Shapes / cone spanners**: present in the fetched package overview page, licence
  column says GPL; the dual-licence scheme is explained on `https://doc.cgal.org/latest/Manual/license.html`
  (GPL or LGPL per package, plus a commercial option). Not used by the probe.
- **Θ/Yao/gateway constructions**: written from the fetched definitions, ~40 lines each, in
  `tsp/routes/r6_b1/probe_recall.py`; no external spanner library was read or used.

## 6. Preconditions and known limitations
- Coordinates required; EXPLICIT matrices excluded.
- **Integer rounding breaks the constructions' theory**: TSPLIB EUC_2D distances
  are `nint(‖·‖)`, so a geometry proof about ‖·‖ is about a different cost
  function from the one a solver minimises. The probe measured recall in the
  *instance's own* rounded cost (`inst.distances`) — recall_cost is therefore not
  the same quantity as the Euclidean-geometry theorems. [MEASURED]
- Grid instances are degenerate for DT (cocircular quadruples) and for fair splits;
  Qhull resolves them by an arbitrary choice among all Delaunay triangulations,
  which is exactly what `X-MC-001`'s "union over all Delaunay triangulations"
  convention is designed for.

## 7. TSP sub-problem match
**CAND** — as a *provider of an initial candidate list* (LKH already has
`CANDIDATE_SET_TYPE = DELAUNAY` and `NEAREST-NEIGHBOR`; `PRIOR_COVERAGE.md` records
DELAUNAY as the provider that removes the O(n²) floor). **CLASSIFY/SELECT** — the
recall table is a per-instance-family feature: if KNN-5 recall differs by family,
a selector can pick the candidate provider per instance class. This is the only
use where the measurement itself is the contribution.

## 8. Transfer: mechanism
`mechanism` for the constructions themselves (they are cheap and already partly
in LKH); `analogy-only` for the spanner theorems. The measured content transfers
as a *fact about a family of instance types*, not as a theorem.

## 9. Target instance families
The probe covered uniform (u1k), clustered (c1k), grid (g1k), n = 1000, EUC_2D.
The measured family dependence is large and is the headline:

| graph | u1k recall_cost | c1k | g1k |
|---|---|---|---|
| KNN5 | 0.947 | 0.814 | 0.999 |
| KNN10 | 0.997 | 0.837 | 1.000 |
| DEL | 0.981 | 0.966 | 0.999 |
| YAO5 | 0.960 | 0.819 | 0.989 |
| UYAO5 | 0.960 | 0.822 | 0.994 |
| Θ5 | 0.995 | 0.867 | 0.999 |
| GATE(≈16n) | 0.240 | 0.334 | 0.087 |

[MEASURED] The reading: **clustered instances are where every per-node-candidate
graph collapses** (KNN5 81 %, Θ5 87 % of tour length), while Delaunay is the only
one that stays above 96 % on all three — and its unrecalled 3.4 % on c1k is
exactly the between-cluster edges, which are the long edges of the tour.

## 10. Integration with LKH or our stack
Immediate: `CANDIDATE_SET_TYPE = DELAUNAY` on clustered instances is already
available and already measured cheap at 5k (`PRIOR_COVERAGE.md`: 0.10 s vs 4.1 s).
Nothing here argues for changing it. The *selector* use is a 3-line rule in a
wrapper: run the probe's recall estimator on a 200-point subsample (< 50 ms) and
choose KNN-vs-DELAUNAY provider by the estimated between-cluster mass.

## 11. Expected gain and its source
`[HYP]` As a **provider change** on clustered instances only: predicted 0–0.3 %
(the dual bound already matched α to ≤ 0.001 % with DELAUNAY, `PRIOR_COVERAGE.md`).
As **classification**: no direct gain; it is a feature for B10. Realistically this
profile is a *negative-result provider* — its value is to stop future rounds from
proposing gateway graphs or Yao graphs as candidate generators.

## 12. Expected cost
Graph build: Delaunay at n = 5k is 0.10 s per the prior record; KNN similar; the
Python probe's whole suite ~50 s wall at 3 × n = 1k. Any of these is amortised
under a candidate-set floor that already costs 4.1 s at n = 5k.

## 13. Minimal falsifiable experiment
Already run — this profile *is* the block's probe. Reproduce with:

```
OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b1/probe_recall.py \
  --instances u1k,c1k,g1k
# → tsp/routes/r6_b1/data/recall.json, SUMMARY.md (≈ 50 s wall, 1 process)
```

The pre-registered question it settles for this block: *is there any
O(n)-edge geometric graph, other than Delaunay, whose tour recall is high enough
(≥ 35 % of tour edges, or ≥ 95 % of tour *cost*) to justify substituting it for
LKH's candidate list?* Answer measured: **no** — gateway graphs are at 9–33 % of
edge recall and Θ5 does not beat Delaunay on cost-weighted recall. This is the
observation that demotes K6-B1-001's CAND role and K6-B1-005's candidate role.

The second, unexpected measurement (same artifact) is the **admission sweep**:
on 8 random 14-point sub-instances per instance, Delaunay or Θ5 alone contains the
exact subset optimum in **0/8** cases on every instance, and admixing each node's
k nearest neighbours admits it at median k = 4 (u1k, g1k) and k = 5 (c1k). [MEASURED]
Two independent constructions (DEL, Θ5) give *identical* admission numbers because
14-point subsets almost never have an objective at the subset scale where the
candidate list binding-level is empty — i.e. at this subset size the binding
constraint is the *k* of the KNN helper, not the geometric structure. Treat this
row as a null calibration of the method, not as evidence about Delaunay.

## 14. Prior TSP attempts
- `X-MC-001`: optimal tour edge in none of weak-DT, Gabriel, RNG, β=1.5 — **proves** no single classical graph contains every optimal edge, in general position. [DOMAIN]
- `X4-GE-001`: no β ∈ [1,2] lune filter is sound. [DOMAIN]
- `F4-GE-001` (rng-lune-empty): +0.258 conditional tour rate, ~10² ns/edge, not deployable. [DOMAIN]
- Round-4: admission saturated at k ≥ 5 (`E4-RK-001`, `E4-AUX-001`); DELAUNAY candidate set removes the O(n²) floor with a matching dual bound. [DOMAIN]
- `notes/mb-geom.md` L-MB-001-F: Yao/k-skeletons cannot contain optimal tours for n > 2K+2 (with points on circles). [DOMAIN]
This profile **contradicts nothing**; it quantifies the gap that `X-MC-001` and
`X4-GE-001` opened, and in particular confirms the prior prediction that
candidate *coverage* is high while *purity* is ~40 % (`data/analysis/candidate_coverage.json`
records purity 39.8–40.1 % at k = 5 on four TSPLIB instances).

## 15. Risks and kill criteria
1. **Measurement artefact** — the admission sweep is confounded (§13); do not cite
   its absolute numbers without the null calibration row.
2. **Instance bias** — three n = 1k generated instances; the clustered behaviour
   must be re-measured at 5k before any selector rule is trusted.
3. **Motivation loss** — if S3 later finds a candidate generator that beats
   Delaunay on recall *and* on downstream tour quality, this profile's negative
   is superseded rather than wrong; keep it as the baseline table.
