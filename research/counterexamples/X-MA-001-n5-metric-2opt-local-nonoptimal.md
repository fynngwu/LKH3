# X-MA-001 — A 5-point metric instance whose 2-opt-local tour is non-optimal (and whose T△T* has a degree-4 vertex)

- **Type:** Counterexample
- **Route:** M-A
- **Owner:** math-graph; repaired by `route-ma` (2026-12-02): truncated metric sentence, wrong superposition claim, δ* restated in the Σc_e = 1 normalisation, and the "two decompositions" claim withdrawn (it is one decomposition) — see `## Correction history` (items 1–4)
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved
- **Provenance:** [ORIGINAL] (tour `T*` and matrix supplied by the external reviewer, EXT1-01, 2026-12-02; re-derived and extended independently here)
- **Review:** unreviewed-but-reproduced (a copy of the matrix and of the key claims was re-verified by the Lead in `research/audits/artifacts-v2/ext1-five-point.{py,json}` before this record; a formal `AUD-V-*` is still owed)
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

1. `c` is a **metric**: symmetric, zero diagonal, all off-diagonal entries `>= 10 > 0`, and
   `c[a][b] <= c[a][d] + c[d][b]` for every ordered triple of distinct vertices (0 violations
   among the 60 ordered triples; `repro_ext1.py --repro`). It is **metric but not Euclidean**:
   by Schoenberg's criterion a symmetric matrix `c` with zero diagonal is a Euclidean squared-
   distance matrix only if `c²` (entrywise square) is a Euclidean squared-distance matrix; for
   `c²` the criterion is: `c²` is realisable (points `p_1..p_n`) iff `B = -1/2 J M J` is PSD,
   `M = c²`, `J = I - 11^T/n` (classical scaling). Here the eigenvalues of `B` are
   `(-42.705, -3.739, -0, 133.739, 292.705)`: two strictly **negative** ones, so no point set
   in any Euclidean space has exactly these distances (numerical, one-line reproduction in
   `## Evidence`). It *is* metric: the violated triangle inequalities here number 0, whereas the
   `(5, N_cyc)` LP value drops from `1/3` (arbitrary symmetric `c`) to `1/9` (metric `c`,
   L-MA-003 §4), i.e. the constraint set is not empty on this instance but the extremum is
   elsewhere. So a Euclidean 5-point witness, if it exists, is a different matrix.
2. `c(T) = c01+c12+c23+c34+c40 = 10+10+10+10+20 = 60`.
3. **Every 2-opt neighbour of `T` costs at least 60** (list below), i.e. `T` is 2-opt-local.
4. `c(T*) = c01+c13+c34+c42+c20 = 10+10+10+10+10 = 50 < 60`, so `T` is **not optimal**;
   `T*` is the unique optimal tour.
5. `D := T△T*` has `|D| = 6` edges, `deg_D = (2,2,4,2,2)` — vertex 2 has degree 4, so
   `z(D) = 1`. `D` has **exactly 2 transition systems** but **exactly ONE decomposition** into
   alternating closed trails (the single trail through all six edges of `D`). **[CORRECTED
   2026-12-02 — see `## Correction history`, item 4. The earlier "exactly two decompositions,
   `0-4-2-1-3-2-0` and `0-4-2-3-1-2-0`" was wrong: those two vertex sequences are the *same*
   trail read in different directions, i.e. one decomposition.]**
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

**Metric certificate.** All 60 ordered triples `(a,b,d)` of distinct vertices satisfy
`c[a][b] <= c[a][d] + c[d][b]`; the 0 violations are recorded in `repro_ext1.json`
(`triangle_violations: 0`). Since all seven distinct values of `c` are multiples of 10, the
scale-free statement is: every triple satisfies `max <= sum of the other two` in units of 10
(`(10,10,10)`, `(10,10,20)`, `(10,20,20)` — all three patterns are metric equalities/strict).

**Non-Euclidean certificate (numerical).** Eigenvalues of `B = -½ J c² J`:
`(-42.7051, -3.7386, -0, 133.7386, 292.7051)`; two strictly negative eigenvalues rule out a
Euclidean realisation (Schoenberg: a symmetric `c` with zero diagonal is a Euclidean distance
matrix iff the matrix `d²` satisfies the classical-scaling PSD condition, which is exactly
`B ⪰ 0` with `M = c²`). Reproduction:
```
.venv/bin/python -c "import numpy as np; c=np.array([[0,10,10,20,20],[10,0,10,10,20],[10,10,0,10,10],[20,10,10,0,10],[20,20,10,10,0]],float); M=c**2; n=5; J=np.eye(n)-np.ones((n,n))/n; print(np.linalg.eigvalsh(-0.5*J@M@J))"
```

**Structure of `D = T△T*`.**
`T = {01, 12, 23, 34, 04}`, `T* = {01, 13, 34, 42, 20}`; common edges `01, 34`.
`D = {12, 23, 04, 13, 24, 02}`.
`deg_D = (2,2,4,2,2)`; `m(v) = |E(T) ∩ E(T') at v| = (1,1,0,1,1)`, and indeed
`deg_D(v) = 4 - 2 m(v)` for all `v`. `|T\T*| = 3 = |D|/2`.

**The (unique) decomposition.** With `E(T)` as the "T-side" labels, `D` admits **one**
decomposition into alternating closed trails — a single trail through all six edges:

`0-4-2-1-3-2-0`: edges `04 (T), 42 (T*), 21 (T), 13 (T*), 32 (T), 20 (T*)` — alternating,
closed at vertex 2, and it visits the degree-4 vertex `2` twice. Its `T`-edges are
`{04, 12, 23}` and its `T*`-edges `{24, 13, 02}`.

The **transition systems** (pairings of the four `D`-edges at vertex 2 into opposite-colour
pairs) number `2`: `{02,24} & {12,23}` and `{02,12} & {24,23}`. Walking the second one out
gives the vertex sequence `0-4-2-3-1-2-0`, which is the *same* closed trail traversed
differently — a closed trail has no distinguished direction, so the two transition systems
give **one** decomposition. This is the general law (D-MA-001(C), corrected): `#transition
systems = 2^{z(D)}`, `#decompositions ≤ 2^{z(D)}`, with equality only from `z(D) = 0`
(and `z(D) = 1` gives 1, not 2). Verified exhaustively for all tour pairs at `n ≤ 7` by
`tsp/routes/ma_graph/altstruct.py --table 7` (`altstruct.json`).

*The original version of this record quoted this pair as "exactly two decompositions". That
was an artefact of `altcycle.canonical_trail`, which canonicalises a closed trail only up to
rotation, not up to direction reversal — see `## Correction history`, item 4.*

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
* **L-MA-001** — the gain identity; here `D` has a single decomposition, so the example does
  *not* exercise L-MA-001(d) (that needs `z(D) ≥ 2`, see X-MA-002).
* **L-MA-003** — states the sharp LP thresholds. This instance witnesses
  `delta*_metric(5, N_cyc) > 0` (its ratio is `1/14`; the LP maximum `1/9` is attained at a
  different matrix, listed in `L-MA-003` §4).

## Implications

1. The exactness concept must distinguish **strict `N_cyc`** (single simple alternating
   cycle) from **single-trail exchange `N_trail`** (single alternating closed trail). At
   `n = 5`, `N_cyc = N_2 = N^2` (there is no simple 6-cycle on 5 vertices) and
   `delta*_{N_cyc}(5) = 1/3` non-metric and **`1/9` metric** — so the *strict* neighbourhood
   fails, and this instance is a witness for it. The *single-trail* reading `N_trail` is
   **vacuous** at `n = 5` (and also at `n = 6, 7`: every tour pair has a single-trail
   decomposition, 0 exceptions among all 11 / 59 / 359 pairs): `N_trail(T)` is the whole tour
   space, so "CE-local in the trail sense" is a statement about the optimum only. These are
   different statements and must not be conflated (L-MA-003 §2, §3).
2. Any future proposition "CE-local ⇒ optimal" must be stated for a *named* family; for strict
   `N_cyc` it is false from `n = 5`, for `N_trail` the question only becomes non-vacuous at
   `n = 7`.
3. **No superposition occurs in this example at all** (corrected 2026-12-02). `D` has **one**
   decomposition, a single trail through all of `D`, whose gain is
   `+10+10+10 − 20−10−10 = −10 = c(T*) − c(T)`. The trail *is* a legal single move (a 3-opt
   move in the D-MA-002 trail sense), so nothing is hidden at the level of gains: what hides it
   from `T` is only that `D` is **not a simple cycle**, i.e. `T* ∉ N_cyc`. The two vertex
   sequences once quoted as "two decompositions" are one trail in two directions.
   Seven *partial* alternating closed walks use all of `D` as their edge set (5-cycles and the
   two 6-trails); the 5-cycles have gain `+20` (`0-1-3-2-4-0`, `0-2-1-2-4-0`, `0-2-3-2-4-0`) or
   `−10` (`0-2-1-3-2-0`, `0-2-3-1-4-0`, `0-3-1-2-4-0`). A 5-cycle is **not a move**: exchanging
   along it leaves `T` with a doubled edge at the degree-4 vertex, i.e. a 2-factor with a
   2-cycle and a 3-cycle. **There is no pair of negative compatible trails whose sum is `−20`**;
   the original 2026-12-02 draft's "both trails have gain `−10`, sum `−20`" was wrong (there
   is one trail per decomposition, not two), and the corrected statement is the one above. The
   genuine *edge-disjoint* superposition needs `z(D) ≥ 2` and is X-MA-002.
4. The superposition question proper — two *edge-disjoint* negative pieces whose union is
   still something a local search cannot take — is answered by X-MA-002 at `z(D) = 2`
   (two 4-gons with gains `(−1,−3)` versus one 8-trail with gain `−4`; different
   decompositions of the *same* `D`).

## Open Questions

* Is there an analogous **Euclidean** 5-point obstruction to strict-`N_cyc` exactness? `c` here
  is metric but not Euclidean (`## Derivation`, item 1). The LP with triangle inequalities at
  `(5, N_cyc) = (5, N_2)` has value `δ*_metric = 1/9 > 0`, attained at *some* metric matrix
  (`exactlp.json`, row `n=5 dist2 metric=1`, matrix `c` with `c(T) = 29`, `c(T*) = 23`,
  `Σ_e c_e = 54`); whether a **Euclidean** (point-set) realisation exists is open. The
  CR statistic of *this* record is `10/140 = 1/14 < 1/9`, i.e. this particular metric witness is
  not extremal — a useful sanity check that `δ*` is a sup over all metric matrices.
* Why is `N_3` at `n = 5` δ* = 0 while `N_2` fails? At `n = 5` the tours at distance 3 or 5
  (`k ∈ {3,5}`) are exactly the 6 tours that are not 2-opt neighbours; `N_3` is all 12 tours,
  so "3-opt-local" is a property of the optimum only. (The statement `(5, N_3)` exact is about
  the LP/normalisation, and L-MA-003 proves the general fact: **3-opt-local ⇒ optimal for
  `n ≤ 5`** for every symmetric `c`.)

## Review Notes

(empty — to be filled by route V)

## Correction history

**Wrong sentences, quoted verbatim (2026-12-02 first draft):**

> 1. `c` is a **metric** on `V`: symmetric, zero diagonal, all off-diagonal entries
>    `>= 10 > 0`, and `c[a][b] <= c[a][d] + c[d][b]` for every ordered triple of distinct
> The matrix is **metric but not

(text truncation: the sentence is broken and the following paragraph — the Schoenberg argument —
is spliced onto it. (The eigenvalues quoted are correct for `B = -½ J c² J`.)

> 3. Superposition: at `n = 5` **both** trails of `D` have gain `-10`
>    (`g(C) = c(C∩T*) - c(C∩T) = 10 - 20`), and they are edge-disjoint, yet the sum `-20` is
>    *twice* the true tour difference `c(T*) - c(T) = -10`.

> * Is there an analogous **Euclidean** 5-point obstruction ... The LP of L-MA-003 with triangle
>   inequalities at `(5,2)` gives `delta* = 1/9`, so a metric witness exists; a Euclidean one is
>   an open sub-question of O-MA-001.)

> * Is `L-MA-003`'s `(5,3)` bound attained, i.e. is there a metric instance with
>   `c(T) - c(T*) = c(T)` exactly, in the strict single-trail sense? (No — L-MA-003 proves
>   `delta* = 0` there.)

> 5. `D := T△T*` has ... `D` admits **exactly two** decompositions into alternating closed trails,
>    `0-4-2-1-3-2-0` and `0-4-2-3-1-2-0`.

> **The two decompositions.** With `E(T)` as the "T-side" labels: ...

> Both are single closed trails (`z(D) = |{v : deg_D(v) = 4}| = 1`, and the count is
> `2^{z(D)} = 2`).

**Verdict (route-ma, 2026-12-02).** Three repairs, none of which changes the counterexample
itself (items 2–7 of `## Statement` are re-verified by `repro_ext1.py --repro`):
1. the truncated metric sentence is restored and the Euclidean argument stated correctly
   (`B = -½ J c² J`, eigenvalues `(-42.7051, -3.7386, 0, 133.7386, 292.7051)`; two negative ⇒ not
   Euclidean);
2. the superposition claim is corrected: `D` has `2^{z(D)} = 2` decompositions, each a *single*
   trail of gain `−10`; there is no pair of trails with gains summing to `−20`. The 5-cycle
   "partial trails" are not moves;
3. the `δ*` numbers are restated in the `Σ_e c_e = 1` normalisation of L-MA-003: strict
   `N_cyc = N_2` at `n=5` has `δ* = 1/3` (non-metric) / `1/9` (metric); the `(5,3)` row is
   δ* = 0 *and vacuous* (all tours are neighbours), so "attained/not attained" does not apply;
4. **the "two decompositions" claim is withdrawn.** `0-4-2-1-3-2-0` and `0-4-2-3-1-2-0` are the
   same closed trail traversed in different directions, i.e. **one** decomposition; the
   `2^{z(D)} = 2` there counts *transition systems*, not decompositions. Root cause:
   `altcycle.canonical_trail` canonicalises up to rotation but not up to reversal, and the
   Lead's artifact hardcodes the two strings rather than computing them
   (`research/audits/artifacts-v2/ext1-five-point.py`, line 124). **The smallest
   non-uniqueness witness is at `n = 6`**: `T = (0,1,2,3,4,5)`, `T* = (0,1,3,5,4,2)`, `z(D) = 2`,
   4 transition systems and **2** decompositions — one 8-trail, one pair of 4-gons
   (`altstruct.py --selftest`). The counterexample's other claims are unaffected: it is still
   the minimal 2-opt-local and strict-`N_cyc`-local non-optimal instance, in a metric space.

**Status after repair:** every numbered claim of `## Statement` now matches
`repro_ext1.py --repro` and `altstruct.py --selftest`. The record remains **proved**.
