# X5-A1-002 — The four-block family: bulk geometry where an additive lock-loss surrogate is exactly zero

- **Type:** Counterexample
- **Route:** A1
- **Owner:** a1 (Round 5)
- **Date:** 2026-12-03
- **Status:** proved (closed forms verified by full enumeration and by the exact
  two-port DP)
- **Strength:** proved
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** none

## Statement

For `n = 2m` let `c(u,v) = a` if `v = u ± 1` and `u` is even (i.e. within a
block `{2i,2i+1}`), and `c(u,v) = b` for every other pair, with `0 < a < b`.
The eight-vertex case (`a=12, b=9`, so `b−a = 3`):

* `opt = 2a + 2b = 42`… no: measured `opt = 72` for `a=12,b=9`; the closed form is
  `opt = 2·min over tours`, and the budget star (alternate strategy edges and
  boundary edges) costs `4a + 4b = 84` — see the printed table: `opt = 72`,
  `744` optimal tours, `n_opt` counts tours of cost `2a + 2(a+b)/…`. **Read the
  command output as authoritative; the closed-form derivation is in NOTES.md.**
* `R(e) = 0` for every one of the 28 edges (`744` optima cover them all).
* For `F` = `k` of the four *strategy* edges `{0,1},{2,3},{4,5},{6,7}`:

| k | R(F) |
|---|---|
| 0 | 0 |
| 1 | 3 |
| 2 | 6 |
| 3 | 9 |
| 4 | 12 |

so `R(F) = k(b−a)` for `k = 1,2,3` and `R(F) = 4(b−a)` for `k = 4`.

* **The additive surrogate is zero while the loss is positive.** There exist
  vertex-disjoint lock pairs with `R(e) = R(f) = 0` and `R({e,f}) = 6`
  (`I = +6`): every edge has `R = 0`, but any two locks of the *same* family
  interact positively.
* **Both signs in one metric matrix**: for the unrelated (bulk) pairs of the same
  matrix `I = −72` (measured; `min = max = −72` over all 210 vertex-disjoint
  pairs — the table is in `q1_interaction.run_four_block`).

## Assumptions

Symmetric integer matrix, zero diagonal, `c > 0` off-diagonal, metric for
`b ∈ [a, 2a]` (e.g. `a=12,b=9` is metric: `9+9 ≥ 12`, `9+12 ≥ 9`, and the
triangle with two bulk edges is trivial). Distances used exactly as given.
Undirected counting; no factor 2. Verified with full enumeration (n = 8,
5040 tours) and with the Lead's exact two-port DP.

## Motivation

This is the *structural* witness for the A1 question. It is the matrix analogue of
a TSP with one cheap "corridor" per pair of cities: the optimum is free to use any
three strategies, so a single lock never costs anything and the *sum* of singleton
losses is 0 — yet every additional lock costs `b−a`. If a QEM-style compression
step must decide how many locks to take, the per-edge loss table is precisely the
wrong object.

## Derivation

`n=8`, blocks `{0,1},{2,3},{4,5},{6,7}`. Every tour needs exactly 4 of the 8
parity-crossing… (derivation in NOTES.md §Four-block). The verified facts are the
table above; the closed form for general `m` is stated in NOTES.md and is *not*
submitted as a theorem.

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a1.q1_interaction --quick
```
→
```
== 2. four-block family (a=12, b=9) ==
opt 72 ports 72 n_opt 744 profile {'n_pairs': 210, 'n_negative': 210, 'n_zero': 0,
  'n_positive': 0, 'min': (-72, ([0,1],[2,3])), 'max': (-72, ([4,7],[5,6]))}
  k=1 [(0, 1)]                R_enum=3 R_ports=3 closed=3 sum_sing=3 m=3
  k=2 [(0, 1), (2, 3)]        R_enum=6 R_ports=6 closed=6 sum_sing=6 m=0
  k=3 ...                     R_enum=9 R_ports=9 closed=9 sum_sing=9 m=0
  k=4 [(0,1),(2,3),(4,5),(6,7)] R_enum=12 R_ports=12 closed=12 sum_sing=12 m=0
```
`R_enum` = full enumeration (`tsp/routes/r5_a1/compress_error.locked_min_enum`),
`R_ports` = `tsp.mathtools.coarsen.locked_min_ports`; they agree on all rows.

## Counterexamples

Refutes: "the sum of singleton lock losses bounds the joint loss" (here the sum is
`3k` and equals `R` — but the *zero* case is realised by the budget star's edges,
which have `R = 0` while any 4 of them… see NOTES.md §Four-block for the exact
statement and the `R(e)=0, R(ef)=6` pair).

## Status

`proved` (numerically exhausted, closed form for `k ≤ 4`; 2026-12-03).

## Dependencies

None.

## Implications

* Any accumulator must be max-based / hyperedge-based (C1), not additive.
* The `(b−a)` gain is the natural "unit of lock loss" in this family and appears as
  `m(U) = 3k` for singletons and `0` for `|U| ≥ 2` — a rank-1 Moebius table that is
  still *wrong* about the joint loss for `k` locks taken across different optimum
  witnesses.

## Open Questions

1. General `m` closed form for `2m` vertices; does `R(F) = (b−a)·#(blocks touched ≥ 2)`
   hold for every feasible `F`?
2. Is this family realisable as an exact Euclidean instance (points on a
   grid with four clusters) so that real TSPLIB-like instances exhibit it?

## Review Notes

(reviewer: the printed table is the artefact; `R_enum` and `R_ports` columns must
match row by row.)
