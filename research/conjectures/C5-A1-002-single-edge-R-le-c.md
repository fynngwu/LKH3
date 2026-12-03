# C5-A1-002 — Conjecture: the naive single-edge bound R(e) ≤ c(e) is valid (and the metric sharp ratio is 1)

- **Type:** Conjecture
- **Route:** A1
- **Owner:** a1 (Round 5)
- **Date:** 2026-12-03
- **Status:** conjecture
- **Strength:** numerical (no counterexample in ~1300 exact edge rows; no proof found)
- **Provenance:** [REDISCOVERED]
- **Review:** unreviewed
- **Dependencies:** T5-A1-002, X5-A1-001

## Statement

For a symmetric cost matrix `c` with `c ≥ 0`, off-diagonal, zero diagonal, on
`K_n` (`n ≥ 4`), and `R(e) = min{c(S) : S ∋ e} − opt`:

    (i)   R(e) ≤ c(e)  for every edge e;                       [main conjecture]
    (ii)  in the metric case, sup over all instances of R(e)/c(e) = 1, attained
          (four-block family, X5-A1-002: R = b − a, c = … see the note);
    (iii) the naive BRIEF claim R(e) ≤ 2c(e) is therefore sound, and its slack
          is at most a factor 2, attained in the 1-D rectangle family.

## Assumptions

Symmetric, zero diagonal, non-negative entries; distances as given; undirected
counting with no factor 2. Metricity is required only for (ii). Nothing about
Euclidean geometry.

## Motivation

The BRIEF's item 3 offers the naive `R ≤ 2c(u,v)` and asks for a sharpened claim.
The sharpening attempts all failed (T5-A1-001, T5-A1-002(4), X5-A1-003). If (i)
holds, the practically relevant conclusion is: **`c(e)` is an admissible
(sound) scalar lock-loss surrogate**; it can over-estimate by at most the local
slack `c(e) − R(e)`, and in Q1 terms a lock-decision rule using only `c(e)` cannot
under-estimate the loss of any single lock. That is a useful positive result for the
QEM analogue, and it is exactly the kind of thing that must be *proved*, not hoped.

## Derivation

Attempts, and why each fails:

1. *"`S_e` = `e` + Hamiltonian path, so `c(S_e) ≥ c(e)`, so `R(e) ≤ c(S_e) − opt`"* —
   gives only the tautology `R(e) = min_S c(S) − opt`.
2. *"Held–Karp lower bound: `opt ≥` half the sum of two cheapest edges"* — gives
   `R(e) ≤ c(S_e) − opt` with a lower bound on `opt`, no bound in `c(e)`.
3. *"Delete `e` from `S_e`: the remaining path has cost `c(S_e) − c(e)`, and
   `opt ≥` that path's cost is false in general"* — nothing.
4. *"Any tour must use `n` edges, and `S_e` uses `e`, hence
   `c(S_e) − c(e) ≥ (n−1)·min c`"* — a bound in terms of the instance minimum, not
   `c(e)`; combined with `opt ≥ ` (a lower bound), only yields
   `R(e) ≤ c(S_e) − opt`, tautological.

**A counterexample search is therefore the only viable route:** small
counterexamples would need a very cheap `e` whose every tour use forces an
expensive remainder.

## Evidence

Measured: 1297 edge rows (rectangle `a,b ∈ 1..5` = 400, four-block = 28, random L1
6-point = 869): `max R(e)/c(e) ≤ 1`; equality occurs in the four-block family
(`R = c = 3`) and in the rectangle square (`a=b`: `R(diag) = 2`, `c = 2`).

The BRIEF's own verified data are consistent: `R(AC) = 2 min(a,b)` vs
`c(AC) = a+b ≥ 2 min(a,b)` — equality exactly at `a = b`.

## Counterexamples

None found. The search space that would refute (i) is degenerate matrices with one
very cheap edge; these were *not* systematically searched (see Open Questions).

## Status

`conjecture` (2026-12-03).

## Dependencies

None.

## Implications

* A sound-and-cheap per-edge surrogate exists: `c(e)`; use it for safety
  (never under-predict the cost of a single lock).
* It says nothing about *sets*: E5-A1-001 shows the joint loss is not
  `Σ c(e)`, and can be far above `Σ R(e)`.

## Open Questions

1. **Smallest decisive experiment:** exhaustive search over `n = 5` integer matrices
   with entries in `{1, 2, M}` for large `M`, looking for `R(e) > c(e)`. A cheap
   `e` with all tours through `e` forced through one expensive edge would be the
   mechanism.
2. If (i) is true, is `R(e) ≤ c(e) − (cheapest reduction)` the right refined form,
   with "reduction" from the 2-opt witness of T5-A1-002(3)?
3. Does (i) survive to Euclidean instances with `n` large? (Four-block suggests
   equality, so the metric supremum is 1.)

## Review Notes

(none yet)
