# B5 — route brief (Round 6, CDM)

**Read first, in this order:** `AGENTS.md` → `research/ROUND6_CHARTER.md` →
`research/domains/PRIOR_COVERAGE.md` → `research/RESEARCH_STATE_ROUND6.md` →
`research/templates/{TECHNIQUE_PROFILE,DOMAIN_REPORT,TRANSFER_HYPOTHESIS}.md`.

**Write scope:** `research/domains/B5-*.md`,
`research/knowledge/K6-B5-*.md`, `research/hypotheses/H6-B5-*.md`,
`research/routes/B5/`, `tsp/routes/r6_b5/`. Nothing else. Do not commit.

**Deliverables:** (1) domain report 150–300 lines; (2) 10–14 technique profiles,
all 15 sections, ≥4 deep dives; (3) 2–3 transfer hypotheses; (4) `REPORT.md` +
`HANDOFF.md`; (5) append your rows to `research/knowledge/INDEX.md` and
`research/hypotheses/INDEX.md`.

**Domain:** 3-D modelling, computer graphics and geometric processing

## Seeds (not a ceiling — add what you find)

- Quadric error metrics, edge collapse, half-edge collapse, vertex clustering, vertex welding
- Mesh simplification (Garland–Heckbert), feature-preserving decimation, boundary-constrained simplification
- Progressive meshes, vertex splits, selective refinement, view-dependent LOD
- Mesh segmentation: normalized cuts, shape diameter function, random-walk segmentation, hierarchical segmentation, variational segmentation
- Mesh parameterization: LSCM, ABF, conformal, distortion metrics
- Remeshing: isotropic remeshing, edge flips, tangential relaxation, CVT/Voronoi relaxation
- Geometric compression: Edgebreaker, progressive geometry compression, connectivity coding
- Bounding volume hierarchies: SAH build, BVH traversal, spatial splits
- Point-cloud registration: ICP, its convergence basin, feature-based alignment, RANSAC alignment
- Shape analysis: heat kernel signature, wave kernel, spectral shape descriptors
- Surface reconstruction: Poisson, ball-pivoting, alpha-shape reconstruction
- Mesh repair: hole filling, self-intersection removal, non-manifold repair

## Questions that must be answered somewhere in your report

1. Round 5 closed QEM as a *loss algebra* and progressive-mesh *split* as a tour operator (`E5-A8-001`, `E5-A8-002`). What remains genuinely open: (a) segmentation as a **global partition generator** for `CONTIG`, (b) **feature-preserving simplification** as a rule for *which nodes must never be merged*, (c) BVH as a candidate index with guaranteed recall, (d) registration/alignment as a recombination primitive. Take a position on each.
2. Is there a TSP quantity that behaves like *curvature* or *shape diameter*, i.e. a local geometric signature that identifies a node that must keep its own identity in any near-optimal tour?
3. ICP aligns two point sets by alternating correspondence and transform. Tours are two cyclic orders of the same set: is there an "ICP for tours" that finds the best cyclic alignment cheaply, and does it beat edge-set differencing (`E4-RE-002`)?
4. What is the TSP analogue of *mesh connectivity* — is there information in the tour's edge structure that a vertex-only (point-set) view destroys?
5. Does hierarchical mesh segmentation give a *scale-free* partition hierarchy that is more stable than k-means/spectral partitions, and can it be validated without optima?

## Boundary — these belong to another route, do not duplicate

- QEM arithmetic and the Schur/min-plus algebra → Round 5 A8 (closed; cite, do not redo).
- BVH *as a data structure for NN queries* → B1; you own the SAH build and the traversal/pruning policy as a candidate index.
- Spectral graph theory → B2.
- Level-of-detail for *search* (multiscale) → B4.
- Image pyramids / wavelets → B11.

## Prior-coverage hooks (read the linked records before claiming novelty)

- `D5-A8-001`, `E5-A8-001` — a sum of quadrics makes `R` a squared norm: it can neither give "free individually, costly jointly" nor `R(ef)=max(R(e),R(f))`; measured over 5400 exact pairs a quadratic-in-length model is exact 0.0–0.3 % of the time.
- `E5-A8-002` — progressive-mesh split has no tour analogue.
- `E5-A8-003` — multilevel coarsening is exact containment in the `FIX` objective.
- `D5-AUX-001`, `T5-A2-001` — the two/three compressed spaces and the exact `CONTIG` solver that a segmentation-based partition would feed.
- `E5-AUX-001` — the partition dominates the loss (mean 92.7 vs 71.6 at k=3), so a *good partition generator* is the highest-value object in this area; `X5-A3-002` says local loss estimators cannot pick it.
- `E4-RE-002` — what the difference between two good tours actually looks like (3–6 small cycles).

## Optional probe

At most one ≤2-minute single-process probe on ≤3 dev instances, only if it
changes a ranking. No LKH timing runs. Record command + artifact or write "no
probe".
