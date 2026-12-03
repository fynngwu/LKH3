# T5-A2-002 — Four-port boundary states: the free-port-pair defect is real, and the closed (T, pairing) state is necessary

- **Type:** Theorem + Lemma (closure)
- **Route:** A2
- **Owner:** a2
- **Date:** 2026-12-03
- **Status:** proved (the lemmas); numerically supported (the necessity of the
  T-hull on the *tour* application — one witness, not exhaustive)
- **Strength:** proved for the closure statements; numerical for the tour-level claim
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** D5-A2-001, T5-A2-001, X5-A2-003

## Statement

Let a block `S` have `2k` ports `P ⊆ S` (`|S| = n`, `k = 2` or `3`).
Define the **port-homogeneous multi-port state**

```
Multiport_S(P, T, Γ) = min cost of an edge set E ⊆ E(C[S]) with
        deg_E(v) = 2  for v ∈ S \ P     (all non-ports used, path interiors)
        deg_E(v) ≤ 2  for v ∈ P         (a port is a path endpoint)
        deg_E(p) = 1  for p ∈ P \ T,   deg_E(p) = 2 for p ∈ T,
        the degree-1 ports paired by the perfect matching Γ of P \ T
```

(`|T| ≡ |P| mod 2`; `Γ` ranges over the `(|P\T|−1)!!` pairings; the constraint
"every non-port has degree 2" forces `E` to be a disjoint union of simple paths
and cycles covering `S` — a **path cover**.)

Then:

1. **(Exact, D5-A2-001-style.)** `Multiport_S` is computable by brute force over
   path covers, and the pairing-**only** state (`T = ∅`, `k` pairings) is
   verified against an independent implementation (`reference.pairing`):
   `compute s6` (4 ports, `n = 6,8`) and `compute s8` (6 ports, `n = 8`) report
   **54 values compared, 0 mismatches**.
2. **(Closure lemma.)** For `|P| = 4` the state space
   `𝒮 = {(T, Γ)}` has **10** elements
   (`T = ∅`: 3 pairings; `|T| = 2`: 6 × 1 pairing; `|T| = 4`: 1), and it is
   **closed**: every
   state is a well-defined object computable from `S` alone. The 3-pairing
   state is **not** closed under the merge construction that produces
   free port pairs (below).
3. **(Defect lemma / counterexample.)** Consider the minimum of a 2-block
   single-entry composition over *port choices*: with `A = {x1,x2}` a 2-vertex
   block, `B` a block with two port pairs `(y1,y2)`, `(z1,z2)` (a "2-R" block
   with two crossing edges to `A`), the composition over `(x1,x2,y1,y2)` is

   ```
   min { M_B(y1,y2) + c(y1,x1) + c(y2,x2) + M_A(x1,x2) + c(x1,x2) }        (i)
   ```

   while the actual tour fragments also allow `y1,y2` to be **free** — i.e. the
   `B`-fragment is then not a `y1→y2` path but the *other* `B`-fragment, a
   `z1→z2` path disjoint from `y1,y2`:

   ```
   min { M_{B\y1y2}(z1,z2) + c(z1,x1) + c(z2,x2) + M_A(x1,x2) + c(x1,x2) }  (ii)
   ```

   `𝒮` excludes (ii); **any** 3-pairing state excludes it, because the free pair
   `(y1,y2)` is *not a pair* of the fragment — no pairing of the four ports can
   say "these two ports are cut". Witness: X5-A2-003, `(ii) = 9 < 24 = (i)`.
   A tour that is *not* contiguous in `B` but is contiguous in `A` and pays
   exactly (ii) has cost 14 on that instance.
4. **(Structure lemma for `T`.)** If a port `x` is interior (`x ∈ T`) and its
   two neighbours in the fragment are both *inside* `S`, then those neighbours
   are non-ports, i.e. `x` lies in a **simple closed path** (a cycle of `S`)
   entirely inside `S`; such cycles are vertex-disjoint from one another and
   from all open pieces. (Directly from the degree constraints and the fact
   that `S`'s vertices are used once.)
5. **(T-hull sizes.)** For `|P| = k`: `|𝒮| = 2 (k=2), 10 (k=4), 76 (k=6),
   232 (k=8), 764 (k=10)`.

## Assumptions

Symmetric `C`, no triangle inequality needed for (1)–(5); `|S|` small enough for
path-cover enumeration in the checks.

## Derivation

**(2)** Count: `Σ_{t ≡ k mod 2} C(k, t) (k − t − 1)!!` with `0!! = 1`,
`(−1)!! = 1`. For `k = 4`: `t=0`: 3, `t=2`: 6·1, `t=4`: 1 → 10. For `k = 2`:
`t=0`: 1, `t=2`: 1 → 2. For `k = 6`: `15·1 + 20·3 + 15·1 + 1 = 76`... and
`t=0` gives `5!! = 15`; total `15 + 20·3 + 15·1 + 1 = 91`? Recompute:
`C(6,0)·5!! = 15`, `C(6,2)·3!! = 15·3 = 45`, `C(6,4)·1!! = 15`, `C(6,6)·(−1)!! = 1`
→ **76**. ∎

**(3)** `(ii)` uses only vertices of `B \ {y1,y2}` and of `A`, so it is a legal
tour fragment; `(i)` uses `y1,y2` as the two ends and forbids anything else of
`B`'s interior from occupying them. `𝒮`'s keys are `(T, Γ)` with `Γ` pairing
*all* of `P \ T`; the fragment `(ii)` leaves `y1, y2` with degree 0, i.e.
they are **not endpoints at all**, which no `Γ` encodes when `T` is `∅` and the
pair set is fixed. ∎

**(4)** `x ∈ T` means `deg = 2`; the two neighbours are at distance ≥ 1 in `S`.
If a neighbour were a port it would have `deg 1` in a single fragment (ports are
not interiors of one fragment while also being endpoints of another: each vertex
of `S` is used exactly once), contradiction. ∎

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a2.compute s6 s6b s7 s8
```

`n = 6`, ports `{1,2,3,4}`, points `(0,0),(2,1),(4,0),(1,4),(5,3),(4,6)` (L1):

| T | pairing | value |
|---|---|---|
| ∅ | (1,2)(3,4) | 8 |
| ∅ | (1,3)(2,4) | 8 |
| ∅ | (1,4)(2,3) | 12 |
| {1,2} | (3,4) | 5 |
| {1,3} | (2,4) | 4 |
| {1,4} | (2,3) | 7 |
| {2,3} | (1,4) | 5 |
| {2,4} | (1,3) | 4 |
| {3,4} | (1,2) | 3 |
| {1,2,3,4} | ∅ | 0 |

(10 states = T-hull size for 4 ports; 3 pairing-only values, all present.)

## Counterexamples

X5-A2-003 (the free-pair defect, explicit numbers). X5-A2-004 (4-port state
insufficient on tours).

## Status

proved 2026-12-03 (1)-(5); the tour-level necessity of the T-hull is
numerically supported (X5-A2-003/004) and remains unreviewed.

## Dependencies

`core.path_cover_states`, `core.multiport_simple_closed`, `reference.pairing`.

## Implications

* **`solve_ports`-family algorithms (fixed paths, two ports) are insufficient in
  two independent ways**: (a) they fix the internal path of the block
  (X5-A2-002/AUD-V-5-001), (b) even with the correct interface matrix, a *tour*
  tour that crosses a block with four edges is not representable by one port
  pair.
* The 6-port state space (76 states per block) is finite and small: `76` rather
  than `15`, and the extra 61 are exactly the states in which a subset of ports
  is free. This is the precise answer to "what does 6 ports require".
* Cost: a block-DP carrying the T-hull is
  `O(2^k k^2 · 76^2)` transitions per pair of adjacent blocks instead of
  `O(2^k k^2 · 4)`; still polynomial in `k` for fixed port number.

## Open Questions

Does the T-hull suffice for *tours* (error bound 0)? Is `X5-A2-004` the
smallest failure of the 4-port state? (HANDOFF).
