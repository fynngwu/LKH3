# DR-MA-001 — Obstruction analysis for cycle-exchange local optima (partial theorem, explicit gap)

- **Type:** Derivation
- **Route:** M-A
- **Owner:** math-graph
- **Date:** 2026-12-01
- **Status:** proof-attempt
- **Strength:** proof-sketch
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** D-MA-001, D-MA-002, L-MA-001, L-MA-002

## Statement

Goal: characterise CE-local tours that are not optimal and decide C-MA-001 at n=8.
Partial theorem (proved below, P1-P3): Let T be CE-local (D-MA-002), T* an optimal tour
with c(T*) < c(T), and T△T* = C_1 ⊔ ... ⊔ C_c the alternating-cycle decomposition.
Then:
P1. c >= 2 (two or more alternating cycles);
P2. every cycle with negative gain g(C_i) < 0 is of **disconnected type** (the exchange
    T△C_i is a 2-factor with >= 2 cycles, not a tour);
P3. at least one negative-gain cycle exists; consequently every CE-local non-optimal tour
    has >= 2 cycles whose negative gains are carried only by disconnected-type exchanges.
In particular, for n = 8: T△T* must be exactly two 4-cycles C_1, C_2, both disconnected
type, with g(C_1) + g(C_2) = c(T*) - c(T) < 0.

Unproved (the gap): whether this obstruction is realizable (C-MA-001), i.e. whether the
system "g(C) >= 0 for all connected-type alternating cycles C of T" plus "some tour is
cheaper" is feasible. No proof either way; no computation yet.

## Assumptions

Symmetric costs on K_n (metric-free). T CE-local; T* optimal; c(T*) < c(T) so T not
optimal. n arbitrary; the n=8 conclusion uses the counting bound of L-MA-002.

## Motivation

L-MA-002 proves exactness for n <= 7; the natural next question is what the minimal
obstruction is. This derivation shows that a cycle-exchange local optimum can be
suboptimal only through a very specific mechanism: it cannot be improved by any single
alternating cycle, so the improvement must be a **superposition of >= 2 cycles** in which
every individually negative cycle is individually *infeasible as a move* (its exchange
disconnects the tour). This isolates the precise mathematical gap between "single-cycle
exchange local search" and exact optimisation.

## Derivation

P1: If c = 1 then T* = T△C_1 is a tour, so T* ∈ N_cyc(T) and c(T*) < c(T) violates
CE-locality. Hence c >= 2.
P2: Suppose g(C_i) < 0. If C_i were connected-type, then T' := T△C_i is a tour with
c(T') = c(T) + g(C_i) < c(T), and T△T' = C_i, so T' ∈ N_cyc(T) — contradiction with
CE-locality. Hence C_i is disconnected-type.
P3: By L-MA-001(b), sum_i g(C_i) = c(T*) - c(T) < 0, so at least one summand is negative;
by P2 it is disconnected-type.
n=8 specialisation: by D-MA-001 the cycles C_i are vertex-disjoint and have length >= 4,
so two cycles occupy >= 8 vertices; c >= 2 therefore forces c = 2, |C_1| = |C_2| = 4, and
n = 8. Both are 4-cycles; P2 applies to the (at least one) negative one. (Note the other
cycle may be positive; the sum is negative.)

Structure of a disconnected 4-cycle exchange (recorded for the construction/search): let
the 4-cycle have T-edges ab, cd and non-T (i.e. T*) edges bc, da, with T-order
a,b,...,c,d,... . Then removing ab, cd splits T into the paths b...c and d...a, and adding
bc, da closes both — a 2-factor with two cycles. The alternative pairing ac, bd would give
the usual 2-opt tour; CE-locality (in particular 2-opt locality) demands
c_ab + c_cd <= c_ac + c_bd, while the disconnected exchange has gain
g = c_bc + c_da - c_ab - c_cd. At n=8 the union of the two 4-cycle exchanges must give back
the tour T*: a concrete 8-vertex wiring is
T = a-b-e-f-c-d-g-h-a (edges ab, be, ef, fc, cd, dg, gh, ha), with C_1 on {a,b,c,d}
(T-edges ab, cd; T*-edges bc, da) and C_2 on {e,f,g,h} (T-edges ef, gh; T*-edges fg, he);
then T* = a-d-g-f-c-b-e-h-a is a tour and T△T* = C_1 ⊔ C_2. (Verified by hand; explicit
wiring, no computer needed.)

**Exact gap.** Two things are missing:
(G1) Realizability: CE-locality imposes g(C) >= 0 for *every* connected-type alternating
cycle C of T, including long cycles (at n=8: 6-cycles and random 8-cycles), not just the
two 4-cycles. Realizing C-MA-001 needs a joint solution of these linear inequalities in
the 28 distances (plus T* cheaper), or a proof that no solution exists.
(G2) No termwise contradiction is available: L-MA-001's sum can be negative with positive
summands, so one cannot conclude that a negative 4-cycle can be "combined" into an
improving connected exchange; the obstruction is a genuine non-sign argument.
Why hard: the constraints are over the cycle lattice of T, and gains are signed sums on
disjointly supported cycles; connectivity of the union exchange is a global condition.

## Evidence

No numerical evidence: the session was stopped before code was written (see
research/routes/MA/HANDOFF.md). The wiring example is a hand-checked structural fact.
Theorems P1-P3 are complete proofs.

## Counterexamples

None found (no search run). The obstruction is *not* excluded by any proof we have; the
decisive experiment is exhaustive n=8 enumeration (20160 tours) over random symmetric
matrices plus a scan of all connected-type alternating cycles; see HANDOFF.

## Status

proof-attempt (2026-12-01): P1-P3 and the n=8 wiring are proved; realizability (G1) open.

## Dependencies

D-MA-001, D-MA-002, L-MA-001, L-MA-002. Feeds C-MA-001, C-MA-002, O-MA-001.

## Implications

- Any failure of cycle-exchange local search is necessarily a >= 2-cycle superposition with
  all negative cycles individually move-infeasible. This sharply narrows counterexample
  search: at n=8 there is exactly one combinatorial wiring type to test.
- For search mechanisms: to escape such local optima one must perform simultaneous
  multi-cycle exchanges where each individual cycle would break the tour — a structural
  argument for why sequential k-opt/Lin-Kernighan moves (which require positive partial
  gains) can be trapped, and for using non-sequential move evaluation.

## Open Questions

1. Measurable form of C-MA-001: does there exist a symmetric 8x8 cost matrix with a
   CE-local non-optimal tour? (exhaustive/random search or LP feasibility)
2. If yes, is the n=8 wiring essentially unique (two disconnected 4-cycles)?
3. If no: prove CE-local => optimal for all n (a global exactness theorem for
   cycle-exchange local search), or find the first failing n by LP-guided search.

## Review Notes

(empty — not yet reviewed)
