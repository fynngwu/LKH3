# K6-B4-004 — Restriction/prolongation derived from the tour itself (tour-derived coarse space)

- **Domain:** numerical mathematics — two-level / multiscale coarse spaces built from local solves
- **Route:** B4
- **Owner:** b4-multiscale2
- **Date:** 2026-12-04
- **Status:** deep-dive, nominated
- **Maturity:** research-frontier (numerical homogenisation and MsFEM are mature as theory)
- **Modules:** COARSE, DECOMP, SUBSOLVE, MERGE
- **Scores:** gain=3 match=4 scope=4 overhead=2 difficulty=4 maturity=2 novelty=5 cheap=3 → priority=16
  (arithmetic: 3+4+2+5+3 − 2 − 4 = 11; the sheet value is **11**.)
- **Sources:** fetched this session —
  - https://arxiv.org/abs/2110.02160 — the a-posteriori review; supported only the
    equilibrium/residual framing used in §3 (no coarse-space claim taken from it).
  - https://arxiv.org/abs/1703.10240 — coarse-space *quality* as a measurable two-level
    quantity; used for the invariant in §3.
  - https://arxiv.org/abs/2105.13280 — partitioning is NP-complete; used for §6(iii).
- **Programme sources (read in this repository, not fetched URLs):** `E5-A8-003`
  (coarse moves ⊂ S1(T) ⊂ all tours; scalar contraction under-estimates), `T5-A2-001`
  (exact S1 block DP with interface matrices and ports), `T5-A2-002` (port state
  universe and the free-port closure defect), `T5-A8-001` (min-plus merge = exact
  path Schur complement, restricted in the tour), `E5-A5-001` (coarse move empty at
  every 2-opt optimum), `X5-A2-002` (fixed-path block classes strictly worse than F*).

## 1. Origin problem and history
Coarse spaces in multiscale PDE methods (MsFEM, numerical homogenisation, AMGe) were
built **from local solves on the mesh**: each coarse basis function is the fine
solution of a local problem driven by the coarse data, so the coarse space adapts to
the coefficient instead of the mesh. Its lesson for us: the coarse object need not be a
geometric partition; it can be **derived from the operator's own local behaviour**.
For TSP the only object that "knows the fine behaviour" is the tour itself.

## 2. Core mechanism and data structure
The tour-derived hierarchy, concretely (this is the new content of the record):

**Anchor partition from the tour (level 1).**
1. Sort the candidate-graph edges of the current tour `T` by length, descending.
2. Cut `T` at its `k` longest edges: `T` splits into `k` arcs `A_1..A_k`, each a
   contiguous segment of the tour. These arcs are the **coarse vertices**. Every coarse
   vertex is a subsequence of `T`, hence **every arrangement of the arcs around a
   cycle is a tour** by construction — no geometry involved, no expansion step.
3. The coarse state is `(order of arcs, direction of each arc)`. This is *exactly*
   E5-A5-001's "coarse move", but with the partition **chosen by the tour** rather
   than handed to it.

**Restriction `R` (fine tour → coarse state).** Read off the runs of the anchor labels
around `T`; if an arc is split into several runs the state stores each run with its
position (this is the only lossy step, and it is measurable).

**Prolongation `P` (coarse state → fine tour).** Concatenate the arcs in the coarse
order, each in its stored direction, and **close** the last arc to the first: a tour
of V, always. Two variants give the interesting contrast:
- `P_fix`: internal arc order fixed (= E5-A8-003's S1 restricted tour; guaranteed).
- `P_ports`: each arc's entrance/exit ports are re-decided by a *local* interface
  computation — the T5-A2-001 interface matrix `T_l(a,b)` of each arc, port costs
  charged across arc boundaries. This is the multi-port prolongation that T5-A8-001 says
  the min-plus merge cannot reproduce exactly; it is *here*, in `P`, that the tour
  analogy has its Schur-complement defect, and the defect is **measurable**.

**Smoothed prolongation (one extra define-operator step).** Apply `m` 2-opt sweeps to
the prolonged tour restricted to arc boundaries before evaluating: the analogue of
"one smoothing step after coarse correction".

## 3. Why it wins
The invariant: **`P ∘ R` is the identity on tours whose arcs are unsplit**, so coarse
search can only ever move along directions that are tours all the way. The prior
negatives are all about a *fixed* partition supplied from outside; here the partition
follows the tour's own long edges, which is the only partition for which "the coarse
error component" (long edges) and "the coarse space" (arcs) are the same object.
Whether that helps is a hypothesis, not a claim.

## 4. Complexity
Step 1–2: `O(n log n)` (sort). Restricted S1 solve on k blocks: `O(2^k k^2 p^3)` by
T5-A2-001 (p = max ports) — use T5-A2-002's 10-state four-port universe to make `k` the
only blow-up knob. `P_ports` adds one interface-matrix computation per arc: `O(n_a^2)`
per arc, `O(n^2/k)` total.

## 5. Implementations
No existing TSP implementation; T5-A2-001's DP and T5-A2-002's `Multiport_S` are
implemented in `tsp/mathtools` (`coarsen.py`) and the r5_a2 route. Licences: the TSP
code is ours. FEM MsFEM has no drop-in analogue.

## 6. Preconditions and known limitations
(i) The tour must have `k` long, clearly separated edges; on a mature tour they exist
(E4-RE-002: `OPT Δ LKH` is 3–6 small cycles) but they are not necessarily the *long*
edges. (ii) When arcs are interleaved, `R` loses information. (iii) Partition quality
is NP-hard in general (2105.13280) — the tour-derived rule dodges this by *not*
optimising the partition.

## 7. TSP sub-problem match
`COARSE` + `MERGE`. It computes: for the anchor partition, the best coarse ordering
and port assignment, then prolongs and smoothes. Module-perfect fit; unlike the A5/A8
versions, this one is a full two-level scheme.

## 8. Transfer: whole algorithm or mechanism only
`whole` (a two-level scheme, implemented from T5-A2-001 + T5-A2-002) with `mechanism`
caveats: the prolongation is not exact (T5-A8-001(4)).

## 9. Target instance families
All; expected strongest on clustered/multi-scale (long gaps between clusters become the
cut edges). n = 1k–20k dev.

## 10. Integration with LKH or our stack
Standalone stage: take an LKH tour (tour file or in-memory), build the anchor
partition, run the restricted S1/port solve, prolong, smooth by 2-opt, keep if better
(with the E5-A7-002 zero-gain-exit control as the guard). No `SRC/` patch needed for
the first test.

## 11. Expected gain and its source
`[HYP]` Source: *reaching a different basin* — the coarse solve can move several arcs
at once and then lace them optimally, which 2-opt descent from a 2-opt optimum cannot
(the C5-A5-001 "pre-optimal only" reading is exactly this: the coarse operator acts
before descent). Predicted gain 0.1–0.5 % walk on clustered/multi-scale dev
instances; falsified if < 0.05 % on 6 dev instances at equal budget and seeds.
Explicitly: **not** claimed at a 2-opt optimum, because E5-A5-001's zero is a move-set
property and the port variant is a *different* move set that must be measured, not
inferred.

## 12. Expected cost
Seconds per invocation at n ≤ 5k: sort + S1 DP with k ≤ 10. `O(2^k)` DP is the wall;
k must stay ≤ 12.

## 13. Minimal falsifiable experiment
Instances: 6 dev instances (2 clustered, 2 multi-scale, 2 uniform). Control: LKH single
run, same seed, same wall budget, zero-gain-exit control as in E5-A7-002. Treatment:
LKH then this stage once (or in a loop with a cap). Metric: per-instance paired cost
after equal total wall time, 5 seeds. Threshold: median relative improvement ≥ 0.05 %
with ≥ 4/6 instances non-negative, paired sign test p ≤ 0.1. Cost ≤ 60 CPU-min.

## 14. Prior TSP attempts
In-repo: `E5-A8-003` (Walshaw multilevel coarsening = restricted S1 objective, closed
as a solver), `E5-A8-002` (progressive splits, no tour analogue), `E5-A5-001` (coarse
reordering zero at 2-opt optima). Searched arXiv this session: "multilevel travelling
salesman", "graph coarsening travelling salesman" — no hits. **Mechanism difference
from the closed line**: those used a partition fixed in advance (geometry or
clustering) and a scalar contraction; this one derives the partition from the tour's
own long edges and prolongs through the multi-port interface (T5-A2-002), which the
closed records explicitly left open in their own "Open Questions".

## 15. Risks and kill criteria
1. **Same zero**: if arcs chosen by long edges are almost always unsplit at a 2-opt
   optimum, the coarse search sees a degenerate (single-run) state and does nothing —
   measure the run-count distribution *first*; if median runs > 3k/2, the partition is
   not honoured by the tour and the scheme is S2, not S1.
2. **Port-free defect**: T5-A2-002(3) — crossing the boundary twice through the same
   port pair is not representable; if it happens at most arcs, the port variant is
   broken.
3. **DP blow-up** for k > 12: no usable coarse solve.
Kill if 1 or 2 hold on two of six instances, or if the gain is inside seed noise.
