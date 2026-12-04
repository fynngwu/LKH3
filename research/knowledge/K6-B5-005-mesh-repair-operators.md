# K6-B5-005 — Mesh repair operators (boundary repair, self-intersection removal, non-manifold repair) read as first-class TSP objects

- **Domain:** 3-D modelling / geometric processing (mesh repair)
- **Route:** B5
- **Owner:** b5-graphics
- **Date:** 2026-12-04
- **Status:** profiled (one mechanism lifted to a nomination: the *diagnostic-first* discipline)
- **Maturity:** textbook (boundary / non-manifold notions); research-frontier (4-D meshes)
- **Modules:** `RESTORE`
- **Scores:** gain=3 match=3 scope=4 overhead=1 difficulty=3 maturity=2 novelty=3 cheap=3 → priority=+11
  (3+3+2+3+3−1−3)
- **Sources:**
  - https://en.wikipedia.org/wiki/Polygon_mesh — vertex / edge / face elements and the
    "manifold by construction?" question that a repair check must answer.
  - https://en.wikipedia.org/wiki/Progressive_meshes — the ecol/vsplit pair and the
    "two triangles removed by a collapse" bookkeeping that a repair operator must invert /
    keep consistent; supports §6's statement that the tour analogue of repair is on the **path**
    state, not on vertices.

## 1. Origin problem and history

Meshes from scanners, CAD and multi-resolution editing are *wrong*: holes, non-manifold
junctions, self-intersections, inverted normals. Repair tools either patch locally (fill a hole)
or take the global route: lift the mesh to 4-D so that *every* configuration — correct or not —
is a boundary of something, optimise vertex positions in the lift so that the result *is* a
boundary, and re-extract the surface [LIT-UNVERIFIED for the 4-D lifting theorem; not fetched].
What transfers to the TSP is not the lifting but the **discipline beneath it**: a defect is
neutralised iff an *exact, checkable* condition holds, and the repair operator is the smallest
change that makes the condition hold. The programme's recombination problems (invalid tours,
stale ports, broken contiguity after a block swap) are the same shape.

## 2. Core mechanism and data structure

For a tour-fragment state `D` (a set of path fragments, `2k` loose ends) the repair problem is
"add `k` arcs so that the result is one cycle". Three exact pieces, each already in the records,
composed here into one operator:

1. **Defect detection** (`O(n)`): a state is defective iff its edge set is not a single cycle,
   i.e. some fragment endpoint has degree 1. `tourio.tour_from_edges` returns `None` on a defect;
   that is the check.
2. **Neutrality condition** (the transferable form): a defect at fragments `A, B` with ends
   `(a0,a1)`, `(b0,b1)` is *neutral* iff the connecting arc never enters a region the incumbent
   already uses for `A`–`B`: "no alternating predecessor" — provable from the LP/LB structure
   (`L5-A3-002`, `T5-A7-001`), not optimised.
3. **Fill** = the exact port DP (`T5-A2-001`): over the blocks, the free-port pairing that
   minimises added cost; `O(2^k k² p²)`, feasible for `k ≤ 12`.

## ## 3. Why it wins

Repair beats prevention when defect **rate** is high but defect **structure** is local and known:
the programme's recombination produces exactly this (3–6 aligned regions, `E4-RE-002`). A
diagnostic-first pipeline costs one pass and avoids solving a problem that is not defective — the
same economics as a painter's "leave neutral geometry alone".

## 4. Complexity

Boundary extraction `O(n + m)`; the fill DP is the same class as the `CONTIG` DP (`O(2^k·k²·p²)`
for `k` holes, `p` port size `T5-A2-001`); non-manifold repair `O(n + m)` with a half-edge-like
adjacency. 4-D lifting is `O(n)` iterations of a sparse solve in the original.

## 5. Implementations

`MeshLab`/`vcglib` implements repair (GPL-3.0 licence text fetched:
https://raw.githubusercontent.com/cnr-isti-vclab/vcglib/main/LICENSE.txt); `libigl` (MPL-2.0,
https://github.com/libigl/libigl) has boundary-loop utilities. None vendored; none tour-aware.
[LIT] the GPL-3.0 licence text was read.

## 6. Preconditions and known limitations

The exact-condition theory is manifold-triangle oriented; TSP tours are 2-regular even graphs
(so every "hole" is a pair of path ends), which is *simpler*, and the programme's own
"RESTORE" literature (`L5-A3-001`, `T5-A7-001`) already gives the port algebra.

## 7. TSP sub-problem match

`RESTORE`: the operator that reconnects path fragments into a tour. The section on
"defect is neutral iff no alternating predecessor" is the only statement not already in the
records.

## 8. Transfer: `mechanism`

Mechanism: the "neutralise condition + exact fill". Whole: no (4-D lifting has no tour meaning).

## 9. Target instance families

Recombination output from any family; grid (many parallel defects) is the hard case.

## 10. Integration with LKH or our stack

A `RESTORE` helper in `tsp/mathtools/` used by a recombination loop; not a `SRC/` patch.

## 11. Expected gain and its source

[HYP] Defect-first restore improves recombination acceptance (moves kept per 1 000 trials) by
≥ 10 % on the plateau instances where `E4-RE-002` reports near-zero-cost copy swaps; no tour
quality claim. Falsified if acceptance rises < 3 %.

## 12. Expected cost

`O(n + m)` for diagnostics; the fill is the bottleneck only if `k > 8`.

## 13. Minimal falsifiable experiment

Not run this block (probe budget). Cheapest decisive test: take 10 pairs of same-budget tours on
`fl1400` and `d1291`, run the recombination + defect-first restore, control = plain copy
selection; count accepted improving moves. Cost ≈ 15 CPU-min.

## 14. Prior TSP attempts

Searched "repair", "restore", "hole": `L5-A3-001` (contiguity/lock), `T5-A7-001` (barriers),
`E4-RE-002` (repair paths). "LKH patching" (`research/notes/r2-block-lns.md`) is the nearest
destroy-and-repair work; no exact-condition repair formalisation.

## 15. Risks and kill criteria

1. Defects are rare after a good recombination → overhead with no repair. Kill if defect rate
   < 1 % on the sampled pairs.
2. The fill changes the block structure of `CONTIG` (it re-opens ports); kill if the repaired tour
   requires a re-partition at every step.
3. The 4-D lift's analogue ("optimise then re-extract") has no tour extraction step; do not
   build it. Kill the idea.

## Cross-links

- Hypothesis: none of its own (it is a component of `H6-B5-003`'s loop).
- `L5-A3-001`, `T5-A7-001`, `E4-RE-002`, `T5-A2-001`.
