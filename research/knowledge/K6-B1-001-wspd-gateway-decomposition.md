# K6-B1-001 — Well-separated pair decomposition (fair split tree + one-gateway-per-pair graph)

- **Domain:** computational geometry (decomposition of a point set's complete distance graph)
- **Route:** B1
- **Owner:** b1-geometry
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** textbook
- **Modules:** DECOMP, CAND
- **Scores:** gain=4 match=5 scope=4 overhead=2 difficulty=3 maturity=4 novelty=4 cheap=4 → priority=4+5+4+4+4−2−3=+16
- **Sources:**
  - https://en.wikipedia.org/wiki/Well-separated_pair_decomposition — definition (separation factor s, radius ρ, distance ≥ sρ), split tree, O(s^d n) pairs in O(n log n), one edge per pair giving a spanner.
  - https://en.wikipedia.org/wiki/Geometric_spanner — WSPD-spanner: linear edge count from a linear number of pairs, arbitrary stretch t by choosing s.
  - Local: `tsp/routes/r6_b1/probe_recall.py` (b1-geometry, this session) — measured gateway graphs on 3 dev instances.

## 1. Origin problem and history
The WSPD was introduced to answer *all-k-nearest-neighbours*, *all-smallest-circles*,
*MST* and closest-pair queries on n points in O(n) space instead of O(n²). [LIT]
It replaced the O(n²) distance matrix as the object an approximation algorithm
iterates over: any algorithm that would loop over all pairs can loop over WSPD
pairs instead and touch O(1) representatives per pair, losing a factor that is a
function of s only. [LIT] In this programme it is the only geometric construction
found that makes a *complete* distance relation explicit in O(n) space, which is
exactly what a tour-merging or arena-limited local search needs. [HYP]

## 2. Core mechanism and data structure
Two objects.

**(a) The fair split tree.** A binary tree over the point indices; each node u
stores the axis-aligned bounding box B(u) of its points and a child split. The
split cuts B(u) at the middle of its **longest side**; if the cut leaves all
points on one side, slide it to the nearest point so that both children are
non-empty (this is the "fair" condition; the same sliding-midpoint discipline is
what keeps k-d trees from degenerating on clustered data [LIT]). Leaves hold ≤ b
points (b = 8 used in the probe).

**(b) FindPairs(u,v).** Recursion over two nodes that are not ancestor-related:

```
find(u,v):
   if gap(B(u),B(v)) >= s * max(rad(B(u)), rad(B(v))):  emit (u,v); return
   if u is leaf and v is leaf:                           emit (u,v); return
   if rad(u) >= rad(v): find(u.left,v); find(u.right,v)
   else:                find(u,v.left); find(u,v.right)
```

An emitted pair (A,B) is a *witness*: every pair (p,q) ∈ A×B has
d(p,q) ∈ [ρ_low, ρ_high] with ρ_high/ρ_low ≤ 1 + 2/s, and every unordered pair of
points appears in **exactly one** emitted pair — that is the WSPD invariant. [LIT]

**(c) The gateway graph** (the transferable mechanism). Keep one *edge* per
emitted pair: the bichromatic closest pair of (A,B), i.e. argmin over p∈A,q∈B.
At most s^d·n pairs exist, so at most that many edges; and the resulting graph is
a t-spanner for t controlled by s. [LIT] **This is the part that matters for
TSP:** the graph has O(n) edges, contains a path of length ≤ t·d(p,q) between
*any* two points, and its edges are chosen by a *complete* global criterion, not by
a per-node ranking. A per-node candidate list can never see the "this pair of
points is the closest interior two points of these two regions" relation; the
gateway graph can. [HYP]

For the TSP one should prefer **(b') the pair itself as a merge instruction**, not
just its gateway edge: the WSPD hierarchy *is* a nested clustering of the point
set, and each emitted pair says "these two clusters are closest, one tour edge
must cross between them and its length is pinned within [1/(1+2/s)]". A
contraction-style tour merge over WSPD pairs is a decomposition that is
geometrically defined, hierarchically consistent, and has no free parameter except
s. [HYP]

## 3. Why it wins
The invariant is *pair coverage with bounded aspect ratio*: every pair is covered
once, and covered pairs are "fat enough apart" that a single representative is
within (1+2/s) of every point in the pair. The redundancy removed is the O(n²)
matrix: a decision that needed all distances now needs one distance per pair.
The decision made once instead of many times is the *stretch certification* — a
spanner's guarantee holds for all pairs simultaneously, so a local search confined
to the gateway graph knows a global bound on what it cannot see, which no
per-node k-nearest list gives. [LIT]

## 4. Complexity
Fair split tree O(n log n) construction [LIT]; O(n) space for the tree. WSPD size
O(s^d n) [LIT]; in 2-D with s ≈ 2 the constant is small but not 1 — the probe's
own gateway counts came out *below* 3n and *above* 9n depending on the requested
target, which shows the s ↔ size relation is steep (see §13 and §15). Building the
gateway edges costs O(|A|·|B|) per pair if done naively; the probe's per-pair cost
was a full cross product on boxes of ≤ 8 points because trajectory-based range
search was not implemented. A correct implementation uses range searching inside
the boxes and is O(n log n + k) for k pairs. [LIT-UNVERIFIED] (that the
trajectory-based version attains this constant has not been read in a source here.)

Memory on this host (arithmetic, not measured): tree ≈ n × (2 doubles + 2 ints) ≈ 3 MB at n = 50k; pairs at s
chosen for 9n ≈ 450k pairs × (2 ints) ≈ 3.6 MB. No n×n array anywhere. This is
the only technique in the B1 inventory whose memory is O(n) by construction rather
than by luck.

## 5. Implementations
- **Qhull** (the convex-hull engine scipy's `Delaunay` calls; not used for WSPD but used for
  the DT comparisons in K6-B1-004): fetched `https://raw.githubusercontent.com/qhull/qhull/master/COPYING.txt`,
  which grants free copy/modify/redistribute subject to keeping notices, distributing the
  text, marking modifications and *not* renaming the original as Qhull — a permissive,
  BSD-style, non-curated licence (the file itself does not name a standard licence string,
  so this profile does not call it "BSD-3").
- **SciPy**: fetched `https://raw.githubusercontent.com/scipy/scipy/main/LICENSE.txt` — a
  3-clause BSD-style text (copyright Enthought/SciPy Developers). Used only in the probe.
- **CGAL WSPD**: the package overview page fetched this session
  (`https://doc.cgal.org/latest/Manual/packages.html`) was searched for a well-separated-pair
  package; **none was listed**. So: searched, no authoritative CGAL WSPD package retrieved.
- **Original paper (Callahan–Kosaraju)**: attempted four hosts
  (`sarielhp.org/p/97/ckspdcs/slides/read-wspd.pdf`, `users.cs.duke.edu/~pankaj/publications/papers/spd.pdf`,
  a 2023 Wayback snapshot of `cs.duke.edu/.../spd-tr.pdf`, and the Wikipedia article
  "Space efficient well-separated pair decomposition" which does not exist); all 404.
  **No authoritative source retrieved** — the definition used is the fetched
  Well-separated_pair_decomposition page, which cites the original but was not itself read.
- This repo: `tsp/routes/r6_b1/probe_recall.py` contains a self-contained fair-split + find
  + gateway implementation (~120 lines) that ran at n = 1000 in about a second.

## 6. Preconditions and known limitations
- **Metric and coordinates required.** WSPD is defined on points in ℝ^d with a
  Euclidean (or at least box-compatible) distance. On an EXPLICIT matrix instance
  there are no coordinates, and on GEO/ATT/CEIL instances the graph's guarantees
  are stated for the Euclidean metric, not the instance's rounding. [LIT]
- **Separation improves with dimension but 2-D is the best case** — fine for
  TSPLIB EUC_2D, useless for a general symmetric matrix.
- **The spanner property is about *paths*, not about *tours*.** Nothing in the
  definition constrains the Hamiltonian-cycle content of the graph. The probe
  measured exactly this gap: at ~3n edges the gateway graph held 15–21 % of the
  optimal tour's edges (u1k 0.215, c1k 0.205, g1k 0.097 — [MEASURED]).
- Clustered data can make the fair-split slide degenerate; the slide rule above
  prevents it but the resulting tree is not balanced in size, only in fatness.

## 7. TSP sub-problem match
**DECOMP** — the WSPD hierarchy is a nested 2-way geometric clustering at every
scale (a "merge tree" of the point set) with a guaranteed aspect ratio per level.
**CAND** — the gateway graph is a candidate graph with a *stretch* guarantee
rather than a *recall* guarantee. Which of the two roles it plays determines
whether the probe's recall numbers matter: for DECOMP they are irrelevant, for CAND
they are decisive and negative.

## 8. Transfer: mechanism only
`whole` is wrong: no TSP algorithm reads a gateway graph as a tour. `mechanism`
survives in two forms: (i) the *nested clustering* as a tour-merge schedule, and
(ii) the *pair-as-witness* restriction on which merges are admissible. What does
not survive: the stretch guarantee, which says nothing about optimal tours.

## 9. Target instance families
Uniform and clustered EUC_2D at 1k–50k (the sweep is O(n log n) and the tree is
O(n) memory); grid instances are degenerate for the fair split (ties everywhere on
the longest side) and need the slide rule tested explicitly; multi-scale/mixed
instances are the *reason* to use it — a fixed k cannot be right at every scale
when the point set has five scales. [HYP]

## 10. Integration with LKH or our stack
Three interfaces, in increasing intrusiveness:
1. **Tour-file preprocessing** (acceptable to LKH): emit a *merge schedule* of
   cluster pairs; the wrapper runs LKH on each cluster and merges in
   schedule order with IPT (LKH's own merging). Interface: `*.clusters` file.
2. **LIN/SUBSOLVE/ARENA restriction**: LKH-3 allows patching; a WSPD pair gives a
   "go here now" edge between two arenas. Interface: a per-trial extra-candidate
   file, `EXTRA_CANDIDATE_SET_TYPE` (already parameterised by LKH) fed with the
   gateway edges of the *current trial's* nearby pairs.
3. **DECOMP/HiGHS-style component decomposition** with cut generation between
   WSPD regions. Interface: LP with WSPD-crossing cuts — belongs to B3's space.

## 11. Expected gain and its source
`[HYP]` As **DECOMP**: the source of gain is fewer trials wasted on re-deriving the
same global structure; predicted 0.3–1.5 % tour-length gain at 60 s on
5k–20k clustered/mixed instances, falsified if < 0.1 % on u5k and c5k. As
**CAND**: predicted *no* gain, and the probe already shows why (≈20 % edge
recall) — do not spend CPU there.

## 12. Expected cost
Python fair-split + find at n = 1000 took ~1 s wall inside the probe including all
other graphs [MEASURED]; scaled as n log n this is ≲ 60 s at n = 50k in Python, and
should be ≲ 1 s in C (extrapolation, not measured). Memory O(n). Amortised: yes, built once per instance, reused
by every trial.

## 13. Minimal falsifiable experiment
Instances (dev only): **u5k, c5k** (+ one S1-chosen clustered/mixed dev instance; `m5k` is val). Control: LKH with the same trial budget
and no WSPD schedule.
- E1 (structure, cheap): measure, on the LKH incumbent tour after 10 s, the
  fraction of tour edges that coincide with a WSPD gateway edge at s = 2 — this is
  the probe's number at 5× the size. Pre-registered: if the fraction is < 0.35 the
  CAND role is dead and only DECOMP is tested.
- E2 (DECOMP): 16 WSPD clusters of 250 points each, LKH 5 s per cluster, IPT merge
  in tree order vs. plain LKH 80 s + 5 s. Pre-registered success: any of the three
  instances improves by ≥ 0.3 % with the same total wall time; failure: all three
  within ±0.1 %.
- Artifact path: `tsp/routes/r6_b1/exp_wspd_decomp/`.
- Cost estimate: ~25 CPU-minutes, < 300 MB.

## 14. Prior TSP attempts
Round-4 `CANDIDATE_SET_TYPE=DELAUNAY` (removes the O(n²) candidate floor) is the
nearest prior use of a geometric decomposition inside LKH, and it is a *candidate
generator*, not a decomposition; DELAUNAY does not bound boundary size. Searched
the programme's notes for "well-separated", "WSPD", "spanner", "gateway"; found
none outside `notes/mb-geom.md` §L-MB-001-F (which only observes that Yao/k-skeletons
cannot contain optimal tours for n > 2K+2). [DOMAIN] The DECOMP role is not covered
by any Rounds 1–5 record. Round-4's measured hierarchical decomposition negative
(`PRIOR_COVERAGE.md` §0.7 "hierarchical decomposition boundary cycles") is
mechanism-different: those boundaries were cut by a *partition* with no bound on
the cut; the WSPD boundary is a separation *certificate* with a width bound.

## 15. Risks and kill criteria
1. **The s↔size cliff** — the probe's bisection on s produced either ~0.45n or
   ~16n edges at the same n, never 9n (u1k, g1k). If no s yields a usable size
   band, the pair-as-merge-instruction idea has no operating point. Stop if the
   size at the s needed for separation exceeds 10n on two instances.
2. **The clustering is geometric, not TSP-structural** — clusters can be
   unconditionally *not* separated in the optimal tour (a tour wanders between four
   nearby blobs). Detectable in E1: if gateway edges have tour-rate no better than
   random edges of the same length, stop.
3. **Overhead at 50k** — if building the WSPD costs more than 2 % of a 300 s budget,
   it cannot pay for itself in a single trial window.
