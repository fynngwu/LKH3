# E4-DU-003 — Restricted α on a k-NN subgraph: subgraph duals are a different programme

- **Type:** Empirical Finding (with a proved structural part)
- **Route:** R4-DU
- **Owner:** du lab
- **Date:** 2026-12-02
- **Status:** numerically-supported (EMPIRICAL); the structural part is PROVEN
- **Strength:** numerical + proof
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** [L4-DU-001](../lemmas/L4-DU-001-alpha-is-leaf-of-tree-not-length.md),
  [T4-DU-001](../theorems/T4-DU-001-alpha-ordering-family.md),
  [E4-DU-001](E4-DU-001-cheap-dual-proxies-do-not-reproduce-lkh-candidates.md).

## Statement

**Setup.** Estimate α only on the pairs of the symmetric k-NN graph `U`
(k = 8): compute the holding-forest α of the subgraph at LKH's π (one O(nk)
Prim pass + O(nk log n) path-maximum queries) and take the top-k per node.
Pool = `U`; the reference is LKH's own k = 8 candidate list (E4-DU-001).

1. **Structural (PROVEN, T4-DU-001 (3)).** The subgraph dual solves a different
   programme: `b^π_U(i,j) ≤ b^π_{K_n}(i,j)`, so
   `α_U(i,j) = r_{ij} − b_U ≥ α_{K_n}(i,j)` **pointwise**, with strict
   inequality whenever the heavier path edge is outside `U`.  `α_U` is an α of
   the restricted instance (pairs outside `U` simply do not exist); it is **not**
   a valid α for the full instance and cannot certify exclusion (cf.
   [X-ME-002](../../counterexamples/X-ME-002-joint-forcing-boundary-witnesses.md),
   which shows the analogous failure for a restricted candidate graph).
2. **Connectivity.** The Prim pass over the symmetrised 8-NN graph reaches all
   vertices on 0 of 7 dev instances (the underlying neighbour graph is
   *undirected* k-NN, disconnected by construction in the tail), and the
   fraction of pool pairs that have a path in `U` is 0.878–0.995, so 0.5–12 %
   of the pool has no subgraph α at all and needs a fallback.
3. **Empirical.** Top-k membership recall against LKH's list: **0.849**
   [0.820, 0.877] — the *worst* of all evaluated rules, below plain distance
   (0.941) and below full-graph α at LKH's π (0.890).  Precision 0.766.
   Per instance: pr1002 0.800, d1291 0.900, nrw1379 0.888, fl1400 0.863,
   d1655 0.879, pr2392 0.818, eil51 0.797.

**Conclusion.** For reproducing what LKH keeps, restricted α is strictly
dominated by a free distance rule; it is *not* a cheaper α.  The only regime in
which `α_U` could matter is one where the *interaction* between pairs (rather
than membership) decides, which this measurement does not test.

## Assumptions

Same as E4-DU-001: dev instances, k = 8, LKH-provided π, LKH's own candidate
file as ground truth, single-threaded numpy timing on a shared host.

## Motivation

The Lead's question (a): "compute α only for candidates that survive a cheap
geometric filter (quadrant ∪ k-NN), i.e. an ascent over an `O(nk)` subgraph".
The answer has to separate two claims: (i) does the subgraph α reproduce the
full α's ordering (no, and by construction — item 1), and (ii) does it matter for
candidate membership (no — item 3).

## Numbers

`tsp/routes/r4_du/exp_proxy.py` (`P1_knn_sub`), results
`tsp/routes/r4_du/data/proxy_results_dev.json`; connected flag and
`frac_pairs_path` per instance in the same file.

## Status

EMPIRICAL, part PROVEN.

## Open Questions

Does `α_U` correlate *better* with the optimal tour's edges than `α_{K_n}`?
(That would be an independent reason to compute it; testable against the
reference-tour edges of E4-GE-002's label set.)
