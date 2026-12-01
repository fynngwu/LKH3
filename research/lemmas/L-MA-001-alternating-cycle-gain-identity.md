# L-MA-001 — Alternating-trail gain identity (re-audited)

- **Type:** Lemma
- **Route:** M-A
- **Owner:** route-ma (re-audit of `math-graph`'s original, session 2026-12-02)
- **Date:** 2026-12-02 (original 2026-12-01)
- **Status:** proved
- **Strength:** proved
- **Provenance:** [ORIGINAL] (elementary; additivity of k-opt gain over the components of the symmetric difference is classical, literature check pending)
- **Review:** internally re-audited 2026-12-02 (this file); fresh `AUD-V-*` owed
- **Dependencies:** D-MA-001 (corrected)

## Statement

Let `c` be symmetric costs on `K_n` and `T ≠ T'` tours. Let `(C_1, …, C_t)` be **any** one of the
`2^{z(D)}` decompositions of `D = T△T'` into alternating closed trails (D-MA-001(B),(C)) and let

    g(C_i) := Σ_{e ∈ C_i ∩ T'} c_e − Σ_{e ∈ C_i ∩ T} c_e.

Then:

(a) `|C_i ∩ T| = |C_i ∩ T'| = |C_i|/2 ≥ 2` for every `i` (each trail has even length `≥ 4`);
(b) `Σ_{i=1}^{t} g(C_i) = c(T') − c(T)` — for **every** decomposition, with the same total;
(c) `|T \ T'| = Σ_i |C_i|/2 = |D|/2`, independent of the decomposition;
(d) no termwise sign claim holds: `c(T') < c(T)` does not imply some `g(C_i) < 0`, and
    conversely a negative `g(C_i)` in one decomposition need not correspond to any negative
    `g(C'_j)` in another decomposition of the same `D`.

## Assumptions

Symmetric costs, real values; no metric/genericity assumption; tours undirected; `n ≥ 4`.

## Motivation

The identity localises the cost difference between two tours to the pieces of the symmetric
difference, and it is the accounting law behind DR-MA-001 (now superseded) and L-MA-003. The
re-audit's point is (d) in its *strong* form: since the same `D` has several decompositions, the
per-piece gains are not intrinsic.

## Derivation

(a) Consecutive edges of `C_i` alternate between `T` and `T'`, and the trail is closed, so it has
equally many edges of each colour; `C_i ∩ T` is a subset of the matching `T` and has `≥ 2` edges
(a closed alternating trail with one edge of each colour would be a doubled edge). Hence
`|C_i| = 2|C_i ∩ T|` is even and `≥ 4`.

(b) The trails of a decomposition partition the edge set `D` (D-MA-001(B)), and `D` is the
disjoint union `(T \ T') ⊔ (T' \ T)`. Summing: `Σ_i Σ_{e∈C_i∩T'} c_e = c(T' \ T)` and
`Σ_i Σ_{e∈C_i∩T} c_e = c(T \ T')`. Subtract: `c(T' \ T) − c(T \ T') = c(T') − c(T)` because
the common edges `T ∩ T'` appear on both sides of the subtraction. No metric assumption enters.

(c) `T \ T' = ⊔_i (C_i ∩ T)` (partition), so `|T\T'| = Σ_i |C_i|/2`; and
`|D| = |T\T'| + |T'\T| = 2|T\T'|` by (D-MA-001(D)).

(d) X-MA-001: `T \ T* = {04, 12, 23}`, `T* \ T = {02, 13, 24}`, all six edges on the cost
pattern `10` except `04 = 20`. The two decompositions are
`C^(1) = (0-4-2-1-3-2-0)` with `C^(1)∩T = {04,12,23}`, `C^(1)∩T* = {24,13,02}` and
`C^(2) = (0-4-2-3-1-2-0)` with `C^(2)∩T = {04,12,23}`, `C^(2)∩T* = {24,13,02}`.
Here both decompositions have the same pair of edge sets (the trails differ only in the order of
the two `T`-edges visited), and each has gain `g = (10+10+10) − (20+10+10) = −10 = c(T*) − c(T)`.
So at `z(D) = 1` the *edge sets* of the pieces are already forced and only the traversal order
changes. A genuine per-decomposition change of the **partition** of the gain needs `z(D) ≥ 2`;
the smallest case is computed in L-MA-004 (`z = 2`: transition systems `(01;23)` and `(03;21)`
split `D` into two 4-gons with gains `(−1,−3)` and `(−3,−1)`, while `(03;01)` and `(21;23)`
leave `D` a single 8-trail with gain `−4`). The non-fact noted in the original record — a
decomposition whose gains are `(−3, +1)` summing to `−2` — is realisable on two disjoint pieces
and is covered by `altcycle.py --selftest` group 2 (trails partition `D`).

## Evidence

- `altcycle.py --selftest` (8717 checks, 0 failures): every trail of every decomposition
  alternates, has even length, and the trails of each decomposition partition `D`, for random
  tour pairs at `n = 4..8`.
- L-MA-004's `z=2` object (code: `tsp/routes/ma_graph/superpose.py`, `--demo`) exhibits two
  decompositions with different piecewise gain vectors and the same total.

## Counterexamples

None to (a)–(c). The original record's "Counterexamples" note is right in substance; its first
clause (`(−1,−1)` vs `(−3,+1)`) is kept, the `(−1,−1)` example is trivially realisable with two
vertex-disjoint 4-cycles, the `(−3,+1)` with one 4-cycle and one 8-cycle.

## Status

proved (2026-12-02, re-audited; statement unchanged except that "alternating-cycle
decomposition" is replaced by "any alternating-trail decomposition").

## Dependencies

D-MA-001 (corrected). Used by L-MA-003, L-MA-004, X-MA-001, X-MA-002.

## Implications

The cost difference is additive but *the decomposition is not unique*, hence the notion
"the gain of a move" needs a chosen decomposition (or a connectivity condition). This is exactly
the reason why a "sum of independent moves" picture of a local-search barrier fails (L-MA-004).

## Correction history

**Original statement (2026-12-01), WRONG sentence, quoted verbatim:**

> Let T△T' = C_1 ⊔ ... ⊔ C_c be the alternating-cycle decomposition (D-MA-001) and let ...

**Audit finding (2026-12-02).** The symbol is the wrong one — there is no unique
"alternating-cycle decomposition". The audit asks the question the original proof never
addressed: *is the conclusion (a)–(c) still true for an arbitrary decomposition into alternating
closed trails?* Answer: **yes**, because the proof used only (i) trail–edge partition of `D` and
(ii) equal colour counts per trail, neither of which needs simple cycles or vertex-disjointness.
**However** the wrong-object error hides a real change: with a non-unique decomposition, per-piece
gains `g(C_i)` are not invariant across decompositions (new part (d), the strong form). The
original record's "gain additivity" is therefore true as a *total*, and false as a
*coordinate system* for individual moves. That distinction is what L-MA-004 uses.

The original record's derivation also contained the typo sentence

> sum_i sum_{e in T\T} ... precisely sum_{e in T\T'} c_e.

which is corrected in (b) above.

## Open Questions

- Characterise the set of piecewise gain vectors `(g(C_1), …, g(C_t))` achievable over all
  decompositions of a fixed `D` (a subset of the sorted-sum polytope with integrality conditions).
- Does the *sign pattern* of the piecewise gains determine which transition systems are "useful"
  for local search (i.e. which correspond to legal sequential k-opt sequences)? Partly answered
  by L-MA-004: a negative piece never corresponds to a legal single move.

## Review Notes

(empty — internal re-audit above; formal `AUD-V-*` owed)
