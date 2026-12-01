# O-MA-001 — Exactness thresholds of k-opt and cycle-exchange local search

- **Type:** Open Problem
- **Route:** M-A
- **Owner:** math-graph
- **Date:** 2026-12-01
- **Status:** open
- **Strength:** speculative
- **Provenance:** [ORIGINAL] (framing; the underlying "local optima can be non-optimal" facts are classical/folklore, literature check pending)
- **Review:** unreviewed
- **Dependencies:** D-MA-001, D-MA-002, L-MA-002, DR-MA-001, C-MA-001, C-MA-002

## Statement

Determine, for each move family, the smallest n for which a non-optimal local optimum can
exist (any symmetric cost matrix):
 (a) 2-opt: L-MA-002 gives exactness for n <= 5, so the candidate threshold is n=6
     (a failure would have T△T* a single 6-cycle);
 (b) 3-opt (|T\T'| <= 3): exactness for n <= 7, so the candidate threshold is n=8
     (needs T△T* = two 4-cycles);
 (c) N_cyc (single alternating cycle of any length): exactness for n <= 7, candidate
     threshold n=8 (C-MA-001);
 (d) general question: is there a k-opt / cycle-exchange exactness threshold at all, or is
     CE-local = optimal for every n?
Full statement of (d): is every CE-local tour globally optimal?

## Assumptions

Symmetric costs on K_n, no metric assumption. k-opt-local as "no T' with |T\T'| <= k and
c(T') < c(T)". Ties allowed (exactness with respect to strict improvement).

## Motivation

L-MA-002 converts these into finite, sharply localised existence questions. Answers would
give a clean hierarchy "k-opt local search is an exact algorithm iff n <= N(k) / is never
exact", a foundational statement about the power of local search on TSP, and would delimit
what sequential k-opt-style moves can in principle achieve. If (d) is true, local search
with the full single-cycle neighbourhood is exact — a strong (and surprising) structural
theorem about the TSP cycle lattice.

## Derivation

Counting argument (L-MA-002): a non-optimal local optimum T with optimal T* needs a
non-single-cycle or too-long-cycle difference; the smallest configuration for a
multi-cycle difference is two 4-cycles (8 vertices), and for a single k-opt-invisible cycle
length 2k+2. This yields the candidate thresholds above; existence at those n is unproved.

## Evidence

No computation (session interrupted). L-MA-002 supplies the upper bounds (exactness up to
n=5 for 2-opt, n=7 for 3-opt/N_cyc); existence at the candidate thresholds is open.

## Counterexamples

None yet. Candidate constructions: n=6 single-6-cycle wiring for (a); n=8 two disconnected
4-cycles wiring (DR-MA-001) for (b),(c).

## Status

open (2026-12-01).

## Dependencies

L-MA-002 (bounds and counting), DR-MA-001 (n=8 structure), C-MA-001, C-MA-002.

## Implications

Decides when local-search-based TSP algorithms are provably exact on small instances and
identifies the minimal obstruction mechanisms for larger ones; informs whether sequential
(positive partial gain) k-opt can be systematically trapped (DR-MA-001 says yes only if
C-MA-001 true).

## Open Questions

1. Decide (a) at n=6 by exhaustive enumeration over random symmetric matrices (360 tours;
   trivial compute).
2. Decide (b)/(c) at n=8 by exhaustive enumeration over 20160 tours + connected-type
   alternating-cycle scan (the decisive experiment; see HANDOFF).
3. If CE-local = optimal is conjectured, seek a proof via the cycle lattice / parity.

## Review Notes

(empty — not yet reviewed)
