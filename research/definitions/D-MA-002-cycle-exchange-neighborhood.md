# D-MA-002 — Move families on tours: `N_2`, `N_3`, `N_k`, strict `N_cyc`, single-trail `N_trail` (corrected)

- **Type:** Definition
- **Route:** M-A
- **Owner:** route-ma (rewritten successor of `math-graph`'s original, session 2026-12-02)
- **Date:** 2026-12-02 (original 2026-12-01)
- **Status:** proved
- **Strength:** proved
- **Provenance:** [ORIGINAL] (2-opt / k-opt / cycle-exchange move sets are classical; the explicit separation of the strict-simple-cycle and the single-trail readings is ours)
- **Review:** under correction per EXT1-01 (confirmed by the Lead); fresh `AUD-V-*` owed
- **Dependencies:** D-MA-001 (corrected)

## Statement

Let `c` be symmetric costs on `K_n` and let `T` be a tour. Define, for `T' ≠ T` a tour,
`k(T,T') := |T \ T'|` and the move families

    N_k(T)     := { T' : k(T,T') ≤ k }                                   (k-opt neighbourhood)
    N_2(T)     := { T' : k(T,T') = 2 }                                   (2-opt; = N_k for k=2)
    N_cyc(T)   := { T' : T△T' is a single *simple* alternating cycle }    (strict reading)
    N_trail(T) := { T' : some decomposition of T△T' (D-MA-001(C)) consists of a single
                        alternating closed trail }                        (trail reading)

and `N^k_strict(T) := { T' : T△T' is a single simple cycle of length 2k }` (the "genuine"
`k`-opt move). A tour is **`X`-local** for a family `X` if `c(T') ≥ c(T)` for every `T' ∈ X(T)`.

**Proved relations (corrected):**

1. `N_2(T) = N^2_strict(T)`, and `N_2(T) ⊆ N_3(T) ⊆ N_k(T) ⊆ N_cyc(T)` **is false**; the true
   chain is
   `N_2(T) = N^2_strict(T) ⊆ N_3(T) ⊆ N_trail(T)` and `N^k_strict(T) ⊆ N_cyc(T) ∩ N_trail(T)`
   (the latter because a simple cycle is a trail, and `k(T,T') = k` when `T△T'` has length `2k`).
2. **`N_3(T) ⊄ N_cyc(T)`**, and `N^3_strict(T) ⊄ N_cyc(T)`: a 3-opt move with `k = 3` has
   `T△T' =` a single alternating *closed trail* of length 6 that revisits one vertex (a
   "figure-eight"/"bowtie" trail); it is a neighbour in `N_trail` but not in `N_cyc`.
3. `N_cyc(T) ⊆ N_trail(T)`; the inclusion is strict for `n ≥ 5` (any `D` with `z(D) > 0` that is
   a single trail is in `N_trail ∖ N_cyc`).
4. `N_trail(T)` is the family of tours reachable by *one* alternating exchange; it is not
   `N_k(T)` for any `k` (take `T'` with `z(T,T') > 0` and large `k`).

## Assumptions

Symmetric costs; no metric/genericity assumption; tours undirected; `n ≥ 4`.

## Motivation

The original record used `N_cyc` both as "one simple cycle" and implicitly as "any single
exchange", and claimed `N_3 ⊆ N_cyc`. That claim was load-bearing for L-MA-002(iii) and the
whole DR-MA-001 / C-MA-001 / C-MA-002 chain (which concluded CE-local ⇔ optimal up to n=7).
Separating the four families is what makes the threshold table of L-MA-003 meaningful: the
threshold of `N_cyc` differs from that of `N_trail` already at `n = 5`.

## Derivation

1. `N_2 = N^2_strict`: if `k(T,T') = 2`, then `|T△T'| = 4`; `D` is 2-regular
   (`deg_D = 4 − 2m` with `m(v) = 1` everywhere except possibly degree-4 vertices — but
   `|D| = 4` and a degree-4 vertex is isolated from... see below). Precisely: `Σ deg = 8`, each
   non-zero degree `∈ {2,4}`; the only way to write 8 as a multiset of 2s and 4s with each
   component Eulerian is `2+2+2+2` (one 4-gon) or `4+2+2` (impossible: a degree-4 vertex has 4
   `D`-edges, but then the remaining degree-2 vertices use 4 more edges and `|D| ≥ 6 > 4`).
   Hence `D` is a connected 4-cycle; conversely any connected 4-cycle whose colour pattern is
   `T,T',T,T'` on `T`'s edges is exactly a 2-opt move. (Standard; also verified in
   `altcycle.py --selftest`.)
   `N_3 ⊆ N_trail`: if `k(T,T') ≤ 3` then `Σ_i |C_i|/2 = k ≤ 3` with every `|C_i|/2 ≥ 2`, so
   there is exactly one trail (D-MA-001(D)). This is verified exhaustively for all tour pairs
   with `n = 4..8` in `altcycle.py --selftest` ("k<=3 single trail").
2. `T* = (0,1,3,4,2)` vs `T = (0,1,2,3,4)` in X-MA-001 has `k = 3` and `T△T*` has a degree-4
   vertex, so it is not a simple cycle: `T* ∈ N_3 \ N_cyc`. Exhaustive enumeration at `n = 5, 6`
   (`lpthresh.py`, `close_far`) shows the strict-`N_cyc` family is *not* monotone in `k`:
   at `n = 5`, `N_cyc = N_2` has 5 elements while `|N_3| = 10`; at `n = 6` the sets are computed
   in L-MA-003.
3. Strictness: for `n ≥ 5` take a "bowtie" `D`: vertices `a,b,c,d,e`, `T`-edges `ab, bc, cd, de`
   and `T'`-edges `ac, cd'`… concretely (X-MA-001's `D`) `T△T' = {04,12,23,13,24,02}` is a single
   trail with `z = 1`. Any such `T'` is in `N_trail ∖ N_cyc`.
4. `N_trail` is not a `k`-opt family: the memberships depend on `z(D)`, not on `k`.

## Evidence

`altcycle.py --selftest` (8717 checks, 0 failures) contains: `N_3`-membership ⇒ single trail for
all pairs with `n = 4..8`; `T* ∈ N_trail ∖ N_cyc` at `n = 5`; `N_cyc(5) = N_2(5)`. The
`N^k_strict` vs `N_cyc` counts at `n = 5, 6, 7` are tabulated in L-MA-003 (`lpthresh.py`
`close_far("single_cycle"/"single_trail")`).

## Counterexamples

`T* = (0,1,3,4,2)` of X-MA-001: `k = 3`, `T△T*` not a simple cycle, `T* ∈ N_3 \ N_cyc`. It also
serves as an explicit disjoint-connected-interior example (the old Counterexamples section's
hand-waving "12, 34; non-T edges 23?" is replaced by a complete one).

## Status

proved (2026-12-02, corrected). The relation `N_3 ⊆ N_cyc` is **refuted** (see correction
history); everything else survives in corrected form.

## Dependencies

D-MA-001 (corrected). Used by L-MA-002 (refuted), L-MA-003, DR-MA-001 (superseded), X-MA-001,
O-MA-001 (rewritten).

## Implications

- "CE-local" must be defined with a named family; the two natural readings (`N_cyc`, `N_trail`)
  have different thresholds (L-MA-003).
- The old reading "`k`-opt ⊂ cycle exchange" collapses: `N_3` already contains moves that are not
  simple-cycle exchanges, so LKH-style 3-opt escapes some `N_cyc` local optima for free.

## Correction history

**Original claim (2026-12-01), WRONG sentence, quoted verbatim:**

> N_2(T) (2-opt neighbours) = {T△C : C connected-type, |C| = 4} ⊆
> N_3(T) (3-opt neighbours) = {T△C : C connected-type, |C| in {4,6}} ⊆ N_cyc(T).

and its proof sentence

> The inclusion N_3 ⊆ N_cyc is by definition of |T\T'| <= 3, together with the general fact that
> for two tours with |T\T'| = j the symmetric difference has total edge count 2j and every
> component contributes j(C) >= 2, so j <= 3 forces exactly one component.

and in the status field

> proved (2026-12-01) — definitional statements; the neighbourhood is well-defined and the
> inclusions N_2 ⊂ N_3 ⊂ N_cyc hold.

**What was wrong.** Even granting "one component", one component is a *trail*, not a simple
cycle: `|C∩T| = |C∩T'|` and `Σ|C_i|/2 = 3` only forces a single trail, and a single trail of
length 6 through a degree-4 vertex is not a simple cycle. The identification
"one component = single simple cycle" is the dropped step, and it fails as soon as
`deg_D(v) = 4` somewhere (which needs only `n = 5`).

## Open Questions

- Counting formula for `|N_cyc(T)|` and `|N_trail(T)|` as functions of `n` (the `n=5,6` values are
  in L-MA-003; a general formula is not known to me).
- Is the graph on tours with `N_cyc` edges connected for `n ≥ 6`?

## Review Notes

(empty — under correction per EXT1-01)
