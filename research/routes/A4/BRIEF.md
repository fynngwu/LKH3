# A4 BRIEF — Adaptive refinement and optimality-error localisation

**Question (Q3 for the dual side):** given only the incumbent `T` and a
Held–Karp / 1-tree lower bound `L(π)`, which region deserves more degrees of
freedom?

**Mandatory next steps**
1. Prove the **forced-edge certificate** precisely: if a valid full-graph lower
   bound computed with edge `e` excluded satisfies `L_without(e) > c(T)`, then
   every strictly better tour contains `e`; hence `e` is safe to lock when the
   goal is "find something strictly better than `T`". State the exact
   quantifier, the rounding convention, and *why* it must be a full-graph bound
   and not a candidate-restricted one (see DR-FUSION-001 §2). Then the
   analogous **ban certificate**: if `L_with(e) > c(T)` then no improving tour
   uses `e`, so `e` may be excluded.
2. Extend to **sets**: does `L_without(A) > c(T)` for `A` a path segment give a
   lock certificate for the whole segment? Prove the implication or find the
   obstruction (the 1-tree bound is not monotone in exclusion, unlike
   inclusion — check the direction before claiming anything).
3. **Coverage measurement** (this is the real test, and it may be negative):
   on n=6..10 exact instances, compute for every edge of an LKH-quality
   incumbent the certificate `L_without(e) > c(T)` and compare with the true
   `R(e)`. Report: fraction of edges certified lockable, whether every
   certified edge is truly `R = 0` (soundness), and whether the certificate ever
   certifies an edge that is *not* in any optimum (it must not — if it does, the
   proof or the code is wrong).
4. **Error indicators vs truth:** rank correlation of candidate indicators
   (`R(e)` exact, α-nearness, exclusion certificate, local 2-opt gain, edge
   length, frequency over optima) with the true loss. State clearly that a
   correlation is not a solver improvement.
5. **Dörfler marking analogue:** given a budget of `m` blocks to refine, is a
   "mark the smallest set carrying a fixed fraction of the estimated error"
   rule better than "mark the largest error" in an exact small-instance
   experiment? Report measured, not assumed.

**Deliverables:** `L5-A4-001` (forced-edge/ban certificate, with the exact
bound named), `E5-A4-*` (coverage and correlation tables), `X5-A4-*` (a case
where the certificate is vacuous although the edge is clearly bad),
`ALG5-A4-001` (marking rule), code in `tsp/routes/r5_a4/`.
