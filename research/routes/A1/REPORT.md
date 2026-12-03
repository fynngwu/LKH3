# A1 ROUND 5 — REPORT (block 1, final)

Route A1, Round 5 (ACC). Owner: `a1`. Date: 2026-12-03.
Scope: exact small-case mathematics on `R(F)`, interaction coefficients, single-edge
bounds, additivity. Code: `tsp/routes/r5_a1/`.

## 0. Status line

**Established and verified:** negative interaction `I(e,f) < 0` exists and is generic
on metric inputs (X5-A1-001); the four-block family gives positive interaction with
zero singletons and an additivity ratio 5.0 at n = 5 (X5-A1-002, E5-A1-001);
pairs do not determine triples — Lead's C3 instance reverified exactly
(E5-A1-002); **a genuine third-order coefficient with all pairwise interactions
zero exists** (`m(efg) = 7`, metric n = 8, X5-A1-004); the non-additive
blocker/witness algebra is the surviving QEM analogue (C5-A1-001).

**Negative result (equally important):** the BRIEF's "sharpened single-edge bound"
does **not** exist in the form proposed. The free positional bound is false
(T5-A1-001, retracted with its correction history); the "min over legal pairs"
reading is false (X5-A1-003); the only correct statements are the 2-opt witness
bound with an explicit feasibility check (T5-A1-002(3)) and the naive
`R(e) ≤ c(e)` — which has **no proof we could find** and is therefore filed as a
conjecture (C5-A1-002), though it holds on all 1297 measured edge rows.

**Tooling:** `tsp/routes/r5_a1/selftest.py` → **82/82 checks pass** (independent
checks: two engines agree, Moebius identity, 2-opt image feasibility, closed forms).

## 1. Negative interaction I(e,f) < 0 — YES, and it is the generic metric case

| family | n | result |
|---|---|---|
| Manhattan rectangle `a,b ∈ 1..5` | 4 | `I(AC,BD) = −2 min(a,b)` on **25/25** cells |
| four-block `a=12,b=9` | 8 | over all **210** vertex-disjoint pairs, `min = max = −72` |
| random metric, seeds 1000..1599 | 5–8 | **600/600** instances have negative pairs; **0** have positive |
| three-block 2×2 grid, `a,b,c ∈ 1..6` | 6 | **216/216** negative pairs; 0 positive |
| exhaustive entries 1..4 | 4 | **2030/2030** metric matrices negative-only |

Records: `X5-A1-001` (negative), `X5-A1-002` (positive case, four-block).
**Interpretation:** an additive surrogate is an *over*-estimate on metric instances
and an *under*-estimate (exactly 0 vs 3k) in the bulk design — it is wrong in both
directions, which is why C5-A1-001 proposes the max/witness algebra instead.

## 2. Third-order coefficients

* **C3 instance reverified exactly** (n=7, L1, `opt = 64`, 8 optima):
  `R(e)=R(f)=R(g)=18`, `R(ef)=R(eg)=18`, **`R(fg)=38`**, **`R(efg)=40`**;
  `m(ef)=m(eg)=−18`, `m(fg)=+2`, `m(efg)=+20`. Rank-2 reconstruction gives
  `20`, which is **below a measured order-2 value (38)** — pairs do not determine
  triples. Confirmed against the Lead's numbers.
* **Structural lemma:** for disjoint `F`, all pairwise interactions vanish ⟺
  `r(F) = Σ r(e)`; since `r(F) ≥ r(e)` for `e ∈ F`, this forces `R(F) = Σ R(e)`
  unless every `R(e) = 0` and `R(F) > 0`.
* **A genuine order-3 effect with ALL pairwise interactions zero EXISTS**
  (X5-A1-004). Explicit metric 8-vertex matrix, `opt = 59`, `24` optima:
  `e = 01, f = 26, g = 37` give `R(e) = R(f) = R(g) = 0`, `R(ef) = R(eg) = R(fg) = 0`,
  and **`R(efg) = 7`**, so `m(efg) = 7` with every coefficient of order ≤ 2 zero.
  Verified by both engines (`locked_min_ports` and full 5040-tour enumeration).
  Reproduction: the snippet in X5-A1-004 §Evidence prints `True 59 24`,
  `[0, 0, 0] [0, 0, 0] 7`.
  The earlier scans (2000 n=6 bulk matrices, 1500 n=7 quadruple scans) missed it
  because they required four *vertex-disjoint* edges and because `n = 6` is too
  small (see HANDOFF §2: all 5 tested 6-vertex three-block parameter pairs give
  `R(efg) = 0`).

## 3. R(F) versus Σ singletons

1353 `|F|=2` sets, 90 `|F|=3` sets, n = 5..8:

| |F| | sets | ΣR | Σ singletons | mean gap | max gap |
|---|---|---|---|---|---|
| 2 | 1353 | 4564 | 4867 | −0.22 | +8 |
| 3 | 90 | 334 | 333 | +0.01 | +4 |

Worst ratio **5.00** (`euc_n5_1`, `F={(0,4),(1,3)}`, `R=5` vs `Σ=1`).
Four-block: `R = 3,6,9,12` for `k = 1..4` strategy edges.
**The mean gap is negative** (sub-additive on most instances), the positive tail is
the dangerous direction for a lock-decision surrogate. Record: `E5-A1-001`.

## 4. Single-edge lock loss — the honest outcome

| claim | status | evidence |
|---|---|---|
| `R(e) ≤ 2c(e)` (BRIEF) | sound, `R(e) ≤ c(e)` observed | 0 violations / 1297 rows |
| `R(e) ≤ c(a,b) − c(u,v)`, `ab` = free ends | **FALSE** — `S − e`'s ends are `u,v`; the completion is `S` | T5-A1-001 |
| `R(e) ≤ min_{(a,b) legal} [c(ua)+c(vb)−c(ab)]` | **FALSE** — rectangle square: `R(AC)=2`, bound `−1` | X5-A1-003 |
| 2-opt witness with feasibility check | **PROVED**: `R(e) ≤ c(T) − c(S)` for any 2-opt image `T ∋ e` | T5-A1-002(3) |
| `sup R(e)/c(e) = 1` in the metric case | conjecture | C5-A1-002 |

The four-block family shows why no *formula* in local distances can be sharp:
`R(e) = 3` while every local 2-opt delta is `0` — the loss is a global bonus
deficit, not a local geometry effect.

## 5. Tool integrity

A long debugging episode (NOTES §7) was caused by A1's own audit code, **not** by the
environment. Root causes, all now identified:
1. The positional index for "free ends of `S − e`" was wrong (`S − e`'s ends are
   `u` and `v`); the constructed completion was `S` itself → spurious
   "violations" with `d = 0`.
2. Editing a frozenset with `frozenset([frozenset(map(int, E))])` produced a set of
   *tuples* (a stray tuple in the constructor argument), and duplicated elements
   collapsed; all edge algebra was rewritten to sorted `(int, int)` tuples.
3. `np.int64` values from `np.asarray`-indexed matrices must be converted with
   `int()` before integer comparisons.

The three-line environment test from the first HANDOFF returns the expected values:
`len(S - {e}) = 3`, `tour_cost = 8`, `float(np.int64(0)) + 1 = 1.0`. **No environment
defect exists**; the earlier suspicion is retracted.

## 6. Commands

```
.venv/bin/python -m tsp.routes.r5_a1.selftest                # 82/82, ~40 s
.venv/bin/python -m tsp.routes.r5_a1.q1_interaction --quick  # ~10 s: X5-A1-001/002, E5-A1-002
.venv/bin/python -m tsp.routes.r5_a1.q4_additivity --quick   # ~6 s:  E5-A1-001
```
JSON summaries in `tsp/routes/r5_a1/data/` (git-ignored, regenerateable).

## 7. Deliverables

Records: `T5-A1-001`, `T5-A1-002`, `X5-A1-001`, `X5-A1-002`, `X5-A1-003`, `X5-A1-004`,
`E5-A1-001`, `E5-A1-002`, `C5-A1-001`, `C5-A1-002`.
Code: `tsp/routes/r5_a1/{compress_error,q1_interaction,q3_lockloss,q4_additivity,selftest}.py`.
Route files: this REPORT, `NOTES.md`, `HANDOFF.md`.
