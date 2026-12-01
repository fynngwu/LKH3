# C-MA-001 — A cycle-exchange-local non-optimal tour exists at n = 8

- **Type:** Conjecture
- **Route:** M-A
- **Owner:** math-graph
- **Date:** 2026-12-01
- **Status:** conjecture
- **Strength:** speculative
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

conjecture (2026-12-01; not yet computationally attacked).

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

## Review Notes

(empty — not yet reviewed)
