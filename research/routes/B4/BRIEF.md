# B4 — route brief (Round 6, CDM)

**Read first, in this order:** `AGENTS.md` → `research/ROUND6_CHARTER.md` →
`research/domains/PRIOR_COVERAGE.md` → `research/RESEARCH_STATE_ROUND6.md` →
`research/templates/{TECHNIQUE_PROFILE,DOMAIN_REPORT,TRANSFER_HYPOTHESIS}.md`.

**Write scope:** `research/domains/B4-*.md`,
`research/knowledge/K6-B4-*.md`, `research/hypotheses/H6-B4-*.md`,
`research/routes/B4/`, `tsp/routes/r6_b4/`. Nothing else. Do not commit.

**Deliverables:** (1) domain report 150–300 lines; (2) 10–14 technique profiles,
all 15 sections, ≥4 deep dives; (3) 2–3 transfer hypotheses; (4) `REPORT.md` +
`HANDOFF.md`; (5) append your rows to `research/knowledge/INDEX.md` and
`research/hypotheses/INDEX.md`.

**Domain:** numerical mathematics, multiscale methods and scientific computing

## Seeds (not a ceiling — add what you find)

- Multigrid: V/W/F cycles, restriction/prolongation, smoothing, coarse-grid correction
- Algebraic multigrid: strength of connection, coarsening, interpolation, compatible relaxation
- Domain decomposition: Schwarz (additive/multiplicative), coarse spaces, FETI/BDDC
- Adaptive mesh refinement: a-posteriori error indicators, refine/coarsen, hanging nodes
- Continuation and homotopy methods: parameter sweeps, predictor-corrector, pseudo-arclength
- Operator splitting (Strang, ADI), splitting into solvable subproblems
- Trust-region methods; inexact Newton; line search; convergence control
- Fast multipole method; Barnes–Hut; hierarchical far-field approximation
- Hierarchical matrices (H, H², HSS); low-rank approximation (SVD, CUR, randomized)
- Multiscale finite element; numerical homogenisation; coarse spaces from local solves
- Algebraic distance; wavelets as preconditioners; graph-Laplacian multigrid
- Parareal / time-parallel integration; spectral deferred correction
- A-posteriori error estimation as a *budget allocation* device

## Questions that must be answered somewhere in your report

1. What is the TSP analogue of **smooth error** — the error component that local relaxation cannot reduce and that a coarse solve can? Round 5 answered "none at a 2-opt optimum" (`E5-A5-001`) for one coarse move set. Is that a law or a property of the move set? Design the experiment that separates the two.
2. Can a restriction/prolongation pair be derived from the **tour itself** (edge-contraction of the tour, not a geometric partition), so that coarse correction is always tour-feasible?
3. AMR's a-posteriori error indicator is a *budget allocator*: can an estimator computed from LKH's own trial stream (gain per region, per scale) allocate trials better than the uniform schedule? This is the `BUDGET` module and it does not depend on the coarse-move question.
4. Does the FMM/hierarchical-matrix idea give an O(n log n) approximation of the full distance matrix sufficient for candidate generation at n=50k under 2 GB?
5. Is there a homotopy between "easy" TSP structure (e.g. all points on a line) and the instance, along which a solution can be tracked and the tracking path predicts the hard decisions?
6. Does multigrid theory predict *when* coarse correction must fail (e.g. when the coarse space cannot represent the error), and can that prediction be tested on our instances?

## Boundary — these belong to another route, do not duplicate

- Mesh simplification / QEM as a geometric loss → B5 and Round 5's A8 (closed).
- Spectral graph clustering → B2.
- Wavelets as a signal transform → B11; you own wavelets as *preconditioners/coarse spaces*.
- Statistical-physics sampling → B9.
- Time-parallel/incremental *search* reuse → B7 (D*Lite).

## Prior-coverage hooks (read the linked records before claiming novelty)

- `E5-A5-001` — **exact negative**: at all 17 two-opt optima of 10 clustered instances (428 580 tours), the best "reorder clusters only" gain is **0**; 3-opt still improves 5/17; binomial null `p = 1.14e-12`. Coarse improvement is *depleted* at optima.
- `X5-A5-003` — spectral energy on the 3-NN Laplacian predicts repair cost worse than edge count.
- `E5-A8-003` — multilevel coarsening is *exact containment* in the `FIX` objective, which explains A5's 17/17 zeros.
- `T5-A8-001` — min-plus merge is the path Schur complement (exact); `E5-A8-001` — the QEM analogy fails at the quadratic structure.
- `D5-AUX-001`, `T5-A2-001` — `FIX`/`CONTIG`/`ORDER` and the exact `CONTIG` DP; the coarse solver exists, the coarse *correction* does not.
- R4 candidate notes: the α pipeline has an O(n²) floor that DELAUNAY removes; preprocessing cost is the dominant term at n≥5k (`research/notes/lead-round4-candidates.md`).

## Optional probe

At most one ≤2-minute single-process probe on ≤3 dev instances, only if it
changes a ranking. No LKH timing runs. Record command + artifact or write "no
probe".
