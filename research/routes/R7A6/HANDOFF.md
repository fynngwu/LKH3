# R7A6 HANDOFF — separators, tree decomposition, boundary-state DP

Status at handoff (2026-12-07, route A6, ROUND 7): **partial. Instrument
partially built and partially verified; NO experiments run, NO records minted,
NO results tables.** The Lead stopped experiments on this route (subagent
concurrency cap 3) and takes triage of the module.

## What exists

`tsp/routes/r7_a6/separators.py` (381 lines, imports cleanly):

| callable | state | evidence |
|---|---|---|
| `exact_optimum(inst)` | **written, COMPARISON TO BRUTE FORCE NOT DONE**; see the "known bug" section — the cost DP is right, the tour reconstruction currently raises `AssertionError: broken parent chain` | none yet |
| `minimal_separators(adj, s, k)` | written; validated on 80 random graphs, n = 6…11, k = 1..3 | every returned set is a *minimal* separator (`S − v` no longer separates, brute force) and no returned set contains `s`; and `{minimal_separators(·, s, k) : s}` ⊆ `extremal_separators(·, k)` — 0 violations in 80 × 3 × n checks |
| `extremal_separators(adj, k)` | written; the **independent** reference for the above (naive maximal-pair fixpoint from every singleton, recomputed after each growth) | same run as above |
| `knn_adjacency`, `tour_adjacency`, `graph_adjacency` | written (tour edges ⊕ symmetrised k-NN; the matrix is taken from `tourlib.dmat`, i.e. the official distances) | not separately tested |
| `separator_profile(inst, tour, k=3)` | **NOT WRITTEN** | — |
| `boundary_dp(inst, tour, sep, frags)` | **NOT WRITTEN** | — |
| `--selftest` | **NOT WRITTEN** | — |

Nothing was run: no csv under `tsp/runs/r7_a6/exact/`, no LKH tours cached under
`tsp/runs/r7_a6/inputs/`, no `results/*.md`, no `E7-A6-00*` / `X7-A6-001`
records. The BRIEF's kill criterion (exact_optimum vs brute force at n ≤ 10)
is **not yet discharged**, so no number from this route may be cited.

## Known bug to fix first

`exact_optimum` reaches the correct DP value (`cost`) and verifies it against
`Instance.tour_length` after reconstruction; the **reconstruction** fails.
The parent table is keyed `par[j, S]` = predecessor of `j` in state `(j, S)`;
the back-walk is currently written

```python
order, S, j = [], full - 1, last
while j >= 0:
    order.append(j)
    prev = int(par[j, S]); S ^= 1 << j; j = prev
```

and the chain breaks at `n = 6` (`AssertionError: broken parent chain
(S=0, order=[0, 3, 2, 4, 1], ncalls=1)`). Either record `par[keyed by the
target state (j, S|1<<j)]` in the relaxation loop of `exact_optimum`, or walk
with the state that still contains `j` **before** clearing the bit. The
`_DBG` counter at line 130 is a leftover debug aid — remove it with the fix.
A one-line `par` fix is all that stands between the DP and the kill criterion:

```
taskset -c 7 .venv/bin/python -m tsp.routes.r7_a6.separators --selftest
```
(after the selftest is written: n = 6…10, 20 random instances vs *all*
`(n-1)!` permutations through the official matrix).

## Design decisions the next block should keep

* **Enumeration is only over the closed neighbourhood `AS(s) = {s} ∪ N(s)`.**
  Justification (recorded because it is the soundness argument for the search
  space): if `T` separates, a minimal `s`-separator `S ⊆ T` with `s` outside
  `S` exists; choosing `s`'s side of `G − S` as `{s} ∪ N(s)` gives `S ⊆ AS(s)`.
  So `{minimal_separators(adj, s, k) : s ∈ V}` is complete for minimal
  separators of size ≤ k. `extremal_separators` (all maximal `s`-separators,
  any `s`) is the independent superset oracle; a minimum separator is always
  extremal.
* **`separator_profile` semantics to implement:** parts are unions of
  components of `G − S` with `|part| ≥ n / PART_DEN` and `≥ 2` parts
  (this subsumes the literal "components" wording of the BRIEF; report the
  literal `max_min_block` too); `size = 0` when `G` itself is already
  disconnected; also report `max_min_block_one_side = max_S max_comp|G − S|`
  over all **minimal** separators of size ≤ k (a lower bound on treewidth via
  T5-A6-001 — this is the number that turns "no separator" into a proved
  treewidth lower bound).
* **`boundary_dp` must be exact for the stated class**: each fragment one
  contiguous block, either orientation, blocks ordered; every fragment has a
  port in the separator (or is a component singleton), so every tour is exactly
  one arrangement — *no* tour is excluded (contrast X5-A6-001, where the locked
  edges were interior). Use `tourlib.arrangement_cost` (expands and measures
  with `Instance.tour_length`) as the cost function so the ★ identity is
  checked rather than assumed; brute-force oracle = all `(m−1)! · 2^m`
  arrangements on a 4-component toy. Report `m`, `2^m` states (the arrangement
  DP) vs the exact space `(n−1)!/2` and vs the supernode relaxation space
  `(m−1)!/2` (§3.2 accounting), and whether the exact boundary optimum is
  *strictly* cheaper than the tour's own pairing.

## Exact commands used so far (all ≤ seconds, core 7)

```
.venv/bin/python -m tsp.routes.r7_common.tourlib --selftest          # 0 failures
taskset -c 7 OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r7_a6/separators.py --selftest   # NOT YET IMPLEMENTED
```

The random-graph checks of `minimal_separators` vs `extremal_separators` were
run as throwaway scripts in `/tmp` (not kept): 80 graphs, `n ∈ [6,12)`,
`p ∈ [0.2,0.75)`, `k ∈ {1,2,3}`, 0 failures; plus a brute-force check that each
returned set is minimal and does not contain `s`.

## What must NOT be claimed yet

* Any separator census at n ≥ 100 (eil101/u1k/c1k/pr1002): not run.
* Any boundary-DP reduction or quality statement: not written.
* Anything citing `exact_optimum` as "matches brute force": the kill criterion
  is undischarged until the reconstruction bug is fixed and the selftest runs.

## Compute accounting

~0 CPU-minutes of the 30-minute budget consumed (only short verification loops
on core 7; no solver was started, no instance loaded at scale).
