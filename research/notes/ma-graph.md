
---

## 2026-12-02 — M-A correction round (agent `ma-correction`), STOPPED EARLY by Lead

**Time used:** ~25 min of the 75-min budget. **Step 1 barely started, Steps 2–3 not started.**

### What exists on disk now
- `research/counterexamples/X-MA-001-n5-metric-2opt-local-nonoptimal.md` — WRITTEN and
  verified (the only record produced this round). It contains: the 10-entry matrix, all 12
  n=5 tours with costs / k-distances / removed+added edges, the **complete** 2-opt neighbour
  list (5 tours, costs 60,60,60,60,80), the DP optimum (50, unique: T*), `deg_D=(2,2,4,2,2)`,
  `m(v)=(1,1,0,1,1)`, the **two** trail decompositions `0-4-2-1-3-2-0` and `0-4-2-3-1-2-0`
  (gain −10 each, verified in exact integer arithmetic), the `T* ∉ N_cyc` (strict) argument,
  and the CE-locality argument.
- This notebook entry.

### Predecessor's code: VERIFIED (both modules run)
- `tsp/routes/ma_graph/altcycle.py --selftest` → **8717 checks, 0 failures**. The library is
  correct: degree formula, `|D| = 2|T\T'|`, colour balance, `#{trails decompositions} = 2^{z(D)}`,
  trail alternation/partition, the n=5 instance (check group 3), single-trail for k≤3.
- `tsp/routes/ma_graph/lpthresh.py --selftest` → **FAILS** (3 failures) and **crashes**:
  - `certificate()` returns `ok: False` for the `(n=5,k=3)` far tour `(0,2,4,1,3)` in both
    metric and non-metric mode. **Root cause found:** the certificate LP is stated in the
    *homogeneous* form `d + A λ ≤ 0` with `λ ≥ 0`, but the LP primal has `c ≥ 0`, `Σe c_e ≤ 1`.
    When `delta*` is attained at a point where some `c_e > 0`, the correct statement is
    `d + Σλ(v_T − v_T') ≤ t·1` with `t` the *value* (the Farkas certificate must use the
    normalisation). Concretely the valid certificate at (5,3) is
    `λ = 1` on the far tour itself and `t = 1`: `d ≤ 1·(Σe c_e)`, i.e. `c(T) − c(T*) ≤ Σe c_e`,
    which holds because **both tours are sums of n edges each with multiplicity ≤ 1**. This
    is a *pattern*, not a one-off: I expect `c(T) − c(T') ≤ Σe c_e` to be the generic
    certificate, and it must be *sharpened* (needs `λ` from the neighbour set) to be a real
    proof object. **This is the single most important unfinished item.**
  - `selftest()` then raises `TypeError` (`st["delta"]` is `None` because at n=5
    the single-trail neighbourhood is the *whole* tour set — "close = 11, far = 0" — so
    `solve()` returns `delta: None` and the comparison `None < float` crashes).
  - Useful positive finding from the probe: at n=5, `|N_single_trail(T)| = 11 = all tours`,
    i.e. **the single-trail neighbourhood is trivially exact at n=5** (nothing is "far"),
    whereas strict `N_cyc = N_2` has 5 elements and a far set of 6, so `delta*(5,2) = 1/9 > 0`.
    The Lead's "CE fails at n=5" is **only true for the strict (simple-cycle) reading**.

### Lead claims re-checked (independent, exact integer arithmetic)
| claim | verdict |
|---|---|
| 5-point matrix metric, 0 triangle violations, 60 vs 50, 2-opt costs 60×4 + 80 | **CONFIRMED** |
| `deg_D = (2,2,4,2,2)`, two trail decompositions | **CONFIRMED** (`2^{z(D)}, z=1` ⇒ exactly 2) |
| `T*` is a 3-opt neighbour, `T△T*` not a simple cycle ⇒ `T* ∉` strict `N_cyc` | **CONFIRMED** |
| "at n=5 `N_cyc = N_2`, so `T` is CE-local and non-optimal" | **CONFIRMED only for strict `N_cyc`**; false for the single-trail reading (T* IS a single-trail exchange) |
| "LP max is ATTAINED, so δ*=0 ⇒ no counterexample" | **Correct as stated** (the polytope `{c ≥ 0, Σc ≤ 1}` is compact and the constraints are closed, so the max over c is attained). But the **certificate form** in lpthresh.py does not use it — see the bug above. |
| n=5 matrix is "metric" implies useful for a *Euclidean* claim | **WRONG to imply Euclidean**: it is metric but **NOT** Euclidean (Schoenberg: `B = −½JMJ` has negative eigenvalues −42.7, −3.74). A Euclidean witness needs its own search. |

### Records NOT written (owed)
`D-MA-001` (restate + correction history), `D-MA-002` (mark `N_3 ⊆ N_cyc` FALSE),
`L-MA-002` (status `refuted` for the n≤5 and n≤7 clauses + correction history),
`DR-MA-001`/`C-MA-001`/`C-MA-002` (→ `superseded`), `O-MA-001` (true answers),
`L-MA-003` (exact thresholds + Farkas), `X-MA-002` (superposition), `X-MA-003` (Euclidean).
`research/registry.md` and `research/INDEX.md` were NOT touched.

### Partial answer to Step 3 (superposition obstruction), for the successor
From X-MA-001: the two trails of `D` at n=5 have gains **(−10, −10)** and are edge-disjoint,
but only **one** of them is a legal single-trail exchange — they are two alternative routes
around the *same* correction cycle, so their sum (−20) double-counts the true difference
(−10). **Conjecture to test:** two negative-gain *legal* exchanges cannot coexist with every
single *connected* exchange non-negative, because the union exchange is itself a single
alternating structure and the LP dual (L-MA-003 style) has no such certificate — this is the
precise object the successor should attack with the LP machinery once `certificate()` is fixed.
