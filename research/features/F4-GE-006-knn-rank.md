# F4-GE-006 — Symmetric kNN rank (rank of one endpoint at the other)

- **Name:** `knn_rank_min`, `knn_rank_max` (code: `make_dataset.py::candidate_pairs` + `features.py`)
- **Expression:** `r(p,q) = #{x : |px| < |pq|}` (ties by id); `knn_rank_min = min(r(p,q), r(q,p))`,
  `knn_rank_max = max(...)`; capped at 30 in the data (sentinel 31 = not a 10-NN edge).
- **Meaning:** the nearest-neighbour rank of the edge — LKH's quadrant step is built on
  `k`-NN ranks, so this duplicates the information LKH already uses.
- **Computation:** exact kNN (per point, `O(n²)` naive; scipy cKDTree available).
- **Conditions:** float distances; ties on the lattice (g1k) broken arbitrarily.
- **Complexity:** O(n²) naive / O(n k log n) with a kd-tree.
- **Data source:** as F4-GE-001.
- **Predictive contribution:** the single strongest unconditional separator (AUC 0.94–0.95
  inverted: rank 1 ⇒ tour edge with probability 0.84–0.94). Within rank band 1–2, 84–94 %
  of candidate edges are tour edges (L4-GE-001 : no constant-rank filter is sound).
- **Real solver contribution:** the baseline the geometry must beat; it does not.
- **Evidence grade:** EMPIRICAL (E4-GE-002, L4-GE-001).
