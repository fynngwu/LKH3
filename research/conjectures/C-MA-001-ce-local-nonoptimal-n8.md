# C-MA-001 — A cycle-exchange-local non-optimal tour exists at n = 8

**Round 3 archive note.** Below, the old derivation and `L-MA-003 §5` reference are historical. For the strict simple-cycle reading, the existence statement is true at `n=8` because [X-MA-001](../counterexamples/X-MA-001-n5-metric-2opt-local-nonoptimal.md) pads on a shared edge using [L-MA-004](../lemmas/L-MA-004-padding-locality.md). For unrestricted cyclic trails, a different first failure is actually at `n=8`; see [L-MA-005](../lemmas/L-MA-005-cyclic-trail-threshold.md).

- **Type:** Conjecture
- **Route:** M-A
- **Owner:** math-graph
- **Date:** 2026-12-02 (original 2026-12-01)
- **Status:** **superseded** — the premise ("n=8 is the first n where a two-cycle superposition can occur") is false: a CE-local non-optimal tour already exists at **n = 5** (X-MA-001). The conjecture's *content* (a failing instance at n=8) is implied by the n=5 witness padded to n=8 (L-MA-003 §5), so the n=8 question is no longer an open threshold question. Replaced by L-MA-003.
- **Strength:** proved (superseded form) / speculative (original)
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** D-MA-001, D-MA-002, L-MA-001, L-MA-002, DR-MA-001

## Statement

There exists a symmetric cost matrix c on n = 8 vertices (28 real parameters, no metric
assumption required) and a tour T such that:
(a) T is CE-local: c(T) <= c(T') for every tour T' with T△T' a single alternating cycle
    (equivalently, every connected-type alternating cycle of T has gain >= 0);
(b) T is not optimal: some tour T* has c(T*) < c(T).
By DR-MA-001 the only possible structure is T△T* = C_1 ⊔ C_2, two 4-cycles, each of
disconnected type; the conjecture is that this obstruction is realizable.

**Falsifiable prediction.** Exhaustive enumeration over the 8!/2 = 20160 tours of a random
ensemble of iid symmetric matrices (say >= 100 instances) finds at least one CE-local
non-optimal tour; and/or an explicit 8x8 matrix (or 8-point Euclidean instance) plus a
finite certificate listing every connected-type alternating cycle C of T with g(C) >= 0
while a cheaper tour is exhibited. A refutation is: exhaustive search over a broad random
ensemble (and/or an infeasibility proof of the linear system) shows every CE-local tour is
optimal at n=8, which would demote the conjecture and suggest exactness of N_cyc for all n.

## Assumptions

Symmetric costs, n=8, tours undirected. No metric assumption (a Euclidean realization would
be a stronger, separate conjecture). Ties: CE-locality uses non-strict inequalities; the
non-optimality is strict.

## Motivation

L-MA-002 proves exactness of N_cyc for n <= 7; n=8 is the first size where a two-cycle
superposition can occur. C-MA-001 asserts the threshold is exactly n=8 and is the decisive
smallest test of whether "single-cycle exchange local search" can be trapped. If true, the
witness is a minimal computational proof that local optimality in the richest single-cycle
neighbourhood is still not global optimality (a clean discrete-optimisation obstruction).
If false, N_cyc is a candidate exact neighbourhood (at least for n=8; then C-MA-002 is
attacked by larger-n search).

## Derivation

Necessary structure fully derived in DR-MA-001 (P1-P3, n=8 specialisation and the explicit
8-vertex wiring T = a-b-e-f-c-d-g-h-a). Under that wiring, CE-locality reduces to a finite
system of linear inequalities in the 28 distances: gains >= 0 for every connected-type
alternating cycle (4-, 6-, 8-cycles) of T, plus c(T*) - c(T) = g(C_1)+g(C_2) < 0, plus 2-opt
locality c_ab + c_cd <= c_ac + c_bd etc. No solution or infeasibility is proved here; this
is a conjecture, not a derivation result.

## Evidence

None yet: no experiment was run in this interrupted session (see
research/routes/MA/HANDOFF.md). The only support is the structural reduction that leaves
exactly one wiring type to test — a strong narrowing, not evidence of existence.
Status honestly: unattacked.

## Counterexamples

None (would refute the conjecture). Note the negation is not a counterexample record but a
failed hunt: exhaustive n=8 search finding no witness should be recorded as a negative
result for this conjecture, plus a new conjecture on exactness.

## Status

superseded (2026-12-02): implied by X-MA-001 at n=5; the n=8 "first obstruction" claim is
false. Original 2026-12-01 status: conjecture, unattacked.

## Dependencies

DR-MA-001 (necessary structure), L-MA-002 (why n=8 is minimal). Related: C-MA-002, O-MA-001.

## Implications

If true: cycle-exchange local search has exactness threshold n=8; an explicit minimal
counterexample to the exactness of any single-cycle-exchange local search, and evidence that
sequential k-opt-style search needs multi-cycle (non-sequential) moves; gives a benchmark
instance family for escape mechanisms.
If false: N_cyc exact at n=8 -> supports a theorem "CE-local => optimal" and would make the
N_cyc neighbourhood a mathematically clean (if expensive) local-search operator.

## Open Questions

1. Random-matrix exhaustive n=8 hunt (cheapest decisive test).
2. LP feasibility over the 28 distances for the fixed wiring (28 variables, finitely many
   strict linear inequalities; scipy linprog/milp or rational LP).
3. If found for general symmetric c: is there a Euclidean 8-point realization? (separate
   geometric claim, M-B territory).

## Correction history

> (a failing instance at n=8) is implied by the n=5 witness padded to n=8 (L-MA-003 §5)

The existence conclusion under the simple-cycle reading still holds, but the cited old padding is false. Replace it with [L-MA-004](../lemmas/L-MA-004-padding-locality.md); the separate trail reading is handled by [L-MA-005](../lemmas/L-MA-005-cyclic-trail-threshold.md).

**Wrong sentences, quoted verbatim:**

> Dependencies: D-MA-001, D-MA-002, L-MA-001, L-MA-002, DR-MA-001

> By DR-MA-001 the only possible structure is T△T* = C_1 ⊔ C_2, two 4-cycles, each of
> disconnected type; the conjecture is that this obstruction is realizable.

> L-MA-002 proves exactness of N_cyc for n <= 7; n=8 is the first size where a two-cycle
> superposition can occur. C-MA-001 asserts the threshold is exactly n=8 and is the decisive
> smallest test of whether "single-cycle exchange local search" can be trapped.

> The only support is the structural reduction that leaves exactly one wiring type to test — a
> strong narrowing, not evidence of existence.

**Verdict (2026-12-02).** All four sentences rest on the **vertex-disjointness step** of old
D-MA-001 (two vertex-disjoint 4-cycles need 8 vertices). `D = T△T'` is Eulerian of maximum degree
4, not 2-regular, so no such vertex count exists; the strict `N_cyc` failure appears at `n = 5`
(X-MA-001, metric, δ*(5, N_cyc) = 1/9 > 0, L-MA-003). The "exactly one wiring type to test" is
therefore not a narrowing: the true minimal scale is n = 5, and the n=8 question is answered
affirmatively (by the n=5 witness, padded — L-MA-003 §5) rather than remaining open.

**Conclusion.** The conjecture is superseded: true at n=8 (as a consequence of the n=5
counterexample), but not a *threshold* statement. The successor question is the threshold table
L-MA-003.

## Review Notes

(empty — voided by EXT1-01/02; formal `AUD-V-*` owed)
