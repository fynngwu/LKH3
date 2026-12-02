# F4-GE-001 — RNG-lune emptiness (β=2, double-disk convention)

- **Name:** `lune2` (code: `features.py::_lune_closed(beta=2)`, edge value = 1 iff both endpoint views are lune-empty)
- **Expression:** `lune2(p,q) = 1[ L_2(p,q) ∩ X = {p,q} ]`, `L_2(p,q) = B(p,2|pq|) ∩ B(q,2|pq|)`
  (D4-GE-001). Equivalent: `rad(p,q) > 2|pq|` where `rad` is the largest circumradius over triangles `p q x`.
- **Meaning:** the classic *relative neighbourhood graph* test: no third point is within both
  the disks of radius `2|pq|`. Geometric "this edge is a relative neighbour".
- **Computation:** two dot-product inequalities per third point; `O(deg²)` with the 10-NN
  list (the lens lies inside `B(p,2|pq|)`, so the 10-NN list contains the blocking witnesses
  empirically; ~0.3 ms/edge unvectorised, vectorised over 2048-point blocks).
- **Conditions:** distinct positions; float plane geometry; `β=2` family, **not** the
  D-MB-001 centre-moving family.
- **Complexity:** cheap, one pass over neighbours; no precomputation beyond kNN / DT.
- **Data source:** TSPLIB EUC_2D dev instances + reference tours (pr1002, d1291 optimal;
  nrw1379, fl1400, d1655, pr2392 LKH 20 s; u1k, c1k, g1k generated + LKH).
- **Predictive contribution:** largest *conditional* (α-decile) signal among all geometric
  features: median +0.258 tour-rate difference between upper and lower halves, positive on
  9/9 instances; rank-band AUC 0.57–0.93 (E4-GE-002). Unconditional AUC 0.86–0.90 — mostly
  length.
- **Real solver contribution:** untested. Candidate role: tie-break inside the last two
  slots of LKH's α-ordered candidate list, or a bounded admission rule.
- **Evidence grade:** EMPIRICAL (E4-GE-002), non-sound (X4-GE-001).
