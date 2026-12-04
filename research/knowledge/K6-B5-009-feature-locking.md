# K6-B5-009 — Feature-preserving simplification as a lock rule: which nodes may never be merged

- **Domain:** 3-D modelling / geometric processing (feature-preserving decimation; selective
  refinement)
- **Route:** B5
- **Owner:** b5-graphics
- **Date:** 2026-12-04
- **Status:** deep-dive (the 2-D broadcast construction and the seals are this route's derivation;
  `[MEASURED]` counts from the probe runs are in §2/§13)
- **Maturity:** production (in graphics: boundary / feature-locking in every decimator)
- **Modules:** `COMPRESS`, `DECOMP`
- **Scores:** gain=3 match=4 scope=4 overhead=1 difficulty=2 maturity=4 novelty=4 cheap=3 → priority=+15
  (3+4+4+4+4−1−2)
- **Sources:**
  - https://hhoppe.com/proj/pm/ — Hoppe, *Progressive meshes* (SIGGRAPH '96): abstract and the
    construction paper's goal "preserve not just the geometry … but … discrete and scalar
    appearance attributes", plus the author's point that later criteria (QEM) came after; the
    **edge-collapse / vertex-split** pair is the simplification primitive that a feature rule must
    veto.
  - https://en.wikipedia.org/wiki/Level_of_detail_(computer_graphics) — DLOD/CLOD distinction and
    the "objects are displayed with the minimum amount of detail required to satisfy the heuristic"
    formulation ("the LOD is chosen by a heuristic that judges how much detail is being lost").
  - https://en.wikipedia.org/wiki/Polygon_mesh — vertices/edges/faces: what a "boundary" is in a mesh.
  - https://en.wikipedia.org/wiki/Hausdorff_distance — "two sets are close if every point of either
    set is close to some point of the other": the metahierarchical model.

## 1. Origin problem and history

Every decimator that respects shape locks something: boundaries (boundary edges are never
collapsed, or are collapsed along the boundary), sharp edges (dihedral angle above a threshold),
and characterised features; because a naive collapse across a boundary or a crease visibly
destroys it. Progressive meshes were built to *preserve appearance attributes* [LIT via the author
page]. Rounds 1–5 of this programme locked edges by *frequency* (how often an edge appears in
good tours); this profile asks what geometry says instead.

## 2. Core mechanism and data structure

**The sharp lock (analogue of boundary/crease locking).** A tour is a closed polygonal curve
through its vertices; its *bend points* are the vertices at which the polyline turns sharply. A
"merge" of nodes removes bend points, so the feature rule is: *a node may not be merged if its tour
corner angle is below `θ`*. [MEASURED] at `θ = 130°` (one of four values swept during the run, so descriptive, not pre-registered) the counts
are 314 / 71 / 594 — 22.4 %, 7.1 %, 46.0 % of the nodes — on `fl1400` (n = 1400), `pr1002`
(n = 1002), `d1291` (n = 1291), read at the tour reference
(`tsp/routes/r4_ge/data/ref/fl1400.tour`, `data/raw/tsplib/tours/pr1002.tour`,
`data/raw/tsplib/tours/d1291.tour`). This is the intensity calibration a lock rule needs before it
is built: a 5 % lock (the §11 pre-registration; ~1/4 of the 22 % at 130° on `fl1400`) is calibrated for
the clustered instance and would lock nearly all of `d1291`'s corner nodes — reason enough for the
§15.2 stability kill criterion.

**The bake-cast (analogue of "boundary must keep its identity").** For a node `u`, look at the
angular gaps between the directions to `u`'s neighbours (its `k` nearest). A gap of more than
`π` means `u` is an **extreme point** of the point set — the 2-D analogue of a mesh boundary
vertex, which a decimator may never collapse along. [MEASURED] the counts are small as it should
be: `{>180°: 7, >270°: 1}` on `fl1400`, `{15, 0}` on `pr1002`, `{8, 1}` on `d1291`. The cheap
2-D feature is therefore *only* the angular gap, and a "convex corner" worth locking at a scale
between 0 and 180° must be defined relative to the tour (see §6).

**Seals (the interesting new object).** For a node `u`, a pair of neighbours `(a, b)` is
**sealed** iff the closed lens `B(a, |au|) ∩ B(b, |bu|)` (the RNG lens of `a` and `b`, evaluated
at the smaller of the two radii) contains no point other than `u`. A sealed pair marks a
*tour-corner-shaped* feature that the gate of K6-B5-001 would accept; it is the closest tour
analogue of "a boundary edge sees its two endpoints and nothing else". Seals are computed per
tour corner in `O(k)` with the `k`-NN angular order, so a full seal scan is `O(nk)` per tour. No
seal population was measured this block (the probe measured RNG-edge admission instead, 1 000/1 000
in K6-B5-003 §3); this is stated as a gap, not as a result.

## 3. Why it wins

Because it is size-independent and tour-independent in construction: the
lock is a function of the points and their near-neighbour graph; it cannot be over-fit to one
tour. And its cost is `O(n log n)` (a k-NN + angular sort), the same as the cheap features S1
already uses. This is the principled replacement for frequency-based locking that the brief asks
for.

## 4. Complexity

Angular sort per node `O(k log k)`; sharp lock `O(n)`; bake-cast `O(n log k)`; hierarchy
`O(n log n)`.

## 5. Implementations

The lock rules are new and were computed as a **post-probe diagnostic** with an inline snippet
(not saved as a script, because the block's single probe slot was spent on K6-B5-003/001); the
regeneration recipe is in `research/routes/B5/REPORT.md` §5 with the exact three tour paths and the
angle convention. A successor should commit the 30-line snippet before building on the numbers.
For the graphics-side implementations and licences (fetched):
`hhoppe/Mesh-processing-library` (Hoppe's PM code, MIT — licence text at
https://raw.githubusercontent.com/hhoppe/Mesh-processing-library/master/LICENSE, "MIT License,
Copyright (c) Microsoft Corporation"), `vcglib` (GPL-3.0,
https://raw.githubusercontent.com/cnr-isti-vclab/vcglib/main/LICENSE.txt), `libigl` (MPL-2.0,
https://github.com/libigl/libigl). None needed.

## 6. Preconditions and known limitations

Needs coordinates. On circle instances (`d1291`) nearly half the nodes are at a sharp corner — the
concept "sharp corner" is geometrically degenerate on a ring of points where every node sits on a
smooth curve: the tour *itself* is the curve, so **"corner" is defined relative to the tour and
thus tour-dependent**, which breaks the "tour-independent lock" promise. This is the central
limitation and is handled by making the rule *tour-conditional* (per-iteration), not static.

## 7. TSP sub-problem match

`COMPRESS`: it decides what may be merged. `DECOMP`: it decides what is its own block (a locked
node: `|B| = 1`, which `T5-A2-001` excludes; use locked *pairs* instead).

## 8. Transfer: `mechanism`

Comes across: the veto rule ("may not merge"). Not: the decimator (the PM/edge-collapse machinery
is closed, `E5-A8-002`); the loss (QEM) is refuted.

## 9. Target instance families

Grid and clustered (`fl1400`: 22 % sharp at 130°); circle (`d1291`: 46 %) — but see §6.

## 10. Integration with LKH or our stack

A `CONTIG` lock set (rows of a candidate-adsorption table): lock edges into forced constraints for
the `T5-A2-001` DP; interface = a forced-edge list, which the DP supports natively.

## 11. Expected gain and its source

[HYP] Locking the 5 % of nodes with the sharpest corners (lowest 5 % quantile of tour corner angle)
*and* their two tour edges as un-mergeable reduces `CONTIG` loss (mean over partitions, `k = 3`)
by 5–15 % vs frequency locking; falsified if < 2 %. Source of gain: prevents the partition
generator from cutting through a tour's local geometry that no good tour will move.

## 12. Expected cost

`O(n log n)` once per incumbent; re-evaluated per tour (θ changes).

## 13. Minimal falsifiable experiment

Not run this block (budget). Planned: on `fl1400` and `d1291`, `k = 3` partitions, lock vs
frequency lock vs no lock, `CONTIG` loss and S2/S1 gap; cost ≈ 20 CPU-min. The angle-count table
in §2 (three instances, `O(n log n)` each) is the only measurement produced.

## 14. Prior TSP attempts

Searched "lock", "forced", "frequency": `L5-A4-001` (forced-edge/ban certificates) is the nearest;
fre-quency locking is in Rounds 3–5 destroy/repair notes (`research/notes/r2-block-lns.md`).
No geometry-based lock. `E4-RE-001` shows "fixed-outside" windows are vacuous on LKH tours, a
warning: a lock that is *too strong* changes nothing.

## 15. Risks and kill criteria

1. Locking too many edges makes `CONTIG` infeasible (`T5-A2-001` needs `|B| ≥ 2` and free ports).
   Kill if the locked fraction exceeds 15 % of nodes.
2. The sharpness statistic is tour-dependent; if two incumbents at the same budget rank nodes
   differently by > 30 % (Kendall τ < 0.5), the lock is not stable → kill.
3. Tsplib large instances (`n ≥ 20 000`): an `O(n log n)` pass is fine, but the lock's effect may
   be below noise; kill if the `CONTIG` loss difference < 1 % at n = 4 461 (`fnl4461`).

## Cross-links

- Hypothesis: `H6-B5-001` (this is the (b)-part of the brief's question 1; its independent value
  is measured only after the partition part).
- `L5-A4-001`, `E4-RE-001`, `T5-A2-001`, `E5-AUX-001`, `X5-A3-002`.
- Graphics side: `K6-B5-008` (closed loss), `K6-B5-002` (the gate that the seal is a fragment of).
