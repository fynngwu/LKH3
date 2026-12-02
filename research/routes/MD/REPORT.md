# M-D — Dynamics & topology of the TSP solution space: state report

**Historical Round 1 report.** For current definitions, scope and evidence, use the [Round 3 handoff](HANDOFF.md#round-3-handoff--m-d-2026-12-02-asiashanghai). In particular the drafted two-count/double-bridge identification and barrier-distance wording below are superseded by [D-MD-006](../../definitions/D-MD-006-kick-conventions.md) and [L-MD-002](../../lemmas/L-MD-002-minimax-and-activation-barriers.md).

Route: **M-D** (`math-dyn` / this session owner `large-n`), shared task `task-10`.
Status: **code-ready, unmeasured** (session ended by user before the family sweep).
KB records: **none published** (definitions below are drafts, marked unverified per handoff
instruction — no filler records). No conjectures have been tested; drafts listed in
`HANDOFF.md`.

Read first: `research/MATHEMATICS_PROGRAM.md`, `research/registry.md`, this file,
`research/routes/MD/HANDOFF.md`, code `tsp/routes/md_dyn/descent.py`.

## 1. The object (definitions, drafts, unverified)

Notation: instance = complete graph `K_n` with metric costs `c_ij` (Euclidean unless
stated), `n <= 9` for exhaustive work.

**Draft D-MD-001 (tour state space and 2-opt move graph).**
A *tour* is an undirected Hamiltonian cycle on `[n]`. Canonical representative:
`(0, p_1, ..., p_{n-1})` with `{p_1,...,p_{n-1}} = {1,...,n-1}` and `p_1 < p_{n-1}`
(rotations fixed at 0, orientation fixed by the inequality). Thus
`|X_n| = (n-1)!/2` = 60, 360, 2520, 20160 for n = 6,7,8,9.
The *2-opt move graph* `G_n` has vertex set `X_n`; two tours are adjacent iff one is
obtained from the other by a single 2-opt move (cut two non-adjacent edges, reverse the
segment between them). Every vertex has degree `M = C(n,2) - n` (27 for n=9) in the
simple-move sense (moves are counted as cut-edge pairs; a move may return its own tour
only for degenerate n, not for n>=5).
Exact move order used everywhere (needed for deterministic tie-breaks): pairs
`(i,j)`, `0 <= i < j <= n-1`, `j >= i+2`, excluding `(0,n-1)`; move `(i,j)` reverses
positions `i+1..j`.

**Draft D-MD-002 (descent maps, attractors, basins, basin-size distribution).**
For a tour `T` let `N(T)` be the set of its 2-opt neighbours.
*Best-improvement map* `B(T) = argmin_{S in N(T)} c(S)` if `min c(S) < c(T)`, else
`B(T)=T`; ties broken by the first move in the fixed order (deterministic, not
lexicographic).
*First-improvement map* `F(T)` = neighbour of the first move in the fixed order with
`c(S) < c(T)`, else `T`.
Both are strictly cost-decreasing except at fixed points; hence every orbit terminates
at a fixed point. Fixed points of `B` (equivalently of `F`) = *2-opt local optima* =
*attractors*. The *basin* of an attractor `a` is
`Bas(a) = {T in X_n : orbit of T under the map ends at a}`; basins partition `X_n`.
*Attractor count* `K`, *basin-size distribution* `(|Bas(a)|/|X_n|)_a`,
*basin entropy* `H = -sum_a p_a log p_a`, *optimal-basin mass* = total mass of the
basins of attractors whose cost equals the global optimum, *depth* of a state = number
of descent steps to its attractor.

**Draft D-MD-003 (double-bridge kick set and attractor transition graph).**
A *double-bridge kick* of a tour `T` is obtained by cutting 4 edges and reconnecting the
4 resulting paths in one of the two non-identity single-cycle ways (for each 4-subset of
edges there are exactly 3 distinct undirected tours: `T` itself + 2 double bridges).
The *attractor transition graph* `H_n` has vertices the 2-opt attractors; there is a
directed edge `a -> b` with multiplicity = number of distinct double-bridge kicks of the
canonical tour of `a` whose descent orbit ends in `b`. `self_loop_frac` = fraction of
kicks returning to the same attractor (kick failure rate); `n_components`, `diameter`
of the symmetrised graph; transition matrix `P` = row-normalised counts;
`spectral gap = 1 - |lambda_2(P)|`.

**Draft D-MD-004 (barrier distance).**
Barrier distance `beta(a,b)` = minimum number of double-bridge kicks + descent steps (or
minimum number of kicks) needed to move from basin `a` to basin `b`; equivalently graph
distance in `H_n`. (Defined for later; no computation yet.)

## 2. What has been computed exactly (one instance only, sin of the selftest)

`descent.py --selftest --selftest-n 6` and `... --selftest-n 7` build a random instance
from `numpy.random.default_rng(12345+0)` coordinates in `[0,1)^2` and cross-check the
vectorised engine against a naive pure-Python descent. Both **PASS**: root assignment and
basin sizes identical for `best` and `first`.

| n | states (n-1)!/2 | op | K attractors | note |
|---|---|---|---|---|
| 6 | 60 | best | 1 | all 60 tours descend to the unique fixed point (= optimum) |
| 6 | 60 | first | 1 | same |
| 7 | 360 | best | 1 | all 360 tours descend to the unique fixed point |
| 7 | 360 | first | 1 | same |

Interpretation: for these two *single random instances* the 2-opt landscape is
unimodal from every starting tour (K=1). This is a selftest artifact, NOT a family
result: it is one instance per n, not sampled, and must not be used as evidence for any
conjecture until the sweep below is run. The fact that K=1 for both operators implies
the unique attractor is the global optimum (the optimum is always a fixed point).

## 3. Code (complete, cross-checked, never run over families)

`tsp/routes/md_dyn/descent.py` (numpy only, single process):
- `gen_instances(n)`: deterministic families — uniform (3 seeds), regular polygon
  "circle" (convex position, symmetric, exact ties), jittered circle, collinear (2 seeds),
  two-cluster (2 seeds); 9 instances per n.
- `enumerate_states`, `encode` (base-n code), `build_moves`, `neighbour_arrays`
  (fully vectorised: all `|X_n| x M` neighbours built at once, canonicalised, looked up
  by binary search in the sorted code array).
- `descent_map(op=best|first)` with hard assertion that every non-fixed step decreases
  cost; `attractor_roots` (pointer doubling), `descent_depths`, basin sizes/entropy,
  optimal-basin mass, attractor cost gaps; `basin_connectivity` (label propagation
  restricted to same-basin edges) to test whether basins are connected in `G_n`.
- `double_bridge_kicks` (enumerates all 4-cut reconnections, dedupes canonical tours),
  `transition_graph`, `graph_stats` (connectivity, diameter, `|lambda_2|`, spectral gap,
  second singular value).
- `selftest` = independent naive implementation cross-check (n=6,7 PASS).
- Outputs when run: `data/instances.json`, `data/descent_stats.csv`,
  `data/transition_stats.csv`, `data/transition_graphs.json`,
  `data/raw/<instance>_<op>.npz` (target/root/cost/depth arrays), `data/raw/*_transition_counts.npy`.
  Data dir was created empty; no sweep output exists yet.

## 4. Position / obstacle

Position: definitions are precise enough to publish as D-MD-001..004 immediately after one
verification read; the engine is finished and self-checked; **zero family data**.
Obstacle: session ended during first M-D block (programme pivot consumed the block; no
scientific blocker). Nothing was tried and failed. No experiments are running/resumable.
