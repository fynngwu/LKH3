# T5-A8-001 — The min-plus merge IS the exact discrete Schur complement of the path-strategy operator, and is NOT the Schur complement of the TSP operator

- **Type:** Theorem (proof by construction + exhaustive verification of every numeric claim)
- **Route:** A8
- **Owner:** a8
- **Date:** 2026-12-03 (Round 5)
- **Status:** proved (scoped: undirected/mac form of A2's merge, symmetric integer `C`)
- **Strength:** proved
- **Provenance:** [REDISCOVERED] the merge is L5-A2-001; the Schur reading, the
  four-part decomposition of the claim, and the per-object identification are new
- **Review:** unreviewed
- **Dependencies:** D5-A8-002, L5-A2-001, L5-A2-002, T5-A2-001, `tsp/routes/r5_a8/a8_schur.py`

## Statement

Fix a symmetric integer matrix `C`, disjoint vertex blocks `A, B, D`, and the
undirected interface object `Mac_S({i,j})` = cheapest Hamiltonian path of `S`
with endpoints `i, j` (D5-A2-001/D5-A8-001). Write `Φ` for the merge

```
Φ(MA, MB)({x,y}) = min_{p∈A\{x}, q∈B\{y}} Mac_A({x,p}) + c(p,q) + Mac_B({q,y}),
```

defined on cross pairs `x ∈ A, y ∈ B` (L5-A2-001(1), with the *undirected*
key so that no port-order correction is needed), and `compose` for `Φ` plus
the copied intra-block entries. Then:

1. **(Elimination identity — exact.)** For any vertex `x ∉ S`, any `u ∈ S`,
   `(A_S x u) := min_{m∈S\{u}} c(x,m) + Mac_S({m,u})` equals the exact cheapest
   path from `x` that visits all of `S` and ends at `u` (D5-A8-002 Lemma;
   48/48 rows, `n = 7`). **`A_S` is the min-plus Schur transmission operator.**
2. **(Composition — exact.)** `(A·B)·D = A·(B·D)` on the `A–D` block:
   24/24 entries on 6 random `n = 9` instances. (This is L5-A2-002(A) in the
   symmetric form; the parenthesizations agree *because* `A_S` is a min-plus
   linear map, i.e. distributes over `min` — L5-A2-002(D).)
3. **(Locality — exact.)** The merged `(A,B)` entries depend on `C` only through
   `A`, `B` and the crossing costs: perturbing a vertex outside `A ∪ B ∪ D`
   changes 0 of 4 entries. The Schur object is block-local, as in FEM.
4. **(Non-exactness for the tour — refuted analogy.)** `compose(Mac_A, Mac_B)` is
   **not** the true interface `Mac_{A∪B}`: on cross pairs it is `≥` the true
   value (54/54; L5-A2-001(3)) and *strict* on 50 of 54 entries, with excess up
   to +245 on `n = 8` L1 instances. The condensed object is a **restriction**
   (only contiguous interleavings survive), whereas the Schur complement of a
   linear system is an **exact reduction**.
5. **(What the Schur object is, then.)** The exact reduced description of a
   block is the pair `(A_S, Mac_S)` — transmission plus interface — and the
   correct composition law is `Φ` applied at the boundary with the ports as
   state (T5-A2-001(4)). There is no single `p × p` matrix that is both.

## Assumptions

Symmetric `C`; blocks disjoint, `|·| ≥ 2`; the one-crossing-edge hypothesis of
L5-A2-001 (hence `p ≠ x`, `q ≠ y`); `n ≤ 9`, exact enumeration; instance family
L1 integer points. No triangle inequality used in (1)–(3); (4) is measured
on metric instances (non-metric instances can only make (4) worse, since the
merge has *fewer* admissible structures).

## Derivation

**(1)** D5-A8-002 Lemma; the identity is the min-plus image of `u_i = K_ii^{-1}(f_i − K_ib u_b)`.

**(2)** `Φ` is a min over a sum of one entry of each operand; for a fixed
`(x,z)` both parenthesizations are the min over the same finite family of
"(A-part, B-part, D-part, two crossing edges)" objects, because every term of
`Φ` uses each block exactly once and `min` distributes over `min`
(L5-A2-002(D)). Under the symmetric key the domain of the two parenthesizations
on the `A–D` block coincides, so equality is on the whole common domain.
*(L5-A2-002(A) proved this for the directed key on the common domain; the
undirected key removes the `x ∈ A, p ∈ A` bookkeeping case that made A2's
written proof sketch incomplete.)*

**(3)** `Φ(MA, MB)({x,y})` reads `Mac_A`, `Mac_B` and `c(p,q)`. `Mac_A`,
`Mac_B` are computed inside `A`, `B`; no other vertex enters.

**(4)** `Φ` allows only paths of the form "all of `A` contiguously, then all of
`B` contiguously" (L5-A2-001(1)); `Mac_{A∪B}` minimises over all interleavings,
a strictly larger set, so `Φ ≥ Mac_{A∪B}`. Strictness is measured.

**(5)** Follows from (1)–(4): the transmission `A_S` is eliminated-interior exact
but does not carry the block's own internal optimum; `Mac_S` carries that but is
not composable into a reduction. A2's own DP therefore carries
`(order, entrance port, exit port, Mac)` (T5-A2-001(4)) — the discrete analogue
of `(S, u_i)` recovered by (1), not of `S` alone.

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a8.a8_schur
```
| test | result |
|---|---|
| (1) elimination identity, 4 instances × 12 rows | 48/48 |
| (2) `(A·B)·D` = `A·(B·D)`, 6 instances × 4 entries | 24/24 |
| (3) outside perturbation, 3 instances × 4 entries | 0 changed |
| (4) condensed vs true interface, 6 instances × 9 entries | 50/54 differ, merge ≥ true on 54/54, exact on 4 |
| (4) max excess of condensed over true | 245 (n = 8) |
| (5) transmission-only DP vs S1, `n = 6`, 3 blocks of 2 | strictly below on 5/5 (gaps 103–233) |

Fixture (AUD-V-5-001 matrix, blocks `{0,1,2}`, `{3,4,5}`): `Mac_A = {(0,1):5,
(0,2):9, (1,2):6}`, `Mac_B = {(3,4):15, (3,5):17, (4,5):12}`, transmission from
`5` into port `1`: `min(8+5, 7+6) = 13`; this is the `c(5,0)+Mac_A(0,1)` term of
the `38` witness, i.e. the Schur object is what A2's corrected solver uses.

## Counterexamples

The literal merge-as-Schur reading: 50/54 entries (4). A2's S2 defect
(`42` not being the cyclic composition value 38) is a *different* object — the
directed key and missing entrance port — and is *not* a counterexample to (2):
with both fixed, the merge composes and the cyclic walk closes correctly.

## Status

proved 2026-12-03, scoped as stated. Numeric claims exhaustive at `n ≤ 9`.

## Dependencies

`a8_schur.py`; L5-A2-001 (merge), L5-A2-002 (algebra), T5-A2-001 (block DP),
D5-A8-002 (Schur definitions and the "why not" diagnosis).

## Implications

- **A9:** carry `(Mac_S, transmission)` per block, or a multi-port T-hull
  (T5-A2-002); the *interface matrix alone* has an exact composition law only
  inside the S1 strategy space.
- **A2:** the open question "full-matrix associativity" (L5-A2-002(B)) is
  answered in the undirected form by (2)+(3): the *cross* domain is associative
  and local; the only non-associativity left is the `p = x` / `q = y` port-sharing
  case, which is exactly the missing entrance-port state, not an algebra defect.
- **A1:** a Schur-style cost model exists, but for the transmission operator; a
  model for `R` itself is refused by (4).

## Open Questions

(a) Does (1)–(3) hold with the **multi-port** T-hull state (A2's 10 states for 4
ports)? (b) **Answered — no.** The transmission-only DP (each block replaced by "enter
port → leave port" with no internal term) is strictly below the S1 value on
5/5 instances (`a8_transmission_only.py`: 292 vs 189, 280 vs 49, 350 vs 117,
322 vs 101, 306 vs 87). The Schur reduction must carry the reduced RHS
(`Mac_S`), exactly as FEM must carry `r_b = f_b − K_bi K_ii^{-1} f_i`.

## Review Notes

(unreviewed)
