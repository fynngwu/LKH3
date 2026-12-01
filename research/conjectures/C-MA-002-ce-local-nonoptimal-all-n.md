# C-MA-002 — Cycle-exchange-local non-optimal tours exist for every n >= 8

- **Type:** Conjecture
- **Route:** M-A
- **Owner:** math-graph
- **Date:** 2026-12-01
- **Status:** conjecture
- **Strength:** speculative
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** D-MA-002, L-MA-002, DR-MA-001, C-MA-001

## Statement

For every n >= 8 there exist a symmetric cost matrix on n vertices and a CE-local tour T
that is not optimal. (C-MA-001 is the n=8 base case; this asserts extendibility.)

**Falsifiable prediction.** A padding/extension construction from an n=8 witness
(e.g. adding a well-separated cluster whose internal optimal order is forced and whose
connection to the old set preserves all cycle-exchange gains) produces witnesses for
n=9,10,11; alternatively an explicit family for all n. Refutation: prove that no n=9 (or
some n) instance admits a CE-local non-optimal tour, or prove CE-local => optimal for some
n >= 8.

## Assumptions

Symmetric costs, no metric assumption (a Euclidean version is stronger and separate).
Tours undirected; costs real.

## Motivation

Complements L-MA-002(iii) (exactness for n <= 7) with the natural persistence claim.
If true, the failure of single-cycle-exchange local search is not an n=8 accident; if
false, there is a "second threshold" phenomenon worth characterising.

## Derivation

No proof. Plausible mechanism: DR-MA-001's obstruction (>= 2 alternating cycles whose
negative gains sit on disconnected-type exchanges) is realised at n=8 by two 4-cycles;
adding vertices outside the union of the cycles leaves the gain constraints on the old
wiring unchanged if the new vertices are inserted in a way that every alternating cycle
touching them has non-negative gain (e.g. forced local structure / triangular padding),
while the cheaper tour is extended consistently. This is the intended construction, not a
proof; the preservation argument for *all* connected-type alternating cycles is the gap.

## Evidence

None: not attacked, no computation (session interrupted; see research/routes/MA/HANDOFF.md).

## Counterexamples

None.

## Status

conjecture (2026-12-01; unattacked).

## Dependencies

C-MA-001 (n=8 witness), DR-MA-001, L-MA-002. Related: O-MA-001.

## Implications

If true: minimal exactness threshold of cycle-exchange local search is n=8 for all larger n;
gives families of minimal local-search traps and a structural programme for escape moves.
If false: there is an exactness regime beyond n=8, a sharper theorem than L-MA-002.

## Open Questions

1. Settle C-MA-001 first (n=8).
2. Find a clean padding lemma preserving CE-locality while adding vertices.
3. Same question restricted to Euclidean instances (M-B interaction).

## Review Notes

(empty — not yet reviewed)
