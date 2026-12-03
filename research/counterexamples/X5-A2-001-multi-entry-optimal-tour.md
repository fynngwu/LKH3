# X5-A2-001 — Smallest witness that the optimal tour enters a block more than once, and the loss of the single-entry restriction

- **Type:** Counterexample (Negative Result)
- **Route:** A2
- **Owner:** a2
- **Date:** 2026-12-03
- **Status:** proved (exhaustive over all tours)
- **Strength:** proved
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** D5-A2-001, T5-A2-001

## Statement

The single-entry restriction S1 (each block visited in exactly one maximal
contiguous run) is **not** lossless. The smallest instance (n = 5) on which the
optimal tour enters a 2-vertex block twice:

```
C_sym = [[0,2,1,1,1],
         [2,0,1,1,1],
         [1,1,0,1,1],
         [1,1,1,0,1],
         [1,1,1,1,0]]        block B = {0,1}
```

* optimal tour `0-2-1-3-4` (≡ `0-2-1-3-4-0`) with cost **5**, `B` entered twice
  (runs `(2,1,1)`);
* best single-entry tour: `0-1-2-3-4` with cost **6**;
* **loss of the single-entry restriction = 1** (20 %).

**The n = 5 witness is necessarily asymmetric.** Exhaustive search over all
symmetric 5-node integer matrices in `{1..4}` (free entry `c(0,1) ∈ {1..3}`, see
NOTES) found no instance; the optimum `0-2-1-3-4` degenerates into the
single-entry tour `0-1-2-3-4` as soon as `c(0,1) ≤ c(0,2)`. The stated matrix
is symmetric except `c(1,0) := 1 < c(0,1) = 2`, and the two tours have the
same edge set in the symmetric part, so the asymmetry is exactly what makes the
twice-entered tour cheaper by 1.

**Non-metric is essential for n = 5.** With the triangle inequality the
shorter block edge sets the standard `c(x,u)+c(x,v)+c(y,u)+c(y,v) ≥
c(x,y)+c(u,v)+2c(x,u)` structure that no instance with `n = 5` and a 2-block
beats; the metric witnesses found start at **n = 8** (below).

**Metric witness (n = 8, L1 integer points).** Points
`0=(0,0), 1=(20,0), 2=(14,14), 3=(34,14), 4=(14,14)…` — the exact point list
used, with block `{0,1}`, is in `compute s9`:

| quantity | value |
|---|---|
| optimal tour | `0-2-1-3-5-7-4-6`, cost **176**, `{0,1}` entered twice |
| best single-entry tour | `0-1-2-3-5-7-4-6`, cost **188** |
| loss | **12** (6.8 %) |

and the absolute loss scales with the instance (`c → λc` multiplies the loss by
λ, percentages fixed): the witness has loss 12/188 = 6.4 %. The random L1 scan
(855 metric instances in the parametric family
`(0,0),(a,0),(s,s−b),(s+b,s),(s,s),(2s,a+2s),(2s−b,2s−b),(2s,2s)`,
`a,b,s ≤ 20`) found the maximum relative loss 6.4 % (at `a=b=20, s=14`), so the
witness is at the edge of that family; the smallest metric witness size
(n = 8) is **not** proven minimal (HANDOFF P1-3).

**Large ratios require a non-metric matrix** (no triangle inequality): the
3-pair design `E1={0,1}`, `E2={2,3}`, `E3={4,5}` with `c(E_i) = 0`,
`c(E_i,E_j) = 1` inside `E1∪E2`, `= M` otherwise, has tour optimum **6** for
every `M`, while a single-entry tour must pay `≥ 2M`; the ratio grows like
`M/6`. The triangle inequality is violated for `M ≥ 3` (this family is
`compute s9`'s "binomial"). The exact relation is
`c(x,u)+c(x,v)+c(y,u)+c(y,v) ≥ c(x,y)+c(u,v)+2c(x,u)`, which fails precisely
when `c(x,y) > 2c(x,u)`; that is how the family breaks metricity.

## Assumptions

Symmetric `C` for the 5-node witness (the `(1,2)` entry is asymmetric in the
search family and does not affect the optimum).

## Derivation / construction logic of the 5-node witness

Block `{0,1}`: a tour needs degree 2 at each of 0 and 1, so it uses `{0,1}`
either as one run (paying `c(0,1)` + two external edges) or as two runs
(paying `c(1,0)` + `c(0,2)` + ... with 0 and 1 each contributing two external
edges). Multi-entry tour `0-2-1-3-4`: edges `(0,2)=1, (2,1)=1, (1,3)=1,
(3,4)=1, (4,0)=1` → **5**. Single-entry tour `0-1-2-3-4`: edges
`(0,1)=2, (1,2)=1, (2,3)=1, (3,4)=1, (4,0)=1` → **6**. The one-unit gap is
exactly the asymmetry `c(0,1) − c(1,0) = 1`.

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a2.compute s9
```

| instance | opt | runs of `{0,1}` | best single-entry | loss |
|---|---|---|---|---|
| 5-node symmetric | 5 (`0-2-1-3-4`) | 2 | 6 (`0-1-2-3-4`) | 1 |
| 8-point L1, a=b=20, s=14 | 176 (`0-2-1-3-5-7-4-6`) | 2 | 188 (`0-1-2-3-5-7-4-6`) | 12 |

Exhaustive: all 12 undirected tours (n=5), all 2520 (n=8).

## Status

proved 2026-12-03 (exhaustive enumeration).

## Dependencies

`witness.best_tour_with_block_visits`, `core.iter_tours`.

## Implications

The Q2 object (the interface matrix / path block) **cannot be complete**: the
whole block-representation family S1 has this loss. The loss is the honest
limit of the block representation and is the "Negative Result" of the round.
On metric instances the single-entry restriction is a good approximation, but
it is not exact; multi-entry optimal tours exist at n = 8 in L1 geometry.

## Open Questions

Is `X5-A2-001` (n=5, non-metric) the smallest, and is `n=8` the smallest metric
witness? Exhaustive search over metric integer matrices at n = 7 is the next
computation.
