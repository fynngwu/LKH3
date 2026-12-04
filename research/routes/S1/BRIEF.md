# S1 — route brief (Round 6): TSP instance-structure knowledge base

**Read first:** `AGENTS.md` → `research/ROUND6_CHARTER.md` →
`research/domains/PRIOR_COVERAGE.md` → `research/RESEARCH_STATE_ROUND6.md` →
`research/templates/DOMAIN_REPORT.md`.

**Write scope:** `research/features/` (new `F6-S1-*` records and
`TAXONOMY_ROUND6.md`, `TABLE_ROUND6.md`), `tsp/features/`,
`research/routes/S1/`, `research/knowledge/INDEX.md` (append only, `F6-S1` rows
belong in `research/features/` not the K index). Do not commit.

## Goal

Turn "instance structure" from a slogan into a measured, reproducible object:
a taxonomy of structure classes, a feature extractor, and a feature table that a
successor can query without re-deriving anything.

## Deliverables

1. `tsp/features/extract.py` — one function per feature, a `FEATURES` registry
   with `name → (callable, cost_class, needs_coordinates)`, a CLI
   (`python -m tsp.features.extract --tsp <path> --out <json>`), and a
   `--selftest` that checks each feature against a hand-computed fixture (a
   unit square, a 3×3 grid, two far clusters, a ring). Cost classes: `A` =
   O(n log n) and < 0.1 s at n=10k, `B` = O(n log n) but seconds, `C` = O(n k)
   with k ≈ 32, `D` = anything heavier (must be optional).
2. `tsp/features/synth.py` — generators with **frozen seeds** for the families
   below; deterministic; writes TSPLIB-format files; a `--manifest` that records
   generator version, seed, n and parameters. Families: uniform, clustered
   (Gaussian, k clusters), grid (with and without holes), mixed/multi-scale,
   ring/annulus, two-far-clusters, elongated strip, boundary-rich (points on a
   square boundary plus interior), hierarchical (clusters of clusters),
   narrow-corridor (two blobs joined by a thin bridge), and one
   "grid-chain" family matching `T5-AUX-001` (known product structure).
3. `research/features/TAXONOMY_ROUND6.md` — the structure classes with:
   definition, generator parameters, which harness instances fall in it, which
   feature separates it from its neighbours, and which solver modules it is
   expected to stress. A class may overlap another (the user's spec allows
   non-exclusive classes) but the *separating feature* must be named.
4. `research/features/F6-S1-NNN-*.md` — records: one per feature *family*
   (definition + measured distribution + cost), not one per scalar. Expect 8–12.
5. `research/features/TABLE_ROUND6.md` — the measured table: 111 TSPLIB
   instances + the 23 harness suite instances + ≥10 synthetic families × 3
   seeds. One row per instance, one column per feature, plus a summary by class.
   Include the command that regenerates it and the artifact path.
6. `research/routes/S1/REPORT.md` + `HANDOFF.md`.

## Feature groups (the user's spec, translated)

**Geometry:** n; distance type; NN-distance distribution (mean, cv, p1, p99,
ratio p99/p1); local density via kNN radius (k=8) and its variation; bounding-box
aspect ratio; convex-hull fraction; hole count and size (α-shape or grid-based
occupancy at a fixed resolution); uniformity statistic (e.g. discrepancy against
a Poisson process, or Ripley's K at two radii); grid-strength (fraction of NN
distances within ε of the modal spacing).

**Graph:** MST edge-length distribution (mean, cv, max/median); kNN-graph
connectivity (is it connected at k=5, 10?); clustering coefficient; community
modularity at the best resolution; cut structure (min bisection estimate, or
normalised-cut value at k=2); candidate-edge length distribution at k=10.

**Multi-scale:** cluster counts at 3–5 resolutions (single-linkage merge tree
heights, or 0-dim persistence — coordinate with B11, do not re-derive the
theory); hierarchy depth; local-vs-global density contrast.

**Solver-process features:** *design only, no runs.* Write the specification
(initial-solution quality, improvement rate, local-optimum diversity, common
edges among good solutions, recovery after perturbation, per-operation yield)
and the protocol under which a later block may measure them. Do not run LKH.

## Hard constraints

- Memory is the binding constraint: **never materialise an n×n matrix for
  n > 5000.** Use `scipy.spatial.cKDTree` and chunked queries. `n=50000` must
  work in < 2 GB.
- Single process, `OMP_NUM_THREADS=1`. Total compute budget for the whole route:
  ~30 CPU-minutes. The 111-instance table is the priority; the synthetic sweep
  second.
- TSPLIB structural analysis is allowed for taxonomy and generator design. You
  must **not** fit any predictive model on the frozen test instances
  (`brd14051, u10k, c10k, g10k, m10k, u50k`) and must not use reference optima
  or optimal tours as features or labels. State this in the report.
- Every number in `TABLE_ROUND6.md` must be regenerable by one named command;
  put the raw JSON under `research/routes/S1/data/` (git-ignored).
- Tag claims `[LIT]` / `[HYP]` / `[MEASURED]` as in the charter.

## The question the Lead actually needs answered

> Do the harness's `uniform / clustered / grid / mixed` families separate on
> cheap (class A) features, and is there a structure class present in TSPLIB but
> absent from the suite?

Answer it in `TAXONOMY_ROUND6.md` §"Separability", with the separating features
and a confusion table. If they do **not** separate, that is a finding and it
changes the specialist-library plan — say so plainly.
