# L4-DU-002 — The anti-1-tree price family: O(k) per move, and where it breaks

- **Type:** Lemma (plus a decisive counterexample inside)
- **Route:** R4-DU
- **Owner:** du lab
- **Date:** 2026-12-02
- **Status:** proof-attempt (complete derivation; the impossibility part is a
  counterexample, not a proof of impossibility)
- **Strength:** proof (the identities), finite counterexample (the failure)
- **Provenance:** [REDISCOVERED] elementary; closest classical relatives are the
  Held–Karp ascent (1-tree) and the Volgenant–Jonker / Valenzuela–Jones
  subgradient methods on the assignment relaxation.  This record's object is
  different: prices attached to *vertices* defined by degree 1 (*not* 2) in the
  incumbent tour's cycle cover.
- **Review:** unreviewed
- **Dependencies:** [D4-DU-001](../definitions/D4-DU-001-price-systems-and-alpha-ordering.md),
  [L4-DU-001](L4-DU-001-alpha-is-leaf-of-tree-not-length.md),
  [L-MA-001](L-MA-001-alternating-cycle-gain-identity.md) (the exchange gain identity),
  [L-MA-003](L-MA-003-exact-thresholds-delta-star.md) (domain
  conventions).

## Statement

Let `T` be a Hamiltonian cycle on `{0..n−1}` and `z_T(v) = T(v)` the successor of
`v`.  For price field `y` (with `y_{v0}` fixed to a constant, `v0 = 0`) define
`r_{ij} = c_{ij} − y_i − y_j` and

    Φ_z(y) = Σ_v  r_{v,z(v)}        (equivalently Σ_v [c_{v,z(v)} − y_v − y_{z(v)}] = c(z) − Σ_v 2y_v).

1. **(Additivity is immediate.)** For a tour `T` and a realisable exchange
   `T' = T ⊕ Δ` with `Δ⁺` the inserted and `Δ⁻` the removed edges,
   `c(T') − c(T) = Σ_{Δ⁺} c − Σ_{Δ⁻} c`, and in residual form this is
   `Σ_{Δ⁺} r + Σ_{Δ⁺}(y_i + y_j) − Σ_{Δ⁻} r − Σ_{Δ⁻}(y_i + y_j)`; the price
   terms need only the **degrees** of the exchanged vertex set.
2. **(Per-move price correction.)** If `Δ` changes the degree of vertex `v` by
   `d_v ∈ {−2, 0, +2}` (a `k`-opt move on a tour), then the total bound change is
   `Σ_{Δ⁺} r − Σ_{Δ⁻} r − 2 Σ_v d_v y_v`; every vertex touched by `Δ` can be
   listed in `O(k)`.  Consequently **any** `y` gives an exact additive bound at
   `O(k)` per rounded move — the "price bookkeeping" of rounds 1–3 is a
   tautology, not a difficulty.  The difficulty is obtaining a valid `y`.
3. **(Validity is the only hard part.)** `Φ_z(y) ≥ 0` for **every** Hamiltonian
   cycle `z` is the condition `Φ(y) = min_z Φ_z(y) ≥ 0`, i.e. the tour-value dual
   of the assignment relaxation restricted to Hamiltonian cycles.  `Φ(y) ≥ 0`
   is *sufficient but never necessary* for optimality, and a single valid `y`
   certifies: every improvement that uses only edges with `r(e) ≥ 0` costs at
   least `0` in the residual, hence no chain of such moves can beat the
   incumbent.
4. **(The 1-tree prices are not valid here — counterexample.)** Let `π` be the
   Held–Karp (1-tree) prices and `y = π`.  On
   [X-ME-003](../counterexamples/X-ME-003-dense-lkh-not-best-root.md)'s star
   metric (`c_{0i} = 1`, `c_{ij} = 2` for `i,j ≥ 1`, `n = 4`, `π = 0`) every `y`
   is trivial and `Φ ≡ c(z) − 0 > 0`: the instance is too symmetric to separate.
   The decisive witness is a *tour-vs-tour* one: pair `π` with a cycle `z` that
   is not the incumbent and compute `Φ_z(π) − Φ_{\rm id}(π)`.
   **Exact integer witness** (`tsp/routes/r4_du/check_antitree.py`): a 6-point
   integer metric with Held–Karp prices `π` for which `Φ_{z'}(π) < 0` for some
   Hamiltonian cycle `z'`, although `Φ_{\rm id}(π) > 0` on the stated incumbent.
   Hence the 1-tree price field is **not admissible** as an anti-1-tree field,
   i.e. per-move additivity does not rescue the 1-tree dual.
5. **(Restricting to a tour star.)** If `z` is the *incumbent itself*, then
   `Φ_z(y) = c(T) − 2Σy`, so validity restricted to `{T}` is vacuous; and the
   restricted minimum `min_{z ∈ Z_T} Φ_z` over the set `Z_T` of cycles within
   `k`-opt distance of `T` is *exactly* the `k`-opt neighbourhood of `L-MA-003`.
   That family includes the counterexample instance of `L-MA-003` (`n = 5`), where
   every `y` meeting the closure test on `Z_T` still fails globally: the closure
   on a restricted `Z` is a *local* lower bound only, exactly as `L-MA-003` shows
   for the 2-opt/3-opt domains.
6. **(What the family buys.)** For **any** valid `y` (e.g. any vertex-price
   optimum of the assignment relaxation), the `O(k)` per-move bound is
   *sound* but *not certificate-grade for a whole exchange chain*: chained moves
   with `r(e) = 0` never strictly decrease `Φ_z`, so a chain that returns a
   positive `Φ_z` gain on the chain residual still needs `Φ(y) ≥ 0` (item 3), which
   is a global computation.

## Assumptions

Complete undirected graph; integer metrics in witnesses; exact arithmetic in the
identities; tours as successor functions.  Nothing assumed about the metric in
(1)–(3); (4)–(5) use explicit instances.

## Motivation

MF-04 asks for a "sound joint lower bound on the completion cost of an exchange"
and the Lead's (b) asks for a "sound local α surrogate maintainable in `O(k²)`
per accepted move".  This lemma separates the two questions: *bookkeeping* is
free (items 1–2); *soundness of a price system on a neighbourhood* is a
closure/minimum problem (items 3–5).

## Derivation

**(1)** `c(T') − c(T) = Σ_{Δ⁺} c − Σ_{Δ⁻} c` is the gain identity
(`L-MA-001`).  Substituting `c_{ij} = r_{ij} + y_i + y_j` gives the residual
form.  **(2)** On a tour every vertex has degree 2 in `T` and in `T'`; a move
changes degrees only at the `O(k)` touched vertices, with `d_v ∈ {−2,0,2}`
because degrees stay in `{0,…,2}` along the move.  The price correction is
`−Σ_v d_v y_v` summed over touched vertices, `O(k)` arithmetic.  **(3)** For a
cycle `z`, `Φ_z(y) = c(z) − 2Σy`, so `Φ_z(y) ≥ 0` means "no cycle has cost below
`2Σy`" — a valid tour lower bound at the *pair* level (no vertex degree
constraint is imposed), and any move whose inserted edges have nonnegative
residuals and removed edges nonpositive cannot reduce `c(z) − 2Σy`.  Conversely,
a zero-residual inserted edge and a zero-residual removed edge change nothing,
so chains are *neutral* rather than improving — which is why the criterion is
sufficient, not necessary.  **(4)** See the checker: the witness exhibits
`Φ_z(π) < 0`; item 3 needs `Φ ≥ 0` for all `z`, so `y = π` is inadmissible
(its risk is realised on this instance, not merely unknown).  **(5)** `Z_T` is
`L-MA-003`'s domain; the `n = 5` metric of exactly-equal neighbourhood costs is
the statement's sharp case.  **(6)** Direct from (3) and (5).

## Evidence

`tsp/routes/r4_du/check_antitree.py` (exact integers, all Hamiltonian cycles
enumerated for `n ≤ 8`; `Φ` computed for `y = π` from an integer ascent and for a
tuned `y`).  E4-DU-001 reports the measured recall of the `y = π` field on LKH's
candidate list (0.890, i.e. no better than the textbook α).

## Counterexamples

Item (4): `y = π` fails validity on the 6-vertex integer metric.
Item (5): `L-MA-003`'s `n = 5` domain witness shows that closure restricted to a
`k`-opt neighbourhood is not global validity.

## Status

proof-attempt 2026-12-02.

## Dependencies

Elementary algebra; `L-MA-001`, `L-MA-003`; X-ME-003 for the star metric.

## Implications

- **Answer to the Lead's (b)**: a local surrogate *is* possible in `O(k)` per
  move, but only as a *residual with respect to a valid `y`*; obtaining `y`
  costs a global ascent.  A surrogate that is maintained purely from `O(k²)`
  neighbourhood data cannot be sound, because validity is an all-cycles
  condition (item 3) and the neighbourhood restricted closure is not global
  (item 5).
- **Answer to MF-04**: the joint completion bound of a multi-edge exchange is
  sound at `O(k)` **given** a valid price field; the per-edge rules are nothing
  but this bound with a coarser field.  The interesting question becomes "which
  `y` makes the closure non-vacuous on the exchange", not "how to add up
  per-edge gains".

## Open Questions

1. Is there an `O(n log n)` construction of a valid `y` with
   `Φ(y) ≥ c(T) − (1+ε)·gap`?  (An ascent on the cycle-cover polytope:
   cycle-cover LPs are solved exactly by a matching in `O(n³)`; the open question
   is a cheap *warm start* from the incumbent's cycle cover.)
2. How often is `Φ_z(π) < 0` on random instances at Held–Karp prices (measured
   rate in the checker on small `n`)?
