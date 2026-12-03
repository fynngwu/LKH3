# A5 BRIEF — Multigrid / spectral decomposition of the residual error

**Question:** does the residual error of a local optimum have an identifiable
multi-scale structure, or is the multigrid analogy empty here?

**Read first:** the round brief's warning — a coarse 2-opt on contracted *fixed
paths* is usually the same operation as a fine 2-opt, so an apparent gain must be
attributed to search cost, candidate structure, or a genuinely different
neighbourhood. Do not assume a scale hierarchy exists.

**Mandatory next steps (all exact, n ≤ 10)**
1. Build the 2-scale census on 12–16 vertices as **several n≤10 instances**:
   3 clusters of 3–4 vertices each (clustered L1 and Euclidean integer
   matrices). For each instance enumerate *all* tours; classify each tour by
   (within-cluster order vector, between-cluster order vector) and compute the
   exact best-improvement available from: all 2-opt moves, all 3-opt moves, all
   "reorder clusters only" moves (fix each cluster's internal order, permute
   cluster order/directions), and all "reorder within one cluster only" moves.
   Report the four improvement potentials at the same incumbent, for incumbents
   that are LK-stable, 2-opt optimal, and random.
2. **Prediction test that can fail:** is the *remaining* improvement after a
   full 2-opt descent concentrated in the coarse (between-cluster) component
   more often than a matched random sample of tours with the same cost? Give a
   null model and a p-value; n≤10 gives exact distributions.
3. Spectral formalisation only if it earns its keep: build the geometric graph
   (kNN or Delaunay) on the instance, define the symmetric-difference vector
   `x = 1_{T} − 1_{T*}`, and test whether its energy `xᵀLx` predicts the scale of
   the needed repair better than edge count. State the graph, the inner product,
   and the projection explicitly. If the spectral quantity has no predictive
   value, record that as the result — that is a legitimate Q3 answer.
4. If high-frequency and low-frequency errors turn out to be separable, state a
   testable rule for *when* they are (instance family, n, density), not a
   universal claim.

**Deliverables:** `E5-A5-*` (the census tables; positive or negative),
`C5-A5-*` (the scale-separation conjecture, if the data support one),
`X5-A5-*` (a case where the coarse/fine decomposition gives no signal),
code in `tsp/routes/r5_a5/`. `REPORT.md` must state explicitly whether Q3 got a
positive, mixed, or negative answer.
