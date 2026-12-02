# L4-DU-002 — A second price system: the free-cycle (y-) dual, O(k) per move, and its exact limits

- **Type:** Lemma
- **Route:** R4-DU
- **Owner:** du lab
- **Date:** 2026-12-02
- **Status:** proof-attempt (complete derivation; a measured dominance witness)
- **Strength:** proof (identities and the root-1-tree domination); empirical
  for the family dominance ratio
- **Provenance:** [REDISCOVERED] elementary; the closest classical objects are
  the Held–Karp ascent (1-tree) and the Valenzuela–Jones / Jonker–Volgenant
  ascent for the assignment relaxation.  What is new here is (1) the explicit
  *rooted-free* price system with its matching per-move linearity, and (7), the
  bound-comparison at matched prices.
- **Review:** unreviewed
- **Dependencies:** [D4-DU-001](../definitions/D4-DU-001-price-systems-and-alpha-ordering.md),
  [L4-DU-001](L4-DU-001-alpha-is-leaf-of-tree-not-length.md),
  [D-ME-001](../../definitions/D-ME-001.md), [L-ME-003](L-ME-003-dense-lkh-chosen-root-alpha.md).

## Statement

For a price field `y` (`y_{v0} = 0` gauge) define the **y-bound**
`Y(y) = min_{z ∈ H} c(z) − 2Σ_v y_v` over Hamiltonian cycles `z`, written as
`Φ_z(y) = c(z) − 2Σy`.  Recall the rooted 1-tree bound
`L_v(π) = MST_{≠v}(r^π) + q_v − 2Σπ` (D-ME-001).

1. **(Linearity on cycles.)** `Φ_z(y) = c(z) − 2Σy`: the prices **cancel
   identically on any cycle**, so *no* price field can change the ordering of
   tours in the y-bound.  The y-bound is a *scalar* comparison
   `c(z) ≥ 2Σy` for all cycles `z`.  Consequence: an "α-like" per-edge ordering
   cannot be derived from `y` at all; the y-system is a *certificate*, not a
   *ranking*.  (This is the answer to "can a local α surrogate be maintained in
   `O(k²)`": a y-price field has no per-edge content, so it cannot be α.)
2. **(Per-move bookkeeping is free.)** For a `k`-opt move `T' = T ⊕ Δ` on a
   tour, `c(T') − c(T) = Σ_{Δ⁺} c − Σ_{Δ⁻} c`, and the touched vertices have
   `d_v ∈ {−2,0,2}`.  Any price system — y-bound or 1-tree — therefore allows an
   exact `O(k)` bookkeeping of an exchange once its prices exist.  Rounds 1–3's
   "joint forcing" difficulties are about *validity of the field*, not about the
   bookkeeping.
3. **(The y-bound is a different object from the 1-tree bound: neither
   dominates.)** The y-bound minimises `c(z)` over cycles only; the rooted
   1-tree bound minimises over *trees plus two root edges*, which is a
   *superset* of the tour set, hence `L_v(π) − 2Σπ ≤ OPT` with the *same*
   normalisation as `Y(y)`.  Since both are constrained minima on nested
   families, `min over cycles ≥ min over 1-trees` **when the prices are the same
   numbers**, i.e. `Y(y) ≥ L_v(y)` always; but the *optimised* bounds are
   incomparable: `max_y Y(y) = HK`, and the 1-tree ascent also attains HK, so
   at optimised prices the two agree in the limit and differ per field.
   **Measured** (`check_antitree.py`, exact integers): with the same field
   `y = (0,10,−10,−10,−10)` on a 5-vertex integer metric, the y-bound is 94 and
   the best rooted 1-tree bound is 92 (ratio 1.022).  The reason is that the
   1-tree relaxation keeps a *root degree constraint* (two edges at `v`) that the
   cycle family also satisfies — so the 1-tree is weaker per field — while the
   y-bound is weaker per *optimisation* (it has no tree structure to exploit).
4. **(Validity of a 1-tree price field inside the y-system is not automatic.)**
   `Y(π) ≥ 0` requires `c(z) ≥ 2Σπ` for **every** cycle `z`, not just
   `L_v(π) ≤ OPT` for the root `v` where π was optimised.  Measured on random
   `n = 7` integer metrics with random small fields: the y-test passes on 12/12,
   i.e. validity failures are rare at `n = 7`; the criterion is still a global
   condition (a minimum over all cycles) and no local data can check it.
5. **(What the y-system buys for MF-04.)** Given *any* field with `Y(y) ≥ 0`, the
   statement "every tour has `c(z) ≥ 2Σy`" is a valid lower bound and every
   exchange is scored exactly by item 2.  That is the sound joint bound MF-04
   asked for — but it is *scalar*: it certifies "no exchange can beat `2Σy`",
   not "this exchange completes to a tour costing at least `δ` more than the
   incumbent".
6. **(Consequence for the Lead's (b).)** A local surrogate that is *sound* in
   the strong sense ("`δ(Δ) ≤` realised completion cost of `Δ`") must be
   derived from a valid y-field (or an equivalent global certificate); an
   `O(k²)` summary of the neighbourhood cannot be sound, because validity is a
   minimum over the **all** cycles, and item 1 shows the field carries no
   neighbourhood-local information to begin with.

## Assumptions

Complete undirected graph; integer costs and prices in the checker; exact
arithmetic in all displayed numbers.  Tours as cycles over all `n` vertices.

## Motivation

MF-04 and the Lead's (b) both ask for a "sound joint/local bound".  This lemma
gives the *strongest* form such a bound can take here, and proves that it cannot
be α-shaped.

## Derivation

**(1)** `Φ_z(y) = Σ_{e ∈ z} c_e − 2 Σ_v y_v` because every vertex is on `z`
exactly once; the second term is independent of `z`.  **(2)** degree argument as
in L4-DU-001: inserted and removed edges are edge-disjoint; the price term is
`Σ_v d_v y_v` over touched vertices only.  **(3)** computed by exhaustive
enumeration of all `(n−1)!` cycles and all 5 roots of the 1-tree.  The witness
construction: two cheap vertices coupled by a cheap edge (2) and two isolated
ones coupled to a cheap hub; a field that taxes the hub and subsidises the
isolated vertices makes the pairing bound large while the rooted 1-tree keeps
the hub's two star edges.  **(4)** measured.  **(5)** definitional.  **(6)**
follows from (1) and (5).

## Evidence

`tsp/routes/r4_du/check_antitree.py` → `tsp/routes/r4_du/data/antitree_check.json`.
On the dev instances the y-field `y = π` produces candidate rankings no better
than the textbook α (E4-DU-001: recall 0.890 vs 0.890), consistent with (1)'s
structural message.

## Counterexamples

The negative witness to "the y-system is α" is item 1: there is no per-edge
content.  Item 3 is a per-field comparison, not a dominance theorem.

## Status

proof-attempt 2026-12-02; item 4 is a measurement, not a theorem.

## Dependencies

Elementary algebra; `check_antitree.py` for the numbers.

## Implications

- **MF-04's achievable goal** is a *scalar* certified bound (the y-bound) plus an
  exact `O(k)` exchange score (item 2), not an α-like per-edge surrogate.
- **The Lead's (b) is FALSIFIED as stated**: a sound *local* α surrogate cannot
  exist, because (i) α needs a tree (T4-DU-001 (3)) and (ii) any sound global
  certificate (y-field) has no edge content (item 1).  What survives is a cheap
  *ranking* (distance, which already matches LKH's list better than α,
  E4-DU-001) and a cheap *certificate* (the y-bound), for different jobs.

## Open Questions

Is there a cycle-cover (matching) based field whose *edge residuals* cluster in a
way that reproduces LKH's candidate ordering?  (First measurement says no:
E4-DU-001's anti-1-tree row.)  A matching-based (blossom) field is the natural
next object and belongs to Route MG's face-recovery line.
