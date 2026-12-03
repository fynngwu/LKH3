# X5-A6-001 — The common part of two tours excludes the optimum already at n = 4

- **Type:** Counterexample
- **Route:** A6
- **Owner:** A6 (Round 5)
- **Date:** 2026-12-03
- **Status:** proved
- **Strength:** proved (by enumeration; the instance is small enough for a hand proof)
- **Provenance:** [REDISCOVERED]
- **Review:** unreviewed
- **Dependencies:** T5-A6-001, E5-A6-001

## Statement

The smallest (and hence every) instance where the optimum of a TSP lies
**outside** the locked space `Omega(F) = {R tour : F ⊆ R}` with
`F = T ∩ S` for two tours `T`, `S` is `n = 4`; and a **strict-metric**
witness exists at `n = 4` as well.

**Strict-metric witness (`n = 4`).**

```
c01 = c23 = 3     c02 = c03 = c12 = c13 = 2        (all triangle ineq. strict)
T = 0-1-2-3   c(T) = 3+2+3+2 = 10
S = 0-1-3-2   c(S) = 3+2+3+2 = 10
F = T ∩ S = {01, 23}
Omega(F) = {T, S}   (the only tours using both 01 and 23)   -> locked optimum 10
R = 0-2-1-3   c(R) = 2+2+2+2 = 8  <  10
```

`R` breaks both common segments: it leaves 0, 1, 2, 3 through edges outside
`F` at vertices already saturated by `F`.

## Assumptions

Undirected, symmetric costs used as given.  The witness above is a strict
metric on `K_4` (verified for all 24 ordered triples).  The non-strict shadow
`c01 = c23 = 2`, others 1 (costs 6, 6, 4) is scale-free but has equalities.

## Motivation

T5-A6-001 C1 gives an exact algorithm for `Omega(F)`.  How much does that
cost in solution quality?  This record gives the sharpest possible answer: it
fails at the smallest `n` where the question can be posed.

## Derivation

`n = 4`: `T ∩ S ⊆ T`, so `|F| <= 4`.  If `|F| >= 3`, two tours already share
3 of 4 edges and are the same tour, so `|F| <= 2` and `Omega(F)` contains at
most 2 tours.  The witness above realises the maximal case `|F| = 2` and
`Omega(F) = {T,S}`, and a third tour is cheaper.

`n = 3`: there is a unique tour, so the question is vacuous.

Sharpness: with `|F| = 3` at higher `n` the locked space can be large, so the
counterexample is about the *set* `T ∩ S`, not about its size per se.  It
shows that no theorem of the form "the optimum contains `T ∩ S`" can hold.

## Evidence

```
.venv/bin/python tsp/routes/r5_a6/witness.py
```

Prints the witness (`n=4`, `lens=(2,1,1,1)`, opt 4, locked 6) and checks
(`checks passed: 6`, on the non-strict shadow).  Independent recomputation in
`contract.py` for a strict-metric variant:

```
.venv/bin/python -c "
import sys; sys.path.insert(0,'.')
from tsp.routes.r5_a6.witness import analyse
from tsp.routes.r5_a6.k8_fixture import all_tours
n=4; T=[0,1,2,3]; S=[0,1,3,2]
r=analyse(n,T,S,(3,2,2,1),all_tours(n)); print(r['opt'], r['locked'], sorted(r['F']))"
-> 8 10 [(0, 1), (2, 3)]
```

The sweep in `witness.py` (`segment_break_witness`) finds a witness for
**2 / 2** tour pairs already at `n = 4` and stops there.

## Counterexamples

This record *is* the counterexample.  Control where the opposite holds: the K8
fixture (E5-A6-001) has `opt = 104` and `S` lies in `Omega(T ∩ S)`, so the
failure is not automatic.

## Status

proved (2026-12-03): the `n = 4` instance is verified by hand and by
enumeration; minimality is by the `n = 3` vacuity argument.

## Dependencies

T5-A6-001 (the model whose completeness this refutes); E5-A6-001 (the
complementary control).

## Implications

Any exact search restricted to the common part of two tours — including the
ports DP of T5-A6-001 and the Lead's `locked_min_ports` — is a *lower-level
sub-routine*, never a complete multi-structure exchange algorithm.

**Novelty boundary.** LKH's `PatchCycles` and EAX both escape this by
construction: `PatchCycles` walks the active alternating path across
`CandidateSet` edges regardless of whether they are common
(`vendor/lkh3-official/SRC/PatchCycles.c`, the `s1..s2` scan with
`FixedOrCommon` only used to skip *fixed* edges elsewhere), and EAX's
`setABcycle` recombines the full AB-cycle set of the two parents.  So neither
needs the agreement to contain the optimum.  A6's finding is the *negative*
scope statement: contraction alone cannot replace those mechanisms.

## Open Questions

The largest `n` where a *strict-metric* instance can have
`Omega(T ∩ S)` non-empty for **every** pair of near-optimal tours.

## Review Notes

(unreviewed)
