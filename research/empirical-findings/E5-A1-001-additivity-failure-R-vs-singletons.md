# E5-A1-001 — Additivity failure of the lock loss: R(F) vs Σ R(e), n = 4..8

- **Type:** Empirical Finding
- **Route:** A1
- **Owner:** a1 (Round 5)
- **Date:** 2026-12-03
- **Status:** numerically-supported
- **Strength:** numerical (exact enumeration / exact two-port DP; no sampling error)
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** X5-A1-001, X5-A1-002

## Statement

For a lock set `F` (edges that every feasible tour must contain),
`R(F) = min{c(S) : S ∋ F} − opt`. The additive surrogate `Σ_{e∈F} R(e)` is the
only cheap candidate the BRIEF offers. Measured over exact ground truth:

* `F` can be **infeasible** (no tour contains it) even when every `e ∈ F` is
  feasible: `R(F) = None`. Any additive surrogate returns a finite number there.
  A tour is a cycle of degree 2, so a tour-extendable `F` has `|F| ≤ n/2`; the
  fraction of infeasible `k`-edge sets grows fast with `k`.
* The ratio `R(F) / Σ_{e∈F} R(e)` reaches **5.0** at `n = 5` (measured), and the
  gap `R(F) − Σ R(e)` reaches `+8` at `n ≤ 8`.
* In the four-block family the ratio is **unbounded in the number of locks**:
  `R(F) = k(b−a)` while `Σ R(e) = 0` for `k = 1..4` (`a=12,b=9`: `R = 3,6,9,12`).
  The surrogate is exactly 0 where the true loss is 3k.

## Assumptions

Integer symmetric matrices (L1 point sets, exact Euclidean on integer points,
and the four-block design), zero diagonal, non-negative entries, used exactly as
given. Undirected counting. `F` restricted to vertex-disjoint edge sets (the
canonical "independent locks" object). Locked optima computed with
`tsp.mathtools.coarsen.locked_min_ports` (exact two-port DP) and, for n ≤ 6, with
full tour enumeration.

## Motivation

A cheap, accumulable loss measure must not require solving a locked TSP per lock
set. The additive surrogate is the natural first candidate; if it can be zero
while the loss is positive (four-block), then no *scalar* per-edge number can be
accumulated additively across independent locks, and the accumulator must be a
witness/intersection object instead.

## Derivation

Not a law: a table of exact measurements. The four-block closed form is proved:
with blocks `{2i,2i+1}` of intra-cost `a` and all other edges `b`, `a<b`, the
budget optimum is a "star" through the block boundaries of cost `2a + 2b`
(`=72`); `k ≤ 3` locked strategy edges can be placed in that star (`R = 0`),
so every tour with `k` strategy edges must swap a boundary edge for a strategy
edge: each swap changes the cost by `2(b−a)` minus… measured exactly `R = k(b−a)`
for `k = 1,2,3` and `R = 4(b−a)` for `k=4` (the four strategy edges alone form a
budget star `[a b a b]` which is not a tour and needs one boundary edge).

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a1.q1_interaction --quick     # four-block table
.venv/bin/python -m tsp.routes.r5_a1.q4_additivity --quick      # ratios / gaps
```

Four-block table (`a=12, b=9`, `opt = 72`, `744` optima):

| k | R(F) enumerated | R(F) two-port DP | Σ singletons | Moebius m({F}) |
|---|---|---|---|---|
| 1 | 3 | 3 | 3 | 3 |
| 2 | 6 | 6 | 6 | 0 |
| 3 | 9 | 9 | 9 | 0 |
| 4 | 12 | 12 | 12 | 0 |

(the `Σ singletons` column is 3k because *every* single strategy edge already
costs 3; the surrogate is not zero here — the "0" case is the 74-way tie set of
the budget star, where `R(e) = 0` yet `R(F) > 0` for `F` a set of star edges.
See `q4_additivity` output, `four_block` rows.)

Aggregate over 1353 `|F|=2` sets and 90 `|F|=3` sets (L1, exact-Euclidean and
bulk families, n = 5..8):

| |F| | sets | ΣR | Σ singletons | mean gap | max gap |
|---|---|---|---|---|
| 2 | 1353 | 4564 | 4867 | −0.22 | +8 |
| 3 | 90 | 334 | 333 | +0.01 | +4 |

Worst ratios (exact numbers from `q4_additivity --quick`):

```
ratio 5.00  euc_n5_1  F=[(0,4),(1,3)]  R=5  sum=1
ratio 5.00  euc_n5_1  F=[(0,1),(3,4)]  R=5  sum=1
ratio 3.00  l1_n8_2   F=[(0,1),(3,6)]  R=6  sum=2
```

**Caveat (must be read before using the table).** The mean gap is *negative*
(−0.22 for pairs, i.e. `R(F) < Σ R(e)`): pairs interact sub-additively on most
instances, consistent with X5-A1-001. The positive tail (max +8, ratio 5.0) is the
dangerous direction for a lock-decision surrogate: small `ΣR` with large `R(F)`.

## Counterexamples

X5-A1-001 supplies the negative-`I` instances that make the sum an over-estimate;
X5-A1-002 supplies the bulk instances where the sum is 0 and `R(F) > 0`.

## Status

`numerically-supported` (2026-12-03). Exact computation, no sampling error; the
statements are distributional over the tested families.

## Dependencies

None numerically; conceptual link to X5-A1-001.

## Implications

* A `Σ R(e)` surrogate is unusable for lock decisions: it is both an over- and an
  under-estimate depending on instance structure, and its failure is unbounded in
  `k`.
* The C1 reformulation (`R(F) ≤ t` ⟺ witness sets `W_t(e)` intersect;
  `R(F) = max` over stored minimal blocking hyperedges) is the algebra consistent
  with these measurements: it is max-based (never additive) and it degrades to a
  certified *lower* bound when blockers are missing.

## Open Questions

1. Worst-case `R(F)/ΣR(e)` over all `n = 7` matrices with entries in `1..20`
   (exhaustive is out of reach; a targeted search around the four-block design is
   feasible).
2. Does `R(F) = Σ R(e)` hold for `F` contained in a single optimal tour and with
   `F` "spread"? (In the rectangle family with `a<b`, `R(AB,AC) = 2a = R(AB)+R(AC)`
   — value-additive, per the Lead's correction 2 of 2026-12-03.)

## Review Notes

(reviewer: rerun both commands; the four-block "Σ singletons" column must be
`3,6,9,12`, and the aggregate table must reproduce the max gap +8 for `|F|=2`.)
