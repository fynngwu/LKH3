# F4-DU-001 — Candidate dad–target margin and distance rank under α prices

- **Feature ID:** F4-DU-001
- **Route:** R4-DU. **Date:** 2026-12-02. **Status:** measured, effect size
  small; recommend **against** a solver test alone (see Evidence).
- **Definition.** For a node `i` and a candidate `j ≠ Dad(i)` in the k-NN pool,
  let `r_{d} = c_{i,Dad(i)} + π_i + π_{Dad(i)}` be the transformed cost of the
  dad edge and `r_{ij}` the transformed cost of the pair.  The two features are
  `margin_dad = r_{ij} − r_d` (≈ α at π = 0 with `Dad` taken as the path max,
  i.e. LKH's own recurrence shape, F4-DU-002 generalises it) and
  `nn_rank` = the rank of `j` in `i`'s 8-NN list (integer 1..8).
- **Computation.** `O(nk)` with the 1-tree `Dad` (no n² α table, no path-max
  query).  Requires the 1-tree + π (the ascent) — i.e. it is **not** cheaper than
  LKH's own α, only cheaper than a n² path-maximum sweep.
- **Evidence.** E4-DU-001: `Distance rank` reproduces LKH's k=8 membership with
  recall 0.941 [0.930, 0.953]; adding the dual (textbook α at LKH's π, recall
  0.890) *hurts*; `margin_dad` was not shown to add anything over `nn_rank` on
  the pool, and the ≤ 6 % list difference bounds any possible gain.
- **Why keep it** — the *diagnostic* value: `margin_dad − nn_rank` separates
  "the dual disagrees with distance" pairs, which is where LKH's list deviates
  from the ball (26 % of d1291's entries).  Use it as a probe for the one open
  question in E4-DU-001, not as a solver feature.
- **Do not use** pooled Spearman/Kendall against distance as an evaluation:
  α is anti-correlated with distance by construction (L4-DU-001); the metric must
  be top-k membership.
