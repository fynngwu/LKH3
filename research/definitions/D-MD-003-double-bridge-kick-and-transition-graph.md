# D-MD-003 — Archived kick transition graph (historically called double bridge)

- **Type:** Definition (historical ID)
- **Route:** M-D
- **Owner:** route-md
- **Date:** 2026-12-02 (Round 3 correction)
- **Status:** refuted (identification with simple cycles or classical double bridges); archived graph retained under the corrected label
- **Strength:** numerical (archived outputs; replacements contain arguments)
- **Provenance:** [ORIGINAL] archived instrumentation convention, not an attribution to a classical kick.
- **Review:** unreviewed
- **Dependencies:** [D-MD-001](D-MD-001-tour-state-space-and-2opt-move-graph.md), [D-MD-002](D-MD-002-descent-maps-basins.md), [D-MD-006](D-MD-006-kick-conventions.md), [D-MD-007](D-MD-007-perturbation-destination-law.md)

## Statement

The archived engine used **exactly four undirected edges removed and added, with connected changed support** (`K_conn`), not a simple alternating 8-cycle and not the disjoint-cut ILS double bridge. For every best-improvement root `a`, the directed multiplicity to root `b` counts distinct resulting tours in `K_conn(a)` with terminal root `b`. Divide each row by its total for the unconditional proposal distribution. The archived diagonal/total ratio averages proposal return across source–kick tickets; symmetrised components are weak components; `1−|λ₂|` is the reported eigenvalue statistic, not by itself a mixing guarantee.

## Assumptions

Canonical undirected tours and deterministic full best-improvement 2-opt as used in the archived sweep. No acceptance, no claim about actual LKH kick support or weights.

## Motivation

Keep the old numeric columns interpretable without silently switching their operator.

## Derivation

[Engine](../../tsp/routes/md_dyn/descent.py#L281-L319) tests symmetric difference size and the number of connected components of the changed support; it does not test degree two. [D-MD-006](D-MD-006-kick-conventions.md) distinguishes and counts all three conventions; [D-MD-007](D-MD-007-perturbation-destination-law.md) gives the precise pushforward and acceptance correction.

## Evidence

[Round 3 checker](../../tsp/routes/md_dyn/round3_checks.py) (`kicks --compare-engine`) constructs reconnections and matches the archived sets at identity tours `n=6…10` with counts 15/91/292/702/1425; invariance in the source follows by relabelling. Old selftest used the same predicate for both scans, so it did not validate the operator's mathematical name.

## Counterexamples

At `n=6` the archive returns 15 tours, but no simple 8-cycle fits on six vertices. D-MD-006 gives explicit changed-support examples and proves the disjoint-cut ILS kick is *excluded* by the archived filter.

## Status

Historical equivalence refuted, 2026-12-02. Retain CSVs with the connected-four-edge label only.

## Dependencies

D-MD-001/002 define states and roots; D-MD-006/007 replace all operator/transition interpretations.

## Implications

Own-basin return is a **local** kick-support overlap, not basin volume or ILS progress. Reachability in a symmetrised support does not establish two-way reachability in the directed proposal graph.

## Open Questions

Compare directed outcome rows under the separate operators on a bounded instance before drawing any transition conclusions.

## Correction history

- 2026-12-02 Round 3: withdraw “`E(t) Δ E(k)` is a **single** alternating 8-cycle”, “Rivest's criterion says a `k`-opt move has at most `k-1` alternating cycles”, “one kick can be a 4-opt reconnection of several nested 4-subsets” and “`|Kick|` must be computed by the exact test, never by a formula.” The implementation checks connected support, the attribution was not verified, the four-edge removed set is unique, and the enumerated formulas are in [D-MD-006](D-MD-006-kick-conventions.md). Replace interpreting the diagonal as “how wide the attractor's own basin is” with [D-MD-007](D-MD-007-perturbation-destination-law.md).

## Review Notes

Awaiting V.
