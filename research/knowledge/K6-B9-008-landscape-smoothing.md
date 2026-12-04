# K6-B9-008 — Landscape smoothing (homotopic convex transformation) as multi-objectivisation

- **Domain:** statistical physics / ergodic theory of search spaces
- **Route:** B9
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** research-frontier
- **Modules:** INIT, COARSE, BUDGET, LOCAL
- **Scores:** gain=2 match=3 scope=3 overhead=4 difficulty=5 maturity=3 novelty=4 cheap=2 → priority=8
- **Sources:**
  - <https://arxiv.org/abs/2401.03237> (Wang, Shi, Sun, Liefooghe, Zhang, *A New Parallel Cooperative Landscape Smoothing Algorithm and Its Applications on TSP and UBQP*) — HC transformation for TSP exists, toy-unimodal construction is proved for UBQP, LSILS iterates HC + local search, PC-LSILS improves smoothing (abstract). Read in this session.
  - local `research/empirical-findings/E5-A5-001-coarse-reordering-never-improves-a-2opt-optimum.md` — the measured TSP analogue of "the smoothed objective's coarse structure is empty at a 2-opt optimum" (read).
  - local `research/notes/md-dyn.md` — unimodality on convex-position instances (K=1, optimal) and the K(n) result (read).

## 1. Origin problem and history
*[LIT]* The homotopic convex (HC) transformation smooths a combinatorial landscape by adding a convex toy objective: f(x) + λ·g(x) with g unimodal-of-known-structure and λ decreased to 0 along the run; for UBQP the authors construct and prove a unimodal toy of any size, and report an iterated variant (LSILS) and a parallel cooperative variant (PC-LSILS) that improves smoothing `[LIT]` 2401.03237. The idea has a statistical-physics reading: a smoothed landscape has lower barriers, so annealing or descent mixes better.

## 2. Core mechanism and data structure
For TSP the HC object is the "unimodal toy": the authors note HC exists for TSP `[LIT]` ibid. abstract ("homotopic convex (HC) transformation for the traveling salesman problem"). Implementation for us: g(tour) = total squared distance to a convex surrogate — the natural one is the *distance to a convex-position tour*, e.g. g(T) = Σ_e (|e| − 0)² penalising long edges, or (as this record proposes) g(T) = number of edges not in a fixed honeycomb/space-filling skeleton. Objective: c_λ(T) = c(T) + λ g_λ-norm; λ annealed λ_0 → 0 over segments. Data: the skeleton (O(n) edges from a space-filling curve or the convex hull layer), and the incumbent.

## 3. Why it wins
*[LIT]* In its own test beds smoothing lowered the depth/height of the landscape enough that local search improved `[LIT]` 2401.03237. *[HYP]* For TSP the gain must come from the *early* phase: at λ > 0 the optimum is closer to a structured tour, which helps construction and the first descents; at λ = 0 it is the original problem. The measured risk is E5-A5-001: at a 2-opt optimum the coarse (between-cluster) moves have exactly zero improvement, so the smoothed landscape and the true landscape have the same coarse structure there — smoothing can only act *before* the first 2-opt optimum.

## 4. Complexity
g evaluates in O(n); the λ-annealed descent is ≤ S sweeps per λ level with S ≥ 3 typical. Memory O(n). The cost is the extra descent passes, i.e. it spends budget on a different objective.

## 5. Implementations
No TSP-capable smoothing library was verified; the paper's code was not located/read (arXiv abstract only). The re-implementation for TSP is ~200 lines on top of LKH's tour file interface (compute g, perturb the tour to minimise g, run LKH, anneal λ), but needs a per-λ LKH invocation, which is expensive.

## 6. Preconditions and known limitations
1. A convex toy with the right distance normalisation; a bad g is a different problem.
2. λ must reach 0 before the end; otherwise the solver returns a smoothed solution.
3. On instances whose sets are already convex-position (circle, convex hull layers) the true landscape is unimodal (md-dyn K=1) and smoothing has nothing to do.
4. On grid/regular instances, ties dominate and every λ > 0 creates exact equal-cost levels — the constant-offset problem of K6-B9-005.

## 7. TSP sub-problem match
INIT (the smoothed objective shapes the construction), COARSE (it is a coarse-grained surrogate), BUDGET (the λ ladder spends trials), LOCAL (it needs LKH to descend under the surrogate, which requires a *different cost function* — an LKH patch).

## 8. Transfer: whole algorithm or mechanism only
**Mechanism only**, and only the λ-schedule + surrogate; the UBQP unimodality proof does not transfer.

## 9. Target instance families
Clustered/mixed with holes at n 1k–5k, where a structurally steep landscape exists; circle-like instances excluded.

## 10. Integration with LKH or our stack
Preprocessing stage: generate λ-perturbed tours with a Python g and use them as seeds, or patch LKH `Distance` via a cost-matrix override (`EXPLICIT` matrix files) and anneal λ by rewriting the matrix — slow and I/O heavy, but implementable without a source patch.

## 11. Expected gain and its source
*[HYP]* 0–0.5 % at 10 s on clustered instances, 0 on uniform. Source: better initial tours under a smoothed objective, not better local search.

## 12. Expected cost
Each λ level costs a matrix rewrite (O(n²) file I/O at n=5000: 200 MB) and a full LKH run; prohibitive at n ≥ 5k.

## 13. Minimal falsifiable experiment
| item | value |
|---|---|
| instances | c1k, g1k |
| control | LKH from its own construction |
| treatment | λ ∈ {0.1, 0.01} smoothing descent of 100 trials, then LKH on the true matrix |
| budget | equal total trials |
| seeds | 10 |
| success threshold | ≥ 8/10 seeds strictly better on c1k |
| cost | ≤ 60 CPU-min |
| artifact | `tsp/routes/r6_b9/smooth/` |

## 14. Prior TSP attempts
HC for TSP is reported by the fetched paper; the programme's own coarse-reordering census (E5-A5-001) is the negative that constrains *where* it can act. **Not the same line as E5-A5-001:** that asked whether a coarse *move* helps at a 2-opt optimum (no); this asks whether a smoothed *objective* produces better starting points (untested).

## 15. Risks and kill criteria
1. Gains disappear once λ → 0 and LKH descends to the same local optimum → no transfer.
2. The λ ladder's cost ≥ 10 % of budget with no measurable gain → close on cost.
3. On grid instances every λ creates exact ties → close for that family.
