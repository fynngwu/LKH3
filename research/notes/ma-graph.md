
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

## 2026-12-02 round 3 (`route-ma`) — results

**Records written / corrected:** D-MA-001 (twice), D-MA-002, L-MA-001 (re-audit), L-MA-002
(refuted), L-MA-003 (new, thresholds), DR-MA-001 (void), C-MA-001, C-MA-002 (superseded),
O-MA-001 (rewritten), X-MA-001 (repaired). HANDOFF and STATE updated.

**The threshold table (L-MA-003), normalisation `Σ_e c_e = 1`:**

| n | family | δ* non-metric | δ* metric |
|---|---:|---:|---:|
| 5 | `N_2 = N^2 = N_cyc` | 1/3 | 1/9 |
| 5 | `N_k, k ≥ 3` | 0 (certified) | 0 (certified) |
| 6 | `N_2` | 1/4 | 2/17 |
| 6 | `N_3` | 1/6 | 1/16 |
| 6 | `N^3` genuine | 2/5 | 4/25 |
| 6 | `N_cyc` | 1/5 | 2/21 |
| 6 | `N_4`, `k ≥ 4` | 0 (certified) | 0 (certified) |
| 4 | all | vacuous | vacuous |
| 5,6,7 | `N_trail` | vacuous (all tours) | vacuous |

**Headline: 3-opt-local ⇒ optimal for `n ≤ 5`, any symmetric costs (no metric assumption);
3-opt first fails at `n = 6`; 4-opt is exact at `n = 6`.**

**Second-pass correction (important):** `2^{z(D)}` is the number of *transition systems*, not
of *decompositions*. `z(D) = 1` gives **one** decomposition (a trail read in two directions is
one trail). The Lead's `ext1-five-point.py` hardcodes the two "decompositions" at line 124;
`altcycle.canonical_trail` fails to identify reversal. Smallest true non-uniqueness: `n = 6`,
`T = (0,1,2,3,4,5)`, `T* = (0,1,3,5,4,2)` → 4 transition systems, **2** decompositions
(one 8-trail; two 4-gons). Verified by `altstruct.py --table 7`:
`z = 0: (1,1)`, `z = 1: (2,1),(2,2)`, `z = 2: (4,2),(4,3)`, `z = 3: (8,2),(8,3)`,
`z = 4: (16,4)`, `z = 5: (32,6),(32,7),(32,8),(32,10)`, `z = 7: (128,20),(128,22)`.

**Normalisation warning:** `lpthresh.py` used a slack normalisation; its fractions are not
comparable with the table above. Use `exactlp.py`.

**Step 3 (superposition) — open.** Positive pieces whose union is legal add up, so an
obstruction needs a non-legal union; the first multi-decomposition instance (`n=6` above) gives
δ* = 0 under `N_2`, strict `N_cyc` and `N_trail(k ≤ 3)`, so it is *not* a witness. The LP over
`|D|` costs with the union of all legal singles as constraints is the next step.
