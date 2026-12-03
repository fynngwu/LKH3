# A5 HANDOFF — next block

**Previous block (Round 5, 2026-12-03): Q3 answered NEGATIVE.**  Read
`research/routes/A5/REPORT.md` first, then `E5-A5-001`, `E5-A5-003`,
`X5-A5-001`, `X5-A5-002`, `X5-A5-003`, `C5-A5-001`.

## State in one paragraph

The coarse (between-cluster) move is **empty at every 2-opt optimum** of 10
exhaustive clustered instances (`n = 6..10`; 428 580 tours enumerated; 0/17
2-opt optima have an improving coarse move; exact pooled binomial
p = 1.1e-12 against the null that coarse gains are typical for a tour).  It is
strong on bad tours (97/120 random incumbents) — so the coarse scale exists, but
it is consumed by 2-opt descent and leaves nothing behind.  The residual of a
local optimum is fine/3-opt-scale only.  The spectral formalisation is also
negative (`xᵀLx` mean |r| 0.151 vs edge count 0.517).

## The three next computations, in order

### 1. Separate the *separation* explanation (highest priority, cheapest)

**Why:** the census cannot distinguish "coarse is vacuous at 2-opt optima
*always*" from "coarse is vacuous *because these clusters are far apart*"
(REPORT §5).  All 10 instances have `sep/scale = 10`.

**Exactly what to run:** the same `run_census` with
`clustered_matrix(..., sep=10.0, scale=100.0)` — i.e. clusters whose bounding
boxes **overlap**.  That one keyword change makes the instances genuinely mixed.

```python
from tsp.routes.r5_a5.run_census import clustered_matrix
D = clustered_matrix(n, clusters, seed, kind, sep=10.0, scale=100.0)   # <- only change
```

**Falsifiable prediction:** if C1 survives, `gcoarse < 0` still at 0/17 or near
0; if it is an artefact of separation, the coarse-only count rises above 0.
Run it on the three n = 6 instances and the two n = 8 instances first (fast:
seconds).  **If coarse-only > 0 anywhere, that is the first concrete multigrid
witness and `X5-A5-001` must be superseded, not edited.**

### 2. Exhaustive n = 10 coarse-only sweep (the recorded open question)

`X5-A5-001` states the exact next case: all 181 440 tours at `n = 10` for
`c2x5_e1` and `c3x3_2_l1`, testing `gcoarse < 0 and g2 >= 0 and g3 >= 0` at
every tour.  `sweep.py` already implements the predicate but was run on a
sampled frame for `n = 10`; change `sample_9plus` to `None` and drop the
sampling branch.  Cost ≈ 1 h/core with the current code (dominated by
`best_coarse`, `O(k! 2^k n)` with k ≤ 6 runs).

### 3. The one spectral-adjacent test still worth running

`X5-A5-003` open question: does the **cycle-length profile of `T Δ T*`** (number
and lengths of alternating cycles) predict repair cost better than edge count?
This is the multi-scale invariant E4-RE-002 actually found, and it is the only
spectral object not already refuted.  Implement as a regression of `δ(T)` on
`(number of cycles, max cycle length)` over all tours of the n = 8, 9 instances
and compare with the edge-count baseline `r = 0.60`.

## Instrument debt handed to the Lead (do not fix inside A5)

`X5-A5-002`: `tsp.mathtools.local.three_opt` emits **80/96** distance-3 tours at
n = 8 (and 135/165 at n = 9).  Impact currently measured as 0 missed
improvements in 102 checks, but any record claiming "complete 3-opt" via
`local.improving_moves(families=("3opt",))` or `local.descend(...,("3opt",))` is
suspect.  Drop-in replacement: `tsp/routes/r5_a5/census.py::_dist3_tours`.
Owner: tool owner (`tsp/mathtools/`); A5 is forbidden to edit it.

## Do not re-run

- The full 4-potential census on separated clusters at `n <= 10` — done, exact.
- The cost-matched null from BRIEF item 2 as literally stated — it is degenerate
  (null sizes 1–2); use the global binomial instead.
- `xᵀLx` as a predictor — refuted, `X5-A5-003`.

## Conventions a successor must preserve

- Distances are **integer and exact** (Euclidean rounded via `np.rint`, or exact
  Manhattan).  Never report a float-based comparison here.
- "3-opt" in this route means the **tour set** at 2-opt distance exactly 3, not
  `local.three_opt_moves`.
- "coarse" means: permute cluster occurrences and directions, internal vertex
  sequence of each cluster fixed (as in the incumbent's own tour).
- `best_coarse`/`best_fine` return `(0, tour)` when nothing improves; `0` means
  "no strictly improving move", never "an improving zero-gain move".
- Every number in a record must keep its regenerating command in the same file.
