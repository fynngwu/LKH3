# C5-A1-001 — Conjecture: lock loss is a max over minimal blocking hyperedges (the QEM analogue that survives)

- **Type:** Conjecture
- **Route:** A1
- **Owner:** a1 (Round 5)
- **Date:** 2026-12-03
- **Status:** conjecture
- **Strength:** speculative (motivated by exact data, not derived)
- **Provenance:** [ORIGINAL] (partly inspired by the Lead's report of consultation
  C1's witness-intersection reformulation; the formulation here is A1's own)
- **Review:** unreviewed
- **Dependencies:** E5-A1-001, E5-A1-002, X5-A1-001, X5-A1-002

## Statement

For a budget `t ≥ 0` and `e ∈ E(K_n)` define the *witness family*

    W_t(e) = { S : S tour, e ∈ S, c(S) ≤ opt + t }.

**(C1) Witness intersection.** `R(F) ≤ t` ⟺ ⋂_{e ∈ F} W_t(e) ≠ ∅.

This is *not* a conjecture — it is a tautology given the definition of `R`
(`R(F) = min{c(S) : S ∋ F} − opt`: a single tour of cost `≤ opt + t` containing
all of `F` is a common witness). It is recorded here because it is the *correct
shape* of a scalar loss algebra: the accumulator is intersection, which is
idempotent and **not additive**, matching X5-A1-001/E5-A1-001.

**(C2) Blocking hyperedges — the actual conjecture.** Call `H ⊆ E(K_n)` a
*t-blocker* if `R(H) > t` and every proper subset `H' ⊊ H` has `R(H') ≤ t`.
Claim: for every `F ⊆ E(K_n)` and every `t ≥ 0`,

    R(F) > t   ⟺   ∃ t-blocker H with H ⊆ F,                        (upper)

and consequently, storing the family `ℬ_t` of `t`-blockers,

    R(F) ≤ t  if `F` contains no stored blocker,   and
    R(F) ≥ min_{H ∈ ℬ_t ∩ 2^F} …                  (a certified *lower* bound).

The practical reading: a **lower bound** on `R(F)` is obtained from any blocker
`H ⊆ F` (by monotonicity `R(F) ≥ R(H)`); an **upper bound** needs witnesses. The
interesting conjecture is that the *whole* function `R` is determined by its
blocking hyperedges at all `t`, i.e. that `F ↦ R(F)` is a "max over minimal bad
sets" functional. Equivalently: for every `F`, `R(F) = max_{H ⊆ F, H ∈ ℬ_{R(F)−1}} R(H)`
is **false** in general (the blockers are minimal, so `R(H) > t` only);
the correct statement to conjecture is the *threshold* version (upper) above.

## Assumptions

Any symmetric cost matrix on `K_n`; `R` as defined; `t` integer when `c` is
integer. Undirected counting. Nothing metric-specific.

## Motivation

The A1 question (Q1) asks for a cheap, *accumulable* measure of the loss caused by
compressing variables. The exact data say:

* additive accumulation is wrong (E5-A1-001: ratio up to 5.0 at n = 5, and exactly
  `0` surrogate vs positive loss in the four-block family, X5-A1-002);
* pairwise accumulation is wrong (E5-A1-002: rank-2 reconstruction gives 20 vs 40);
* so the accumulator must be a *set object* with an intersection / max semantics.
  This record makes that precise and states the falsifiable form.

## Derivation

`R(F) ≤ t` ⟺ ∃ tour `S ∋ F` with `c(S) ≤ opt + t` ⟺ `⋂_{e∈F} W_t(e) ≠ ∅` (definitions).
`F ↦ W_t(F) = ⋂_{e∈F} W_t(e)` is antitone and `W_t(F) = W_t(F')` is *not* additive,
so `R` inherits only the *values* `R(F) = inf{t : W_t(F) ≠ ∅}` (a union-default).
For the blocker statement: `R` is monotone in `F` (fewer locks is easier), so if
`R(F) > t` the inclusion-minimal bad subsets of `F` are `t`-blockers, and every
proper subset is ≤ t. The converse direction is trivially true. The *open* part is
whether the minimal blockers are few (structurally small) — the four-block family
suggests they are: every pair of strategy edges is a `(b−a)-blocker`, so `ℬ_t` for
`t = b−a−1` has 6 elements among 4 edges, and the family is hypergraph-like rather
than combinatorial.

## Evidence

Design of the decisive experiment (not yet run — the two commands below are the
exact next step):

```
# 1. Compute R(F) exactly for all F ⊆ E in an n=7 L1 instance and compare with the
#    threshold model that stores only blockers of size <= 3.
.venv/bin/python -m tsp.routes.r5_a1.q1_interaction --quick   # bank the current tables
```

Current measured anchors the conjecture must respect:
* C3 instance (E5-A1-002): `R(efg) = 40`, `R(fg) = 38`, `R(e) = 18` — a threshold
  model with `t = 37` has blocker `{f,g}`; with `t = 39` the blocker is `{e,f,g}`.
* Four-block (X5-A1-002): `t = b−a−1 = 2` has the six 2-element blockers among the
  four strategy edges; `R` of any 2 locks = 6 > 2, `R` of any single = 0 ≤ 2.

## Counterexamples

None searched yet for (C2) — the record is a conjecture by design.

## Status

`conjecture` (2026-12-03). The witness-intersection half is a tautology; only the
blocker-threshold half is open.

## Dependencies

E5-A1-001, E5-A1-002 for the data that forced the non-additive shape.

## Implications

* A practical compression-error ledger should store, per edge, the *witness set at
  a few levels* `t`, and intersect — an `O(n)` bitset per level, not a scalar.
* Safety (lock only edges in every optimum) is the `t = 0` case: `W_0(e)` must be
  non-empty for the lock to be free, and `W_0(F) ≠ ∅` for the set to be free
  jointly. This is exactly the "unsafe predictor" criterion of the BRIEF's item 5.

## Open Questions

1. Size of `ℬ_t` as a function of `n` and `t` on Euclidean instances (is it
   polynomial?).
2. Does the threshold model need blockers of size ≥ 4 on some n ≤ 10 instance
   (i.e., is the reconstruction rank *unbounded*, unlike a fixed-order Moebius
   truncation)?

## Review Notes

(none yet)
