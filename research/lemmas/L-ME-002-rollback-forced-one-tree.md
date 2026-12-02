# L-ME-002 — Exact rollback update for fixed-price forced 1-trees

- **Type:** Lemma
- **Route:** M-E
- **Owner:** dual-lab
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED] elementary exchange in the contracted forest and remaining root slots; no priority claim. See [source note](../notes/me-round3-sources.md).
- **Review:** reviewed-by-AUD-V-002 (PASS, mathematical update and LIFO)
- **Dependencies:** [D-ME-002](../definitions/D-ME-002-joint-rooted-forcing.md).

## Statement

Let `B` be any minimum rooted 1-tree containing the admissible `F` at the
fixed root and price. To force a new edge `e`:

1. If `e∈B`, keep `B` and just mark `e` forced.
2. If `e∉B` is nonroot, add it and drop a maximum-weight **unforced** edge on
   the unique nonroot tree path between its ends.
3. If `e∉B` is incident to the root, replace a maximum-weight **unforced**
   edge of the selected root pair by `e`.

No available edge to drop in cases 2–3 means infeasible; otherwise the new
basis minimizes weight subject to `F+e`. The increment is `w_e−w_d` if an
edge `d` is dropped, or zero when no swap is needed. All weights may be
negative; no zero initialization for a path maximum.

## Assumptions

Fixed complete undirected graph, root and exact prices; ties are arbitrary.
In a rollback stack, the only removal of a force is undoing its most recent
addition. Does not cover arbitrary deletion of constraints or changing prices.

## Motivation

Re-solving a dense forced MST per branch state would miss the opportunity to
reuse the parent basis. This is the multiple-force counterpart of the
singleton exchange in [T-ME-002](../theorems/T-ME-002.md).

## Derivation

If `e` is already in `B`, its value remains attainable while the feasible set
shrinks, proving case 1. In case 2 let `C` be any 1-tree containing `F+e`.
Removing `e` from its interior tree gives two components; the `B` path
between the ends of `e` crosses their cut. A crossing edge `g` of the path
cannot belong to `F`, since `C−e` retains `F`, so `C−e+g` is feasible for `F`.
Let `d` maximize weight among unforced edges on the path. We get

`w(B) ≤ w(C)−w_e+w_g ≤ w(C)−w_e+w_d`.

`B+e−d` is itself a rooted 1-tree containing `F+e`, so the inequality proves
optimality. If no eligible `d` exists the entire cycle is forced, which is
impossible in an interior tree. For case 3, `C−e` has one root edge; some
member `g` of the old pair is absent from `C−e` and thus is not forced.
`C−e+g` is feasible for `F`, and the identical inequalities with `d` from
that pair prove optimality. If both old pair edges are forced, no distinct
third root edge can be admitted. In either case optimality for `F` implies
that the replacement cost is nonnegative. The common price offset cancels.

Record the forced edge and the optional dropped edge. Removing its mark and
reversing that one swap restores the exact previous basis and scalar cost.
Inducting on insertions from an unconstrained minimum `B₀` also proves:
for **each** admissible `F` there exists an optimal `B_F⊆B₀∪F`. No update
ever introduces an edge other than the next forced edge. This is an exact
sparsifier for a query or a force stack, derived from a **full-graph**
minimum `B₀`, not a license to replace the complete graph by arbitrary
LKH candidates or to reuse `B₀` across prices.

## Evidence

The [route updater](../../tsp/routes/r6_dual/joint_one_tree.py) uses Kruskal
initialization on the complete graph, a path walk and a LIFO log; the
[checker](../../tsp/routes/r6_dual/check_joint_one_tree.py) tests both insertion
orders for each tested set and independently prices the actual selected base.
See [E-ME-002](../empirical-findings/E-ME-002-exact-joint-forcing-controls.md).

## Counterexamples

Dropping the heaviest edge without checking its forced mark can undo a
committed edge. On the metric `K4` in [X-ME-002](../counterexamples/X-ME-002-joint-forcing-boundary-witnesses.md),
force `23` then `13`; blindly dropping the heaviest interior path edge `23`
would turn the true joint cost 12 into 11. Failure of arbitrary candidate
sparsification is separate; see the same record.

## Status

`proved` (2026-12-02): [AUD-V-002](../audits/AUD-V-002-round-3-exchange-and-forcing.md)
independently accepted the exchange, rollback and same-base sparsifier proofs.
This does not evaluate solver performance.

## Dependencies

[D-ME-002](../definitions/D-ME-002-joint-rooted-forcing.md) for feasibility;
[T-ME-003](../theorems/T-ME-003-fixed-price-joint-supermodularity.md) is an
independent expression for the marginal, not needed for the exchange proof.

## Implications

After initialization, the prototype uses `O(n)` worst-case operations to
walk the interior tree and a constant number of set operations for a root
push/pop (hash-table updates expected constant). The maintained basis and
history take `O(n)` space beyond the full edge weight table; initialization
sorts `m=|E|` edges (`O(m log m)` time, `O(m)` temporary space). This is a
complexity statement about the instrument, not a measured speedup.

## Open Questions

Can an exact dynamic path maximum excluding marked edges reduce work versus
walking the path, without making rollback or audit expensive? First compare
the current update and independent contraction on bounded branch stacks.

## Review Notes

[AUD-V-002](../audits/AUD-V-002-round-3-exchange-and-forcing.md) independently passes the cut witness with forced edges, root occupancy, exact LIFO, and `B₀∪F` sparsification for a fixed full-graph base.
