# K6-B6-004 — Quadratically penalised analytical placement with a rising density weight (the force-directed / ePlace pattern)

- **Domain:** EDA / VLSI placement
- **Route:** B6
- **Owner:** b6-eda
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production (RePlAce/DREAMPlace family; OpenROAD/VPR ship it)
- **Modules:** COMPRESS, COARSE, LOCAL, RESTORE
- **Scores:** gain=2 match=3 scope=3 overhead=3 difficulty=5 maturity=5 novelty=2 cheap=2 → **priority=6**
  arithmetic `(gain+match+maturity+cheap+novelty) − (overhead+difficulty)` = `(2+3+5+2+2) − (3+5)` = 14 − 8 = **6** (`scope` recorded, not summed per charter §8).
- **Sources:**
  - https://yibolin.com/publications/papers/PLACE_DAC2019_Lin.pdf — fetched (DREAMPlace preprint). Eq. (1): `min Σ_e WL(e; x, y) + λ·D(x, y)`; "the density constraints can be satisfied by gradually increasing the weight λ"; cells as charges, density penalty as potential energy, density gradient as electric field, potential via a Poisson solve; RePlAce uses Nesterov/conjugate-gradient.
  - https://en.wikipedia.org/wiki/Placement_(electronic_design_automation) — fetched. "Most modern placers do not optimize wire-length directly, but rather construct their objective functions as a differentiable approximation of wire-length" (HPWL is not differentiable); "global placement … minor overlaps allowed", "detailed placement shifts each instance to nearby legal location".
  - https://vtr.readthedocs.io/en/latest/vpr/basic_flow/ — fetched. VPR defaults to the *analytical placement flow* (joint packing + placement) with the sequential pack→place→route flow as a legacy option.
  - https://raw.githubusercontent.com/verilog-to-routing/vtr-verilog-to-routing/master/LICENSE.md — fetched. MIT (2012 VTR Developers), with ABC/benchmarks excluded.
  - https://raw.githubusercontent.com/limbo018/DREAMPlace/master/LICENSE — fetched. BSD 3-Clause, "Copyright (c) 2019".
  - https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD/master/README.md — fetched. Lists "Global Placement" and "Detailed Placement — Legalize placement".
- **Not fetched:** Kahng–Lienig–Markov–Hu textbook (Springer); ePlace TCAD paper (Lu et al.); the "recursive bisection alone cannot are placers routable" line. All `[LIT-UNVERIFIED]`.

## 1. Origin problem and history

[DOMAIN] Placement minimises wire length subject to non-overlap. Early placers were combinatorial (SA, partitioning); as designs grew to millions of cells the combinatorial cost became prohibitive and analytic methods won: model wire length by a *continuous differentiable* function, minimise it with a fast optimiser, then repair overlaps ([placement wiki], fetched). [DOMAIN] The canonical form is `min Σ WL + λ·D` where D is a density penalty and λ is a weight that *grows* during the run so that overlaps are tolerated early and forbidden late ([DREAMPlace], Eq. 1). [DOMAIN] The ePlace/RePlAce/DREAMPlace family realises D as an electrostatic potential (charges = cells, potential = density penalty, field = gradient) solved by a Poisson solve, which is what makes the iteration cheap on a grid [DREAMPlace, fetched].

## 2. Core mechanism and data structure

1. **Continuous relaxation.** Variables = coordinates (continuous). Wire length = a smooth HPWL surrogate (log-sum-exp or weighted-average, with the sharpening parameter γ); the wiki page states HPWL itself is non-differentiable and is replaced by such a surrogate ([placement wiki], fetched); DREAMPlace gives the smoothing parameter γ explicitly.
2. **Penalty schedule.** Weight λ multiplies the density penalty and *increases* with the outer iteration; the fetched statement is "density constraints can be satisfied by gradually increasing the weight λ". This is a continuation / increasing-penalty method — the same shape as PathFinder's `pres_fac` schedule (K6-B6-001), applied to a *continuous* constraint.
3. **Legality repair.** Overlaps are removed by a discrete repair (DREAMPlace: Abacus row-based legalisation, fetched) and then detailed placement.
4. **Solver.** Nesterov / conjugate gradient on a smooth objective; gradient of the density term via a DST/DCT-based Poisson solve [DREAMPlace, fetched].

## 3. Why it wins

[DOMAIN] The good decisions (where each macro/cell sits relative to its neighbours) are made in *one global continuous optimisation* rather than through millions of discrete swap tests; the discrete stage is left with local legality. The mechanism that makes this legitimate is the *continuation*: the non-smooth constraint (no overlap) is replaced by a soft penalty early and annealed into a hard constraint late, so the optimiser never has to satisfy it while far from a good configuration. The analogue of "the constraint is relaxed then tightened" is what PathFinder does for routing capacity too.

## 4. Complexity

[DOMAIN] Per outer iteration: a Poisson-type solve on an M×M bin grid (spectral) plus an O(#pins) wire-length gradient pass; DREAMPlace reports GPU speedups over CPU in its README (number not quoted here — licence-relevant only). [LIT-UNVERIFIED] textbook complexity for the quadratic-only version is O(n^1.5)–O(n2) dense / O(n log n) with a multigrid solver. On this host a Python prototype at n = 5 000 is feasible for the *quadratic* part (sparse solve) but not for a full ePlace.

## 5. Implementations

- DREAMPlace — BSD-3, `LICENSE` fetched; Python/PyTorch + CUDA, `requirements.txt` lists torch, scipy, numpy, shapely (fetched, via https://raw.githubusercontent.com/limbo018/DREAMPlace/master/requirements.txt).
- OpenROAD `gpl` (RePlAce lineage) — shipped in OpenROAD (BSD-3 root licence fetched); internal sources not reachable this session.
- VPR analytical placement — MIT [VTR LICENSE fetched].
- Nothing vendorable for TSP as code; the analogue is the *pattern*.

## 6. Preconditions and known limitations

- Requires a *continuous relaxation with a cheap gradient*. On a tour the "layout" is the position of each vertex along a Hamiltonian cycle — which does not exist until the cycle does. Any continuous relaxation of tour order (Lin–Kernighan-style relaxation, sub-tour elimination relaxations) pushes the hardness into subtour constraints (the classical CLP relaxation needs exponentially many cuts).
- Requires a *density field* with a smooth local measure. A tour has a uniform degree field; the analogue is edge length per unit area, which is where it collapses into the "convex costs sum to a global term" argument.
- The legality-repair stage has no TSP counterpart: any tour is legal, so the relaxed solution must already be a valid tour.

## 7. TSP sub-problem match

Weak. COMPRESS (a relaxed sub-problem) and COARSE (an aggregate solve) are the closest modules, but the thing a placer optimises — *where* objects sit — has no TSP variable. A use of the pattern as an *analogy* for budget scheduling (λ rising) is already covered by LKH's own α-ascent schedule and by the closed anytime-scheduling line.

## 8. Transfer: whole algorithm or mechanism only

**analogy-only.** What survives: the *continuation* pattern (relax a combinatorial constraint, anneal it in) and the observation that the discrete stage is then cheap. What does not survive: everything that needs coordinates.

## 9. Target instance families

Geometric families only, and only if the relaxation is coordinate-based. n: unbounded in principle.

## 10. Integration with LKH or our stack

None at this stage. A wrapper that places points would change the problem, not solve it.

## 11. Expected gain and its source

[HYP] At most a *construction* heuristic (a relaxation-based initial tour), which is already a crowded area (space-filling curves, α-nearest, Delaunay). Expected gain ≤ 0.1 % and source would be "better INIT", which LKH spends little time on.

## 12. Expected cost

High: a sparse solver dependency, O(n) to O(n log n) memory, and a re-implementation of the legality stage that does not exist for tours.

## 13. Minimal falsifiable experiment

Not worth CPU now. The cheapest decisive test would be a *quadratic* placement relaxation of the tour-order problem solved by the LKH α-ascent itself (which it already is), so the experiment reduces to comparing LKH's own INIT variants — a different route.

## 14. Prior TSP attempts

- B4 (numerical/multiscale) owns the electrostatics/continuum analogy; this profile records only the placement *system* view and defers the mathematics to B4.
- `E5-A5-001` (coarse reordering empty) and `E5-A8-003` (multilevel coarsening = exact containment) close the discrete-coarse versions of the same intuition.
- The programme already found that LKH's ascent, a *continuous* Lagrangian relaxation, is a poor use of budget at short horizons (`lead-round4-candidates.md` Finding 2: the ascent is a 1.3 s bet that loses badly at short budgets on clustered instances).

## 15. Risks and kill criteria

1. The relaxation loses the degree-2 constraint and needs exponentially many cuts.
2. The continuous solution is unrepairable to a tour without a local-search stage — i.e. it reproduces LKH's own ascent+descent at higher cost.
3. Memory/runtime on this host: any prototype at n ≥ 2 000 with a Poisson solve is out of the 2-minute probe class.

**Status note:** kept as a *complete but screened-out-flavoured* profile: worth reading for the rising-λ continuation pattern (shared with K6-B6-001), not worth an experiment in block 2.
