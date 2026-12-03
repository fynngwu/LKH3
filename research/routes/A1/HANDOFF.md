# A1 ROUND 5 — HANDOFF (block 1 → block 2)

## 0. No environment defect (previous handoff withdrawn)

The tool anomaly reported earlier was **A1's own code**, now diagnosed and fixed
(NOTES §7, REPORT §5): a wrong positional index, a botched set constructor, and
missing `int()` conversions on `np.int64`. The environment test returns the expected
values. Do not spend time on it.

## 1. Single-edge lock loss: the decisive open question is C5-A1-002

`R(e) ≤ c(e)` has **no proof we could find**, yet it holds on all 1297 measured edge
rows. Two possible outcomes and what to do:

**Compute (highest value, cheap):** exhaustive `n = 5` integer matrices with entries
in `{1, 2, M}`, `M` large. For each, check whether some edge has `R(e) > c(e)`.
The mechanism that would break it: a cheap edge `e` such that *every* tour through
`e` is forced to use a very long detour (so `mini c(S ∋ e) − opt > c(e)`).
Scan:

```
n=5, entries in {1,2,50}: 3^10 = 59049 symmetric matrices (off-diagonal pairs = 10)
for each: for each edge e: if R(e) > c(e): report
```
Use `tsp.mathtools.coarsen.locked_min_ports` (exact, ~microseconds at n=5).
If a counterexample exists, it becomes `X5-A1-005` and C5-A1-002 is refuted — that is
a *good* outcome: it would mean no scalar surrogate is even safe.

**Prove or refute (harder):** `R(e) ≤ c(e)` would follow if `opt ≥ c(S_e) − c(e)`
for the cheapest `S_e ∋ e`, i.e. if deleting `e` from `S_e` always leaves a path of
cost ≥ `opt`. That is false in general (a 4-node case: `e` cheap, the path is the
expensive part), so a proof must use something else or the conjecture is false.

## 2. Third-order coefficient: RESOLVED (positive), next question is minimality

`X5-A1-004` gives an explicit metric 8-vertex instance with `m(efg) = 7` and all
coefficients of order ≤ 2 equal to zero. Verified with both engines.

**Next question:** the effect needs 6 distinct vertices, so `n = 6` is the only
smaller case. All 5 tested 6-vertex three-block parameter pairs give
`R(efg) = 0` (measured, see the snippet below). **Is `n = 8` minimal?** If yes, the
obstruction is combinatorial (three disjoint locks need 6 vertices, but the
over-constraint needs two more free vertices to pivot), and the family should be
characterised: cheap-edge path gadgets where 2 locks leave a pivot and 3 do not.

Also open: does the effect persist for `n = 10, 12` bulk instances at the same
density (does `m_3` grow with `n`)?

The 6-vertex family check (all five pairs give 0):

```
.venv/bin/python - <<'PY'
import sys; sys.path[:0]=['.','tsp/routes']
import numpy as np
from r5_a1.compress_error import *
for a in (1,2,3):
    for b in (a+1, 2*a+1):
        C = np.full((6,6), b); np.fill_diagonal(C, 0)
        for u in (0,2,4): C[u,u+1]=C[u+1,u]=a
        o = locked_min_ports(C, frozenset())
        F = [frozenset((0,1)), frozenset((2,3)), frozenset((4,5))]
        print(a,b,o,[locked_min_ports(C,frozenset(s))-o for s in
                    [[F[0]],[F[1]],[F[2]],[F[0],F[1]],[F[0],F[2]],[F[1],F[2]],F]])
PY
```

## 3. C1 reformulation (C5-A1-001): the measurement that decides it

On an n = 7 L1 instance, enumerate all `F ⊆ E` with exact `R(F)` (two-port DP) and:

1. For each `t`, collect the **minimal** `t`-bad sets (`R(H) > t`, all proper
   subsets `≤ t`) — the blockers.
2. Report the **maximum size of a minimal blocker** as a function of `n` and `t`.
   If it stays `≤ 2`, a pair table suffices (contradicting E5-A1-002's C3 instance,
   so expect size 3); if it grows, no fixed-order truncation is enough — that is the
   quantitative death of the Moebius/rank-k approach and the quantitative case for
   the blocker store.
3. Also measure `|ℬ_t| / C(n·(n−1)/2, t)` (how sparse the blocker family is).

## 4. Predictor study (BRIEF item 5, not started)

Cheap predictors for `R(e)` on n = 6..9 exact instances: `c(e)`;
`c(e) − min 2-opt delta to an optimal tour`; `|W_0(e)|` = number of optimal tours
containing `e`; LKH `α(e)`. Report Spearman ρ **and** the unsafe-lock rate
(fraction of the predictor's top-`k` with `R(e) > 0`). `compress_error.spearman`
and `optimal_tours` are ready; exact `R` is available up to n = 16.

## 5. Housekeeping

* Record IDs used in block 1: T5-A1-001, T5-A1-002, X5-A1-001, X5-A1-002,
  X5-A1-003, E5-A1-001, E5-A1-002, C5-A1-001, C5-A1-002.
  Free for block 2: L5-A1-001, X5-A1-005…, E5-A1-003…, C5-A1-003….
* Do not edit `tsp/mathtools/coarsen.py`. Do not trust any number in
  `q3_lockloss.py`'s older audit paths; its `audit_theorems` was rewritten twice and
  is currently **disabled pending the int()-conversion fix** — prefer the
  selftest's checks.
* `research/routes/A1/NOTES.md` §7 is the debugging log; keep it updated if the
  same class of bug reappears.
