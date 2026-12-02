# X-ME-003 — LKH's adaptive dense leaf rule does not maximize over all roots

- **Type:** Counterexample
- **Route:** M-E
- **Owner:** dual-lab
- **Date:** 2026-12-02
- **Status:** proof-attempt
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] simple star metric witness for the code interpretation; no priority claim.
- **Review:** unreviewed
- **Dependencies:** [L-ME-003](../lemmas/L-ME-003-dense-lkh-chosen-root-alpha.md), [D-ME-001](../definitions/D-ME-001.md).

## Statement

On a complete four-vertex metric, the dense LKH adaptive-leaf value at
`π=0` can be strictly below `max_v L_v(π)`. Its ordinary α at the selected
root need not equal full-MST sensitivity on the star, and positive α is
possible on an optimal-tour edge even at that selected root.

## Assumptions

Undirected symmetric complete STSP, vertex `0` the hub, `c_{0i}=1` for
`i=1,2,3`, all other costs 2, `π=0`. Use the plain dense source branch
(as in L-ME-003), not a sparse graph or a per-root reoptimization.

## Motivation

Replace the `max_v` identity inferred in the earlier route handoff from
several matching instances. It is false even on a metric.

## Derivation

All triangle inequalities follow from the star metric. The unique full
MST is the hub star of cost 3; all its leaves have cheapest non-tree edge
cost 2. Thus the dense leaf rule always gives 5 (`5·Precision` in code), no
matter which leaf wins the tie. The hub is not eligible. Rooting at the hub
costs 6 because the nonroot MST on the three leaves costs 4 and its root
pair costs 2. Each tour uses two hub edges plus two leaf edges, so all
three tours cost 6. For a chosen leaf root, say `1`, the edge `12` can be the
extra root edge at weight 2, so `α(12)=0` while full-MST sensitivity is
`γ(12)=2−1=1`. The off-star edge `23` has `α(23)=2−1=1>0`, yet it is in the
optimal tour `01230`; the actual forced lower bound is 6, not strictly
above an incumbent of 6.

## Evidence

The [checker](../../tsp/routes/r6_dual/check_joint_one_tree.py) enumerates
rooted minima for all four roots (values `[6,5,5,5]`); see
[compact artifact](../routes/ME/artifacts/joint_one_tree.json). Dense-rule
value 5 is from the directly verified source rule, not a simulated
benchmark or a run supplied with an optimum.

## Counterexamples

This record refutes the all-root identity, not the validity of the dense
LKH value for its chosen root. It provides a true-α witness for N1 of
[X-ME-001](X-ME-001.md), separate from the earlier MST-proxy counts.

## Status

Complete finite counterexample, 2026-12-02; `proof-attempt` / `proof-sketch`
pending V.

## Dependencies

[D-ME-001](../definitions/D-ME-001.md) for root convention and sign;
[L-ME-003](../lemmas/L-ME-003-dense-lkh-chosen-root-alpha.md) for the code rule.

## Implications

Do not define LKH's root to be `argmax_v L_v(π)` at a fixed price. A
rooted evaluator can use any finite prices (including LKH prices, with
consistent units), but must independently instantiate the desired root
and minimum before assembling a certificate.

## Open Questions

Reproduce the witness directly on official LKH 3.0.6 with subgradient
disabled and no reference parameter, then check non-star/tied inputs.

## Review Notes

Pending V: confirm the MST leaf rule and all four minima independently.
