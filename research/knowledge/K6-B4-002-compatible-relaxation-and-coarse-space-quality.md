# K6-B4-002 — Compatible relaxation and the true residual norm: the AMG instrument for *measuring* whether a coarse space can work

- **Domain:** numerical mathematics — algebraic multigrid (coarsening and coarse-space quality)
- **Route:** B4
- **Owner:** b4-multiscale2
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** research-frontier (setup algorithms still changing; the *measure* is standard)
- **Modules:** DECOMP (partitioning), COARSE (quality measure of the coarse space), CLASSIFY
- **Scores:** gain=1 match=3 scope=5 overhead=1 difficulty=2 maturity=4 novelty=4 cheap=5 → priority=13
  (arithmetic: 1+3+5+4+4 − 1 − 2 = 14; the sheet value is **14** — see §11 for the
  split: as a *diagnostic* it is cheap and universal, as a *solver* it is nil on TSP.)
- **Sources:** fetched this session —
  - https://arxiv.org/abs/1703.10240 — optimal interpolation vs ideal interpolation,
    compatible-relaxation-style estimates of coarse-grid quality, a new sharp measure
    under optimal interpolation that lower-bounds the two-grid convergence rate,
    and a bootstrap algorithm producing sparse interpolants. Abstract + intro read.
  - https://arxiv.org/abs/2105.13280 — coarse/fine partitioning as a constrained
    combinatorial problem, NP-complete; simulated annealing coarsening beats the
    greedy baseline in the origin field.

## 1. Origin problem and history
Classical AMG had to choose coarse grids and interpolation from the matrix alone. Two
questions recurred: (a) *how good is a given coarse space?* and (b) *can the matrix
choose it?* Compatible relaxation answers (a) cheaply: run the smoother on `A e = 0`
starting from a random `e` that is **zero on the coarse grid** (`e = 0` on C). If
relaxation leaves such an `e` large, the coarse space is bad — the error component the
smoother cannot touch is not representable on C. The `[LIT]` modern form goes further:
define "experimental convergence factor" from a measured two-level operator, compare
optimal and ideal interpolation, and prove that the optimal-interpolation measure
lower-bounds the convergence factor.

## 2. Core mechanism and data structure
Data: split of the index set into F (fine-only) and C (coarse); a smoother (Gauss–
Seidel or `S*`); an interpolation matrix `P` (C → all).
1. **Compatible relaxation.** Sample `e` with `e|_C = 0`, initialise `x = e` (so the
   residual is `A x`), apply `nu` smoothing sweeps, track
   `rho_CR = (||e_after|| / ||e_before||)^{1/nu}` in the `A`-norm or a chosen norm.
   Small `rho_CR` ⇒ the coarse space is capable. `[LIT]` (1703.10240 intro).
2. **True/experimental convergence factor.** With `P` known, form the two-level
   operator `M = S (I − P (P^T A P)^{-1} P^T A)` and measure its worst-case damping
   on the fine-only subspace. `[LIT]` (same source).
3. **Optimal vs ideal interpolation.** Ideal interpolation minimises a weak
   approximation property; optimal interpolation directly minimises the two-grid
   rate. The paper's sharp measure under optimal interpolation **lower-bounds** the
   two-grid rate for a given grid: a number one can compute before running a solver.
   `[LIT]`.
4. **Partitioning is the hard part**: the best coarse grid under a two-level
   reduction-based AMG is a constrained combinatorial problem, shown NP-complete;
   simulated annealing approximates it better than greedy `[LIT]` (2105.13280).

## 3. Why it wins
Because it replaces "convince me by a run" with "compute a number that cannot improve
under any smoother". In the origin field this removed entire coarsening heuristics:
a bad coarse space is detected in milliseconds instead of by a failed solve.
**For us this is the generalisation device the programme most needs.** Every past
negative (A5, A8, A2) is a *measurement* on one partition; compatible relaxation gives
the measurement procedure that would tell us whether *any* partition of a given
instance could have helped — a bound on the whole line, not one point of it.

## 4. Complexity
Compatible relaxation: `nu` sweeps of a matrix–vector product on the F-only submatrix,
i.e. `O(s nnz(A) / s)` with s = number of samples; typically 5–10 samples. On TSP the
"matrix" is a candidate graph with `nnz ≈ 10n`, so a full estimate is `O(nu * 10n)`
work — linearithmic and cheap. The two-level operator needs `P^T A P`, i.e. one
sparse–sparse product: still cheap for TSP's candidate graph. `[LIT]` for the
algorithmic shape; constants `[LIT-UNVERIFIED]`.

## 5. Implementations
`PyAMG`, `hypre` (BoomerAMG), `AMGCL`, `PETSc`/GAMG provide compatible relaxation in
setup for RLX/CR criteria. None read in this session; licences **not read**. For a TSP
diagnostic we need only ~100 lines; `networkx`/`scipy.sparse` suffice.

## 6. Preconditions and known limitations
Requires an SPD operator whose "smooth error" is meaningful. The TSP analogue has no
SPD operator; the honest analogue must be built (K6-B4-006: the Laplacian of the
tour's own candidate graph), and *that* is where the transfer is weakest — round 5's
`X5-A5-003` already showed a graph-Laplacian energy carries less signal than edge
count. Compatible relaxation would measure a surrogate problem, not the TSP.

## 7. TSP sub-problem match
`COARSE` quality measure, `DECOMP` diagnostic. What it computes: for a candidate
partition of V into C ∪ F and a chosen interpolation derived from the tour
(K6-B4-003), the *experimental convergence factor* of the associated discrete operator.
If that factor is ≈ 1 on every partition found by a geometric or graph partitioner on
our instances, then **no** multigrid-style coarse correction can work on those
instances, whatever the move set — this is the only route to turning `E5-A5-001` from
an observation about one move set into a statement about a class of methods.

## 8. Transfer: whole algorithm or mechanism only
`analogy-only` as a solver; `mechanism` as a measurement. Be explicit: the AMG
iteration itself is *not* proposed for TSP. What transfers is the practice of
computing a coarse-space quality number before building the method that relies on it.

## 9. Target instance families
All; the point is to produce a *per-instance* number. The interesting prediction is
that clustered instances (where a coarse space looks plausible) and uniform instances
(largest torus-like `Ω(√n)` TSP constant, `[LIT-UNVERIFIED]` Beardwood–Halton–Hammersley)
get different factors; if they get the same factor the instrument is vacuous.

## 10. Integration with LKH or our stack
Standalone diagnostic stage in `tsp/routes/r6_b4/quality.py`: input = instance + a
partition (from LKH's fixed edges, from k-means on coordinates, or from geometry);
output = `rho_CR`, experimental factor, and the Dörfler concentration of the estimator
(K6-B4-001). No LKH modification. This is the cheapest possible "should we even try"
gate.

## 11. Expected gain and its source
`[HYP]` Expected *solver* gain 0 — this record is nominated only if it can
**falsify or generalise** a closed line. Its value is (i) a negative that covers all
partitions, not one, and (ii) a guard against block 2 re-proposing a coarse scheme.
Predicted outcome: `rho_CR` ≈ 1 for every partition tried on clustered instances
(i.e. coarse correction is empty for a reason stronger than move-set choice) —
falsified if some partition yields an experimental factor well below 1 while the
2-opt-optimal tour still cannot be improved by it.

## 12. Expected cost
Per partition estimate: seconds at n ≤ 5k with the n ≤ 5000 float-matrix cap of
charter §6. Amortised: once per instance.

## 13. Minimal falsifiable experiment
Instances: three dev instances, one clustered, one uniform, one grid (IDs fixed from
`data/raw/tsplib/INDEX.json`). Partitions: (a) k-means with k ∈ {4, 16, 64}; (b) the
connected components of the tour after deleting its longest edges (this is the
tour-derived partition of K6-B4-004). Compute `rho_CR` for each. Control: the same
estimate with a random partition of the same block sizes. Threshold: report the
numbers; pre-register only that *if* no partition gives an experimental factor < 0.9
while the tour is improvable by 3-opt (the `E5-A5-001` 5/17 pattern), the coarse-space
line is closed for the instance class. Command shape:
`OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b4.quality <inst> <partition>`.
Cost ≤ 10 CPU-min.

## 14. Prior TSP attempts
Searched arXiv this session ("algebraic multigrid", 150 hits scanned; "coarse-grid
selection") — no TSP use of compatible relaxation or of a coarse-space quality measure
found. The nearest programme evidence is `E5-A5-001` (one move set) and `E5-A8-003`
(exact containment in a restricted objective); this record adds an *a priori* measure.

## 15. Risks and kill criteria
1. **Surrogate drift**: the operator we can measure is not the TSP, so a small factor
   proves nothing about the tour and a large factor is the only usable outcome. The
   record is one-sided evidence by construction.
2. **Partition search is NP-hard** (2105.13280) — we will test three partitioners, not
   the best one possible, and must say so.
3. Kill if the random-partition control gets factors indistinguishable from the
   structured partitions: then `rho_CR` is measuring the smoother, not the coarse space.
