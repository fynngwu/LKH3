# E5-A6-001 — Independent reproduction of the DR-FUSION-001 K8 fixture

- **Type:** Empirical Finding
- **Route:** A6
- **Owner:** A6 (Round 5)
- **Date:** 2026-12-03
- **Status:** numerically-supported
- **Strength:** numerical (exhaustive at n=8: all 2520 tours)
- **Provenance:** [REDISCOVERED]
- **Review:** unreviewed
- **Dependencies:** L-MA-005, DR-FUSION-001 (compared afterwards, not used as input), A6 BRIEF task 1

## Statement

The fixture described in the A6 BRIEF (and in L-MA-005 / DR-FUSION-001) is
reproduced from the *description alone*, before reading DR-FUSION-001: with
lengths 11 (shared), 16 (old-only), 15 (new-only), 21 (other) on `K_8` and
`T = 0-1-2-3-4-5-6-7`,

| quantity | brief value | A6 recomputation |
|---|---|---|
| c(T) | 108 | **108** |
| partner tour S = `0-5-6-3-4-1-2-7` cost | 104 | **104** (found from the four length classes, not given) |
| flip P = `01,14,45,05` alone | two cycles | **2-regular, 2 cycles** |
| flip Q = `23,36,67,27` alone | two cycles | **2-regular, 2 cycles** |
| joint flip | tour, 104 | **tour `0-7-2-1-4-3-6-5`, 104** |
| one-trail neighbours below 115 | none | **best one-trail neighbour = 115** (2509 neighbours; cost-115 class has exactly 12) |
| every other tour | >= 109 | **min over the 2518 tours not in {T,S} = 115** |

The stronger statement holds: no tour other than `T` and `S` costs below
115, so the brief's 109 is correct but not tight; 109 is the bound that the
*class-count* proof gives, and 115 is the actual next value (the 109 bound is
sharp for the cost *identity*, not for the tour set).

## Assumptions

`K_8`, undirected, integer costs used as given; the matrix is a constructed
strict metric (`21 < 2*11` keeps every triangle inequality strict; verified for
all 8*7*6 ordered triples). Not Euclidean; no Euclidean conclusion follows.

## Motivation

DR-FUSION-001's "conditional exhaustive completion" contract rests on this
fixture. If the fixture were mis-stated, the minimal counterexample to
one-trail descent would be mis-stated too.

## Derivation

**One-trail membership.** `T \ U` is a subgraph of the tour `T`, so it is a
union of vertex-disjoint paths. The one-trail definition (L-MA-005) asks for a
closed walk on the changed edges alternating `T` / non-`T`, edge-distinct,
colours alternating also across the closure. Implemented as an exhaustive DFS
on the edge-ends `(edge, endpoint)`.

**The >= 109 proof (own).** With `F = T ∩ S`, `O = T \ S`, `Nw = S \ T`,
`H = E \ (T ∪ S)` and `a,e,g,h` the counts of each class used by a tour `U`:
`a+e+g+h = 8` and

    c(U) = 11a + 16e + 15g + 21h = 120 − 4a + e + 6h.         (*)

(*) verified for all 2520 tours (77 distinct profiles). Only two profiles can
give `c < 109`: `(4,0,4,0)` -> 104 (exactly one tour: `S`) and
`(4,4,0,0)` -> 108 (exactly one tour: `T`). Every other profile gives
`c >= 109` by (*) with `0 <= a,e,g,h <= 4`; the exhaustive scan confirms the
minimum outside `{T,S}` is 115. This proof uses only (*) and the cardinality
bounds — no metric assumption beyond the four given lengths.

## Evidence

Command (no reference tour is read as input; the partner tour is *found* from
the four length classes):

```
.venv/bin/python tsp/routes/r5_a6/k8_fixture.py
```

Result: `selftest checks passed: 21`; `n_tours 2520`; `opt 104`; `c_T 108`;
`flip_P_ncycles 2`; `flip_Q_ncycles 2`; `c_joint 104`; `n_one_trail 2509`;
`n_two_opt 20`; `best_one_trail 115`; `min_excl_T_S 115`;
`identity_violations []`; `low_tours []`.

Historical cross-check (Round 3): L-MA-005 reports c(T)=108, c(S)=104, both
individual exchange gains -2, and every other tour >= 109, agreeing.

## Counterexamples

`X5-A6-001` shows that the *one-trail* test is not the same as "two disjoint
removed paths": on K8, 996 tours satisfy the two-path structure while 2509
satisfy the one-trail walk definition. A criterion of the form "exactly two
removed paths" reproduces the 2509 only at n <= 4 and under-counts badly from
n = 5.

## Status

numerically-supported (2026-12-03). Exhaustive at n = 8; the two "found" facts
(`S` realises the classes; `S` is the unique optimum) are enumeration results.

## Dependencies

L-MA-005 (one-trail definition), A6 BRIEF task 1. DR-FUSION-001 read only
after the reproduction; its numbers are identical.

## Implications

The fixture is a *cost-local 4-opt* counterexample, not a two-opt one: each
4-circuit has **gain +2** (it lowers cost) but leaves a 2-factor, so no single
flip is feasible and each must be patched by the other. This is exactly the
structure LKH's `PatchCycles` addresses and EAX's multi-cycle assembly
addresses; A6 contributes only the exact reprodution plus the dependency-graph
view (both cycles are vertex-disjoint ⇒ dependency graph = 2 isolated
vertices, treewidth 0).

## Open Questions

None at this size; the successor question is the census of E5-A6-002.

## Review Notes

(unreviewed)
