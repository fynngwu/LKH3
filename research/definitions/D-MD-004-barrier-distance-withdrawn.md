# D-MD-004 — Barrier distance between basins (withdrawn)

- **Type:** Definition (historical ID)
- **Route:** M-D
- **Owner:** route-md
- **Date:** 2026-12-02
- **Status:** refuted as a cost-barrier definition; withdrawn, ID retained
- **Strength:** proof-sketch (distinction of objects)
- **Provenance:** [ORIGINAL] historical M-D draft, not a new terminology proposal.
- **Review:** unreviewed
- **Dependencies:** none (withdrawn)

## Statement

The old draft named a **count of kick+descent rounds** a cost barrier. A count is reachability on a declared kick proposal graph; it is not a cost threshold in the undirected 2-opt graph. Use [D-MD-005](D-MD-005-barrier-height.md) and [L-MD-002](../lemmas/L-MD-002-minimax-and-activation-barriers.md) for the cost object and its proof.

## Assumptions

Not applicable to the withdrawn identification. The replacements state graph and cost hypotheses.

## Motivation

Keep this ID resolvable without reviving the old conflation (EXT1-05).

## Derivation

Changing cost scale can rescale raw heights while leaving reachability unchanged for scale-consistent descent. The kick support may jump between states that are not adjacent in 2-opt. Thus the height and the round count carry different information by construction.

## Evidence

[E-MD-003](../empirical-findings/E-MD-003-round3-cached-reconciliation.md) reaggregates the cached numbers under their actual distance orientation and kick support.

## Counterexamples

There are zero collinear cost barriers with both one-round and two-round distances in these archives; the neutral plateau is a separate geometric fact in [L-MD-003](../lemmas/L-MD-003-geometric-controls-for-attractor-count.md).

## Status

Withdrawn; do not use this ID for a definition. Replacement D-MD-005 with Round 3 proof in L-MD-002, 2026-12-02.

## Dependencies

See [D-MD-006](D-MD-006-kick-conventions.md) for the distinct kick supports.

## Implications

Report cost and directed reachability separately and do not infer causal information from either when a comparator is constant.

## Open Questions

See the replacements.

## Correction history

- The historical phrase “the minimum number of double-bridge kicks + descent steps (or the minimum number of kicks) needed to move from basin `a` to basin `b`; equivalently graph distance in `H_n`” does not measure a cost barrier. Replaced by [D-MD-005](D-MD-005-barrier-height.md) and [L-MD-002](../lemmas/L-MD-002-minimax-and-activation-barriers.md).
- Round 3: replace “would have produced a *constant* at these `n`” with [E-MD-003](../empirical-findings/E-MD-003-round3-cached-reconciliation.md); the slice varies on ten instances and the legacy perturbation was not the disjoint-cut ILS double bridge.

## Review Notes

Awaiting V.
