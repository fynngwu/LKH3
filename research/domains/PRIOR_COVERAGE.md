# Prior coverage map — what Rounds 1–5 already established, by domain

Purpose: stop Round 6 from re-proposing a line this programme has already closed.
Every route must read its own section **before** writing a hypothesis, and must
cite the relevant records in `## 14 Prior TSP attempts`.

Rules of reading:

- A *closed* line may be re-opened only with a **mechanism-level** argument: name
  the closed record, name the mechanism it tested, and state which mechanism is
  different in your proposal. "The result was negative but my parameters are
  better" is not an argument this programme accepts.
- Status vocabulary: **CLOSED** (tested, negative, do not re-run), **PARTIAL**
  (tested in a narrow regime; scaling up is open), **OPEN** (identified, never
  tested), **PROVEN** (mathematical fact, not to be contradicted without a new
  proof).
- Round 5 numbers are exact small-case computations (`n ≤ 16`), not solver
  benchmarks. Rounds 1–4 numbers are LKH measurements on this host. Never mix
  them in one table without saying so.

## 0. Programme-wide state (inherited, do not re-litigate)

1. Rounds 1–5 did **not** beat LKH-3.0.6 at equal budget (0-for-5).
2. **Candidate admission is saturated at k ≥ 5** and candidate *ordering* inside
   LKH is at seed-noise level. Learning-to-rank for candidates is CLOSED
   (`E4-RK-001`, `E4-AUX-001`, `research/notes/lead-round4-candidates.md`).
3. Exact window/segment local optimisation on mature LKH tours: **0 ppm** yield
   (`research/notes/r2-block-lns.md`).
4. `OPT Δ LKH-LS` is a bundle of 3–6 small cycles, or one large cycle in the same
   basin, or a near-zero plateau of hundreds of edges (`E4-RE-002`).
5. Joint dual bounds are sound (`T-ME-003`, `DR-FUSION-001`) with **no** measured
   computational payoff.
6. LKH already contains patching, non-sequential moves, candidate sets, tour
   merging (IPT/GPX2), and EAX assembles alternating cycles. Check before
   claiming novelty.
7. Standing negative list (do not re-run): random candidate augmentation; learned
   candidate admission/ranking at k ≥ 5; time-budget scheduling of LKH trials;
   stall-triggered restarts; exact segment/window local search; hierarchical
   decomposition boundary cycles; coarse reordering as a move space.

## B1 — Computational geometry

| line | status | evidence |
|---|---|---|
| Delaunay/Gabriel/RNG membership of optimal edges | CLOSED | `X-MC-001`: an optimal tour edge lies in **none** of weak Delaunay, Gabriel, RNG, β=1.5 |
| Single-edge lune filters β∈[1,2] | **PROVEN impossible** | `X4-GE-001` |
| RNG-lune-empty as a candidate score | CLOSED (not deployable) | `F4-GE-001`: +0.258 conditional tour rate at ~10² ns/edge |
| α-candidate generation cost | PARTIAL | α pipeline 1.3 s @1.3–2.4k, ~24 s @5k; `CANDIDATE_SET_TYPE=DELAUNAY` removes the O(n²) floor (0.10 s) with the dual bound matching α to ≤0.001 % |
| ~30 geometric edge scores (F4-GE/RK/PR/QV) | CLOSED at seed noise | `research/features/F4-*` |
| Uncrossing / β* = √2 lens / Yao-k-skeleton theory | PROVEN (scoped) | `research/notes/mb-geom.md`, `T-MB-005` |

**Still open in geometry:** provable-recall candidate graphs (spanners, WSPD),
geometric separators with boundary bounds, space-filling-curve tour orders,
medial-axis / α-shape identification of bottlenecks. None of these is closed.

## B2 — Graph algorithms

| line | status | evidence |
|---|---|---|
| Spectral structure predicts repair cost | CLOSED (negative) | `X5-A5-003`: 3-NN Laplacian energy predicts *worse* than edge count |
| Treewidth / cut-vertex decomposition headroom at n≤12 | CLOSED (negative) | `E5-A6-002`: treewidth 0 in 82/90, no cut vertex in any |
| Contraction as a complete exchange | **PROVEN impossible** | `X5-A6-001`, `T5-A6-001` (set identity) |
| Multilevel coarsening as a solver | CLOSED | `E5-A8-003`: it is exact containment in the `FIX` objective |
| Partition *selection* | OPEN, highest value | `E5-AUX-001` partition dominates loss; `X5-A3-002` local estimators blind; `X5-A3-001` loss not monotone in block count |
| Effective-resistance sparsification | OPEN | never tested |
| Community detection / Louvain-Leiden | OPEN | never tested |
| Dynamic/incremental graph maintenance of a tour | OPEN | never tested |

## B3 — OR and exact methods

| line | status | evidence |
|---|---|---|
| 1-tree lock/ban certificates | SOUND but VACUOUS at maturity | `L5-A4-001`, `E5-A4-001`, `X5-A4-001` |
| Held–Karp ascent inside LKH | PARTIAL | it *is* LKH's α; `research/notes/me-dual.md` |
| Joint rooted forcing | PROVEN sound, no payoff | `T-ME-003`, `DR-FUSION-001` |
| Exact segment/window re-opt | CLOSED (0 ppm) | `research/notes/r2-block-lns.md` |
| Column generation / set partitioning | OPEN | never tested |
| CP `circuit` propagation | OPEN | never tested |
| Intermediate-maturity reduced-cost fixing | OPEN | the A4 negative is at `c(T)=OPT` only |

## B4 — Numerical / multiscale

| line | status | evidence |
|---|---|---|
| Coarse reordering improves a 2-opt optimum | **CLOSED, exact negative** | `E5-A5-001`: 0/17, binomial null p = 1.14e-12 |
| Multigrid analogy with a geometric partition | CLOSED | as above + `E5-A8-003` |
| Residual of a local optimum has multi-scale structure | CLOSED (fine-scale only) | `C5-A5-001` |
| A-posteriori error indicator as a **budget allocator** | OPEN | never tested; does not depend on the coarse-move negative |
| Restriction/prolongation derived from the tour itself | OPEN | never tested |
| FMM / H-matrix distance approximation at n=50k | OPEN | never tested |

## B5 — 3-D graphics

| line | status | evidence |
|---|---|---|
| QEM as a compression-loss algebra | **CLOSED structurally** | `D5-A8-001`, `E5-A8-001` (squared-norm argument; 0.0–0.3 % exact) |
| Progressive-mesh split as a tour operator | CLOSED | `E5-A8-002` |
| Min-plus merge = path Schur complement | PROVEN | `T5-A8-001` (transmission operator only, 48/48) |
| Mesh segmentation as a partition generator | OPEN | never tested; feeds `CONTIG` |
| Feature-preserving simplification as a lock rule | OPEN | never tested |
| ICP / registration as tour alignment | OPEN | never tested |

## B6 — EDA

Nothing in this domain has been tested by the programme. The nearest prior work
is destroy-and-repair LNS (`research/notes/r2-block-lns.md`, 0 ppm), the
zero-gain-exit control (`E5-A7-002`), and LKH's own patching. The EDA
contribution that is *not* covered by those is the **history term** in negotiated
congestion and the **net-ordering / rip-up-radius** discipline.

## B7 — Robotics

| line | status | evidence |
|---|---|---|
| Anytime budget scheduling inside LKH | CLOSED (negative) | `research/notes/r1-anytime-scheduling.md` |
| Stall-triggered restart | CLOSED (negative) | same |
| Incremental trial cost (don't-look bits across trials) | **OPEN, highest-value untested lever** | Round-4 handoff; `LinKernighan.c:60-70` reactivates all nodes |
| D*Lite-style reuse, ARA* suboptimality bounds, CBS conflict repair | OPEN | never tested |

## B8 — SAT / compilers

| line | status | evidence |
|---|---|---|
| Static candidate re-ranking | CLOSED | `E4-RK-001`, `E4-AUX-001` |
| Repeat detection as a restart trigger | PARTIAL (seed noise) | `F4-LS-002` |
| Dynamic activity scores over edges/moves | OPEN | not covered by the static-ranking negative |
| Learned nogoods / clause learning | OPEN | never tested |
| E-graph-style plateau representation | OPEN | `E5-A7-001` shows the plateau is not zero-gain connected |

## B9 — Statistical physics

| line | status | evidence |
|---|---|---|
| Record-order hazard law | NOT ESTABLISHED (needs tie/stop-aware nulls) | `T-MF-001`, `research/notes/mf-inf.md` |
| Age as a state variable | REFUTED | `C-MF-003` |
| Replica overlap | CONJECTURE, partly measured | `C-MF-002` |
| Basin connectivity, K(n), barriers | PROVEN/measured at small n | `research/notes/md-dyn.md`, `T5-A7-001` |
| Population annealing / replica exchange / cross-entropy at fixed budget | OPEN | never tested |
| EAX as a population method | measured, does not beat LKH at equal quality; O(n²) memory | `tsp/baselines/eax/` |

## B10 — ML / algorithm selection

| line | status | evidence |
|---|---|---|
| Learning candidate admission/ranking | CLOSED | `E4-RK-001`, `E4-AUX-001` |
| Feature measurement protocol | ESTABLISHED | `F4-*` (~30 records) |
| Algorithm selection across a specialist library | OPEN | never tested; the library does not exist yet |
| Ideal-selector upper bound | OPEN | never computed |
| Cheap-feature ladder / break-even cost | OPEN | never computed |
| ANN indexes (HNSW/LSH) at n=50k | OPEN | never tested |

## B11 — Signal / topology / bioinformatics

| line | status | evidence |
|---|---|---|
| Spectral and coarse predictors of repair cost | CLOSED (negative) | `E5-A5-001`, `X5-A5-003` |
| Topological invariants (persistence, Mapper, Reeb) | OPEN | never tested |
| Sequence alignment / breakpoint distance between tours | OPEN | `E4-RE-002` characterises the object, not the operator |
| Genome rearrangement (sorting by reversals) | OPEN | note: 2-opt *is* a reversal |
| Medial axis / skeleton of the point set | OPEN | never tested |

## B12 — HPC / DB / scheduling / open

| line | status | evidence |
|---|---|---|
| Preprocessing cost dominates at large n | MEASURED | `research/notes/lead-round4-candidates.md` |
| Per-trial cost 8–13 ms at n≈2.4k | MEASURED | Round-4 handoff |
| Bit-parallel / cache-oblivious / parallel portfolio | CLOSED (block 1) | K6-B12-004 (10^6 windows/s refuted by arithmetic; layer sweep = cost only), K6-B12-005 (layout measured 8.4–15.3 % on the kernel, renumbering zero), K6-B12-006 (portfolio loses k·P(n) preprocessing) |
| Join ordering as a permutation problem | CLOSED (block 1) | K6-B12-001 (cliff at ~12 FROM items; gate, not bigger DP), K6-B12-007, H6-B12-003 |
| k-server / work-function potential arguments | CLOSED (block 1) | K6-B12-002 (amortised ≠ pointwise; offline k-server poly ⇒ no admissible TSP heuristic from this source) |
| MCTS over move families | OPEN → H6-B12-002 | K6-B12-003; screen is 10 CPU-min, gated on zero-reward fraction |

## Cross-cutting: instruments and their known defects

- `tsp/mathtools/local.py` — **integrity alarm H**: `three_opt` omits 10–18 % of
  the distance-3 neighbourhood (`X5-A5-002`); **alarm I**: `or_opt` returns the
  input tour for some descriptors (`notes/tool-mathtools.md`). Any measurement
  built on these must filter `result == T` and must not assume completeness.
- `tsp/mathtools/coarsen.py` — exact `FIX`/`CONTIG` solvers, `locked_min_ports`
  (validated 1200/1200 adversarially). Use it; do not re-implement exact
  compressed-tour solvers.
- `tsp/harness.py` — TSPLIB parse, independent tour verification, anytime
  streaming logs, paired bootstrap + sign test. Splits: dev = eil101, pr1002,
  pr2392, pcb3038, fnl4461, u1k, u5k, c1k, c5k, g1k; val = att532, vm1084,
  rl5915, pla7397, u20k, c20k, m5k; **test frozen = brd14051, u10k, c10k, g10k,
  m10k, u50k**.
- `vendor/lkh3-official/LKH` (reference) and `vendor/builds/r4-src/LKH`
  (instrumented, per-trial CSV). Reference tours and published optima are
  research instruments only, never solver inputs.

### B12 annotation (2026-12-04, block 1 close)

Rows edited in place above (status only, no other route's rows touched). New
unassigned-field lines opened by B12: RMQ/kick-site selection (K6-B12-008, nominated
H6-B12-001), streaming edge spectra (K6-B12-012), versioned subproblem catalogues
(K6-B12-010), MTS master algorithms (K6-B12-011), mergeable-heap frontiers (K6-B12-013),
Traveling Tournament Problem (K6-B12-009, analogy only).
