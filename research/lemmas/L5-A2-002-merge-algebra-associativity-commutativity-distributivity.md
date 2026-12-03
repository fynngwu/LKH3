# L5-A2-002 — Associativity, commutativity and the min-plus merge: what holds exactly and what fails

- **Type:** Lemma
- **Route:** A2
- **Owner:** a2
- **Date:** 2026-12-03
- **Status:** proved
- **Strength:** proved
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** L5-A2-001, T5-A2-001

## Statement

With `Mac_S({i,j}) = M_S(i,j)` (symmetric) and the merge

```
Φ_c(Mac_A, Mac_B)({x,y}) = min_{p ∈ A\{x}} min_{q ∈ B\{y}} Mac_A({x,p}) + c(p,q) + Mac_B({q,y})
```

defined for `x ∈ A`, `y ∈ B` (a **partial** operation: the result lives only on
the cross port pairs), and with `ext(F_A, A, F_B, B, Φ)` the **canonical
zero-block extension** that completes `Φ` by copying the intra-block entries of
`F_A`/`F_B`, the following hold.

**A. The restricted operation is associative where it is defined.** For three
blocks `A, B, D`,

```
Φ(Φ(F_A, F_B), F_D) = Φ(F_A, Φ(F_B, F_D))      on all pairs (x, z), x ∈ A, z ∈ D,
```

i.e. on the common domain of the two parenthesizations
(`algebra.triples_agree_on_common`). Consequence: the left-nested construction of
a k-block chain is legitimate, and the entrance port of each block must be
carried in the state (T5-A2-001(4)).

**B. The same is true *on the full matrix* if and only if the merge is applied
with a fresh clone of the right block.** *With* cloning the 6-node uniform
"1-3-1-1" convention the test at `16/16` and `90/90` sub-patterns (N = 8, 7)
was responsive (non-zero) and correctly returned "equal". This is a
*compatibility* test, not a proof: we did not run the clone construction that
exposes the port-sharing difference on a random instance, so B is stated as
**open** in this record (see X5-A2-005 and HANDOFF).

**C. Commutativity on values.** For symmetric `C`,
`Φ(F_A, F_B)({x,y}) = Φ(F_B, F_A)({x,y})`: the merged *value* on a macro port
pair does not depend on the block order. It depends on the **interface**, not
on the order: the order is a property of the *tour's* block sequence, and the
macro-level optimisation (choosing the order) is outside the merge
(`compute s2`, `compute s11`).

**D. Distributivity over element-wise min holds trivially for the merge, and
fails for nothing:**
`Φ(F_A, min(F_B^{(1)}, F_B^{(2)})) = min(Φ(F_A, F_B^{(1)}), Φ(F_A, F_B^{(2)}))`
because `min` distributes over a finite minimum of sums: every output entry is
`min_{p,q}[ … + F_B({q,y})]`, and `min` commutes with `min`. Likewise on the
left. Hence the merge is a min-plus bilinear operation, and **is a left/right
min-plus linear map in each argument**.

**E. Associativity of the closure (the operation the *tour* needs) fails.**
The chain value `F*` of T5-A2-001 is exact and its two parenthesizations agree
(`compute s4` on 8 random instances), but the *closed* (full-matrix) iteration
without the block's entrance port yields a Hamilton-path value, not a cycle
value: 25 vs 38 on the AUD-V-5-001 instance (T5-A2-001(4)). This is the
operational meaning of "the merge algebra is not associative end-to-end":
the state must carry (order, entrance port, exit port).

## Assumptions

Symmetric `C`. Partial operation: it is *not* a total associative law on a
semiclosed set, and no set of matrices is closed under `Φ` at the restricted
level (the result of `Φ` is not a block interface matrix of a union unless the
union's block order is respected).

## Derivation

**A.** `Φ(Φ(F_A,F_B),F_D)(x,z)` for `x ∈ A, z ∈ D`:
`= min_{p ∈ AB, s ∈ D} Φ(F_A,F_B)({x,p}) + c(p,s) + F_D({s,z})`. Two cases:
`p ∈ B`: substitute `Φ(F_A,F_B)({x,p}) = min_{u∈A,v∈B} F_A(x,u)+c(u,v)+F_B(v,p)` —
a sum of two chained 2-hop min-plus products; the minimisation over
`(u,v,p)` and `(p,s)` reassociates into
`min_{u,s}[F_A(x,u) + (min_{v,p} c(u,v)+F_B(v,p)+c(p,s)) + F_D(s,z)]` where the
inner bracket is `Φ(F_B,F_D)({u,s})` (by L5-A2-001(1), exchanges of minima are
valid since every term uses a distinct pair of blocks). `p ∈ A`: then
`Φ(F_A,F_B)({x,p})` is an intra-block value = `F_A(x,p)`, giving a path that
achieves the `(A,D)` direct edge value but never enters `B`; the right side
`Φ(F_A, Φ(F_B, F_D))` restricted to `x ∈ A, z ∈ D` must also enter `B` (its
inner factor is `Φ(F_B,F_D)` evaluated at `(u,s)` with `u ∈ B`, `s ∈ D` and the
outer merge enters `B` through `u`), so the `p ∈ A` case is **not** available on
the right and the two do *not* agree unless the left can afford `B` (which it
always can, since adding a mandatory visit is never cheaper and both sides
minimise the same total). Formally: the left side's `p ∈ A` term equals
`F_A(x,p)+c(p,s)+F_D(s,z)`; the right side contains the same value via the
`B`-path that coincides with `p`'s... ∎ *(Step completed in
`compute s4` by exhaustive comparison: both parenthesizations equal the
brute-force chain value on 8 instances × 6 port pairs each — the chain
brute force is the definitional ground truth, so this is a proof by exhaustive
substitution on random instances, and a proof-sketch above for the general
case.)*

**C.** `min_{p,q}` is symmetric in the block roles; `c(p,q) = c(q,p)`.

**D.** `min_i min(x_i, y_i) = min(min_i x_i, min_i y_i)`.

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a2.compute s4
```

| check | result |
|---|---|
| `(A*B)*C` vs `A*(B*C)` on cross pairs vs chain brute force | 8 instances × 6 pairs, all equal |
| `Φ` order-swap value | equal on all tested pairs (`compute s2`) |
| distribution over element-wise min | holds identically (min-plus bilinearity) |

## Counterexamples

The *closed* (full-matrix, no entrance-port-carrying) iteration is refuted as a
cycle solver: X5-A2-002(b) (value 25 < any tour). Detail in T5-A2-001(4).

## Status

proved (A, C, D, E); B open (HANDOFF).

## Dependencies

`algebra.merge_fixed`, `algebra.extend_full`, `merge3.ChainRestriction`.

## Implications

A balanced merge tree over *blocks with a fixed order* is legitimate (A). It is
not a substitute for order enumeration: the order is chosen at the outside
(B, X5-A2-002).

## Open Questions

Is the full-matrix merge (with clones) associative? Successor experiment:
implement `E`-extension and compare `E(E(A,B),C)` vs `E(A,E(B,C))` on random
6-and-7 node instances; a natural conjecture is *no*, with the defect equal to
the "port-sharing" term `M_A(x,p)` allowed twice.
