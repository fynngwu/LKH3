# C-MA-002 — Cycle-exchange-local non-optimal tours exist for every n >= 8

**Round 3 archive note.** The earlier all-spokes padding is invalid. [L-MA-004](../lemmas/L-MA-004-padding-locality.md) replaces it with forced common-edge subdivision and a metric-leaf construction. Strict simple-cycle failure persists for `n≥5`; unrestricted cyclic-trail failure persists for `n≥8` by [L-MA-005](../lemmas/L-MA-005-cyclic-trail-threshold.md). Do not use this historical record for arbitrary at-most-`k` thresholds; the current scope is [L-MA-003](../lemmas/L-MA-003-exact-thresholds-delta-star.md).

- **Type:** Conjecture
- **Route:** M-A
- **Owner:** math-graph
- **Date:** 2026-12-02 (original 2026-12-01)
- **Status:** **superseded** — true, and for a trivial reason: X-MA-001 provides a failing tour at n = 5, and the padding construction (L-MA-003 §5) lifts any failing tour to n+1 while preserving local optimality, so failures exist for **every n ≥ 5** (and hence every n ≥ 8), for 2-opt, strict `N_cyc`, and `N_k` for every fixed k with n ≥ k+3. There is no "extendibility" question left.
- **Strength:** proved (superseded form) / speculative (original)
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

superseded (2026-12-02): true for all n >= 5 by X-MA-001 + the padding construction of
L-MA-003 §5. Original 2026-12-01 status: conjecture, unattacked.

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

## Correction history

> add a vertex with huge incident costs; every move family is
> preserved and the locally non-optimal core survives.

Round 3 refutes this padding argument; the supported replacements are [L-MA-004](../lemmas/L-MA-004-padding-locality.md) and [L-MA-005](../lemmas/L-MA-005-cyclic-trail-threshold.md). The clauses below record the earlier correction.

**Wrong sentence, quoted verbatim:**

> For every n >= 8 there exist a symmetric cost matrix on n vertices and a CE-local tour T
> that is not optimal. (C-MA-001 is the n=8 base case; this asserts extendibility.)

and

> Refutation: prove that no n=9 (or some n) instance admits a CE-local non-optimal tour.

**Verdict (2026-12-02).** The *statement* is true but its scope is wrong: the failure scale is
`n ≥ 5`, not `n ≥ 8`, and "extendibility" is not an issue because the padding construction
(L-MA-003 §5) is elementary — add a vertex with huge incident costs; every move family is
preserved and the locally non-optimal core survives. The conjecture is superseded by L-MA-003 §5
(proved for all `n` and all the move families of D-MA-002), and no longer an open question.

## Review Notes

(empty — voided by EXT1-01/02; formal `AUD-V-*` owed)

