# A1 ROUND 5 — HANDOFF (block 1 → block 2)

## 0. FIRST: resolve or clear the tool anomaly (blocking)

`research/routes/A1/NOTES.md` §7 documents that in this session statements like
`S - {e}` on sets of frozensets, `frozenset([frozenset(map(int, e))])`, and
`float(np.int64)` inside module functions sometimes behaved as if the operation
had not been applied, while the identical statements in a fresh script behaved
correctly. **Before building on any A1 numeric table, reproduce the following in one
process and report the result to the Lead:**

```python
import sys; sys.path[:0]=['.','tsp/routes']
import numpy as np
from r5_a1.compress_error import *
S = frozenset([frozenset((0,1)), frozenset((0,2)), frozenset((1,3)), frozenset((2,3))])
e = frozenset((0,2))
print(len(S - {e}))                       # expect 3
C = rectangle(1,2)                        # from r5_a1.q1_interaction
print(tour_cost(C, tour_edges((0,1,3,2))))  # expect 8
print(float(np.int64(0)) + 1)             # expect 1.0
```
If those three lines are correct, the anomaly was an artefact of the interactive
tool and the tables stand. If not, it is a real environment defect and the Lead
must know (it would affect every route that does edge-set arithmetic).

## 1. Single-edge lock-loss: the one open mathematical item

**Question.** Prove the sharp single-edge bound. Established: the BRIEF's
`R({uv}) ≤ min_{(a,b) legal}[c(ua)+c(vb)−c(ab)]` is the *negative* of a 2-opt
delta and is false as a lower bound on `R`; the true statement is
`R(e) ≤ c(T) − c(S)` for every tour `T ∋ e` one 2-opt away from a tour `S ∋ e`
(`T5-A1-001`, corrected).

**Next concrete computation — the golden-ratio sharpness question.** For the
1-D metric `x ∈ R` the altitude bound `R(e) ≤ c(e) − ½(c(u,a)+c(v,b)−c(u,b)−c(v,a))²/(c(u,a)+c(v,b))`
is sharp at `b/a = 1+√3` on the rectangle. Compute, for `b/a ∈ {1.5, 2, 2.5, 2.7,
1+√3, 3}` with `a = 10`, the exact `R(diagonal)/c(diagonal)` up to `n = 16` with
the ports DP, and check whether the 1-D optimum ratio is
`sup over 1-D instances of R(e)/c(e) = √3 − 1` (i.e. `b/a = 1+√3`).
Command skeleton:

```python
for ratio in [1.5, 2, 2.5, 2.7, 1+3**0.5, 3]:
    for b in range(...): C = rectangle(10, int(10*ratio)); print(R/c)
```

## 2. The third-order question is still open (highest value)

E5-A1-002 §Open-Questions 1: find `U`, `|U| = 3`, with `m(V) = 0` for all `|V| ≤ 2`
and `m(U) ≠ 0`. The lemma narrows it to: three disjoint cheap edges, each in some
optimum, every two jointly free, but all three jointly expensive.

**Next concrete case:** the 6-vertex three-block matrix `{0,1},{2,3},{4,5}` with
intra cost `a` and bulk `b`. For `k = 3` strategy edges each in some optimum, check
`R(e)=R(f)=R(g)=0`, `R(ef)=R(eg)=R(fg)=0`, `R(efg) > 0`. Also try the 8-vertex
two-level family of X5-A1-001 (a replicated metric) — it already has 64 negative
triples, only pairwise signs so far measured.

```
.venv/bin/python -m tsp.routes.r5_a1.q1_interaction --quick   # run_bulk_vanishing
```

## 3. C1 reformulation: make it exact and measurable

`C5-A1-001` states the blocker-threshold conjecture. The decisive experiment:

1. On an n = 7 L1 instance, enumerate all `F ⊆ E` with `R(F)` (two-port DP).
2. Build `ℬ_t` for `t = 0..max` (minimal `t`-bad sets) and test
   `R(F) > t ⟺ ∃H ∈ ℬ_t, H ⊆ F` for every `F` and every `t` — this is *true by
   construction* (monotonicity), so the informative test is: how large can a
   minimal blocker be (size ≥ 4?), and what is `|ℬ_t|`?
3. Rank-k reconstruction on the same instance: rank-1/2/3 vs exact, first `|F|`
   where each fails. Expected from C3: rank 2 fails at `|F| = 3` (gives 20 vs 40).

## 4. Predictor study (BRIEF item 5, not started)

Object: for each edge `e` on n = 6..9 exact instances, compare `R(e)` with cheap
predictors (`c(e)`, `c(e) − min(c(u,a),c(v,b))` over 2-opt partners, frequency in
the optimum set / `W_0(e)` size, LKH `α` if available). Report Spearman ρ **and**
"unsafe locks" = fraction of the predictor's top-`k` edges with `R(e) > 0`.
The `W_0(e) ≠ ∅` criterion (safety) is exactly `R(e) = 0`, so the safety side is
free once exact `R` is computed; the predictor side is the new work.
Skeleton exists: `compress_error.spearman`, `kendall_tau`, `optimal_tours`.

## 5. Housekeeping

* Do not edit `tsp/mathtools/coarsen.py` (Lead's); import
  `locked_min_ports` / `locked_min_edges`.
* Record IDs used this block: T5-A1-001, X5-A1-001, X5-A1-002, E5-A1-001,
  E5-A1-002, C5-A1-001. Free IDs for block 2: T5-A1-002, L5-A1-001, X5-A1-003…,
  E5-A1-003…, C5-A1-002….
* X5-A1-003 was reserved in the text of T5-A1-001 but never written — mint it only
  for the rectangle positional counterexample if it is still needed after the
  correction (it is currently covered by T5-A1-001's Correction section).
