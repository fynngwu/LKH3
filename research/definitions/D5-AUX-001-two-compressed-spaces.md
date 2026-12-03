# D5-AUX-001 — Two compressed spaces for a path-block partition, and their exact solvers

- **Type:** Definition + Lemma (with a verified witness separating the two)
- **Route:** AUX (Lead); the separating witness is due to the independent audit
  [AUD-V-5-001](../audits/AUD-V-5-001-round5-opening-cases.md), finding 12
- **Owner:** lead
- **Date:** 2026-12-03 (Round 5)
- **Status:** proved (definitions + equivalence + witness, all recomputed)
- **Strength:** proved
- **Provenance:** [REDISCOVERED] the two-port contraction is standard; the point
  here is that the *free-internal-order* space is a strictly different object
  with a different exact solver, and that mixing them is an error the programme
  actually made
- **Review:** the separating witness was produced and independently verified by
  A10; the repair (interface composition) was verified by the Lead
- **Dependencies:** [T5-AUX-001](T5-AUX-001-grid-chain-lock-safety-product.md)
  (product testbed), `tsp/mathtools/coarsen.py`

## Research question

When a tour is compressed by contracting path blocks into supernodes, **which
freedom is actually removed**, what is the loss, and what exactly solves the
compressed problem? The round's Q2 asks for a block representation that keeps
the connection information; the answer differs for the two natural readings, and
the difference decides what a "coarse move" can be.

## Definition

Fix an instance `(C, n)`, a partition of the vertices into blocks `B_1..B_k`, and
the incumbent tour `T` restricted to each block (a spanning path `P_i`).

- **(S1) fixed-internal-path space** `Σ1(P_1..P_k) = {tours S : P_i ⊆ S for all i}`
  — equivalently (see the lemma) the tours that traverse each `B_i` contiguously
  *in the given order*. Free choices: block order and the direction of each `P_i`.
- **(S2) free-internal contiguous space** `Σ2(B_1..B_k) = {tours S : each B_i
  occupies a contiguous run of S}`. Free choices: block order, internal order,
  direction.

`Σ1 ⊆ Σ2`, and the *compression loss* of the scheme is
`min_{S∈Σj} c(S) − opt(C)` for `j = 1` or `2`.

## Lemma 1 (contiguity ⇔ spanning-path membership)

A tour visits `S ⊆ V` contiguously **iff** it contains some spanning path of `S`
as an edge set. Proof: (⇐) interior vertices of that path already have degree 2,
so no external edge exists; the two path ends take one external edge each.
(⇒) the tour restricted to `S` is a spanning path. The statement is vacuous for
`|S| = 1` (both sides trivial) and for `|S| = n`.

## Lemma 2 (S1 is a union of locked classes and is solved exactly by the ports DP)

`Σ1 = Ω(P_1 ∪ … ∪ P_k)` up to the `2^{k-1}` direction classes, where
`Ω(F) = {tours containing F}`. Hence `min_{S∈Σ1} c(S) = min over direction
classes of the locked minimum`, which is what `coarsen.solve_ports` /
`coarsen.locked_min_ports` compute. Restoration is the identity, so there is no
decompression error *for S1*; the only loss is the compression loss.

## Lemma 3 (S2 needs the interface matrix, and the two-port DP does not solve it)

For `k = 2` with block order fixed at `B_1` then `B_2`,
`min_{S∈Σ2, order (1,2)} c(S) = min_{a1,a2∈B_1, b1,b2∈B_2, a1≠a2, b1≠b2}
[M_{B_1}(a1,a2) + c(a2,b1) + M_{B_2}(b1,b2) + c(b2,a1)]`,
where `M_B(i,j)` is the cheapest Hamiltonian path of `B` from `i` to `j`
(`coarsen.interface_matrix`). The two-port DP replaces `M_B(i,j)` by the single
value belonging to the *given* internal path, hence it may return a strictly
larger value. For general `k` the exact object is the cyclic min-plus composition of interface
matrices, solvable by a subset DP over blocks with state
`(visited blocks, current block, entry port, exit port, first block's entrance
port)`, not by `solve_ports`. **Correction (2026-12-03, route A2,
`T5-A2-001`):** the first block's entrance port must be in the state as well,
because the closing edge returns to that port; without it the DP is wrong. A2
verified the corrected DP against brute force on 30/30 instances, `k <= 4`,
`n = 5–8`. (Note: for `k = 2` the formula above is already complete — a cyclic
order of two blocks is the same as its reverse — so no first-port state is
needed there.)

## The separating witness (all values recomputed)

```
C =  0   5   1  13  12   8
     5   0   4  14  13   9
     1   4   0  12  11   7
    13  14  12   0   7   5
    12  13  11   7   0  10
     8   9   7   5  10   0
```
blocks `{0,1,2}`, `{3,4,5}`; `opt(C) = 38`.

| object | value |
|---|---|
| tour `0-1-4-3-5-2` (contiguous on both blocks) | **38** |
| true `min Σ2` by enumeration of all contiguous tours | **38** |
| `solve_ports` (space S1, given internal orders `0-1-2`, `3-4-5`) | 46 |
| interface composition `min M_A(a1,a2)+c(a2,b1)+M_B(b1,b2)+c(b2,a1)` | **38** (at `(0,1,4,5)`, `M_A(0,1)=5`, `M_B(4,5)=12`, `c(1,4)=13`, `c(5,0)=8`) |
| unrestricted optimum `opt_ports` | 38 |

So `Σ1 ≠ Σ2` at `k = 2`, `|B| = 3`: the two-port DP misses an 8-unit
improvement that lives in its own *intended* feasible set if that set is
mis-stated as `Σ2`.

## Why a size-2 test cannot see this

A block of size 2 has exactly one internal Hamiltonian path, so `Σ1 = Σ2`
whenever every block has size ≤ 2. Every one of the round's early fixtures used
blocks of size 2 (the 1-D merge, the `n=6` selftest), so they had **zero**
discriminating power for this question. This is an instance of the repository
rule "a selftest drawn from the same belief as the code is not a test": the
fixture must contain a block of size ≥ 3.

## Scope and consequences

- Both spaces are legitimate *targets*; the error is to solve one and claim the
  other. A3's loss tables must state which space they use; A9's prototype must
  choose deliberately (S2 dominates in quality at equal `k` but its state is an
  interface matrix, not a scalar).
- The "no decompression error" statement is correct **only** for S1.
- Lemma 3 shows the interface matrix of A2 is not an approximation tool: it is
  the *exact* carrier of the free-internal-order space, which is precisely Q2's
  question.
- Nothing here says a coarse move beats a fine k-opt move: for a fixed block
  order the S1 move set is *contained* in the original move set, as Round-5's
  A5 brief warns.

## Measured: how much does the free internal order buy? (`k = 3`, n = 9)

`.venv/bin/python -m tsp.routes.r5_aux.space_gap` — one **fixed, tour-independent**
partition (three blocks of consecutive vertex indices), three instance families,
four instances each, `opt` exact by the ports DP. `Σ1(optT)` / `Σ1(2optT)` are S1
with the internal orders induced by the optimal tour and by a 2-opt-descent
incumbent respectively; `Σ2` ignores the internal order.

| family | `loss Σ1(optT)` | `loss Σ1(2optT)` | `loss Σ2` |
|---|---|---|---|
| L1 | 142, 266, 172, 106 | 142, 198, 204, 46 | 142, 128, 172, 24 |
| clustered | 4, 0, 2, 4 | 4, 0, 4, 2 | 2, 0, 0, 0 |
| exact Euclidean | 116, 182, 162, 155 | 116, 182, 162, 52 | 116, 98, 133, 44 |
| mean over 12 | 109.3 | 92.7 | **71.6** |

Three facts, all exact:

1. **The partition dominates the loss.** On geometrically coherent partitions
   (the clustered family) compression costs 0–4 units; on an arbitrary index
   partition of the same size it costs 100–266. No algebraic refinement of the
   loss model can compensate for a bad partition — the decision that matters is
   *which blocks*, not how cleverly they are composed.
2. **Free internal order is worth roughly a quarter of the loss** (`92.7 → 71.6`
   mean, i.e. S2 recovers ≈ 23 % of what S1 loses, never less: `Σ2 ≤ Σ1` held in
   all 12 cells, as it must).
3. **The optimal tour's own internal order is not the best S1 order.** Row 2 of
   L1: `Σ1(optT) = 640` but `Σ1(2optT) = 572` — using the *optimal* tour's induced
   paths gives a worse compressed optimum than using a mere 2-opt tour's. So
   "compress along the best tour you know" is not a sound design rule.

## Next concrete action

Repeat the table at `k = 3..5` with *candidate* partitions chosen from geometry
(bottleneck/backbone rules) rather than vertex index, and check whether the
`Σ1 → Σ2` gain shrinks when the partition is coherent; if it does, A9 can afford
S1 (scalar state) on good partitions and needs the interface matrix only for the
loss bound.
