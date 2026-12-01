# `tsp/mathtools` — API contract

Shared mathematics toolkit for the TSP research programme. **Owner:** route TOOL.
Seven other routes import this code, so this file is a contract: signatures,
semantics, complexity, memory, determinism and hard limits are binding.
Behaviour changes require a note in `research/notes/tool-mathtools.md`.

```
taskset -c 15 .venv/bin/python -m tsp.mathtools.selftest          # 112 checks, ~13 s, exit 0 = all green
taskset -c 15 .venv/bin/python -m tsp.mathtools.selftest --quick  # ~4 s
taskset -c 15 .venv/bin/python -m tsp.mathtools.selftest --only exact,altstruct
taskset -c 15 .venv/bin/python -m tsp.mathtools.selftest --list
```

Modules: `tourio`, `exact`, `altstruct`, `lpmatrix`, `local`, `enumerate`,
`dual`, `refdiff`, `selftest`. Not yet shipped: `geometry`, `stats`, `basin`.

---

## Conventions (all modules)

* **Vertices are 0-based** (`0..n-1`). TSPLIB files are 1-based; conversion only at the IO boundary.
* **A tour is a `list[int]`** of all vertices, cyclic (no repeated start vertex).
* **An edge is a `frozenset({a, b})`**; an edge set is a `frozenset` of edges (hashable, orientation-free).
* **Distance matrices are `np.int64`, shape `(n, n)`**, symmetric, zero diagonal, non-negative for `exact`.
* **Determinism:** no function uses unseeded randomness. Where ties exist the rule is stated per function.
* `.venv/bin/python` is required (system python3 lacks numpy).

---

## `tourio`

| function | returns | cost / memory | notes |
|---|---|---|---|
| `load_instance(name_or_path)` | `tsp.harness.Instance` | O(file) | name, stem or path |
| `distance_matrix(name_or_path)` | `(n,n) int64` | O(n²), 8n² B | bit-identical to `Instance.tour_length` |
| `instance_matrix(inst)` | same | same | GEO/EUC_2D/CEIL_2D/ATT |
| `tour_cost(D, tour)` | `int` | O(n) | cyclic length |
| `edges(tour)` | `frozenset` | O(n) | |
| `is_tour(tour, n=None)` | `bool` | O(n) | permutation test |
| `tour_from_edges(E, n=None)` | `list[int]` or `None` | O(n) | `None` if not a single cycle |
| `canonical_tour(tour)` | `list[int]` | O(n) | rotate to 0, orient so `t[1] < t[-1]`; equals `tour_from_edges(edges(t))` |
| `read_tour_file` / `write_tour_file` | 0-based list / cost | O(n) | |
| `check_tour_0based(inst, tour)` | `(ok, length, note)` | O(n) | delegates to `harness` |
| `find_reference_tour(inst_or_name)` | `Path` or `None` | O(#tours on disk) | verified reference tours only |
| `tsp_file_for_matrix(D, name)` | `Path` | O(n²) | EXPLICIT FULL_MATRIX for LKH |
| `run_lkh(inst_path, budget, seed)` | `(tour0, cost)` or `(None,None)` | external | writes under `tsp/runs/` via harness |

---

## `exact`

Exact symmetric TSP for small `n`. Costs `int64`; sentinel `INT64_MAX//2`; no float ever decides a tie.

**Tie rule:** in every DP state the predecessor with the **smallest vertex index** wins; the reconstructed tour is passed through `canonical_tour`. The C and Python backends return the *identical* value and tour (checked in selftest at n = 5, 8, 11, 13, 16).

| function | returns | limit | cost / memory |
|---|---|---|---|
| `held_karp(D, return_tour=True, start=0)` | `(opt, tour)` or `opt` | n ≤ 18 | O(n²2ⁿ); 8·n·2^(n-1) B (+1 B/state parents in C) → 213 MB at n=18 |
| `held_karp_value(D, start=0)` | `int` | n ≤ 18 | same |
| `brute_force(D, return_all=True)` | `(opt, tours)` / `(opt, tour)` | n ≤ 9 | O((n-1)!·n) |
| `count_optimal_tours(D, cap=100000)` | `int` or `None` | n ≤ 12 | O(n²2ⁿ), 16·n²2ⁿ⁻¹ B |
| `enumerate_optimal_tours(D, cap, with_flag=False)` | tours / `(opt,tours,truncated)` | n ≤ 12 | O(n²2ⁿ) + #tight-arrows |
| `all_tours_count(n)` | `(n-1)!/2` | — | O(n) |
| `c_backend_available()` | `bool` | — | gcc compiled once into `$TMPDIR/mathtools_hk_<uid>/` |

**Counting convention (M-C depends on this).** `count_optimal_tours` counts
**edge-set classes**, not sequences: the DP counts directed optimal tours from
0 and divides by 2, so the `2n` rotation/reflection representations of one tour
collapse to 1. All-ties `n` gives `(n-1)!/2` (n=8 → 2520, verified).
`cap` is **censored**: `None` means "more than cap", never a wrong number.
`enumerate_optimal_tours` deduplicates by edge set (necessary when zero-cost
edges let the tight-arrow walk reach one tour by several arrow paths) and
returns `truncated=True` when it hit the cap, keeping the lexicographically
smallest tours.

---

## `altstruct` — symmetric-difference structure (D-MA-001, corrected)

`deg_D(v) = 4 − 2·m(v) ∈ {0, 2, 4}`. `m(v)=0` (degree 4) is the case the
original theory dropped; such vertices make alternating trails **share vertices**
and make the decomposition **non-unique** (`2^{z(D)}` decompositions).

| function | returns | cost |
|---|---|---|
| `symmetric_difference(T, Tp)` | `frozenset` | O(n) |
| `t_edges` / `tp_edges(T, Tp)` | edges only in T / T' | O(n) |
| `degree_formula(T, Tp)` | `{v: 4-2m(v)}` | O(n) |
| `degrees(E)` | `{v: deg}` (zeros omitted) | O(|E|) |
| `decompose_alternating_trails(T, Tp, D=None, costs=None, transition_choice=0)` | `list[Trail]` | O(n log n) |
| `verify_decomposition(T, SD, trails)` | `bool` | O(|SD| log) |
| `count_decompositions(SD)` | `2^{z(D)}` | O(|SD|) |
| `count_trails(SD)` | `z(D)` = #degree-4 vertices | O(|SD|) |
| `is_simple_cycle(E, n=None)` | `bool` | O(|E|) |
| `is_alternating_trail(T, walk)` | `bool` | O(k) |
| `exchange(T, SD)` | tour or `None` | O(n) |
| `symdiff_size(T, Tp)` | `(|T\T'|, |D|)` | O(n) |
| `k_opt_distance(T, Tp)` | `|T\T'|` | O(n) |
| `verify_symmetric_difference(T, Tp)` | full report `dict` | O(n log n) |

**`Trail`**: closed walk `v0,e1,v1,...,v0` with alternating `T`/`T'` edges;
fields `vertices`, `edges`, `simple` (no repeated vertex), `gain`, `closed_path`.
A trail may be **odd** (an even number of edges is not guaranteed — only
vertex-simple cycles have it); the real invariant is colour balance
`|C∩T| = |C∩T'|`, which `verify_decomposition` checks.

**Decomposition is a transition system**, not a greedy walk: at each degree-4
vertex the 2 T-edges are paired with the 2 T′-edges (2 choices ⇔
`transition_choice`), then Euler tours are traced. A trail closes when the
pairing points back to its **starting edge**, not when the walk reaches the
start vertex. `count_trails` (= z(D)) is *not* the number of trails in a
decomposition; use `len(decompose_alternating_trails(...))`.

---

## `lpmatrix` — LP construction of matrices with prescribed local optima

`exists_matrix_making_tour_local(n, k, metric=False, extra_rows=None, min_dist=None, budget=None)`
→ `LPResult(.delta_star, .matrix, .witness, .far_tour, .feasible, .counterexample_exists)`.

* One LP per `(n, k, metric)`: all tours on `n` labelled vertices are
  relabelling-equivalent and the constraints are relabelling-invariant, so fixing
  `T = (0,1,…,n-1)` loses no generality; only the far tour `T*` varies and it is
  enumerated.
* Constraints: `c ≥ 0`, `c(T') − c(T) ≥ 0` for every `T'` with `0 < |T\T'| ≤ k`,
  `c(T) − c(T*) ≥ δ`, triangle inequalities in metric mode, plus the normalisation.
* **Normalisation is the EQUALITY form `Σ_e c_e = 1`.** The Lead's validated
  `research/audits/artifacts-v2/ext1-lp-thresholds.py` uses the **slack** form
  `Σ_e c_e ≤ 1`; route-ma's `exactlp.py` uses the equality form. Both give the
  same `δ*` when a witness exists (rescaling by `1/s` is homogeneous of degree 1
  and only increases the gap; the equality set is contained in the slack set).
  **`δ*` is unit-sum-normalised and NOT comparable to raw edge weights.** A table
  must state which form it used.
* `δ` is explicitly bounded by `n` (valid: `δ ≤ c(T) ≤ n·max c ≤ n·Σc`), which is
  needed because HiGHS otherwise reports the model unbounded.
* Determinism: far tours in fixed lexicographic order, strict `>` keeps the
  earliest; HiGHS default mode. Compare `δ*` with a tolerance across HiGHS versions.
* Cost: LP with `n(n−1)/2 + 1` variables and `O(#tours + n³)` rows;
  practical to `n = 8`, minutes at `n = 9`.

`verify_witness(matrix, k, metric=False, tol=1e-7)` → `{"local", "optimal", "gap",
"costT", "best_cost", "worst_neighbour_delta", "n_tours", "metric_ok",
"improving_neighbours"}` — **brute force over all tours**; always use this on a
witness before publishing a threshold.

---

## `local` — neighbourhoods and local search

Neighbourhoods are defined by 2-opt distance (`0 < |T\T'| ≤ k`), which is
family-agnostic, so "no improving move" is a statement about all moves of that
strength, not just those a generator emits.

| function | returns | cost |
|---|---|---|
| `two_opt_moves(T)` | `(i, j)` pairs, `n(n-3)/2` of them | O(n²) |
| `two_opt(T, i, j)` | neighbour tour | O(n) |
| `two_opt_gain(D, T, i, j)` | exact int gain | O(1) |
| `or_opt_moves(T, max_seg=3)` | `(start, length, insert_pos, rev)` | O(n²·max_seg·2) |
| `or_opt(T, ...)` / `or_opt_gain(D, T, ...)` | tour / exact int gain | O(n) / O(1) |
| `three_opt_moves(T)` | `(i, j, k, kind)`, kind 1..7 | O(n³·7) |
| `three_opt(T, move)` | tour or `None` | O(n) |
| `apply_move(D, T, move)` | tour | O(n) |
| `tour_gain(D, T, Tp)` | `c(Tp) − c(T)` | O(n) |
| `neighbours_exhaustive(D, T, k=2)` | `[(cost, tour, r)]` sorted | `O(C(n,r)·C(N−n,r)·n)`; n≤10 k≤3, n≤12 k=2 |
| `is_2opt_local(D, T)` | `bool` | O(n²) |
| `is_k_opt_local(D, T, k)` | `bool` (exact) | as above |
| `improving_moves(D, T, families, max_seg)` | `[(gain, desc)]` sorted | depends on families |
| `best_improving_move(...)` | `(gain, desc)` or `None` | same |
| `descend(D, T, families, strategy="first"|"best", neighbour_lists=None)` | `(tour, cost, history)` | 2-opt/or-opt O(n²) per step |
| `ils(D, T, iterations, seed, accept="improve"|"equal")` | `(best_tour, best_cost, history)` | iterations × descent |
| `double_bridge(T, seed=0)` | tour | O(n) |

Determinism: generators are in fixed order; `descend` is first-improvement in
that order (`strategy="best"` breaks ties by descriptor); `ils` is seeded.
`neighbour_lists` restricts 2-opt to candidate edges — a **heuristic** scan,
say so in any write-up. Validated: the 2-opt generator equals the exhaustive
distance-2 set; every 3-opt reconnection is at distance ≤ 3; the 3-opt family
agrees with exhaustive search on random cases (it covers 101 of 116 tours at
distance ≤ 3 for n=8; the rest need 4-opt).

---

## `enumerate`

| function | returns | cost / limit |
|---|---|---|
| `num_tours(n)` | `(n-1)!/2` | O(n) |
| `iter_tours(n)` | iterator, canonical lexicographic | n ≤ 12 |
| `all_tours(n)` | `list` | n ≤ 10 (181 440 tours ≈ 40 MB at n=10) |
| `tour_index(tour)` / `index_tour(n, i)` | mutually inverse bijections, `0..(n-1)!/2−1` | O(n³) |
| `all_local_optima(D, families, max_seg)` | `[(cost, tour)]` sorted | exhaustive O(#tours·n²); n ≤ 10 |
| `descent_targets(D, starts=None)` | `{cost: [attractors]}` | n ≤ 10 |
| `basin_sizes(D, starts=None)` | `{(cost, tour): count}` | n ≤ 10 |
| `random_instance(n, seed, kind)` | `int64` matrix (`euclid`/`random`/`constant`) | O(n²) |

Caution for M-C: on random Euclidean instances small `n` often has a **single**
local optimum (n=8 Euclidean → 1). "Few local optima" is a property of the
instance family, not a general fact; use `kind="random"` or tie-heavy matrices
to get multiplicity.

---

## `dual`

| function | returns | cost |
|---|---|---|
| `one_tree(D, pi=None, v=0)` | `OneTree(cost, bound, degree, edges, pi_sum)` | O(n²) |
| `held_karp_bound(D, iterations=200, ub=None, v=0, pi0=None, step0=None)` | `DualResult(pi, bound, ub, gap, gap_ppm, history)` | O(iters·n²) |
| `certified_exclusion(D, pi, ub)` | `frozenset` of edges | O(n²) / brute force for n ≤ 9 |
| `certified_exclusion_check(D, pi, ub)` | dict with `sound` | n ≤ 9 |
| `sensitivity(D, pi, edges=None)` | `{edge: {rc, slack, forced, in_one_tree, ...}}` | O(n²) |
| `max_edge_on_path(D, pi, tree_edges, u, v)` | `((a,b), weight)` or `None` | O(n) |
| `check_bound(D, pi, tours=None)` | `bool` | O(#tours·n) |

`bound = L(π) − 2Σπ` lower-bounds every tour cost (verified by brute force in
selftest). Subgradient ascent is fixed-iteration and deterministic; the returned
`π` is the **best** found, not the last. eil51 at 200 iterations: 422.489 vs the
426 optimum (99.18%).

**Honesty note on exclusion.** The tempting rule "`rc(e) > ub − L(π)` ⇒ excluded"
is **unsound in general** (exhaustive checking refutes it). `certified_exclusion`
therefore computes the **exact** set by brute force for `n ≤ 9`
(`is_certified(n)`), and for larger `n` returns a reduced-cost *candidate* set —
never treat it as a proof. "Forced edge" claims are similarly restricted to the
conservative condition documented in `sensitivity`.

---

## `refdiff` — reference optimum vs solver tour (EXT1-09)

**Research use only.** No evaluated algorithm may read reference tours or
optimal values (`research/algorithm_eval_protocol.md`); never import this from a
solver or a selection rule.

`diff_report(D, T_solver, T_ref, max_subset=4)` returns `k = |T\T*|`,
`gap`, the symmetric difference with degrees and `2^{z(D)}`, trails and their
gains (sum of gains == gap, L-MA-001), and:

* `independent` — each trail alone: `gain` and `is_tour`;
* `joint` — minimal trail sets that must be flipped together to stay a tour;
* `combining` — subsets whose members are individually non-improving but sum to a gain.

Pinned case (selftest, n=9): two trails with gains **+2 and +3**, each not a
tour alone, jointly a gain of **5** — "single moves raise the cost but combine to
lower it". Cost O(2^t) with `t` trails; cap via `max_subset`.

---

## Limits summary

| item | limit | reason |
|---|---|---|
| `held_karp` | n ≤ 18 | 213 MB DP table |
| `brute_force` | n ≤ 9 | (n−1)! |
| `count_optimal_tours` / `enumerate_optimal_tours` | n ≤ 12 | 2ⁿ tables |
| `all_tours` / `all_local_optima` | n ≤ 10 | enumeration, not search |
| `lpmatrix` | n ≤ 9 | LP size (practical to 8) |
| `local.neighbours_exhaustive` | n ≤ 12 (k=2), n ≤ 10 (k=3) | combinatorial |
| `local.three_opt_moves` | n ≤ 150 practical | O(n³) |
| `dual` | n ≤ 5000 | dense O(n²) weights |
| `certified_exclusion` proof | n ≤ 9 | brute-force certification |
