# T5-A6-001 — Exact correspondence between the contracted common part and the locked tour space

- **Type:** Theorem
- **Route:** A6
- **Owner:** A6 (Round 5)
- **Date:** 2026-12-03
- **Status:** proved (proof-sketch verified by exhaustive machine check at n <= 8)
- **Strength:** proved
- **Provenance:** [REDISCOVERED]
- **Review:** unreviewed
- **Dependencies:** A6 BRIEF task 2, E5-A6-001, X5-A6-001; `tsp/mathtools/coarsen.py` (independent oracle)

## Statement

Let `C` be a symmetric cost matrix on `n` labelled vertices, `T` and `S` two
tours, `F = T ∩ S` their common edge set, `P_1, ..., P_m` the maximal paths of
the graph `(V, F)`, and `V_0` the vertices meeting no edge of `F`.  Put
`k = m + |V_0|` and call each `P_i` a *two-port object* (entry at one endpoint,
exit at the other, internal cost fixed) and each `v ∈ V_0` a *single-port
object*.

1. **(C1, exact correspondence.)** Every tour `R` with `F ⊆ R` visits each
   `P_i` contiguously and enters/leaves it at its two endpoints, and visits
   each `v ∈ V_0` as a singleton.  Conversely every cyclic order of the `k`
   objects together with a choice of traversal direction per object yields a
   tour containing `F`.  The two maps are inverse.  Therefore

   ```
   { R : R tour, F ⊆ R }  ≅  { cyclic port-consistent orders of k objects }
   ```

   and `min{c(R) : F ⊆ R}` is computed exactly by a subset DP over object
   sets in `O(2^k k^2)` time and `O(2^k k)` memory.  **There is no
   decompression error**: restoring the path orders is the identity on tours.

2. **(C2, what is lost.)** The correspondence is with `Omega(F)`, not with all
   tours.  A tour that uses an edge outside `F` at a vertex already saturated
   by `F`, or that visits some `P_i` non-contiguously, lies outside the model.
   The model is a *certified sub-neighbourhood*: its optimum is an upper bound
   on the true optimum, valid only inside `Omega(F)`.

3. **(C3, sharpness.)** `Omega(F)` need not contain the optimum, already at
   `n = 4` (X5-A6-001): there `opt = 8 < min{c(R) : F ⊆ R} = 10`.

## Assumptions

Symmetric costs used as given (no metric assumption is needed for C1/C2; C3's
witness is a strict metric).  `n >= 3`; ties allowed (the DP returns a value,
not a unique tour); `F` may be empty (`k = n`, the whole TSP) or a full tour
(`k = 1`, infeasible).

## Motivation

This is the Q4 question of the round: does contracting the agreement between
two tours turn a multi-structure exchange into a small exact problem?  C1
says yes *inside* the agreement; C2 and C3 say the agreement can exclude the
optimum.

## Derivation

**C1.** (⇐-direction.) Let `R` be a tour with `F ⊆ R`.  Suppose `R` visits a
vertex `v` interior to some `P_i` (i.e. `v` has two `F`-neighbours on `P_i`)
and also uses an edge `e ∉ F` at `v`.  Then `v` has degree >= 3 in `R`,
contradiction.  Hence every interior vertex of every `P_i` has exactly its two
`F`-edges in `R`, and the path `P_i` appears in `R` as a contiguous segment
with its two endpoints free to connect outward.  Vertices of `V_0` have no
`F`-edge and appear as singletons.  Restricting `R` to `F` and adding the
`k` connecting positions gives a cyclic port-consistent order.

(⇒-direction.) Given an order and directions, traversing each path in its
direction and connecting consecutive objects, then closing, gives a
degree-2 connected spanning edge set, i.e. a tour `R`; it contains all `F`
edges by construction.  The two constructions are inverse because an
`F`-maximal decomposition is unique (the maximal paths of `F` are unique).

Exactness of the DP: the DP enumerates exactly the cyclic port-consistent
orders (object 0 fixed to remove rotational over-counting; both ports of
object 0 enumerated to preserve the two directions), so its minimum equals
`min{c(R) : F ⊆ R}`.

**C2.** Immediate from the proof of C1: a tour violating contiguity has a
vertex of degree >= 3 at an `F`-saturated vertex.

**C3.** See X5-A6-001 for the `n = 4` witness and the strict-metric variant.

## Evidence

```
.venv/bin/python tsp/routes/r5_a6/contract.py
```

`selftest checks passed: 7`, including:
* K8 fixture: `k = 4` objects (the four common edges `12,34,56,07`), locked
  optimum 104 == enumeration 104 == ports brute force 104;
* random tour pairs on n = 6..8 (~400 pairs): port DP optimum == enumeration
  optimum == block-order brute force for `k <= 6`;
* **count bijection**: for n = 6..7 the set of tours containing `F` equals the
  set of canonical tours produced by all block orders x directions (exact set
  equality, not just equal counts).

Cross-check against the Lead's instrument (`tsp.mathtools.coarsen`, imported,
not edited): `coarsen.locked_min_ports` and the A6 port DP agree on every
fixture object count.

## Counterexamples

C3 / X5-A6-001: `n = 4`, `c01 = c23 = 3`, others 2 (strict metric);
`T = 0123`, `S = 0132`, `F = {01,23}`; `Omega(F) = {T,S}` at 10; `0213` costs 8.

## Status

proved (2026-12-03).  The correspondence is a bijection argued in full above
and machine-checked exhaustively at n <= 8 over random tour pairs.  It is
[AUD-V] pending.

## Dependencies

L5-A3-001-style path-block contiguity ("a tour visits S contiguously iff it
contains a spanning path of S") is the same lemma applied to `F`'s paths;
`tsp/mathtools/coarsen.py` `locked_min_ports` is the same algorithm.

## Implications

* The AO (agreement-of-optima) subproblem is solvable exactly in `O(2^k k^2)`,
  `k` = number of common segments + uncovered vertices.
* For a mature pair `(T, S)` with a large agreement, `k` is small: measured on
  the K8 fixture `k = 4` and on the census instances `k` = number of common
  segments (not measured here; see HANDOFF).
* **Novelty boundary.** This is the same object as `locked_min_ports` in the
  Lead's instrument and as LKH's *tour locking* idea; it is also the "route
  with fixed subpaths" special case of the path-block DP.  The ports DP is not
  novel.  What C2/C3 add is the *scope statement*: LKH's `PatchCycles`
  (`vendor/lkh3-official/SRC/PatchCycles.c`) deliberately extends the active
  alternating path across *any* candidate edge rather than staying inside a
  locked agreement, so it is not restricted to `Omega(F)` — it can and does
  break common segments.  The contracted model therefore does not subsume
  PatchCycles; it is the exact inner problem, and C3 shows the inner problem
  alone is insufficient.

## Open Questions

`k` = number of common segments for real LKH-vs-optimum pairs at n <= 16 —
the largest exact `k` reachable within the 2.2 s ports-DP budget.

## Review Notes

(unreviewed)
