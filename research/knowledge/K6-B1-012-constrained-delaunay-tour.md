# K6-B1-012 — Constrained Delaunay triangulation of the current tour (tour as break lines)

- **Domain:** computational geometry (constrained triangulations)
- **Route:** B1
- **Owner:** b1-geometry
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** textbook / production
- **Modules:** LOCAL, PERTURB, RESTORE
- **Scores:** gain=2 match=4 scope=3 overhead=2 difficulty=3 maturity=4 novelty=3 cheap=3 → priority=2+4+4+3+3−2−3=+11
- **Sources:**
  - https://en.wikipedia.org/wiki/Constrained_Delaunay_triangulation — definition (forces segments as edges; empty-circle property wherever a vertex is visible from the edge), O(n log n) algorithms, linear time for a simple polygon, applications: break lines, mesh conforming, Delaunay refinement.
  - https://en.wikipedia.org/wiki/Delaunay_triangulation — DT facts.

## 1. Origin problem and history
CDT exists because a terrain model that lets a triangulation edge cross a river is
wrong; the constraints (break lines) are exactly the segments the model must
respect. [LIT] The same requirement appears whenever a planar subdivision must
respect prescribed connectivity — mesh generation, GIS, and (our observation) a
tour.

## 2. Core mechanism and data structure
Input: points + non-crossing segments (the tour). Output: a triangulation of the
convex hull containing every tour edge, in which every unconstrained edge has a
witness circle whose interior visible vertices are blocked by a constraint. [LIT]

**TSP reading.** The tour, as a set of segments, is a planar straight-line graph
(a tour of a Euclidean point set does not have to be uncrossed *to be* a PSLG — but
the *optimal* tour is non-crossing, `L-MB-001-A`, so for the incumbent of any
solver worth using it is). So the CDT of (points, incumbent tour) exists and is
computable in O(n log n) from the DT plus constraint recovery.

The data structure a solver would use: the **dual of the CDT** = a triangulated
face-adjacency; tour edges are *separating* edges; the faces on each side are the
"inner" and "outer" neighbourhoods of each tour segment. Perturbations that flip two
adjacent tour edges correspond to constrained edges whose removal/enforcement
changes the dual structure locally.

## 3. Why it wins
The invariant is **blocking**: a CDT edge's emptiness is only required up to
constraints, so every tour edge acquires a *canonical witness region* — the pocket
between the tour and the next-nearest points. That region is exactly what an
LKH-style move must "un-consume" to improve. Locality (which moves can be
shortening moves for a given edge) becomes a question about the CDT's dual, not
about a global ranked candidate list.

## 4. Complexity
O(n log n) for the CDT from a DT [LIT]; the DT is 0.1 s at n = 5k (prior record).
Memory O(n). Rebuilding after a k-edge change costs O(k log n) with a constrained
insert/delete; without that support, rebuild is O(n log n) per move, which is the
constant that decides usability.

## 5. Implementations
- **CGAL triangulation packages**: the fetched package overview
  (`https://doc.cgal.org/latest/Manual/packages.html`) lists 2D triangulations, the
  triangulation data structure and 2D constrained Delaunay triangulations, with licences
  given per package (the dual GPL/LGPL scheme is described on the fetched
  `https://doc.cgal.org/latest/Manual/license.html`). The exact licence of the CDT package
  was not read in isolation here.
- **CDT library by Artem Ogre**: named as an external link by the fetched
  Constrained_Delaunay_triangulation page; **not visited**, so no licence claim is made.
- **scipy/Qhull** (BSD-style) can produce an unconstrained DT but not a CDT with dynamic
  constraint insertion; it is therefore insufficient for the per-move update in §4.

## 6. Preconditions and known limitations
- Coordinates required; grids degenerate (cocircular).
- **The CDT depends on the incumbent tour.** Two incumbents give different
  structures; nothing is amortised across restarts unless the tour is stable.
- For near-optimal tours, almost every tour edge is a Gabriel edge (`L-MB-001-B`),
  which means the CDT of the optimal tour is nearly the DT — so the structure is
  least informative exactly where the solver already is.
- Non-metric distances: CDT is defined for segments whose length is Euclidean.

## 7. TSP sub-problem match
**LOCAL**/PERTURB: the pocket structure around each tour edge is the arena for
2-opt/3-opt; **RESTORE**: after each pertubation, repair only the CDT around the
changed edges.

## 8. Transfer: mechanism
`mechanism`: the pocket/dual view. `whole` is wrong — a CDT is not a tour.

## 9. Target instance families
Clustered and boundary-rich (pockets exist); uniform (pockets are thin — limited);
grid (degenerate).

## 10. Integration with LKH or our stack
A wrapper that, per trial, identifies tour edges whose CDT pocket contains a point
pair with a shorter reconnection, and offers them to LKH as an `EXTRA_CANDIDATE_SET`.
Interface: `*.extra` candidate file.

## 11. Expected gain and its source
`[HYP]` Better *move proposal*: predicted 0–0.3 % at 60 s on c5k/m5k; falsified at
< 0.1 %. The failure mode is likely: LKH's α candidates already contain the pocket
endpoints of every short edge.

## 12. Expected cost
Per trial O(n log n) rebuild = 5× the per-trial cost target (8–13 ms at 2.4k from
Round 4) — **this is the decisive cost fact**: the rebuild cannot be per-trial. Only
the incremental version (O(k log n) per move) is affordable, and it needs the
constraint-maintaining structure.

## 13. Minimal falsifiable experiment
Instances: c5k, u5k. Measure (no LKH): on the 60 s incumbent, for each tour edge,
whether the free-port pair minimising the reconnection lies inside its CDT pocket;
compare with LKH's candidate list of that edge's endpoints. Pre-registered: **the
mechanism is only alive if ≥ 10 % of improving reconnections are outside both
endpoint candidate lists**; otherwise it is subsumed by α and dropped. Cost < 3
CPU-min.

## 14. Prior TSP attempts
None found ("constrained", "break line", "CDT" searched). Related: LKH's α
nearness is a per-edge candidate *score*, while the CDT pocket is a *region*; the
profile's test (§13) is precisely whether that difference is observable.

## 15. Risks and kill criteria
1. **Subsumed by α** — the §13 test.
2. **Per-trial rebuild too expensive** — only incremental support is viable.
3. **Optimal tours are Gabriel ⇒ CDT ≈ DT** — no extra structure near the endgame.
