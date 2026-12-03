# L5-A2-003 — Error propagation through a merge tree: additive, exact for one entry, and the counterexample to the BRIEF's 4-port hope

- **Type:** Lemma (with a computed refutation)
- **Route:** A2
- **Owner:** a2
- **Date:** 2026-12-03
- **Status:** proved (all bounds); the BRIEF's hoped-for bound is refuted by X5-A2-004
- **Strength:** proved
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** L5-A2-001, D5-A2-001

## Statement

Let `M̂_S` be any approximation of `M_S` with entries satisfying
`|M̂_S(i,j) − M_S(i,j)| ≤ ε_S` for all ports, and let `Φ` be the merge
(L5-A2-001). Then

1. **Additive propagation, per level.**
   `|Φ(M̂_A, M̂_B)(i,j) − Φ(M_A, M_B)(i,j)| ≤ ε_A + ε_B` for every output pair
   `(i,j)`. The merge uses exactly **one** entry of each operand, so the errors
   add and the number of ports does not enter.
2. **Additive propagation through a tree.** For a merge tree over blocks
   `B_1..B_k` in a fixed order, with depth-first (chain) or balanced shape, the
   output error is `≤ Σ_l ε_{B_l}` (sum of the leaf errors). Balanced and
   chain trees give the *same* worst-case bound; only the number of *levels*
   differs (a ρ-ary balanced tree has depth `⌈log_ρ k⌉`, a chain has `k − 1`).
   The bound is **multiplicative in nothing**: neither in the number of ports
   nor in the tree depth.
3. **Tightness at a single output entry.** There is a perturbation of the two
   operands with `|δ| = ε` attaining the error `ε_A + ε_B` at an output entry
   (`compute s5`: exact equality on the tight entry, admissible error ≤ 2 with
   ε = 1).
4. **The two-entry bound is not tight — it is what a one-entry restriction
   would suggest.** A bound `ε` stated only as "the entry the minimum selects
   is wrong by ε" is *not* sufficient, because the argmin may move: the correct
   statement is the *span form*
   `min_i [M̂_i + δ_i] − min_i [M_i + δ_i] ≤ max_i (M̂_i − M_i)^+`, since the
   incoming costs `δ_i` are fixed for the whole block. This is the cheapest
   correct bound: keep the entrywise bound and form the max of non-negative
   parts at the level of the *span*, after the incoming costs are known.
5. **What a 4-port state does NOT buy.** Trying to bound the *single-entry*
   restriction (S1) by evaluating the true optimum on 4-port states at the two
   vertices through which the multi-entry tour leaves a block fails: on
   X5-A2-004 the 4-port evaluation gives 13, the true S1 optimum is 16, and the
   tour optimum is 16 as well (cost 14 for the tour that is contiguous on `A`
   and double on `B`). The 4-port state is a *restriction*, and restricting is
   not an approximation with error — it is a different problem.

## Assumptions

Symmetric `C`; the error is entrywise absolute; the merge is the min-plus
product of L5-A2-001 with the *exact* cross distances `c` (approximating `c`
adds its own term `ε_c` per edge, hence `ε_A + ε_B + ε_c`).

## Derivation

**(1)** Each output value is `min_t (a_t + b_t)` over a finite family; for
each `t`, `a_t ∈ [M_A − ε_A, M_A + ε_A]` etc., so
`min_t (a_t + b_t) ∈ [min_t(M_A + M_B) − ε_A − ε_B, min_t(M_A + M_B) + ε_A + ε_B]`.
**(2)** Induct over the tree; at each internal node apply (1).
**(3)** Attainment by the standard min-plus adversarial argument; verified
numerically (`compute s5`).
**(4)** For fixed `δ_i`: `min_i(M̂_i + δ_i) ≤ min_i(M_i + ε + δ_i) = min_i(M_i + δ_i) + ε`,
and the increase cannot exceed `max_i (M̂_i − M_i)^+` if some entry is exact.
**(5)** See the witness numbers in X5-A2-004.

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a2.compute s5
```

| check | result |
|---|---|
| random ±ε perturbations vs bound `ε_A+ε_B` | no violation, 200 perturbations × 10 instances |
| tight entry attained (`ε = 1 + 1`) | gain of exactly 2 on the worst entry |

## Counterexamples

X5-A2-004 (the 4-port "cheapest correct bound" does not exist in the hoped
direction: restriction ≠ approximation).

## Status

proved 2026-12-03.

## Dependencies

`algebra.error_propagation_bruteforce`, `audit_repair.error_cost`.

## Implications

For the coarse solver the relevant error is *not* the interface error but the
restriction loss `F* − opt` (X5-A2-001). If an interface matrix is compressed
(e.g. kept only at the `r` cheapest ports), the total error is `Σ ε_l` — the
same for any tree shape, so **shapes should be chosen for DP state size, not for
error**.

## Open Questions

Low-rank min-plus compression of `M_S` (the BRIEF's harder question): what is
the cheapest correct bound when `M̂_S = min_r (u_r(i) + v_r(j))`? Conjecture:
the additive bound `ε_S` still holds with
`ε_S = max_{i,j} |min_r(u_r+v_r) − M_S|`, but computing it costs `p^2`;
see HANDOFF.
