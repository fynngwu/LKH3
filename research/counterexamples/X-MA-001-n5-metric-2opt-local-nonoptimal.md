# X-MA-001 — A 5-point metric instance whose 2-opt-local tour is non-optimal (and whose T△T* has a degree-4 vertex and two decompositions)

- **Type:** Counterexample
- **Route:** M-A
- **Owner:** math-graph (records corrected by successor `ma-correction`, session 2026-12-02)
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved
- **Provenance:** [ORIGINAL] (tour `T*` and matrix supplied by the external reviewer, EXT1-01, 2026-12-02; re-derived and extended independently here)
- **Review:** unreviewed (a copy of the matrix and of the key claims was re-verified by the Lead in `research/audits/artifacts-v2/ext1-five-point.{py,json}` before this record; a formal `AUD-V-*` is still owed)
- **Dependencies:** D-MA-001 (corrected), D-MA-002 (corrected), L-MA-001, L-MA-002 (refuted), L-MA-003

## Statement

Let `V = {0,1,2,3,4}` and let `c` be the symmetric matrix

```
       0   1   2   3   4
  0    0  10  10  20  20
  1   10   0  10  10  20
  2   10  10   0  10  10
  3   20  10  10   0  10
  4   20  20  10  10   0
```

Let `T = (0,1,2,3,4)` and `T* = (0,1,3,4,2)`. Then:

1. `c` is a **metric** on `V`: symmetric, zero diagonal, all off-diagonal entries
   `>= 10 > 0`, and `c[a][b] <= c[a][d] + c[d][b]` for every ordered triple of distinct
The matrix is **metric but not
   Euclidean**: by Schoenberg's classical criterion (equivalently classical MDS) a squared-
   distance matrix `M` is Euclidean iff `B = -1/2 J M J` (`J = I - 11^T/n`) is positive
   semidefinite. Here the eigenvalues of `B` are `(-42.705, -3.739, -1.7e-14, 133.739,
   292.705)` — **negative** ones — so no point set in any Euclidean space realises `c`
   (checked in `tsp/routes/ma_graph/repro_ext1.py`). The Euclidean question therefore needs
   a separate search: see X-MA-003 (not yet written).
2. `c(T) = c01+c12+c23+c34+c40 = 10+10+10+10+20 = 60`.
3. **Every 2-opt neighbour of `T` costs at least 60** (list below), i.e. `T` is 2-opt-local.
4. `c(T*) = c01+c13+c34+c42+c20 = 10+10+10+10+10 = 50 < 60`, so `T` is **not optimal**;
   `T*` is the unique optimal tour.
5. `D := T△T*` has `|D| = 6` edges, `deg_D = (2,2,4,2,2)` — vertex 2 has degree 4 — and
   `D` admits **exactly two** decompositions into alternating closed trails,
   `0-4-2-1-3-2-0` and `0-4-2-3-1-2-0`.
6. `T*` is a 3-opt neighbour of `T` (`|T\T*| = 3`) but `T△T*` is **not** a simple
   alternating cycle, so `T* ∉ N_cyc(T)` in the strict D-MA-002 sense.
7. At `n = 5` a simple alternating cycle has length 4 (a 6-cycle needs 6 distinct
   vertices), so `N_cyc(T) = N_2(T)` there; hence `T` is also **CE-local and not optimal**:

> **Consequence.** (a) 2-opt-local ⇏ optimal already at `n = 5` (kills L-MA-002(i));
> (b) CE-local ⇏ optimal already at `n = 5` (kills the spirit of L-MA-002(iii) and of
> DR-MA-001/C-MA-001/C-MA-002); (c) `N_3(T) ⊄ N_cyc(T)` (kills D-MA-002's inclusion and
> clause (c) of the old D-MA-001).

## Assumptions

Symmetric TSP on `K_5` with costs in a **metric** space (triangle inequality holds on every
triple). Ties: 2-opt locality is meant in the non-strict sense (`c(T') >= c(T)`); the
non-optimality is strict (`50 < 60`). Tours are undirected edge sets.

## Motivation

This is the smallest possible witness of everything the D-MA-001 proof got wrong at once:
a degree-4 vertex of the symmetric difference (dropping the case `m(v) = 0`), a
non-unique alternating decomposition, a 3-opt move invisible to the "single simple cycle"
neighbourhood, and a local-search failure at an `n` where the old "two vertex-disjoint
4-cycles need 8 vertices" counting argument claimed exactness. It is the base object of the
M-A correction round (EXT1-01).

## Derivation

**All 12 tours (canonical: start at 0, second vertex < last), costs and 2-opt distances.**
`k = |T\T'|`; `simple` records whether `T△T'` is a single simple cycle.

| T' | k | cost | removed from T | added | T△T' simple cycle? |
|---|---:|---:|---|---|---|
| (0,1,2,3,4) = T | 0 | 60 | — | — | — |
| (0,1,2,4,3) | 2 | 60 | 04, 23 | 24, 03 | yes |
| (0,1,3,2,4) | 2 | 60 | 12, 34 | 13, 24 | yes |
| (0,1,3,4,2) = T* | 3 | **50** | 04, 12, 23 | 02, 13, 24 | **no** (deg 4 at v=2) |
| (0,1,4,2,3) | 3 | 70 | 04, 12, 34 | 03, 14, 24 | no |
| (0,1,4,3,2) | 2 | 60 | 04, 12 | 02, 14 | yes |
| (0,2,1,3,4) | 2 | 60 | 01, 23 | 02, 13 | yes |
| (0,2,1,4,3) | 3 | 70 | 01, 04, 23 | 02, 03, 14 | no |
| (0,2,3,1,4) | 3 | 70 | 01, 12, 34 | 02, 13, 14 | no |
| (0,2,4,1,3) | **5** | 70 | 01, 12, 23, 34, 04 | 02, 03, 13, 14, 24 | no |
| (0,3,1,2,4) | 3 | 70 | 01, 23, 34 | 03, 13, 24 | no |
| (0,3,2,1,4) | 2 | 80 | 01, 34 | 03, 14 | yes |

**2-opt neighbours of `T`** (`k = 2`), with costs, in the Order of the table:

| remove | add | T' | cost | gain |
|---|---|---|---:|---:|
| 04, 23 | 24, 03 | (0,1,2,4,3) | 60 | 0 |
| 12, 34 | 13, 24 | (0,1,3,2,4) | 60 | 0 |
| 04, 12 | 02, 14 | (0,1,4,3,2) | 60 | 0 |
| 01, 23 | 02, 13 | (0,2,1,3,4) | 60 | 0 |
| 01, 34 | 03, 14 | (0,3,2,1,4) | 80 | +20 |

So `N_2(T)` has exactly `n(n-3)/2 = 5` elements, all with gain `>= 0`: `T` is 2-opt-local.
(The 2-opt neighbourhood is exactly the set of `k = 2` tours; all five are listed, so this
is exhaustive, not sampled.)

**Cheaper tours.** The only tour with `c < 60` in the table is `T*` (cost 50); the DP optimum
is 50 and `T*` is its unique optimizer (the Lead's artifact `ext1-five-point.json` records
`optimal_cost: 50`, `optimal_tours: [[0,1,3,4,2]]`, and the table above agrees).

**Metric certificate.** The 60 ordered triples `(a,b,d)` of distinct vertices all satisfy
`c[a][b] <= c[a][d] + c[d][b]`; there are no violations (checked exhaustively in
`tsp/routes/ma_graph/repro_ext1.py --repro`).

**Structure of `D = T△T*`.**
`T = {01, 12, 23, 34, 04}`, `T* = {01, 13, 34, 42, 20}`; common edges `01, 34`.
`D = {12, 23, 04, 13, 24, 02}`.
`deg_D = (2,2,4,2,2)`; `m(v) = |E(T) ∩ E(T') at v| = (1,1,0,1,1)`, and indeed
`deg_D(v) = 4 - 2 m(v)` for all `v`. `|T\T*| = 3 = |D|/2`.

**The two decompositions.** With `E(T)` as the "T-side" labels:

`0-4-2-1-3-2-0`: edges `04 (T), 42 (T*), 21 (T), 13 (T*), 32 (T), 20 (T*)` — T / T*
alternating, closed at vertex 2, visits vertex 2 twice. Uses T-edges `{04, 12, 23}` and
T*-edges `{24, 13, 02}`.
`0-4-2-3-1-2-0`: edges `04 (T), 42 (T*), 23 (T), 31 (T*), 12 (T), 20 (T*)` — also
alternating and closed, same edge set, different transition system at vertex 2.
Both are single closed trails (`z(D) = |{v : deg_D(v) = 4}| = 1`, and the count is
`2^{z(D)} = 2`). Each has `|T-side| = |T*-side| = 3 = |T\T*|`.

**Why `T* ∉ N_cyc(T)`.** `T△T*` has a vertex of degree 4, so it is not a simple cycle.
The strict D-MA-002 neighbourhood `N_cyc` is `{T' : T△T' a single *simple* alternating
cycle}`; at `n = 5` that is exactly `N_2(T)` (its 5 elements above, `k = 2`; every tour with
`k = 2` is a single 4-cycle, `|D| = 4`). All five have cost `>= 60`, so `T` is CE-local
(strict sense) and non-optimal. Note that under the *single-trail* reading of the
neighbourhood ("some decomposition consists of one alternating closed trail") `T*` **is** a
neighbour: this is the central ambiguity fixed by the corrected D-MA-002.

## Evidence

Reproduced independently of the Lead's artifact:

```
taskset -c 8 .venv/bin/python tsp/routes/ma_graph/repro_ext1.py --repro
# -> writes tsp/routes/ma_graph/repro_ext1.json
```

The script recomputes, from scratch and with exact integer arithmetic: the cost table above;
the 2-opt neighbourhood and its costs; the DP optimal tour(s); the triangle inequalities on
all ordered triples; `deg_D` and `m(v)`; all decompositions of `D` into alternating closed
trails (`altcycle.decompositions`, which enumerates all `2^{z(D)}` transition systems); and
`N_cyc(T)` at `n = 5`. Library selftest `altcycle.py --selftest` = 8717 checks, 0 failures
(it contains this instance as check group 3).

## Counterexamples

This record **is** the counterexample. It refutes:
* L-MA-002(i) (2-opt-local ⇒ optimal for `n <= 5`) — the decisive witness;
* L-MA-002(iii) (CE-local ⇒ optimal for `n <= 7`) — via the strict `N_cyc`, at `n = 5`;
* the inclusion `N_3 ⊆ N_cyc` of D-MA-002 (clause (c) of the old D-MA-001) — `T*`;
* the "unique / vertex-disjoint" clauses of the old D-MA-001 — vertex 2 and the two
  decompositions.

## Status

proved (2026-12-02). Every claim above is a finite, exhaustively checked statement about 12
tours and 10 edges; the optimality of `T*` comes from the complete cost table.

## Dependencies

* **D-MA-001** (corrected) — supplies the degree formula, the induced edge colouring and the
  trail-decomposition notion used in items 5 and 6; also `|T\T'| = |D|/2`.
* **L-MA-001** — the gain identity (not needed for the numbers here, but it is what makes the
  two trails mutually cancelling instead of "both negative").
* **L-MA-003** — states the sharp LP thresholds; this instance is the metric extremal
  realisation at `(n,k) = (5,2)` with `delta* = 1/9`.

## Implications

1. The exactness concept must distinguish **strict `N_cyc`** (single simple alternating
   cycle) from **single-trail exchange** (single alternating closed trail). At `n = 5` the
   strict neighbourhood has `delta* = 1/9 > 0` (fails), the trail neighbourhood has
   `delta* = 0` (exact). Both numbers are computed in L-MA-003.
2. Any future proof of "CE-local ⇒ optimal" must exclude `n = 5`; equivalently it must use a
   neighbourhood at least as large as `N_3`.
3. Superposition: at `n = 5` **both** trails of `D` have gain `-10`
   (`g(C) = c(C∩T*) - c(C∩T) = 10 - 20`), and they are edge-disjoint, yet the sum `-20` is
   *twice* the true tour difference `c(T*) - c(T) = -10`. This is the superposed-trail
   double count: the two trails are two alternative routes around the *same* correction
   cycle (both convert `04,12,23` into `24,02`, differing only in whether the T-edge `12`
   or the T-edge `23` is traversed), so at most one of them can be applied. X-MA-002 (not
   yet written) asks the general question.

## Open Questions

* Is there an analogous **Euclidean** 5-point obstruction to strict-`N_cyc` exactness? (The
  LP of L-MA-003 with triangle inequalities at `(5,2)` gives `delta* = 1/9`, so a metric
  witness exists; a Euclidean one is an open sub-question of O-MA-001.)
* Is `L-MA-003`'s `(5,3)` bound attained, i.e. is there a metric instance with
  `c(T) - c(T*) = c(T)` exactly, in the strict single-trail sense? (No — L-MA-003 proves
  `delta* = 0` there.)

## Review Notes

(empty — to be filled by route V)
