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
   `compute s6` (**36 pairing values**, 4 ports, 12 instances `n = 6`) and
   `compute s8` (**60 pairing values**, 6 ports, 4 instances `n = 8`) —
   **96 values compared, 0 mismatches**; `selftest t5` adds the mixed case.
2. **(Closure lemma.)** For `|P| = 4` the state space
   `𝒮 = {(T, Γ)}` has **10** elements
   (`T = ∅`: 3 pairings; `|T| = 2`: 6 × 1 pairing; `|T| = 4`: 1), and it is
   **closed**: every
   state is a well-defined object computable from `S` alone. The 3-pairing
   state is **not** closed under the merge construction that produces
   free port pairs (below).
3. **(Defect lemma.)** Let `B`'s boundary carry 4 ports `y1, y2, z1, z2` and let
   a tour cross the boundary twice through the **same** pair `(y1,y2)`. The
   `B`-fragment is then `[y1 … z1]` and `[y2 … z2]`, whose value is

   ```
   FreePair = min { M_B(z1,z2) + c(y1,z1) + c(y2,z2),
                    M_B(z1,z2) + c(y1,z2) + c(y2,z1) }           (free form)
   ```

   whereas every pairing `Γ` of the four ports asserts degree 1 for **all** four
   ports, giving objects such as `M_B(y1,y2) + …`. In the free form the ports
   `y1, y2` have degree **0** in the fragment, and no `Γ` on the same port set
   encodes degree 0. Hence the 3-pairing state is not closed; the T-hull
   (`T = {y1,y2}`) is. Numerical values of the T-hull on a 6-node example are in
   the Evidence table; the state universe question (which keys exist) is
   answered exactly there.
4. **(Structure lemma for `T`.)** If a port `x` is interior (`x ∈ T`) and its
   two neighbours in the fragment are both *inside* `S`, then those neighbours
   are non-ports, i.e. `x` lies in a **simple closed path** (a cycle of `S`)
   entirely inside `S`; such cycles are vertex-disjoint from one another and
   from all open pieces. (Directly from the degree constraints and the fact
   that `S`'s vertices are used once.)
5. **(T-hull sizes.)** For `|P| = k`: `|𝒮| = 2 (k=2), 10 (k=4), 76 (k=6),
   764 (k=8)`.

## Assumptions

Symmetric `C`, no triangle inequality needed for (1)–(5); `|S|` small enough for
path-cover enumeration in the checks.

## Derivation

**(2)** Count: `|𝒮(k)| = Σ_{t ≡ k (2), 0 ≤ t ≤ k} C(k, t) · (k − t − 1)!!` with
`0!! = 1`, `(−1)!! = 1`.
`k = 2`: `C(2,0)·1!! + C(2,2)·(−1)!! = 1 + 1 = 2`.
`k = 4`: `3 + 6·1 + 1 = 10`.
`k = 6`: `C(6,0)·5!! + C(6,2)·3!! + C(6,4)·1!! + C(6,6) = 15 + 45 + 15 + 1 = 76`.
`k = 8`: `C(8,0)·7!! + C(8,2)·5!! + C(8,4)·3!! + C(8,6)·1!! + 1
= 105 + 28·15 + 70·3 + 28 + 1 = 105 + 420 + 210 + 28 + 1 = 764`.
(Verified by computation: `compute s7`.) ∎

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
  than `15`; the extra 61 are the states in which a subset of ports is interior
  (`T ≠ ∅`) and/or degenerate. This is the precise answer to "what does 6 ports
  require".
* Cost: a block-DP carrying the T-hull is
  `O(2^k k^2 · 76^2)` transitions per pair of adjacent blocks instead of
  `O(2^k k^2 · 4)`; still polynomial in `k` for fixed port number.

## Open Questions

Does the T-hull suffice for *tours* (error bound 0)? Is `X5-A2-004` the
smallest failure of the 4-port state? (HANDOFF).
