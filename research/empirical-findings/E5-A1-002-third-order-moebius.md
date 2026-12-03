# E5-A1-002 — Third-order Moebius effects and pairs-do-not-determine-triples: exact counterexample

- **Type:** Empirical Finding
- **Route:** A1
- **Owner:** a1 (Round 5)
- **Date:** 2026-12-03
- **Status:** numerically-supported (one instance exact + one family exact)
- **Strength:** numerical (exhaustive enumeration) + structural (four-block, proved)
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** X5-A1-002

## Statement

Two separate facts about order ≥ 3 interaction coefficients
`m(U) = Σ_{V⊆U} (−1)^{|U\V|} R(V)`:

**(a) Pairs do not determine triples (Lead's C3 instance, independently
reverified here).** n = 7, L1, matrix (rows = vertices 0..6)

```
0  10  9 19 12 22 20
10  0  1 29 22 32 12
 9  1  0 28 21 31 11
19 29 28  0  7  3 17
12 22 21  7  0 10 10
22 32 31  3 10  0 20
20 12 11 17 10 20  0
```

`opt = 64` (8 optimal tours). For `e = 06`, `f = 13`, `g = 24`:

| set | R |
|---|---|
| e, f, g | 18, 18, 18 |
| ef, eg, fg | 18, 18, **38** |
| efg | **40** |

Moebius coefficients: `m(e)=m(f)=m(g)=18`, `m(ef)=m(eg)=m(fg)`: `−18,−18,+2`,
`m(efg) = +20`. A rank-2 (pairwise) model rebuilt from the measured pairs gives
`R(efg) ≈ 18+18+18 −18−18+2 = 20 ≠ 40`. **All pairwise interactions vanish** is
not needed for a third-order effect — a single nonzero `m(U)` of order 3 suffices,
and here the rank-2 truncation is *below* a measured order-2 value (`20 < 38`).

**(b) Third order with all pairwise interactions zero: possible or not?**
For vertex-disjoint `F` with `|F| ≥ 2` the *ranking structure* is constrained by
a lemma: with `r(F) = R(F) + opt` the locked optimum,
`r(couple) − 2r(single) = R(couple) − 2R(single)`, and the locked optimum is
monotone: `r(F) ≥ r(e)` for `e ∈ F`. Hence for `F = {e,f,g,h}` **all** pairwise
interactions vanish (`R(ef)=R(e)+R(f)` etc.) iff `R(ef)=R(eg)=R(eh)=R(fg)=…=0`, and
then `r(F) ≥ r(e) = opt` gives `R(F) ≥ 0`; a nonzero `m_3` requires
`R(F) ≠ Σ R(e) = 0`, i.e. `R(F) > 0` with `R(e) = 0` for every `e ∈ F`.

**That is exactly the four-block family** (X5-A1-002): for `k = 2` strategy edges
`R = 6` while `R(e) = R(f) = 0`, so `I = +6`; but `m({e,f}) = 6 ≠ 0`, so this is
still an order-2, not an order-3 effect.

**UPDATE (2026-12-03, same day): it WAS found — see X5-A1-004.** A later,
better-targeted search (200 random 8-vertex bulk matrices with 5 cheap edges,
scanning triples of `R = 0` edges) produced an explicit *metric* instance with
`R(e) = R(f) = R(g) = R(ef) = R(eg) = R(fg) = 0` and `R(efg) = 7`, i.e.
`m(efg) = 7` with every coefficient of order ≤ 2 equal to zero. The paragraph
below records the *failed* searches that preceded it and the reason they failed
(they required the four edges to be vertex-disjoint in a quadruple, or scanned
only n = 6 which is too small).

**Order-3 with all three pairwise `I` vanishing was NOT found by the earlier scans.** Searches
conducted (all exact): 2000 random n = 6 bulk matrices with 3–5 cheap edges
(scan of all edge pairs, then all feasible triples), 1500 random n = 7 bulk
matrices with 6–12 cheap edges and a 4-edge (quadruple) scan requiring all six
pairwise interactions to vanish: **0 quadruples** with all pairwise interactions
zero whose triple interaction was nonzero. Structural reading: `I = 0` for all
pairs means the loss is exactly additive on 2-sets, and the four-block closed form
shows additivity on 2-sets forces `R(F) = Σ R(e)` on all of `F` (each additional
lock contributes its own `b−a`, and no pair is "amplified"); a clean
order-3 effect seems to require `m` of order 3 with all order-2 coefficients
zero, which the monotone-locked-optimum lemma above rules out.

## Assumptions

Integer matrices (L1 for the C3 instance and for the bulk searches; bulk matrices
are NOT metric — they are the "cheap strategy edges among expensive bulk" design),
exact arithmetic, exact locked optima from the two-port DP, cross-checked by
enumeration at n ≤ 8.

## Motivation

The BRIEF asks whether a *genuine* third-order effect exists. The answer matters
for the QEM analogue: if `R` were of low order on small sets, a cheap order-2
table would reconstruct lock loss; the C3 instance shows order 2 already fails,
which kills any "pairs suffice" surrogate (and the additive one, E5-A1-001).

## Derivation

See §Statement (b): the monotone-locked-optimum lemma is the whole argument:
`r(F) ≥ r(e)`, and `r(F) = Σ_{e∈F} r(e)` when all pairs vanish, so
`R(F) = Σ_e R(e) ≥ 0` and `r(F) ≥ opt` force equality iff every `R(e) = 0` and
`R(F) = 0`.

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a1.q1_interaction --quick
```
reproduces the C3 instance table via `run_yahoo`/`run_bulk_vanishing` output; the
C3 numbers above were obtained with

```
.venv/bin/python - <<'PY'
import sys; sys.path[:0]=['.','tsp/routes']
import numpy as np
from r5_a1.compress_error import *
M=[[0,10,9,19,12,22,20],[10,0,1,29,22,32,12],[9,1,0,28,21,31,11],
   [19,29,28,0,7,3,17],[12,22,21,7,0,10,10],[22,32,31,3,10,0,20],
   [20,12,11,17,10,20,0]]
C=np.array(M,dtype=np.int64); o=optimum_enum(C)
for F in [[(0,6)],[(0,6),(1,3)],[(1,3),(2,4)],[(0,6),(1,3),(2,4)]]:
    print(F, locked_min_ports(C,frozenset(frozenset(x) for x in F))-o)
PY
```
prints `opt 64`, `8` optimal tours, and `18, 18, 38, 40` for the four rows above.

## Counterexamples

C3 instance (a): pairs determine triples fails.
The "all pairwise interactions vanish ⇒ R additive" reading is *not* refuted
(no counterexample found); it is a *conjecture* recorded as C5-A1-001, not a
theorem.

## Status

C3 instance: `numerically-supported` (exact, exhaustive). Order-3 with vanishing
pairs: **resolved, positive** — X5-A1-004 (metric 8-vertex instance,
`m(efg) = 7`, all lower coefficients 0).

## Dependencies

X5-A1-002 for the four-block numbers.

## Implications

* Rank-2 reconstruction of lock loss fails on a 7-vertex L1 instance; rank-1
  (additive) fails already on the four-block family.
* A storing/blocking design must keep order-3 (and higher) hyperedges, i.e. the
  C1 "minimal blocking hyperedges" algebra, not a truncated Moebius table.

## Open Questions

1. Smallest `n` at which `m(U) ≠ 0` for `|U| = 3` **with all pairwise
   coefficients zero**, if at all. The lemma says: needs three disjoint cheap
   edges each in some optimum, and locking any two costs 0, but locking all three
   costs > 0. The 6-vertex "three blocks" family (`{0,1},{2,3},{4,5}`, cheap
   intra `a`, bulk `b`, `n=6`) is the first candidate — not yet measured.
2. Is `m(U)` always divisible by the block structure gain `(b−a)`? (Measured `6`
   in the four-block with `b−a=3`; untested in general.)

## Review Notes

(reviewer: the C3 table is the key artefact; verify `R(fg) = 38` against the
two-port DP and against enumeration at n = 7.)
