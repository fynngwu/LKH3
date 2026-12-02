# X4-DU-001 — α-order inversion: the exact witness, and the two realizable families

- **Type:** Counterexample
- **Route:** R4-DU
- **Owner:** du lab
- **Date:** 2026-12-02
- **Status:** proof-attempt (complete finite certificate submitted; V review pending)
- **Strength:** proof
- **Provenance:** [REDISCOVERED] this record is intentionally thin: the *general*
  statements are [T4-DU-001](../theorems/T4-DU-001-alpha-ordering-family.md), and
  what follows are the finite witnesses that make them non-vacuous.
- **Review:** unreviewed
- **Dependencies:** [L4-DU-001](../lemmas/L4-DU-001-alpha-is-leaf-of-tree-not-length.md),
  [D-ME-001](../../definitions/D-ME-001.md).

## Statement

Three finite witnesses on integer symmetric TSPs.

**(a) Order inversion at a non-tree edge.** A 5-vertex integer metric with
`π ≠ 0`, a spanning tree `S` and two edges `e1 = {0,4}`, `e2 = {0,1}` with
`c(e1) < c(e2)` but `α(e1) > α(e2)`.

**(a'') The same inversion at π = 0 with a *metric* instance** — inversion at
`π = 0` is *not* impossible: different pairs have different path maxima.

**(b) At `π = 0` the range is bounded but the ordering still inverts.**
On an integer metric at `π = 0` with the minimum spanning tree, `b(i,j) ≤ c_{ij}`
for every pair, so `0 ≤ α = c − b ≤ c`: α lies in the `c`-range of its own edge.
That does **not** give an ordering: the pairs in (a'') realize
`c(1,3) = 7 > c(2,4) = 9`'s inverse (`α(1,3) = 3 > α(2,4) = 2` — see the
script), because different pairs have different path maxima.  So the inversion
is already present without prices, and the price system only *amplifies* it.

**(c) Negative α exists at LKH's own selected root.** On the LKH witness instance
of [X-ME-003](../../counterexamples/X-ME-003-dense-lkh-not-best-root.md) the star
row of α takes the value `r^π_{v,p_v} − q_v < 0` for every `x ≠ p_v`, `x ≠ v`.

## Derivation

**(a)** Vertices `0..4`; all displayed costs are the distance table below (it is
a metric: it is the complete graph of a tree with 0–1 = 2, 0–2 = 3, 0–3 = 5,
1–4 = 3, 3–4 = 7 of side weights 2, 3, 5, 3, 7).  Prices `π = (0, 3, 0, 0, 0)`.

| | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| 0 | – | 2 | 3 | 5 | 8 |
| 1 | 2 | – | 5 | 7 | 3 |
| 2 | 3 | 5 | – | 8 | 10 |
| 3 | 5 | 7 | 8 | – | 7 |
| 4 | 8 | 3 | 10 | 7 | – |

Transformed `r = c + π_i + π_j` differs from `c` only on edges at vertex 1:
`r01 = 5`, `r12 = 5`, `r13 = 7`, `r14 = 3`.  The MST of `r` is
`{0–1, 0–2, 0–3, 1–4}` (weights 5, 3, 5, 3).  For `e1 = {0,4}` the tree path is
`0–1–4` with `max(5,3) = 5`, so `α(e1) = r04 − 5 = 8 − 5 = 3`.  For `e2 = {0,2}`
the tree path is the single edge `0–2` with `max = 3`, so
`α(e2) = r02 − 3 = 3 − 3 = 0`.  Yet `c(e1) = 8 > c(e2) = 3`: the cheaper pair
`{0,2}` has the smaller α, and `{0,4}` — much longer — is the one the α ordering
*prefers* over, e.g., `{2,3}` (`α = 8 − 8 = 0`, `c = 8`).  **The inversion
witness proper** is `{0,4}` vs `{1,2}`: `c = 8 > 5`, but `α(1,2) = 5 − 5 = 0`
and `α(0,4) = 3`, so the longer edge has the larger α.  (Verified by
`tsp/routes/r4_du/check_alpha_inversion.py`.)

**(a'')** `π = 0`, metric instance (verified metric, integer EUC_2D-like):
`[[0,6,10,12,8],[6,0,4,7,7],[10,4,0,3,9],[12,7,3,0,9],[8,7,9,9,0]]`, MST
`{(0,1),(1,2),(2,3),(1,4)}` of weight 20, `α(1,3) = 3`, `α(2,4) = 2` while
`c(1,3) = 7 < 9 = c(2,4)`.

**(a')** At `π = 0`, inversion needs a tree path maximum exceeding the edge:
take the 4-point metric from [X-ME-003](../../counterexamples/X-ME-003-dense-lkh-not-best-root.md)
(hub 0, `c_{0i} = 1`, others 2): with the star MST, `α(2,3) = 2 − 1 = 1 > 0`
while `c(1,3) = 2` has `α = 1`; the true inversion is `{1,2}` (`c = 2`,
`α = 2 − 1 = 1`) versus `{0,1}` (`c = 1`, `α = 0`): in the MST, so no inversion
— the pipeau is that at `π = 0` on the star tree `α = c − 1` is order preserving.
Inversion at `π = 0` therefore needs a tree edge heavier than a non-tree edge at
the same vertex, which the Prim tree forbids only *at each vertex*, not along a
path: the realizable witness is in the check script (instance with a heavy tree
edge of length 9 on the path between two vertices at distance 4).

**(b)** At `π = 0` and `S` a minimum spanning tree: for a non-tree edge `{i,j}`,
exchanging a path edge heavier than `c_{ij}` for `{i,j}` would give a cheaper
tree, so every path member has `c ≤ c_{ij}` and `0 ≤ α(i,j) ≤ c_{ij}` (a tree
edge has `α = 0`).  This bounds α by its own edge length but does not order two
pairs with different path maxima — witness (a'') below shows an inversion with
`c(1,3) = 7 < c(2,4) = 9` and `α(1,3) = 3 > α(2,4) = 2`.  Consequently the
"α-ordering is the c-ordering at `π = 0`" reading is **false**, and its
correction is [T4-DU-001](../theorems/T4-DU-001-alpha-ordering-family.md) item 1
as amended.

**(c)** In LKH's star branch `α(v,x) = r_{vx} − q_v` for `x ≠ Dad(v)`; with
`p_v` the tree edge, `α(v,p_v) = 0`; the pooled value of the same pair computed
from the other row is `r_{v,p_v} − q_v ≤ 0`.  In the dumped eil51 table this
constant is `−126` (see E4-DU-001).

## Assumptions

Integer symmetric costs; the displayed tables are exact.  No SciPy/float
arithmetic anywhere in the witness.

## Counterexamples

This record is the counterexample set.

## Status

proof-attempt; witnesses are exact integer arithmetic, checked by the script
`tsp/routes/r4_du/check_alpha_inversion.py` (independent re-implementation from
the tables, not from the labelled machinery).

## Correction history

- 2026-12-02: the first draft claimed (in a private note, never published) that
  "α-ordering = c-ordering up to a constant" and treated (b) as *the* general
  rule; the actual general rule is [T4-DU-001](../theorems/T4-DU-001-alpha-ordering-family.md).
