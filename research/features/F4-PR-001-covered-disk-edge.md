# F4-PR-001 — The diameter-disk ("covered") indicator

- **Feature ID:** F4-PR-001
- **Route:** R4-PR. **Date:** 2026-12-02. **Status:** measured; **do not use alone**
  as a candidate filter at n ≥ 150 (E4-PR-003).
- **Definition.** `covered(e) = 1` iff there is a third point `c` with
  `(a−c)·(b−c) < 0` for the endpoints `a, b` of `e` (Thales: some `c` sees the
  edge under an obtuse angle), i.e. the open disk with diameter `ab` is non-empty.
  `covered = 0` edges are the empty-disk edges (a superset of the Delaunay graph).
- **Computation.** `O(n²)` in a full sweep or `O(1)` per query with a
  disk-range index. Cost per edge: one comparison past a CGAL-style range
  search; the vectorised sweep here runs at ~5·10⁴ edges/s in numpy.
- **Evidence (exact, n = 8..14, 150 instances, E4-PR-002).** Covered edges carry
  **9.9 %** of the optimal-tour mass (26.7 % of edges); per family 0.0 %
  (regular n-gon, vacuous — no point is ever inside such a disk in convex
  position), 6.1 % (lattice), 8.5 % (uniform), 16.8 % (clustered), 19.7 %
  (Gaussian mixture). At n = 500–1000 (E4-PR-003) adding a `−0.2·covered` term to
  an NN-normalised candidate score moves 5-NN recall from 0.976 to 0.983 on
  att532 and by 0.0 on a280.
- **Why it was promising.** It is the standard "PIT"/empty-disk pruned candidate
  construction, it is cheap and geometric, and the RankOrder of families
  (convex ≪ lattice < uniform < clustered) matches the concentration `C` of their
  optima (`r = 0.972` on 5 family means).
- **Why it fails as a filter.** Optimal tours use covered edges on *every*
  process except convex position, and the failure is concentrated on the hard
  families. Any pruning rule built on it must be a *penalty* inside a score, not
  a rejection.
- **Do not use** it as a "prove-not-in-tour" predicate.
