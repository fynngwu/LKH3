# K6-B4-003 — Optimal interpolation, the sharp coarse-space measure, and bootstrap AMG

- **Domain:** numerical mathematics — algebraic multigrid (interpolation and setup)
- **Route:** B4
- **Owner:** b4-multiscale2
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** research-frontier
- **Modules:** COARSE, SUBSOLVE, COMPRESS
- **Scores:** gain=2 match=3 scope=5 overhead=1 difficulty=3 maturity=3 novelty=4 cheap=4 → priority=17
  (arithmetic: 2+3+3+4+4 − 1 − 3 = 12; the sheet value is **12**.)
- **Sources:** fetched this session —
  - https://arxiv.org/abs/1703.10240 (Brannick, Cao, Kahl, Falgout et al.). Supported:
    optimal vs ideal interpolation, a sharp measure under optimal interpolation that
    lower-bounds the two-grid rate for a given grid, a generalized bootstrap AMG that
    computes a sparse approximation to the optimal interpolation, and the numerical
    claim that sparse bootstrapped interpolation spanning several levels outperforms
    the two-grid method with dense ideal interpolation on scalar diffusion problems
    with highly varying coefficients.
  - https://arxiv.org/abs/2105.13280 (Zaman, MacLachlan, Olson, West). Supported:
    the coarse/fine split is a constrained combinatorial problem, posed as NP-complete;
    simulated-annealing coarsening improves on greedy in the origin field.

## 1. Origin problem and history
AMG's classical interpolation (direct interpolation, distance-two) is a heuristic
transfer function. Constructing the *best* interpolation for a fixed coarse grid is a
well-posed optimisation — and it turns out that the ideal-interpolation criterion used
in the textbooks is not the criterion that minimises the two-grid convergence rate.
Optimal interpolation minimises the rate directly. The practical gap was that the
optimal interpolant is **dense**; bootstrap AMG (BAMG) was developed to produce a
*sparse* interpolant that is close to it (1703.10240). Why it mattered: on strongly
varying coefficients the coarse space is where AMG lives or dies, and it is where the
methods were weakest.

## 2. Core mechanism and data structure
Stored: C/F split, the interpolation maps `P_j`, and per-level the smoothed vectors
used to compute them.
1. **Optimal interpolation.** For fixed C, define interpolation as the minimiser of the
   two-grid error reduction `mu(P) = max_{e, e|_C=0} ||(I − M(P)) e|| / ||e||`; its value
   is a function of the fine matrix and the split only.
2. **Sharp measure.** The paper derives a measure under optimal interpolation that
   provably lower-bounds `mu` of the resulting two-grid method — i.e. the number can
   be computed *before* the method is built.
3. **Bootstrap.** Run a few steps of pre-smoothing on `A x = 0` from many random
   starts; use the slow-to-converge vectors as a *basis* from which to fit a sparse `P`
   (leastsquares fit), level by level. `[LIT]` for 1–3 as stated in the source.

## 3. Why it wins
Two preconditions are separated for the first time: *the coarse space* (which vectors
must be represented) and *the transfer operator* (how to represent them). Classical AMG
picks both heuristically at once; BAMG measures the second given the first. The
invariant: any near-null-space vector the smoother cannot damp must lie in the range of
`P`; bootstrap finds exactly those vectors empirically instead of guessing them.

## 4. Complexity
Setup is the dominant cost: several smoothing passes over the matrix (`O(nu nnz)` per
sample) plus a least-squares fit per coarse node (`O(k n)`, `k` = interpolation width).
`[LIT]` for the shape. On the host: the fit is the only place a dense block appears;
keep `k` small and the charter's n ≤ 5000 cap is respected.

## 5. Implementations
`PyAMG` has `smoothed_aggregation`/`ruge_stuben` but not BAMG. hypre has BoomerAMG with
extended+i and distance-two interpolation; neither is optimal interpolation. **No
maintained open implementation of BAMG found in this session** — searched abstract of
1703.10240 only. Licences not read.

## 6. Preconditions and known limitations
(i) `A` must be SPD-ish so "slow vectors" are well defined; (ii) the C/F split must
already be good — this record fixes the split and optimises `P`, and 2105.13280 shows
the split itself is NP-hard; (iii) the measure is a *lower bound* on a two-grid rate,
not a statement about anything outside the two-grid cycle.

## 7. TSP sub-problem match
`COARSE`/`SUBSOLVE`. TSP analogue: fix a partition of V into "chunks" (K6-B4-004 gives a
tour-derived one), fix the coarse-level tour-level decisions (which chunk goes where),
and *optimise the prolongation*: the map from a coarse chunk ordering to a fine tour at
the boundary — i.e. the **port table** of T5-A8-001 / T5-A2-002 (`Multiport_S`), not
the scalar `w(i,j)` of `E5-A8-003`. The bootstrap idea becomes: run 2-opt on the
instance from many random starts, collect the trading regions near local optima, and
fit a small basis of *boundary states* that explains them (which is exactly the
T5-A2-002 state universe, 2/10/76/764 states for 2/4/6/8 ports).

## 8. Transfer: whole algorithm or mechanism only
`mechanism`, and only the *diagnostic* half. The solver half is `analogy-only`: the
two-grid rate has no TSP counterpart that we can prove anything about.

## 9. Target instance families
Clustered and multi-scale (where a chunk structure exists), and boundary-rich uniform
instances. Grid instances are the trap: a geometric grid chunk has a tiny boundary, and
TSP chunks do not — the grid's good results do not transfer by construction.

## 10. Integration with LKH or our stack
Offline stage: given an instance and a partition, compute (a) the optimal-interpolation
measure on the surrogate operator (K6-B4-002's `rho`), and (b) the size of the T5-A2-002
state universe needed to represent boundary states exactly. If (b) explodes for every
partition, coarse correction is *information-theoretically* costly, not merely empty.

## 11. Expected gain and its source
`[HYP]` Source of gain: a cheaper *decision* — one computes whether a coarse scheme can
pay before building it. Bracket: as measurement 0 performance gain; as solver, predicted
0 (falsified if a coarse chunk scheme beats a pure 2-opt baseline on clustered dev
instances at equal trials by ≥ 1 %; control = same baseline, 5 seeds).

## 12. Expected cost
Setup minutes per instance; no per-decision cost because it is not in the loop.

## 13. Minimal falsifiable experiment
Instances: 3 clustered dev instances (IDs fixed from `INDEX.json` before running).
Control: scalar-`w` contraction (the `E5-A8-003` scheme). Treatment: port-table
prolongation (T5-A2-001 exact block DP on the same partition). Metric: S1-vs-S2 gap and
the number of ports needed for a 99 %-of-optimum S1 tour. Threshold: if the port count
needed is ≥ |B|/2 for every partition tried, record the coarse scheme as
*informationally expensive* and stop. Cost ≤ 20 CPU-min. This is a computation, not an
LKH run.

## 14. Prior TSP attempts
Searched arXiv this session ("algebraic multigrid", "multilevel travelling salesman",
"graph coarsening travelling salesman"): no TSP AMG found. Programme records that own
this ground: `E5-A8-003` (scalar contraction is exact containment), `T5-A2-001`
(interface DP exact on S1), `T5-A2-002` (port state universe), `X5-A2-002` (fixed-path
classes strictly worse). This record adds: the *interpolation layer* was the only part
of AMG not covered, and it maps onto T5-A2-002's port tables.

## 15. Risks and kill criteria
1. **Surrogate**: the measure is computed on an operator that is not the TSP.
2. **Port explosion**: the exact prolongation needs the full port table, whose size
   grows like `2(k=2), 10, 76, 764` with ports — the mechanism becomes the very
   combinatorial object it was meant to avoid.
3. **Free-port defect** (T5-A2-002(3)): a tour can cross a chunk boundary twice through
   the same port pair, which no pairing state encodes; the prolongation must carry the
   T-hull, not a pairing.
Kill if the exact prolongation on every partition exceeds the S1 DP's own cost, or if
the free-port defect occurs on most clustered incidences.
