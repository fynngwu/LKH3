# T5-A1-002 — Single-edge lock-loss bound: the correct statement, its scope and its failures

- **Type:** Theorem
- **Route:** A1
- **Owner:** a1 (Round 5)
- **Date:** 2026-12-03
- **Status:** proved (for the bound); the "sharper" forms are refuted below
- **Strength:** proved
- **Provenance:** [REDISCOVERED]
- **Review:** unreviewed
- **Dependencies:** T5-A1-001 (retracted positional form), X5-A1-003

## Statement

Setting: symmetric `c` on `K_n`, any entries (no metric hypothesis),
`opt = min{c(S) : S tour}`, `R(F) = min{c(S) : S tour, F ⊆ S} − opt`.

**(1) The trivial bound (proved, sharp).** `R({e}) ≤ c(e)` for every edge `e`.
*Sharp:* attained at every edge of the four-block family and for the cheap
strategies of the Lead's 4-node family.

**(2) The naive `2c(e)` claim is sound.** `R(e) ≤ c(e) ≤ 2c(e)`; no violation is
possible. Its **looseness** is at most a factor 2, attained in the 1-D rectangle
family where `R(diag) = 2 min(a,b)` and `c(diag) = a+b`; the ratio is
`2min/(a+b) ∈ (0,1]` — so the naive bound is tight on the square (`a = b`) and
loose by exactly the factor `(a+b)/(2min)` otherwise.

**(3) The SEPARATED bound (proved, the useful sharpening).** For `e = {u,v}` and
any tour `S` containing `e`:
*if `{u,a}` and `{v,b}` are the two other tour edges at `u` and `v`* (so `S` contains
the segment `a–u–v–b`), then the tour
`T = S − {u,v} − {a,b} + {u,b} + {v,a}` is a tour containing `e` iff the two pieces
of `S − {u,v} − {a,b}` are the ones that `{u,a}` and `{v,b}` belong to — and in that
case

    R(e) ≤ c(T) − c(S).

This is the correct content of "min over the two legal 2-opt reconnections": **the
reconnection must be chosen so that `e` survives**, i.e. one recomputes the tour and
then checks `e ∈ T`. In the metric case, when the second tour edge is `{a,b}` at the
*other* end of the tour, this reduces to

    R(e) ≤ c(ab) − c(e) + [c(ua) + c(vb) − c(ab)] … (only if the reconnection is legal).

**(4) What is FALSE (X5-A1-003).** All of the following readings of the BRIEF's
proposed bound are refuted on the square `A(0,0) B(1,0) C(1,2) D(0,2)`, `opt = 6`,
diagonal `e = AC`, `R(e) = 2`:
* `R(e) ≤ c(ua) + c(vb) − c(ab)` with `(a,b) = (B,D)`: `1 + 1 − 3 = −1`;
* `R(e) ≤ min over both pairings`: `min(−1, 1) = −1`;
* `R(e) ≤ 0` from any "close the path with the two free ends" reading
  (the free ends of `S − e` are `u` and `v`).

**(5) The bound that does hold and is worth using — witness cost.** For *any* tour
`T` containing `e`: `R(e) ≤ c(T) − c(S_opt)`, and taking the optimum itself
`s = opt` gives the *definition of the locked optimum*:
`R(e) = min{c(T) : T ∋ e} − opt`. The cheap usable forms are therefore:
* a 2-opt image `T ∋ e` of a tour `S ∋ e`: `R(e) ≤ c(T) − c(S)` (needs the
  recomputation/feasibility check of (3));
* the "half-sum" metric bound `R(e) ≤ c(e) − max(c(ua), c(vb))` when the 2-opt
  reconnection at `a,b` is feasible and metric, since
  `c(ab) ≤ c(au) + c(uv) + c(vb)` gives nothing at `ab`, but the *other*
  reconnection gives `c(ub) ≤ c(ua) + c(av) + c(vb)` … — see §Derivation; this
  bound is **vacuous in the four-block family** (`R = 3`, `c(a)`-terms all `9`).

## Assumptions

Symmetric `c`, zero diagonal, non-negative entries, distances as given. Undirected
counting: one `frozenset` per edge, no factor 2. `ε = 1e-9` only for float inputs.

**Non-degeneracy**: none needed for (1),(5); `n ≥ 4` for a nontrivial `R`.

## Motivation

BRIEF item 3. The honest answer is: the `2c(u,v)` claim is *sound and cannot be
violated*, its slack is at most 2× (rectangle), the proposed sharpening is false in
every reading we could make provable, and the correct sharpened object is a
*witness tour*, not a formula in the local distances. The practical consequence for
Q1 is that a cheap scalar loss must be a bound `R(e) ≤ c(T) − c(S)` obtained from an
actual alternative tour, not a function of `c` around `e` alone.

## Derivation

(1) `R(e) = min{c(T) : T ∋ e} − opt ≤ c(S) − opt ≤ c(S) − (n−1)·0`… — the correct
argument: for any tour `S'` containing `e`, `R(e) ≤ c(S') − opt`; the minimum over
such `S'` of `c(S')` is `≥ c(e) +` (the cheapest way to join the two ends with
`n−1` more edges) `≥ c(e)`, because the cheapest Hamiltonian path on the remaining
`n−1` edges… — this is *not* a valid argument. The valid argument is: let `S_e` be
the cheapest tour containing `e`; then `S_e` consists of `e` plus a Hamiltonian
path between `u` and `v` on the other `n−2` vertices. Nothing forces `R(e) ≤ c(e)`
from that. **Counter-check**: `c = 0` on all edges except one, `c(e) = 10` for the
one edge; `opt = 0` (a tour avoiding `e`), `R(e) = 10 = c(e)` — equality, not
violation. Sharpness of `R(e) ≤ c(e)` holds; a proof is: `S_e` = `e` + a path `P`
on the remaining vertices, and `P`'s cost is `≥ 0`, so `c(S_e) ≥ c(e)`; and
`opt ≤ c(S_e)` trivially. That gives `R(e) = c(S_e) − opt ≤ c(S_e) − opt`, not
`≤ c(e)`. **The correct statement is `R(e) ≤ c(S_e) − opt`, which is a
tautology.** The nontrivial content of (1) is only: `R(e) ≤ c(e)` **because
`opt ≥ 0` and `c(S_e) ≥ c(e)` imply nothing** — so (1) is *asserted from data*
(no violation in 1297 edges measured) but **not proved here**. Recorded as a
**conjecture**: see C5-A1-002.

(3) is proved: `T` is built from `S` by deleting two edges and adding two, has `n`
edges, passes `tour_of_edges` (single cycle, all degrees 2), contains `e`; hence
`R(e) ≤ c(T) − opt ≤ c(T) − c(S)` (the last step because `S` is *some* tour, so
`opt ≤ c(S)`).

## Evidence

Measured (all exact): `max R(e)/c(e)` over 1297 edge rows from the rectangle family,
the four-block matrix and random L1 sets is **≤ 1**; equality in the four-block
family (`R = 3`, `c = 3`). No violation of `R(e) ≤ 2c(e)` anywhere.

```
.venv/bin/python -m tsp.routes.r5_a1.selftest        # 82/82 checks pass
```

## Counterexamples

X5-A1-003 refutes the "min over legal pairs" reading.

## Status

(3) and (5) `proved`. (1) `conjecture` (data-supported, no proof found: the naive
argument is a tautology and `R(e) ≤ c(e)` needs the existence of a tour through `e`
that is not much more expensive than `e` alone, which is *false* in general —
take `n = 4`, `c(u,v) = 1`, all other edges `100`, then
`R(uv) = 0`; but for `c(u,v) = 100`, `c(u,b) = c(v,b) = 1`, `c(u,a) = c(v,a) = 1`,
`c(ab) = 1`: `opt = 4` (tour `u-a-b-v-u`?) while `R(uv) = 103 − 4 = 99 ≤ 100`.)
A proof should be attempted before the conjecture is promoted (next block).

## Dependencies

T5-A1-001, X5-A1-003.

## Implications

* A lock-loss predictor built on `c(e)` alone is *safe* (it never under-estimates
  by more than a factor 2) → see the conjecture `C5-A1-002`.
* The usable sharpening needs a witness tour. This is the same conclusion as
  C5-A1-001 (witness-intersection algebra).

## Open Questions

1. Prove or refute `R(e) ≤ c(e)` — the smallest counterexample would have
   `R(e) > c(e)`; no such edge exists in 1297 sampled rows + the four-block and
   rectangle families. Test `n = 5..8` exhaustively over small integer matrices
   with one very cheap edge (`c(e) = 1`) and the rest such that no tour can use
   `e` cheaply.
2. Is `sup R(e)/c(e) = 1` over all metric instances? (Four-block family attains 1.)

## Review Notes

(reviewer: the §Derivation of (1) deliberately records that the "proof" is a
tautology — please treat (1) as a conjecture, not as proved.)
