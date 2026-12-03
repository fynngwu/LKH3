# L5-A3-002 — Monotonicity of locking, with exact equality conditions

- **Type:** Lemma
- **Route:** A3
- **Owner:** a3b (A3 route lab, Round 5, second launch)
- **Date:** 2026-12-03
- **Status:** proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED] (trivial order theory; the value is in the exact equality conditions and in the correction of the "loss is monotone in the number of blocks" intuition — see X5-A3-001)
- **Review:** unreviewed
- **Dependencies:** L5-A3-001

## Statement

Let `omega(F) = {tours T : F ⊆ E(T)}` and `L(F) = min{c(T) : T ∈ omega(F)}`,
`L(F) = +∞` if `omega(F) = ∅`. Then for lock sets `F ⊆ G` (edges):

1. **(nested feasible sets)** `omega(G) ⊆ omega(F)`.
2. **(monotone value)** `L(G) ≥ L(F)`.
3. **(strictness criterion)** `L(G) > L(F)` **iff** every `F`-optimal tour is
   incompatible with `G`, i.e. `∀T ∈ argmin_{omega(F)} c`, `G ⊄ E(T)`.
   Equivalently: `L(G) = L(F)` iff **some** `F`-optimal tour already contains
   `G` (`∃T ∈ argmin c` with `G ⊆ E(T)`).
4. **(equality at the end of a chain)** For a nested chain
   `F_0 ⊆ F_1 ⊆ … ⊆ F_m`, `L(F_0) = L(F_m)` iff there is a single
   `F_0`-optimal tour containing `F_m` — equality can be "lost and regained" in
   the sense that intermediate `L(F_i)` may be strictly larger than both ends
   only if no `F_0`-optimal tour contains `F_m`. (So `L` restricted to a chain is
   non-decreasing and each strict increase is *witnessed* by a tour.)

5. **(block compression corollary)** For P-contiguous space S2 the loss
   `loss(P) = opt(S2) − opt` is **not** monotone in the set of blocks in either
   direction: refining a partition (more blocks) can increase or decrease the
   loss, and coarsening can do either. The only monotone object is the *locked*
   value for a fixed set of locked edges. Counterexample: X5-A3-001.

6. **(equality condition for a single added block lock)** In S1, with `F` the
   frozen internal paths and `g` an extra locked edge inside a block: equality
   `L(F ∪ {g}) = L(F)` holds iff some optimal tour of `omega(F)` contains `g`.
   In particular if the incumbent linearization of a block is already the
   cheapest internal path *and* the ports are the incumbent's, adding `g` is
   free exactly when an optimum already uses it.

## Assumptions

Symmetry of `C` is not needed for 1–3 (they are statements about the feasible
set and a fixed cost function). Item 5's counterexample is an exact-integer
metric; item 3's "iff" needs `omega(F) ≠ ∅`.

## Motivation

The collapse/split scheme refreezes blocks. If locking were monotone in the
number of blocks, a greedy "add locks cheapest-first" rule would be safe. Item 5
says it is not, and item 3 gives the *only* correct equality test — which is
cheap (one locked optimum plus checking whether the incumbent is optimal).

## Derivation

1. Immediate (`F ⊆ G` and `T ⊇ G ⟹ T ⊇ F`).
2. `omega(G) ⊆ omega(F)` and both minima exist ⇒ `min` over a smaller set is
   larger. For empty sets `+∞` dominates.
3. Let `T*` be an `F`-optimal tour. If `G ⊆ E(T*)` then `T* ∈ omega(G)` and
   `L(G) ≤ c(T*) = L(F)`, and by 2 `L(G) = L(F)`. Conversely if **every**
   `F`-optimal tour fails to contain `G`, then no `F`-optimal tour is in
   `omega(G)`; take any `G`-feasible tour `T` — if `c(T) = L(F)` it would be an
   `F`-optimal tour containing `G`, contradiction; so `c(T) > L(F)` for all
   `T ∈ omega(G)`, i.e. `L(G) > L(F)`. ∎
4. `L(F_0) = L(F_m)` with `F_m ⊆ … ⊆ F_0`-superset chain: by 3 applied to the
   pair `(F_0, F_m)`, equality holds iff some `F_0`-optimal tour contains `F_m`.
   Intermediate values are bounded below by `L(F_0)` and above by `L(F_m)`.
5. See X5-A3-001 for the two witnesses (one where splitting increases the S2
   loss, one where it decreases it).
6. Instance of 3.

## Evidence

Regenerating command:

```
cd /home/wufy/projects/LKH3 && PYTHONPATH=. .venv/bin/python -u -m tsp.routes.r5_a3.run_all E
```

`a3exp.cellE` enumerates, on n = 6..7 instances (L1 and exact Euclidean,
alternating), every pair `(F, G = F ∪ {g})` with `F` a subset of a fixed
6-edge universe and `g ∉ F`, and checks all four claims exhaustively:

| check | how |
|---|---|
| nested feasible sets | `{E(T) : T ∈ omega(G)} ⊆ {E(T) : T ∈ omega(F)}` for every pair |
| monotone value | `L(G) ≥ L(F)` with `+∞` for infeasible sets |
| strictness witness | if `L(G) > L(F)`, at least one `F`-optimal tour misses `g` |
| equality witness | if `L(G) = L(F)`, at least one `F`-optimal tour contains `g` |

The counts printed by `cellE` (`pairs`, `nested`, `monotone`, `growth`,
`equal`, `growth_witnessed`, `equality_witnessed`, `violations`) are quoted in
`REPORT.md` §4 next to this command.

## Counterexamples

Item 5 is *refuted as stated for S2 loss* — see X5-A3-001. Nothing refutes
items 1–4.

## Status

Items 1–4, 6: proved (elementary) and exhaustively checked numerically.
Item 5: refuted by X5-A3-001 (non-monotone in the number of blocks).

## Implications

- A greedy "add the cheapest lock first" rule cannot be justified by
  monotonicity of the *loss*; it needs the extra-payoff test of L5-A3-002 (3).
- The practical equality test is: `locked_min_ports(C, F ∪ {g}) ==
  locked_min_ports(C, F)` — exact for n ≤ 16, and it automatically decides
  whether the incumbent survives.

## Open Questions

1. Is `loss(P)` monotone along a *refinement chain of a fixed optimum's own
   partitioning* (the partitioning induced by cutting the optimal tour into
   runs)? This is the only monotonicity that would matter for a desirable
   algorithm; it is not settled.

## Review Notes

Unreviewed.
