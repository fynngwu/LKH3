# L-ME-003 — Plain dense LKH uses the singleton gain at its chosen leaf root

- **Type:** Lemma
- **Route:** M-E
- **Owner:** dual-lab
- **Date:** 2026-12-02
- **Status:** proof-attempt
- **Strength:** proof-sketch
- **Provenance:** [LITERATURE: Helsgaun, *An Effective Implementation of the Lin-Kernighan Traveling Salesman Heuristic*, §4; [journal DOI](https://doi.org/10.1016/S0377-2217(99)00284-2); [archived LKH 3.0.6](https://web.archive.org/web/20211031101450id_/http://webhotel4.ruc.dk/~keld/research/LKH-3/LKH-3.0.6.tgz)]. Source scope and counterexample rechecked in this block.
- **Review:** unreviewed
- **Dependencies:** [D-ME-002](../definitions/D-ME-002-joint-rooted-forcing.md), [L-ME-001](L-ME-001.md), [L-ME-002](L-ME-002-rollback-forced-one-tree.md).

## Statement

In the plain dense complete symmetric TSP path, let `S` be the transformed
MST built on **all** vertices by LKH 3.0.6. For a leaf `v` of `S`, let `p_v`
be its tree edge and `q_v` the weight of its cheapest non-tree root edge.
`Minimum1TreeCost(0)` selects a leaf maximizing `q_v` and returns
`w(S)+q_v−2Σπ = L_v(∅)` at the **selected** root. Its ordinary mathematical
α for an edge `e` is `L_v({e})−L_v(∅)` at that same root/price:

- Off the chosen star: `w_e−max_{g∈P_S(from,to)} w_g`, including tree edges
  with result zero. This equals full-MST sensitivity `γ(e)`.
- On the chosen star: zero at `p_v`; otherwise `w_e−q_v`. This can differ
  from `γ(e)` on the star, not necessarily at every star edge. It may be
  zero for edges outside the returned tree due to alternate minima.

These are not statements about which edges a capped candidate set retains.

## Assumptions

Complete graph; dense computation, no fixed/common/forbidden or input-tour
score overrides, ordinary `GenerateCandidates` (not other candidate types),
correct transformed costs, no sentinel collision or overflow. For the code
phrase “α” use the final evaluated numeric value, not a `c` lower estimate
used for early rejection, candidate membership or an unrelated score cache.
`π` is in the same units as `Precision·c`; positions in the tree use the
root/price of this call. No assumption of uniqueness or ascent optimality.

## Motivation

Correct the conflation of full-MST sensitivity, a rooted singleton gain and
max-over-all-roots. The use of a singleton bound for one edge is already
known; the joint query is the separate object in D-ME-002.

## Derivation

`S−v` is an MST of the graph without `v`: a cheaper spanning tree there could
be joined to `p_v` to beat `S`. The edge `p_v` is cheapest at `v` by the same
replacement argument; therefore `p_v` and a non-tree edge of weight `q_v`
form a minimum root pair, ties included. In the [source path](../../vendor/lkh3-official/SRC/Minimum1TreeCost.c#L23-L63),
`Connect` tests each degree-one vertex. Its [early return](../../vendor/lkh3-official/SRC/Connect.c#L18-L42)
occurs only when an edge already proves the leaf cannot beat the standing
`Max`, so the selected candidate is the largest true `q_v`. Hence the
returned 1-tree is minimum for its selected fixed root. This is not a bound
on what can be obtained at a non-leaf root.

Deleting the special leaf does not change any path between other vertices.
In [GenerateCandidates](../../vendor/lkh3-official/SRC/GenerateCandidates.c#L72-L101),
`Dad` on the nonroot vertices gives a parent-before-child tree ordering.
It follows from the Prim ordering and moving the chosen leaf to the front;
if `Norm=0`, the original MST is a path (the extra edge joins its leaves).
The [reorder](../../vendor/lkh3-official/SRC/Minimum1TreeCost.c#L64-L71)
walks from the special leaf's old neighbor up to the old Prim root, then the
unmoved other arm remains in parent-first order, yielding the same path.
For each `From`, its ancestors are given the running maximum along the path
from `From`; each other `To` extends its father's path by its parent edge.
Thus `Beta(To)` gives the **From–To** path maximum, not a special-root-to-`To`
maximum. By the spanning tree exchange this equals single-edge gain in the
nonroot tree (and gives zero when the tested edge itself is on it). At the
root, the cheapest partner can be `p_v` for any `e≠p_v`; this gives
`w_e−q_v`, exactly the `NextCost` branch in the code. In the optional cheap
`c` path, emitted ordinary values use true `D` again (or zero for a tree
edge). See [source note](../notes/me-round3-sources.md) for archive comparison.

## Evidence

Independent exhaustive arithmetic in [X-ME-003](../counterexamples/X-ME-003-dense-lkh-not-best-root.md)
checks the star example. No LKH executions in Round 3. The previous
1,006,900 count compared dumped `a` with `d−Beta` **from that same generator**;
it is not an independent path-maximum check. The identification above rests
on the source recurrence and exchange argument, not on that count.

## Counterexamples

[X-ME-003](../counterexamples/X-ME-003-dense-lkh-not-best-root.md) refutes
maximization over all roots, exhibits `α≠γ` at a non-tree leaf edge, and gives
a positive mathematical α on a tour-optimal edge. Score overrides and sparse
ascent graphs are outside the statement.

## Status

Complete argument in the scoped dense case submitted 2026-12-02;
`proof-attempt` / `proof-sketch` pending V. No claim for other code paths.

## Dependencies

MST leaf deletion and [L-ME-001](L-ME-001.md) for the nonroot path;
[L-ME-002](L-ME-002-rollback-forced-one-tree.md) for fixed-root exchange;
[primary source note](../notes/me-round3-sources.md) for official functions.

## Implications

A raw full-graph α plus the matching bound at its selected root/price can
express the singleton certificate, but top-k, stored scores, sparse bounds
and target-value heuristics are not such certificates. Prices are valid
when recomputed in any fixed-root relaxation; a different root at the same
price simply yields a different score.

## Open Questions

Independently extract ordinary numeric α and actual unmodified dense bases
on the star and a tied non-star instance; recompute all selected-root
singleton costs with complete-graph enumeration (not the dumped `Beta`).

## Review Notes

Pending V: review code branches, selected-leaf proof, and the `Norm=0`
order argument; challenge tie and special-edge scope.
