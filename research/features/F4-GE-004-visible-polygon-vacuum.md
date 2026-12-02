# F4-GE-004 — Convex-hull visible-polygon vacuum (`vis_gap`) — FALSIFIED predictor

- **Name:** `vis_gap`, `vis_occ` (code: `features.py::visible`, `_chain_vac`)
- **Expression:** for pair {a,b}, rotate the convex-hull vertex list C so that it starts at
  the hull vertex nearest to a (with a substituted) and cut it again at the nearest
  occurrence of b; the interior vertices of the resulting chain C(a,b) (and, in the second
  orientation, C(b,a)) are the visible polygon; `vis_gap = min over the non-empty chains
  of the distance of a chain vertex to segment ab`; `vis_occ = 1[vis_gap > ε]`.
- **Meaning:** the Mehlhorn–Simon–Farber / visible-polygon criterion. For pairs whose
  convex-hull depth is `< hull_depth` it is *sound*: empty chain ⇒ Delaunay edge.
- **Computation:** O(#hull vertices) per pair; vectorised.
- **Conditions:** sound only for pairs with convex-hull depth below a chosen tolerance;
  a vertex *on* segment ab is not an occluder (zero-gap must be excluded).
- **Complexity:** O(h) per edge, h = hull size; 6–12 ms per 1k pairs.
- **Data source:** as F4-GE-001.
- **Predictive contribution:** **FALSIFIED** — conditional median +0.004, sign flips
  across instances; `vis_occ` = 1 for >96 % of candidate pairs (saturated). The
  containment test is sound but far from tight: FP rate 52–62 % on the DT/not-DT
  discrimination, 0 FN (Report R3).
- **Real solver contribution:** none measured; not a candidate filter (too loose).
- **Evidence grade:** FALSIFIED (E4-GE-002), soundness EMPIRICAL (0 counterexamples in
  ~25k DT edges).
