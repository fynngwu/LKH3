# D5-A8-002 — The discrete Schur complement: what static condensation is, and the two min-plus objects that replace it

- **Type:** Definition (+ Lemma on the governing equation and its exact min-plus analogue)
- **Route:** A8
- **Owner:** a8
- **Date:** 2026-12-03 (Round 5)
- **Status:** proved (elementary linear algebra + min-plus transfer; every step re-derived, not quoted)
- **Strength:** proved
- **Provenance:** [REDISCOVERED] static condensation / Schur complement is textbook;
  the min-plus transfer and the "what must be linear" diagnosis are the new part
- **Review:** unreviewed
- **Dependencies:** L5-A2-001, L5-A2-002, T5-A2-001, `tsp/routes/r5_a8/a8_schur.py`

## Research question

BRIEF item 5: derive the 2×2 block elimination formula, state the precise reason
it cannot be copied to TSP, then find the correct discrete analogue (min-plus
elimination) and check on A2's interface-matrix merge whether it *is* the exact
discrete Schur complement.

## Definition (static condensation)

Partition the unknowns into interior `i` and boundary `b`. The linear system and
the quadratic energy are, in block form,
`K = [[K_ii, K_ib],[K_bi, K_bb]]`, `u = (u_i, u_b)^T`, energy
`E(u) = ½ u^T K u − f^T u`.

Solving the interior equations `K_ii u_i = f_i − K_ib u_b` and substituting:

```
K_ii u_i = f_i - K_ib u_b          (1)
u_i      = K_ii^{-1}(f_i - K_ib u_b)
S u_b    = f_b + f_i^T ... :  S = K_bb - K_bi K_ii^{-1} K_ib     (2)
r_b      = f_b - K_bi K_ii^{-1} f_i                              (3)
```

`S` is the **Schur complement**. Four properties:

- (a) **linearity**: elimination is linear, so the reduced problem is the same
  problem in fewer unknowns;
- (b) **composition**: `S_{A∪B}` for `A, B` eliminated interior sets is the
  Schur complement of `S_B` w.r.t. the surviving `A`-boundary; i.e. elimination
  composes: `(A ∘ B)` for disjoint interiors is eliminating `B` after `A` or `A`
  after `B`;
- (c) **superposition**: the energy of a vector sum is additive in the
  bilinear form, `E(x+y) = E(x) + E(y) + 2 B(x,y)`, which is what makes the
  cross term `−K_bi K_ii^{-1} K_ib` a *correction*, not a restriction;
- (d) **exactness**: the reduced problem's optimum equals the full problem's
  optimum on the retained unknowns, and every eliminated unknown can be
  recovered by (1) afterwards.

## The governing equation is exactly the interface-matrix identity

A2's interface matrix `Mac_S({i,j})` = cheapest Hamiltonian path of `S` with
endpoints `i,j` (undirected pair key — see D5-A2-001, and note the undirected
key makes the object symmetric, which A2's *directed* `M_S(i,j)` is not; the
directed version produced A2's `25` vs `30` artefact in the S2 defect note).
Relax path sums to a min-plus linear problem and (1) becomes

```
(A_S x u) = min_{m ∈ S} c(x,m) + Mac_S({m,u})      (min-plus elimination)
```

i.e. **`A_S` is the min-plus analogue of `K_ii^{-1} K_ib`**: the "transmission"
from an outside vertex `x` into the port `u` of the eliminated block `S`.

## Lemma (min-plus elimination is exact on path strategies)

For any block `S` (|S| ≥ 2), any vertex `x ∉ S` and any port `u ∈ S`:

```
min_{m∈S, m≠u} [ c(x,m) + Mac_S({m,u}) ]  =  min cost of a path v_0 = x, v_1, …, v_{|S|} = u
                                                    with {v_1..v_{|S|-1}} = S.
```

Proof. (≥) `Mac_S({m,u})` is a spanning path of `S` with endpoints `m` and `u`;
prepending the edge `(x,m)` gives a path `x → … → m → … → u` that visits every
vertex of `S` exactly once and ends at `u`, so it is admissible and costs
`c(x,m) + Mac_S({m,u})`. (≤) Any admissible path is `x, v_1, …, v_{|S|}=u` with
`{v_1,…,v_{|S|}} = S`; its tail `v_1 … v_{|S|}` is a spanning path of `S` from
`m := v_1` to `u`, so it costs at least `Mac_S({m,u})`, and `m ≠ u` because `u`
is the *last* vertex (so `m ∈ S \ {u}`). ∎

Verified 48/48 rows on 4 random `n = 7` instances (`a8_schur.py`, S1).

## The precise reason it cannot be copied to TSP

Three things must hold for (2)/(b)/(d) to copy across, and the TSP operator has
none of them:

1. **Linearity / superposition (a, c).** `c(S)` is linear in the edge set, but
   the objective of the *compressed* problem is a **minimum of linear
   functionals**, not a linear functional. There is no `K` whose quadratic form
   equals the tour cost; `R(F)` is a difference of minima (D5-A8-001).
   Min-plus algebra replaces `+` by `min` and `×` by `+`; the
   elimination identity survives (Lemma), but **there is no analogue of
   `K_ii^{-1}`** — in min-plus, the "inverse" of a matrix is not a matrix
   (there is no group structure), which A2's L5-A2-002(B) already saw as the
   "full-matrix associativity is open" defect.
2. **Exactness (d).** Elimination is exact because the interior equations are
   *equalities* solved for the interior unknowns. In the tour problem the
   interior commitment is a *choice of contiguity*, and eliminating it means
   replacing `S` by all its spanning paths — that is exactly the step from the
   fine tour to the compressed space (S1/S2 of D5-AUX-001), and it changes the
   feasible set: `min` over the block's paths is a **restriction**, not a
   reduction, unless the block really is contiguous in the target space.
3. **Recoverability of the interior.** (1) recovers `u_i` from `u_b`; in the
   tour the "interior" is recovered as the actual spanning path, which is
   *not unique* and, for S2, need not be the one assumed (D5-AUX-001's
   witness: the S1-optimal path and the S2-optimal path differ, 46 vs 38).

## The correct discrete analogue: two objects, not one

- **The transmission operator** `A_S` (min-plus) — exact and composable, but
  only over *path* strategies; it is the block's action on the outside.
- **The interface matrix** `Mac_S` — the block's *own* optimum given its ports;
  composed by the merge (L5-A2-001) at the boundary.

And the composition claim, proved in T5-A8-001: **min-plus elimination composes
exactly on the transmission operator (S1, S2, S4 of `a8_schur.py`) but is NOT
the exact Schur complement of the TSP operator (S3: 50/54 cross entries of the
condensed object differ from the true interface).** The condensed object is a
*restriction* (a subset of interleavings), not a *reduction*.

## Assumptions

Symmetric integer `C`; the merge defined with the one-crossing-edge
hypothesis (L5-A2-001); `n ≤ 9`, exact enumeration. The linear part uses only
standard algebra and no numerical discretisation (the `K` is 2×2 block
symbolic).

## Derivation of the 2×2 formula (recomputed)

From `K_ii u_i + K_ib u_b = f_i` we get `u_i = K_ii^{-1}(f_i − K_ib u_b)`;
substituting into `K_bi u_i + K_bb u_b = f_b`:
`K_bi K_ii^{-1} f_i − K_bi K_ii^{-1} K_ib u_b + K_bb u_b = f_b`, hence
`S u_b = f_b − K_bi K_ii^{-1} f_i` with `S = K_bb − K_bi K_ii^{-1} K_ib`. The
sign structure is `S = (boundary block) − (transmission)^T (interior block)^{-1}
(transmission)`: the Schur complement is the boundary operator *corrected by the
interior*, never "the boundary operator minimised".

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a8.a8_schur
```
| test | result |
|---|---|
| S1 elimination identity vs exact path | 48/48 rows |
| S2 `(A·B)·D` = `A·(B·D)` on the A-D block | 24/24 entries |
| S2b both parenthesizations vs contiguous 3-run truth | 0/24. The merge omits the intra-block terms, so its value is `truth − (Mac_A + Mac_B)` on every entry; the differences measured (0–154) are exactly those terms, not an error |
| S3 condensed object vs true interface | 50/54 differ; excess up to +245 |
| S4 locality (perturb an outside vertex) | 0/4 entries change (block-local) |
| S5 merge ≥ true interface | 54/54, exact on 4 |

## Counterexamples

The literal "merge = Schur complement" reading is refuted by S3 (and A2's own
L5-A2-001(3)). The exact reading that survives is per-object: the transmission
operator, not the interface matrix, is the Schur object.

## Status

proved 2026-12-03. The positive Schur statement is T5-A8-001.

## Dependencies

- `tsp/routes/r5_a8/a8_schur.py` (S1–S5).
- L5-A2-001, L5-A2-002, T5-A2-001 (A2's merge and DP).
- D5-A2-001 (port interface and boundary state).

## Implications

- A9's prototype should carry the **transmission operator** over ports (which
  composes and has an additive error law, L5-A2-003), not a "condensed cost" of
  a block.
- The multigrid/RAS impulse to "solve the coarse problem and interpolate" has
  no TSP analogue because there is no interpolation: the interior is a
  discrete choice.
- For A1: any cost model of the form `cost(lock) = Σ potentials` is refuted as
  a Schur-like reduction by the same S3 test (compare the condensed object with
  the true one).

## Open Questions

Does the transmission-operator composition stay exact for **multi-port** states
(A2's 4/6-port T-hull)? Conjecture: yes for the value (A2's REPORT §6 says the
value composes), and the analogue of S3 then says the *T-hull* becomes the
right Schur object. Smallest decisive computation: `n = 6`, two blocks of
size 3, 4 ports, compare `Multiport_{A∪B}` vs merge-composed T-hulls.

## Review Notes

(unreviewed)
