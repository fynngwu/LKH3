# T5-AUX-001 — Lock safety on the grid-chain product is a product law, and marginal edge frequency is not a safety certificate

- **Type:** Theorem (elementary product argument) + exact computation
- **Route:** AUX (Lead; large-n testbed for compression safety)
- **Owner:** lead
- **Date:** 2026-12-03 (Round 5, Asia/Shanghai)
- **Status:** proved (scoped to the T-AUX-001 construction)
- **Strength:** proved
- **Provenance:** [REDISCOVERED] product/independence argument over the block ensemble; the underlying construction is [T-AUX-001](../theorems/T-AUX-001-grid-chain-product-ensemble.md)
- **Review:** unreviewed (candidate for AUD-V-5-*)
- **Dependencies:** T-AUX-001

## Research question

Round-5 phase-3 asks for the *retention rate of the optimum set* under edge
locking, and the round brief warns that "a known optimum being excluded does not
mean every optimum is excluded". On typical instances that retention rate is
unknowable. Here is a family where it is **exact at any `n`**, so the gap between
"one optimum excluded" and "all optima excluded" can be measured rather than
guessed, and so that locking heuristics can be scored against ground truth.

## Object

The `r`-block grid-chain product of T-AUX-001: `16r` points, `OPT = 16rs`, and
exactly `6^r` optimal tours, one per choice of one of the six undirected
Hamilton cycles of the `4×4` grid in each block. Write `C_b` for the set of the
six block cycles, `F` for a lock set, `F_b = F ∩` (internal edges of block `b`),
and `c_b(F_b) = |{γ ∈ C_b : F_b ⊆ γ}|`.

## Statement

1. **Product law.** An optimum of the product contains `F` iff, for every block
   `b`, some `γ ∈ C_b` contains `F_b`. Hence the number of optima containing `F`
   is `N(F) = Π_b c_b(F_b)`, and `N(F) > 0` iff every factor is positive. In
   particular `R(F) = 0` ⟺ `F` is contained in at least one optimum of the
   product, which is decided block by block.
2. **Exact block census** (computed, not assumed): `|C_b| = 6`; every one of the
   six cycles contains both port edges (so all seam edges are universal in this
   construction); the six cycles use all `24` grid edges, and the marginal
   frequencies over the uniform block ensemble are `8` edges in all six cycles
   ("backbone"), `8` edges in four, `8` edges in two.
3. **Consequence.** Locking the eight backbone edges is lossless *and* keeps
   `6^r` optima alive, i.e. a provably safe lock of exactly half of each block's
   `16` tour edges. Locking the backbone plus four freq-4 edges keeps an optimum
   alive with probability exactly `(4/5)^r`, so at `r = 20` a frequency-scored
   lock set survives with probability `0.0115`, and the *expected number* of
   surviving optima decays much faster, as `(E[c]/6)^r = 0.148^r`. A heuristic
   that ranks edges by marginal frequency cannot distinguish "0.8 per block" from
   "1.0 per block", which is the whole difference between a safe and a fatal lock
   at scale.
4. **Safety is not marginal.** For `k = 2` locks inside one block, `24` of the
   `276` pairs have `c = 0` while the independence guess `6·Π p_e` is `1.33`
   (i.e. > 1 surviving optimum predicted, none actual). The dangerous direction
   exists: a pair can be *jointly* impossible while each edge is individually
   frequent.

## Assumptions

The T-AUX-001 construction with integer `s ≥ 2` (or exact Euclidean `s`);
undirected edge sets; locks restricted to block-internal edges (seam edges are
universal in this construction, so locking them is trivially lossless and is not
evidence of anything). **Scope warning:** this is an artificial product instance
built for exact controllability. The `50 %` safe-lock figure is a property of
this construction, not an estimate for Euclidean TSPLIB instances, and it must
never be quoted as such.

## Derivation

Every optimum is a splice of one block cycle per block at the seams
(T-AUX-001, derivation items 1–2). A block cycle lies entirely inside its block,
so membership of an internal edge in an optimum is decided by that block's
choice alone; the choices are free and independent across blocks. Multiplying
the per-block counts gives `N(F)`. Part 2 is an exact enumeration of the
`4×4` grid's Hamilton cycles (six, agreeing with T-AUX-001) with the count of
cycles containing each edge; part 3 and 4 are direct readings of that table.
The independence "guess" is `6·Π_e (freq(e)/6)`, the value a marginal-frequency
model would use for a joint count.

## Evidence (regenerating command)

`.venv/bin/python -m tsp.routes.r5_aux.grid_chain_locks`
(code: [grid_chain_locks.py](../../tsp/routes/r5_aux/grid_chain_locks.py))

| quantity | value |
|---|---|
| block cycles `|C_b|` | 6 (matches T-AUX-001) |
| cycles containing both port edges | 6 / 6 |
| internal grid edges used | 24 / 24 |
| marginal frequency tiers | 8 edges ×6, 8 ×4, 8 ×2 |
| backbone (in all six) | 8 of 24 edges = half of a 16-edge block tour |
| pairs inside one block with `c = 0` | 24 of 276 |
| worst joint vs independence error, `k=2` | `c = 0` vs guess `1.33` |
| `P(≥1 optimum survives)` under backbone lock | exactly 1 at every `r` |
| per-block lock (backbone + 4 random freq-4 edges): exact census over all C(8,4)=70 four-subsets | `c(F) = 0` in 14, `= 1` in 50, `= 2` in 6 |
| `P(c > 0)` per block | 56/70 = **0.8 exactly** |
| `E[c]` per block / `E[c]/6` | 0.888… / **0.148** |
| `P(≥1 optimum survives)` for `r` blocks | **(4/5)^r** = 0.8, 0.64, 0.512, 0.328, 0.107, 0.0115, 1.3×10⁻⁴ at `r = 1,2,3,5,10,20,40` |

## Counterexamples / limits

- The product law needs the construction's seam structure. On a general
  instance, `N(F)` is not a product and the same "backbone" notion is not
  computable — this record gives a *calibration*, not an algorithm.
- A lock set chosen as a subset of one *known* optimum's edges survives by
  construction; the exponential decay above appears only when the lock set is
  chosen without reference to a single consistent block cycle (as frequency
  heuristics do).

## Relation to prior work

Complements [E4-RE-002](../empirical-findings/E4-RE-002-repair-path-decomposition-of-symmetric-differences.md)
(the plateau manifold: hundreds of near-equal-cost edges) and
[T-MC-001](../theorems/T-MC-001-low-order-ensemble-identifiability.md)
(marginals do not determine joint laws): here the same warning becomes a
*locking* statement with an exact exponential rate. Feeds A1 (interaction
terms are exactly multiplicative on independent blocks), A3 (which locks are
safe) and A9 (a large-n oracle for the retention term of the evaluation table).

## Next concrete action

Use this testbed as the phase-3 retention oracle: for a heuristic lock policy
from A1/A4, compute its retention exactly on the product and compare with the
backbone upper bound (50 % of edges at zero loss). If a policy cannot approach
the backbone bound here, it will not do so on real instances either.

## Correction history

- 2026-12-03 (same day, before any route used the table): the survival table
  quoted `0.800, 0.590, 0.470, 0.265, 0.080` for `r = 1,2,3,5,10` as if it were
  the exact product law. Those were a 200-trial Monte-Carlo estimate with a
  seed, not exact values; the exact law is **`(4/5)^r`**. Found by
  [AUD-V-5-001](../audits/AUD-V-5-001-round5-opening-cases.md) (finding 6) and
  re-derived here from the exact per-block census over all 70 four-subsets. The
  quoted sentence was "same under backbone + 4 second-tier edges | 0.800, 0.590,
  0.470, 0.265, 0.080, 0.010, 0.000". The product law `N(F) = Π c(F_i)` itself
  was and remains exact; only the *table* was a simulation.
