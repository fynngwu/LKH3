# A1 ROUND 5 — REPORT (block 1)

Route A1, Round 5 (ACC). Owner: `a1`. Date: 2026-12-03.
Scope: exact small-case mathematics on `R(F)`, interaction coefficients, single-edge
bounds, additivity. Code: `tsp/routes/r5_a1/`.

## 0. Status line

Delivered: two closed-form counterexample families with negative interaction
(X5-A1-001), the four-block bulk family (X5-A1-002), an exact additivity-failure
table (E5-A1-001), the C3 "pairs do not determine triples" verification
(E5-A1-002), and the non-additive QEM-analogue conjecture (C5-A1-001).
The single-edge bound item produced only a **partial** result: the positional
statement in the BRIEF could **not** be proved in the form stated; the provable
form is the 2-opt witness bound, and the numerical audit of both was blocked by an
unresolved tool anomaly that is documented in §4 and handed off.

## 1. What was established (with numbers)

### 1.1 Negative interaction I(e,f) < 0 — YES, and it is generic on metric inputs

| family | n | result |
|---|---|---|
| Manhattan rectangle `a,b ∈ 1..5` | 4 | `I(AC,BD) = −2 min(a,b)` on **25/25** cells; `R(AC)=R(BD)=2min(a,b)` |
| four-block `a=12,b=9` | 8 | over all **210** vertex-disjoint pairs `min = max = −72` |
| random metric (star+path sums), seeds 1000..1599 | 5–8 | **600/600** instances have negative pairs; **0** have a positive pair |
| three-block 2×2 square grid, `a,b,c ∈ 1..6` | 6 | **216/216** have negative pairs; 0 positive |
| exhaustive integer grid entries 1..4 | 4 | 2030 metric matrices, **all 2030** negative-only |

Positive `I` appears only in non-metric "bulk + strategy" matrices.
Records: `X5-A1-001`, `X5-A1-002`.

### 1.2 Third-order coefficients with all pairwise interactions zero

* The Lead's C3 instance (n=7, L1, `opt=64`) independently reverified:
  `R(e)=R(f)=R(g)=18`, `R(ef)=R(eg)=18`, **`R(fg)=38`**, **`R(efg)=40`**;
  Moebius `m(ef)=m(eg)=−18`, `m(fg)=+2`, `m(efg)=+20`. Rank-2 truncation gives
  `20 < 38` → **pairs do not determine triples**, and a rank-2 model contradicts a
  measured order-2 value.
* Structural lemma (proved in the record): for disjoint `F`, all pairwise
  interactions vanish ⟺ `r(F) = Σ r(e)` with locked optimum `r`; since
  `r(F) ≥ r(e)`, this forces `R(F) = Σ R(e)` unless every `R(e) = 0` and `R(F) > 0`.
* Searches that **failed** to find a genuine order-3-with-zero-pairs effect:
  2000 n=6 bulk matrices (all pairs + all triples), 1500 n=7 bulk matrices with
  6–12 cheap edges (all quadruples with all six pairwise `I = 0`): **0 hits**.
Record: `E5-A1-002`.

### 1.3 R(F) versus Σ singletons (the additivity table)

1353 `|F|=2` sets, 90 `|F|=3` sets, n = 5..8, L1 + exact-Euclidean + bulk:

| |F| | sets | ΣR | Σ singletons | mean gap | max gap |
|---|---|---|---|---|---|
| 2 | 1353 | 4564 | 4867 | −0.22 | +8 |
| 3 | 90 | 334 | 333 | +0.01 | +4 |

Worst ratios: **5.00** (`euc_n5_1`, `F={(0,4),(1,3)}`, `R=5` vs `Σ=1`), 3.00
several. Four-block: `R = 3,6,9,12` for `k = 1..4` strategy edges.
Record: `E5-A1-001`.

### 1.4 Single-edge lock loss — partial

Naive claim `R(e) ≤ 2c(e)`: no violation in 1297 edge rows (`q3_lockloss`).
Abramowitz-style altitude bound `R(e) ≤ c(e) − h(u,v)` (fold over the chord), with
`h = ½(c(u,a)+c(v,b)−c(u,b)−c(v,a))² / (c(u,a)+c(v,b))`: exact in the rectangle
family, but `h = 0` (vacuous) in the four-block family where `R(e) = 3 > 0`.
The BRIEF's `R({uv}) ≤ min_{(a,b) legal}[c(ua)+c(vb)−c(ab)]` is **not provable** in
that reading: `c(ab) − c(ua) − c(vb)` is the negative of the 2-opt delta, and the
only valid statement is the 2-opt *witness*: `R(e) ≤ c(T) − c(S)` for every tour
`T ∋ e` reachable by one 2-opt from a tour `S ∋ e`.
Record: `T5-A1-001` (with its retraction history).

## 2. What was refuted / corrected in the inherited material

* BRIEF fact 1 (`R(diag) = 2 min(a,b)`): confirmed (25/25).
* BRIEF fact 2 (4-node `c01=c23=a`, others `b`): `I > 0` iff `b > a`, `I = 2(b−a)`:
  confirmed, and extended: for `b < a` the a-edges have `R = 2(a−b)` (Lead's
  correction), e.g. `(a,b)=(2,1)`: `R(01)=R(23)=2`.
* Rectangle additivity: `R(AB, AC) = 2a = R(AB)+R(AC)` — value-additive, so the
  rectangle does **not** refute additivity (Lead's correction 2).
* BRIEF's item-3 "sharp positional bound" does not exist as stated (§1.4).

## 3. Commands (all regenerate the numbers above)

```
.venv/bin/python -m tsp.routes.r5_a1.q1_interaction --quick   # ~10 s: 1.1, 1.2 partial
.venv/bin/python -m tsp.routes.r5_a1.q4_additivity --quick    # ~6 s:  1.3
.venv/bin/python -m tsp.routes.r5_a1.q3_lockloss --quick      # ~18 s: 1.4
.venv/bin/python -m tsp.routes.r5_a1.selftest                 # independent checks
```
(without `--quick` each sweep is 5–10× larger). JSON summaries land in
`tsp/routes/r5_a1/data/` (git-ignored).

## 4. Integrity issue that must be resolved before the numbers are promoted

While auditing T5-A1-001 with an independent implementation, an anomaly appeared:
inside this session, statements of the form

```python
rest = set(S) - {e}                       # S a frozenset of frozensets
new  = something | {frozenset((x, y))}
tour_cost(C, new) - tour_cost(C, S)
```

repeatedly evaluated as if `e` had **not** been removed and as if the added edge had
**not** been added (both the edge-set and an `int` sequence variant). Re-running the
same statements in a fresh interpreter gives the expected values. The effect is not
explained; it may be a tool/REPL artefact of this session, not a numpy bug. Until an
auditor reproduces it, **all A1 numbers should be treated as "computed twice with
the same expression" rather than "computed twice independently"**. Everything in
§1.1–§1.3 depends only on `locked_min_ports` and plain arithmetic and is
unaffected; §1.4's audit is.

## 5. Deliverables

Knowledge records:
`research/theorems/T5-A1-001-*.md`,
`research/counterexamples/X5-A1-001-*.md`, `X5-A1-002-*.md`,
`research/empirical-findings/E5-A1-001-*.md`, `E5-A1-002-*.md`,
`research/conjectures/C5-A1-001-*.md`.

Code: `tsp/routes/r5_a1/{compress_error,q1_interaction,q3_lockloss,q4_additivity,selftest}.py`.
Route files: this REPORT, `NOTES.md`, `HANDOFF.md`.
