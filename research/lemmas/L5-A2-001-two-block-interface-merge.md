# L5-A2-001 — The two-block interface merge, and what the BRIEF's formula actually computes

- **Type:** Lemma (with an explicit refutation of the BRIEF's literal reading)
- **Route:** A2
- **Owner:** a2
- **Date:** 2026-12-03
- **Status:** proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED]
- **Review:** unreviewed
- **Dependencies:** D5-A2-001

## Statement

Let `A, B` be disjoint vertex sets, `C` symmetric. For `i ∈ A`, `j ∈ B`, define

```
(M_A ⊗_c M_B)(i,j) = min_{p ∈ A\{i}} min_{q ∈ B\{j}} [ M_A(i,p) + c(p,q) + M_B(q,j) ]
```

(the **merge**; note `p ≠ i`, `q ≠ j`). Let

```
Contig_{AB}(i,j) = min cost of a path i = v_0 v_1 … v_{m} = j with
                   {v_0..v_{t}} = A, {v_{t+1}..v_m} = B for some cut t
```

(the **single-entry, fixed-order contiguous path** from `i` to `j`). Then

1. **`(M_A ⊗_c M_B)(i,j) = Contig_{AB}(i,j)`** for all `i ∈ A, j ∈ B`.
2. The BRIEF's literal formula, which allows `p = i` and `q = j`, is a
   **lower bound only** and is generally **strict**:
   `min_{p∈A,q∈B}` (no exclusions) `≤ Contig`, with strict inequality on every
   instance with `|A|,|B| ≥ 3` tested (`compute s1`: 9/9 cross pairs strict on
   the n=8 instance).
3. The unrestricted interface matrix `M_{A∪B}` satisfies
   `M_{A∪B}(i,j) ≤ (M_A ⊗_c M_B)(i,j)` for `i ∈ A, j ∈ B`, with strict
   inequality possible (`compute s3`: 4 of 6 cross pairs on an n=7 instance).
   Hence the merge is **not** "the Hamilton-path minimum of `A∪B`", and the
   merge is **not associative** in the plain sense when iterated (L5-A2-003).

## Assumptions

Symmetric `C`; `|A|, |B| ≥ 2`; no triangle inequality.

## Derivation

**(1)** (⊇) Given `p, q`, take the optimal `M_A(i,p)` path and the optimal
`M_B(q,j)` path and join with the edge `(p,q)`: a valid contiguous path, cost
`= M_A(i,p)+c(p,q)+M_B(q,j)`.
(⊆) Let `i = v_0 … v_m = j` be contiguous with cut `t` (so `v_0..v_t ∈ A` and
`v_{t+1}..v_m ∈ B`). Since the `A`-part and the `B`-part use disjoint vertex
sets, `cost = cost(A-part) + c(v_t, v_{t+1}) + cost(B-part) ≥ M_A(i,v_t) +
c(v_t,v_{t+1}) + M_B(v_{t+1}, j)`. If `t = 0` the `A`-part is the single vertex
`i` and `p = i`: a Hamiltonian path of `A` from `i` to `i` does not exist
(`M_A(i,i)` is undefined), so `t = 0` happens only when `|A| = 1`. For `|A| ≥ 2`
every contiguous path through `A` has a first *edge* inside `A`, so
`p ≠ i`; likewise `q ≠ j`. ∎

**(2)** With `p = i` the formula omits the `M_A` term and yields
`c(i,q) + M_B(q,j)` — a walk that re-enters `i` — and with `q = j` similarly.
Both are ≥-violating; the strictness is exhibited by `compute s1`.

**(3)** Any path of `A∪B` is *some* interleaving; the contiguous ones form a
subset, so `M_{A∪B} ≤ Contig`.

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a2.compute s1 s2 s3
```

| claim | result |
|---|---|
| merge = contiguous brute force | 360 port pairs, 0 mismatches (`compute s1`) |
| BRIEF fixture `x=(0,2,3,6)`: `M(0,3)=6, M(0,2)=9, M(1,3)=8, M(1,2)=11` | reproduced |
| BRIEF literal formula strict | 9/9 pairs on the n=8 instance |
| merge < unrestricted on cross pairs (n=7, blocks 3+2) | 4/6, e.g. `M(0,4): 40 (union) vs 62 (merge)` |

## Counterexamples

The BRIEF's formula: it uses `M_A(i,i)` implicitly, which does not exist.
Unrestricted-union reading: `compute s3` instance.

## Status

proved 2026-12-03.

## Dependencies

`core.merge_fixed_order`, `core.naive_walk_product`, `reference.contiguous`.

## Implications

The merge is exact **only** on its own domain (cross ports) and only under the
contiguity restriction; restoring the block in the tour is the identity (path
concatenation), so the only loss is the restriction's (X5-A2-001).

## Open Questions

none.
