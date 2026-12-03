# ALG5-A6-001 — Parameterised exact search: k = modified segments, w = dependency treewidth

- **Type:** Algorithm
- **Route:** A6
- **Owner:** A6 (Round 5)
- **Date:** 2026-12-03
- **Status:** tested (validated on the K8 fixture and against exhaustive enumeration)
- **Strength:** numerical (complexity claims proved; constants measured)
- **Provenance:** [REDISCOVERED]
- **Review:** unreviewed
- **Dependencies:** T5-A6-001, E5-A6-001, X5-A6-001, `tsp/mathtools/coarsen.py`

## Statement

Three exact procedures over the alternating structure of a two-tour
difference, with the search dimension expressed in the BRIEF's parameters.

**A. Contraction search in `k` = number of active segments/objects.**
Given `T` and a candidate `S`, `F = T ∩ S` gives `k` two-port / single-port
objects; the exact best tour containing `F` is the ports subset DP

```
time   O(2^k · k^2)      memory O(2^k · k)
```

and restoration is the identity (T5-A6-001).

**B. Support-restricted `k`-opt brute force (oracle, not the FPT step).**
Given a declared added-edge support `A` with `|A| = a` and a limit `k_max`,
enumerate `Ac ⊆ A` (`C(a,k)` sets) x `R ⊆ T` (`C(n,k)` sets), test
2-regularity + connectivity in `O(n)`; complexity `O(Σ_k C(a,k) C(n,k) n)`.
Used only to certify that no support move below a threshold exists.

**C. Treewidth-parameterised assembly in `w`.**
Take the alternating cycles `Q_1..Q_m` of `T △ U` under a transition system
and the dependency graph `G_dep` (adjacent = share a union vertex).
Then:
* Every **union of connected components of `G_dep` is a closed cycle set**,
  so it is a legal edge exchange with gain = the sum of its cycles' gains;
  consequently the best union of *positive* component gains is exact for the
  disconnected case, in `O(m + n)`.
* For the general case a join-tree DP over a tree decomposition of width `w`
  carries one port state per shared vertex per bag: `O(3^w · poly(m))` time.
  Only the disconnected special case is implemented and measured here; the
  general case is stated, not claimed.

**Honest constants** (measured, `.venv/bin/python tsp/routes/r5_a6/psearch.py`):

| k (objects) | 4 | 6 | 8 | 10 | 12 |
|---|---|---|---|---|---|
| port DP seconds | <0.0001 | 0.0002 | 0.0014 | 0.0102 | ~0.06 |

Scaling is ≈ `2^k · k^2` with a Python factor ≈ 1e-6 s per DP transition; the
practical budget is `k <= 12` in ~0.1 s, `k <= 16` in ~2.2 s (Lead's
instrument figure).

## Assumptions

Symmetric costs as given; n <= 16 for the ports DP; the transition system of
`T △ U` exists (no degree-4 imbalance).  Gains use the "removed − added"
convention.

## Motivation

Q4: can contraction + interface state turn a multi-structure exchange into a
low-dimensional exact search?  Parameters `k` and `w` are exactly the
dimensions that would make that true.

## Derivation

A. Direct from T5-A6-001.

B. A k-opt move is `T △ (R ∪ Ac)` with `|R| = |Ac| = k`; enumerating both and
testing feasibility is exhaustive by definition.

C. **Closedness lemma.** A union of alternating cycles is a 2-regular edge set
(degrees 2 at every touched vertex *within* the union), so `T △ (union)` is
2-regular; it is a tour iff connected, which holds when the union is *all*
cycles of a component of `G_dep` (by definition of the dependency graph as the
intersection graph, no edge leaves the component).  Gains therefore add over
components.

**Treewidth DP (stated).** With a tree decomposition `(X_t)` of `G_dep`, a DP
state per bag is the assignment of "which shared vertices are matched" — at
most `2^{w+1}` states per bag; transitions are bag-local, so
`O(3^w · poly(m))` overall.  In the implemented special case `w` splits into
components and the DP degenerates to per-component sums.

## Evidence

```
.venv/bin/python tsp/routes/r5_a6/psearch.py
```

`checks passed: 16`, including
* **K8 fixture:** support `A = S \ T` (`a = 4`); `k = 4` search finds cost
  104 with exactly **1** feasible move (the joint flip); at `k = 3` the best
  is **115** (4 feasible moves) — the one-trail gap reproduced by search;
* unrestricted 4-opt from `T` also reaches 104;
* `k`-opt from `T` for all `k` equals the exhaustive optimum at n = 6;
* K8 gains: `P` and `Q` each **+2** (cost-improving but infeasible alone);
  exhaustive closed-set search over cycle subsets gives **+4** (both cycles);
* port DP honest constants as tabulated.

Exhaustive-vs-DP validation is also in `contract.py` (7 checks) and the
instrument cross-check `coarsen.locked_min_ports`.

## Counterexamples

X5-A6-001: the `k`-parameterised contraction search is exact only over
`Omega(T ∩ S)`; on a `K_4` strict metric it returns 10 where 8 is achievable.

## Status

tested (2026-12-03).  Complexity claims are proved for the ports DP and the
disconnected assembly; the general treewidth DP is *not* implemented, so its
constant is not claimed.

## Dependencies

T5-A6-001 (A), the standard k-opt normal form (B), the intersection-graph view
of EAX/LK patching (C).

## Implications

**Novelty boundary.**
* **Ports DP (A):** identical to `coarsen.locked_min_ports` (Lead, this round)
  and to path-block DP; *not* novel.  LKH's `PatchCycles` does not do this —
  it patches with *any* alternating cycle, i.e. it is a superset that trades
  exactness of the agreement for reach.
* **(B):** a plain brute force; DR-FUSION-001's branch-and-bound covers the
  same search with a bound, so (B) is only useful as an oracle.
* **(C):** EAX already assembles one *or several* AB cycles per child
  (`tsp/baselines/eax/src/cross.cpp`, `fNumOfAppliedCycle` /
  `changeSol` loop), so *multi-cycle assembly is prior art*.  EAX's selection
  is greedy/sampled (`searchEset`, "Single-AB"/"Block2") and it patches the
  resulting sub-tours with cheap greedy edge selection
  (`makeCompleteSol`), not by a decomposition-exact DP.  What is not reached
  by EAX or LKH: **the exact per-component optimum driven by the treewidth of
  the dependency graph**, and any *certificate* that a componentwise assembly
  is optimal.  LKH's `PatchCycles` has a recursive `M`-cycle limit
  (`PatchingC`) and a patchwork budget but no dependency-graph notion at all;
  `Gain23` only patches two cycles.
* Also not reached by either: the exact *k* = number of *modified segments*
  as a FPT parameter of the whole exchange (both restrict by candidate sets
  and breadth limits instead).

## Open Questions

Implement the `w`-DP and measure `w` on the census instances (E5-A6-002
measures `w <= 1` there, so the DP would be trivial — the interesting regime
is pairs at larger `n`).

## Review Notes

(unreviewed)
