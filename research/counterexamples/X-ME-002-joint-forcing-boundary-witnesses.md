# X-ME-002 — Metric K4 witnesses for joint certification and its boundaries

- **Type:** Counterexample
- **Route:** M-E
- **Owner:** dual-lab
- **Date:** 2026-12-02
- **Status:** proof-attempt
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] small integer constructions for this block, no priority claim.
- **Review:** unreviewed
- **Dependencies:** [D-ME-002](../definitions/D-ME-002-joint-rooted-forcing.md), [T-ME-003](../theorems/T-ME-003-fixed-price-joint-supermodularity.md).

## Statement

A joint fixed-price certificate can reject a pair where both singletons and
its singleton sum fail, even when tours containing the pair exist. Both
edges may individually occur in an optimum. Arbitrary candidate restriction
and treating transient additions as committed membership are not safe
extensions of that certificate.

## Assumptions

Complete symmetric metrics on `0,1,2,3`; root `0`, all prices zero. Undirected
edge order `01,02,03,12,13,23`. `U` is obtained by pricing the cycle `01230`,
not by passing a known optimum into a solver.

## Motivation

Isolate the effect of the coupled exchange against the exact common-price
additive control, not against a proxy or a changed price.

## Derivation

**Coupling and candidate failure.** Take lengths `(3,2,3,2,4,3)` and
`F={13,23}`. The shortest root pair weighs 5. The interior unconstrained
minimum weighs 5 (`12,23`); forcing `13` costs 6 (`12,13`); forcing `23`
alone costs 5; forcing both costs 7. Hence

| Query | `∅` | `{13}` | `{23}` | singleton sum for `F` | `F` |
|---|---:|---:|---:|---:|---:|
| Bound | 10 | 11 | 10 | 11 | 12 |

The three undirected tours `01230,02130,01320` cost `11,11,12`. The first
optimal tour contains `23`, the second `13`, and only the last tour contains
both. At `U=11` the joint test alone certifies exclusion of the combination.
The mixed difference `12+10−11−10=1` is strictly positive, so the function is
not submodular. Even the pair of root edges `{01,03}` has joint gain 1 with
both singleton gains zero (the pair occupies both slots, displacing `02`).
If one removes `02` as a mere candidate, the remaining root pair weighs 6;
then the restricted bound for `{13}` falsely becomes 12 against `U=11`
although a full-graph optimal tour contains `13`.

**Transient membership.** Change lengths to `(4,2,3,2,5,4)` and keep
`F={13,23}`. The three tours `01230 → 01320 → 02130` cost `13 → 15 → 12`;
each arrow is a 2-opt (two edge deletions and two insertions). The middle
tour contains `F`, its fixed-price bound is `5+(5+4)=14 > U=13`, but the
final tour has deleted `23` and improves the incumbent. This is a witness
about the implication, **not** a claim that a specific LK strategy takes
these steps.

## Evidence

The [checker](../../tsp/routes/r6_dual/check_joint_one_tree.py) exhausts 9
rooted 1-trees and 3 undirected tours per metric; see the witness fields of
[the compact artifact](../routes/ME/artifacts/joint_one_tree.json) and the
rerun command in [E-ME-002](../empirical-findings/E-ME-002-exact-joint-forcing-controls.md).

## Counterexamples

This record supplies the counterexamples. `K3` has only one possible 1-tree
and cannot give a finite joint interaction.

## Status

Complete finite witnesses submitted 2026-12-02; `proof-attempt` /
`proof-sketch` pending independent V review.

## Dependencies

[D-ME-002](../definitions/D-ME-002-joint-rooted-forcing.md) supplies the rooted
minimum; the witness needs no optimized penalties or LKH ranking data.

## Implications

Measure new certifications against the same-root/same-price singleton sum,
and ensure required edges persist into **every** final completion represented
by a pruned state. Do not delete an individual edge because a pair failed.

## Open Questions

Which exact branch-state or move-completion representations guarantee
monotone final membership while still producing useful joint interactions?

## Review Notes

Pending V: enumerate the three tours and independently verify candidates,
root pair and transient quantifiers.
