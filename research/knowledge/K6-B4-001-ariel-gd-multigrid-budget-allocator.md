# K6-B4-001 — The a-posteriori error ESTIMATOR as a budget allocator (the multigrid-AMR mechanism that survives the programme's negatives)

- **Domain:** numerical mathematics — adaptive mesh refinement and a-posteriori error control
- **Route:** B4
- **Owner:** b4-multiscale2
- **Date:** 2026-12-04
- **Status:** deep-dive, nominated
- **Maturity:** production (AMR is the standard driver of every production FEM/shock physics code)
- **Modules:** BUDGET (primary), CLASSIFY (secondary — the estimator separates regions)
- **Scores:** gain=4 match=4 scope=5 overhead=1 difficulty=2 maturity=5 novelty=5 cheap=5 → priority=20
  (arithmetic: 4+4+5+5+5 − 1 − 2 = 20)
- **Sources:** fetched this session —
  - https://arxiv.org/abs/2110.02160 (Chamoin & Legoll, pedagogical review of a-posteriori
    error estimation in FEM). Supported: the estimator family split into *recovery*,
    *residual* and *duality-based* methods; the organising concept is **equilibrium** — a
    computable local defect of the discrete solution; the distinction between energy-norm
    estimation and **goal-oriented** estimation of a quantity of interest.
  - https://arxiv.org/abs/1703.10240 (Brannick, Cao, Kahl, Falgout et al.). Supported: AMG
    judges coarse-grid quality by a **measurable two-level quantity** and by compatible
    relaxation — the structural authority for "the indicator needs only to concentrate, not
    to be an improving move".
  - https://arxiv.org/abs/2105.13280 (Zaman, MacLachlan, Olson, West). Supported: coarse/fine
    partitioning is a constrained combinatorial optimisation problem posed as NP-complete.
- **Not sourced:** the two-competing-estimates ("potential" vs "gradient", take the min)
  structure attributed to Ariel & Grinspun's *Global Deviation* — the UBC copies I tried
  returned 404 this session. §2 item 3 below is therefore a design choice of this record
  (`[HYP]`), not a `[LIT]` fact.

## 1. Origin problem and history
FEM codes needed to know *where* the discretisation error lives without knowing the
exact solution. Since the 1970s the answer has been a **local, computable defect**:
the element-wise residual of the strong form, or a recovered-gradient difference, or
a duality-weighted goal functional. The classical result structure is the one that
matters here, not any constant: for a wide class of estimators
`||e|| ≤ C (Σ_T eta_T^2)^{1/2} ≤ C' ||e||` — a **global** estimate assembled from
**local** indicators. AMR then refines the top-`θ` fraction of `eta` and the inequality
guarantees that the refined mesh removes a fixed fraction of the error per pass, with
a mesh-size lower bound. What was displaced: uniform refinement (same factor, more
unknowns). What displaced AMR in turn: nothing; it is still the driver.

## 2. Core mechanism and data structure
Stored: one float per cell (`eta`), one global scalars `eta_total`, and a refine/coarsen
marking per cell. Update rule per pass:
1. solve (or improve) on the current mesh;
2. compute `eta_T` for every cell from local quantities only (element residual +
   jump of the flux over faces, or recovered-gradient difference);
3. mark cells by **Dörfler marking**: sort by `eta` descending, take the smallest set
   `M` such that `Σ_{T∈M} eta_T^2 ≥ θ Σ_T eta_T^2`, with `θ ∈ (0,1]` fixed;
4. refine `M`, optionally coarsen cells caught by the same rule at the bottom;
5. stop when `eta_total ≤ tol` **or** when the budget is spent — the estimator is a
   *ranking device*, and the absolute calibration only matters for the stopping test.
`[LIT]` for the family, the equilibrium concept and the goal-oriented variant
(2110.02160 abstract/intro). `[LIT-UNVERIFIED]` for the Dörfler/quasi-optimality
theorem names (standard textbook knowledge, not fetched).

## 3. Why it wins
Two properties, and *only* these two, carry the transfer:
- **P1 concentration**: the top-`θ` set carries a fixed fraction `θ` of the squared
  error. The estimator need not be an upper bound; AMG itself already abandoned the
  "certified bound" ambition and judges coarse spaces by a measurable two-level
  quantity (K6-B4-002 / 1703.10240). With concentration, spending a budget
  proportionally to `eta` beats spending it uniformly.
- **P2 stability**: `eta` changes slowly between passes, so the allocation can be
  spent before it becomes stale. An estimator that flickers is worthless even if it
  is exact on average.
- **P3 the partition problem is NP-hard** (2105.13280): the *finding* of a good coarse
  partition is not a solved sub-step one can bolt on. Any TSP analogue must therefore
  propose a partition rule, not "the optimal one" — a constraint we honour in
  K6-B4-004 and K6-B4-005.

Note what is **not** required: the refined space need not contain an *improving*
coarse move. AMR allocates work; it does not correct.

## 4. Complexity
`O(m)` per pass for `m` cells (one stencil pass), `O(m)` for the marking pass with a
two-way partition (numpy `argpartition`) plus `O(m log m)` if a stable sort is chosen.
Space `O(m)`. On this host one estimator pass over n=20k tour segments with a
candidate-graph stencil of ≤10 is ~5–15 ms in numpy `[LIT-UNVERIFIED]` (estimate, not
measured). The costs that matter are (i) the cost of *evaluating* a local defect, which
is where the TSP transfer must be cheap, and (ii) pass frequency.

## 5. Implementations
`deal.II`, `FEniCS`/`dolfinx`, `MFEM`, `p4est` for the AMR machinery; the estimator
modules are per-code. None of these was read in this session; licences **not read** —
do not vendor. The TSP version is ~200 lines of numpy over `tsp/` arrays and does not
need any of them.

## 6. Preconditions and known limitations
(i) A notion of *cell*; (ii) a local defect functional with P1 at some `θ`; (iii) a
"refinement" that actually reduces the error in a refined cell — this is the
precondition that **fails** on TSP: a tour segment cannot be "refined" in place.
(iv) Estimator-limited regimes: when the error is global (a single misplaced section
that every local defect underestimates), AMR refines the wrong place and stalls — the
classic pathology, and the TSP analogue exists (a 3-opt repair whose edges all look
locally fine, cf. `E5-A5-001`: 5/17 2-opt optima are 3-opt-improving while all local
2-opt indicators are zero).

## 7. TSP sub-problem match
`BUDGET`, with `CLASSIFY` as a secondary use. What it computes on TSP:
- cells = contiguous tour segments, or nodes of the candidate graph, or the cycles of
  `T Δ T'` between two incumbents;
- local defect `eta(segment)` = a computable "unspent improvement" proxy: the slack of
  the best 2-opt/3-opt move touching the segment, the segment's disagreement between
  the incumbent and the best-known/merged tour, or (cheapest) the empirical failure
  rate of trials whose last move touched it;
- allocation = Dörfler-mark the top-`θ` of the segment budget and aim the
  perturbation/restart machinery there.
Crucially this **does not** claim that a coarse move improves; it claims that failure
is localised.

## 8. Transfer: whole algorithm or mechanism only
`mechanism`. Survives: concentration + stability + marking rule + the budget
interpretation. Does not survive: the refinement operator (no in-place refinement of a
tour), the certified two-sided inequality (no usable norm), and the assumption that
the estimator's *magnitude* is meaningful (only its rank is).

## 9. Target instance families
Clustered, mixed, multi-scale, holey. Predicted flat/zero on uniform random (where the
defect is uniform by homogeneity) — that prediction is itself a cheap falsification.

## 10. Integration with LKH or our stack
Offline study first: LKH's instrumented build `vendor/builds/r4-src/LKH` writes a
per-trial record (`R4_TRIAL_FILE`); each trial names the tour positions it touched and
its improvement. Bucket by segment → `eta` for free, zero extra LKH time. Online
(patch to `SRC/`): replace the uniform random perturbation site with a Dörfler-marked
draw, one estimator pass every `P` trials. Interface: `SRC/Perturb.c` /
`SRC/Restart.c` site selection; nothing else in the search changes.

## 11. Expected gain and its source
`[HYP]` Source of gain is **fewer wasted trials** (not better tours): trials whose
perturbation site has been locally optimal for many trials are re-explored, and the
estimator can suppress them. Bracket: 1–4 % fewer trials-to-equality-of-tour on
clustered instances; falsified if < 0.5 %. On uniform instances predicted ≤ 0.
Risk that the whole gain is already captured by LKH's own unbiased rand/segment
walk choices: this is the *blocker*, not a detail (§15).

## 12. Expected cost
Estimator pass: ~10 ms at n=20k, every `P=100–500` trials → < 0.5 % overhead.
No memory (one array of n floats). Fully amortised; recomputed, not reloaded.

## 13. Minimal falsifiable experiment
Instance IDs: three dev instances picked by structure class from
`data/raw/tsplib/INDEX.json` (one clustered, one mixed, one uniform; IDs fixed before
running, never a frozen-test instance). Control: same seed set, same budget, uniform
perturbation site (LKH default). Seeds: 5 per instance per arm. Metric: trials to hit
the control arm's final tour on that seed (or, if unreached, a censoring rule fixed in
advance). Threshold: ≥ 2 % median reduction, paired sign test p ≤ 0.05, and ≥ 0.5 %
on at least two of three instances. Command shape:
`OMP_NUM_THREADS=1 R4_TRIAL_FILE=tr.bin vendor/builds/r4-src/LKH pars/<file>` then
`python -m tsp.routes.r6_b4.estimate_eta tr.bin` and a second solver phase.
Cost: ≤ 40 CPU-min. Artifact path `tsp/routes/r6_b4/`.

## 14. Prior TSP attempts
Searched this session on arXiv for "adaptive mesh refinement" and "a posteriori error
estimation" (150 hits each, titles/abstracts scanned) plus "multilevel travelling
salesman", "graph coarsening travelling salesman", "multigrid combinatorial
optimization": **no TSP application of a-posteriori estimation as a budget allocator
found**. The nearest programme record is the closed line *time-budget scheduling of
LKH trials* (`PRIOR_COVERAGE.md` §0.7): that one schedules whole trials against a
clock; this one re-weights *where inside the instance* trials land. Different object,
same word "budget" — the distinction must be kept in the INDEX note.

## 15. Risks and kill criteria
1. **Reweighting is a bandit**: the cheapest `eta` is just "this segment has not paid
   for many trials", and plain UCB matches it. If so, the AMR structure earns nothing
   and we keep only a bandit — which is MEMORY, already LKH's territory.
2. **LKH already does it** through its walk-type/candidate-site rules; a control run
   with LKH's own site rules may already be the "adaptive" arm.
3. **Flat `eta`**: if the segment defect map is flat on clustered instances too, the
   estimator is not informative and the line dies at step 2, before any solver work —
   that is the cheap death and it should be run first.
Kill if any of: flat-`eta` on two of three instances; no gain on the clustered one;
plain UCB within 1 % of the AMR allocator.
