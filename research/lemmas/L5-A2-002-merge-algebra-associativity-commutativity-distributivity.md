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

**B. (open) Associativity as a total operation on full matrices.** The
candidate identity is `E(E(F_A,F_B), F_C) = E(F_A, E(F_B,F_C))` where `E` is the
canonical extension (A). Testing it needs the *pad-and-hide* device: clone
`C` (resp. `B`) at distance 0 so that the optimum of the middle group can be
realised as an interface value on the outside without the block contiguity
constraining it (see HANDOFF P0-2). Without that device the micro-level test is
**not responsive** — both sides trivially agree because the right operand of the
first merge is limited to the external block's ports (`NOTES.md` §5). Status:
open, with the expected answer *no* (the defect is "one port used twice", i.e.
the `E`-extension lets the middle block's path be shared by two merges).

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

```
= min_{p ∈ AB} min_{s ∈ D} Φ(F_A,F_B)({x,p}) + c(p,s) + F_D({s,z})
```

(a) `p ∈ B` (the merged group is left through `B`):
`Φ(F_A,F_B)({x,p}) = min_{u∈A, v∈B} F_A({x,u}) + c(u,v) + F_B({v,p})`, and

```
Φ(Φ)(x,z) = min_{u,v,p,s} F_A(x,u) + c(u,v) + F_B(v,p) + c(p,s) + F_D(s,z)
          = min_{u ∈ A, s ∈ D} F_A(x,u) + [ min_{v,p ∈ B} c(u,v) + F_B(v,p) + c(p,s) ] + F_D(s,z)
          = Φ(F_A, Φ(F_B,F_D))(x,z)
```

because the bracketed bracket is exactly `Φ(F_B,F_D)({u,s})` as an *interface*
of the merged group `B∪D` evaluated at `(u,s)` with `u ∈ B`, `s ∈ D`
(exchanging finite minima is valid: every term uses at most one path per block).

(b) `p ∈ A` (the merged group is left through `A`): then
`Φ(F_A,F_B)({x,p}) = F_A({x,p})` (an intra-block entry, there is no `c`-term), so
`Φ(Φ)(x,z)` also contains `F_A(x,p) + c(p,s) + F_D(s,z)` — the **direct** `A→D`
link with no `B` in between. The right side `Φ(F_A, Φ(F_B,F_D))(x,z)` requires
its outer merge to leave through the group `B∪D`, i.e. through `B` or through
`D`; the latter is the same direct link (`p = s`-term in the inner factor with
`u` free), the former is case (a). Hence the two sides agree on every pair
`(x,z)`, `x ∈ A`, `z ∈ D`. ∎

(Computed check: `compute s4` (i) 96/96 chain port pairs and (ii) the
left-nested 4-block chain vs chain brute force, 40/40 endpoint pairs.)

**C.** `min_{p,q}` is symmetric in the block roles; `c(p,q) = c(q,p)`.

**D.** `min_i min(x_i, y_i) = min(min_i x_i, min_i y_i)`.

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a2.compute s4
```

| check | result |
|---|---|
| contiguous-chain parenthesizations vs chain brute force | 96/96 port pairs |
| left-nested 4-block min-plus chain vs chain brute force | 40/40 endpoint pairs |
| merge value independent of operand order | equal |
| distributivity over element-wise min | holds (2 cost functions on one block) |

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
