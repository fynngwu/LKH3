# L-MA-001 — Alternating-cycle gain identity

- **Type:** Lemma
- **Route:** M-A
- **Owner:** math-graph
- **Date:** 2026-12-01
- **Status:** proved
- **Strength:** proved
- **Provenance:** [ORIGINAL] (elementary; the additivity of k-opt gain over cycles is classical, literature check pending)
- **Review:** unreviewed
- **Dependencies:** D-MA-001

## Statement

Let c be symmetric costs on K_n, T,T' tours with T != T'. Let T△T' = C_1 ⊔ ... ⊔ C_c be
the alternating-cycle decomposition (D-MA-001) and let
g(C_i) = sum_{e in C_i∩T'} c_e - sum_{e in C_i∩T} c_e.
Then:
(a) |C_i∩T| = |C_i∩T'| = |C_i|/2 >= 2 for every i;
(b) sum_{i=1}^{c} g(C_i) = c(T') - c(T);
(c) |T\T'| = sum_i |C_i|/2.

## Assumptions

Symmetric costs on K_n (no metric assumption); T,T' undirected Hamiltonian cycles;
costs real. No ties/genericity needed.

## Motivation

(b) is the accounting law behind every statement about "which cycles carry the cost
difference" between a tour and another tour; DR-MA-001 and L-MA-002 rely on it to localise
the gain. It is stated as a lemma because the sign argument does **not** survive termwise
(see Counterexamples/Derivation note).

## Derivation

(a) Each component C_i is a cycle alternating T- and T'-edges (D-MA-001); hence it contains
equally many edges of each tour, |C_i∩T| = |C_i∩T'| = |C_i|/2, and |C_i| >= 4 gives >= 2.
(b) The components partition the edge set T△T' = (T\T') ⊔ (T'\T). Summing g over components:
sum_i sum_{e in C_i∩T'} c_e = sum_{e in T'\T} c_e and sum_i sum_{e in C_i∩T} c_e =
sum_{e in T\T} ... precisely sum_{e in T\T'} c_e. Their difference is
c(T'\T) - c(T\T') = [c(T') - sum_{e in T∩T'} c_e] - [c(T) - sum_{e in T∩T'} c_e] =
c(T') - c(T). (No metric or sign assumption used.)
(c) The T-edges of T△T' are exactly T\T'; each component contributes |C_i∩T| = |C_i|/2 of
them; summing gives the total. (Note this proves in particular that j(C_i) >= 2, i.e. the
number c of components satisfies 2c <= |T\T'|, which is the counting engine of L-MA-002.)

## Evidence

Complete proof above (no computation needed). Independent numerical consistency check was
planned but not run in this interrupted first block (see research/routes/MA/HANDOFF.md);
the identity is elementary and can be spot-checked on any pair of tours.

## Counterexamples

Not applicable (proved). Important **non**-fact: (b) does not imply that some component has
negative gain when c(T') < c(T): e.g. gains (-1, -1) sum to -2 requires both negative, but
gains (-3, +1) sum to -2 and only one cycle is negative. A termwise sign argument is
therefore invalid — this is exactly the "superposition obstruction" exploited in DR-MA-001.

## Status

proved (2026-12-01).

## Dependencies

D-MA-001. Used by L-MA-002, DR-MA-001.

## Implications

Localises a cost difference between tours to its alternating cycles; but because gains can
be positive on some cycles and negative on others, "improvement exists" cannot be decided
cycle-by-cycle. This is what makes cycle-exchange local search nontrivial and motivates
DR-MA-001.

## Open Questions

- Is there a class of instances (e.g. all cycles connected-type, or c=1) where a termwise
  sign argument becomes valid? (A sufficient condition for exactness of local search.)

## Review Notes

(empty — not yet reviewed)
