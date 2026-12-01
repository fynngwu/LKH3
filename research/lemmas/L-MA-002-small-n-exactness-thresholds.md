# L-MA-002 — Exactness thresholds: 2-opt for n<=5, 3-opt and cycle-exchange for n<=7

- **Type:** Lemma
- **Route:** M-A
- **Owner:** math-graph
- **Date:** 2026-12-01
- **Status:** proved
- **Strength:** proved
- **Provenance:** [ORIGINAL] (elementary counting consequence of D-MA-001/D-MA-002; literature check pending — the underlying "k-opt local optima can fail" facts are classical/folklore)
- **Review:** unreviewed
- **Dependencies:** D-MA-001, D-MA-002, L-MA-001

## Statement

For **any** symmetric cost matrix c on K_n:
(i) n <= 5: every 2-opt-local tour is optimal;
(ii) n <= 7: every 3-opt-local tour is optimal;
(iii) n <= 7: every CE-local tour (D-MA-002) is optimal.
Here "2-opt-local" = no cheaper 2-opt neighbour; "3-opt-local" = no tour T' with
|T\T'| <= 3 and c(T') < c(T); "CE-local" = no cheaper tour T' with T△T' a single
alternating cycle. Ties: if the cheapest tour has the same cost as T then T is optimal;
the statements concern existence of a strictly cheaper tour.

## Assumptions

Symmetric costs on K_n. **No** triangle inequality / metric / Euclidean assumption. n >= 3.
Tours undirected.

## Motivation

Makes precise the intuition "small n local search is exact" and localises the first
possible failure: by the proof, multi-cycle obstructions need n >= 8, a single 6-cycle
(3-opt) obstruction needs n >= 6, so the thresholds are sharp as *necessary* conditions.
It converts the vague question "when can local search be trapped?" into exact small-n
statements and identifies n=8 as the minimal size of a genuine superposition obstruction.

## Derivation

Let T be the local tour, T* an optimal tour with c(T*) < c(T). Then T != T* (as edge sets),
so D := T△T* is nonempty. By D-MA-001, D is a disjoint union of alternating cycles
C_1,...,C_c, each of length >= 4, and the components are **vertex-disjoint**.

*Counting step.* If c >= 2 then n >= 4+4 = 8 (two vertex-disjoint even cycles of length at
least 4). Hence for n <= 7, c = 1: D is a single alternating cycle C and, since T* is a
tour, T* = T△C. Moreover |T\T*| = |C|/2 (L-MA-001(a)).

(i) n <= 5: |C| >= 4 and |C| even; |C| = 6 is impossible because a 6-cycle has 6 distinct
vertices and n <= 5. So |C| = 4, |T\T*| = 2, i.e. T* is a 2-opt neighbour of T (a 2-opt
move removes 2 non-adjacent edges and adds 2; its symmetric difference is exactly a
connected 4-cycle, D-MA-002). Then c(T*) < c(T) contradicts 2-opt locality.
(ii) n <= 7: |C| in {4,6} (length 8 needs 8 vertices). Then |T\T*| = |C|/2 <= 3, so T* is a
3-opt neighbour (|T\T*| <= 3), contradicting 3-opt locality.
(iii) n <= 7: c = 1 means T* ∈ N_cyc(T) (D-MA-002), contradicting CE-locality.
If no strictly cheaper tour exists, T is optimal. This proves all three statements.
(The counting step also proves the necessity of n >= 8 for any non-optimal CE-local tour
and of n >= 6 for any non-optimal 2-opt-local tour: a single 6-cycle needs 6 vertices.)

## Evidence

Pure proof; no computation required. The proof is complete; every step is cited to
D-MA-001/D-MA-002 except the elementary fact that a cycle of length 2k uses 2k vertices.

## Counterexamples

None can exist in the stated n-ranges (proved). Sharpness *candidate*: the theorem does not
assert, and we have not proved, that failures exist at n=6 (2-opt) and n=8 (3-opt, CE);
those are the open problems O-MA-001 / C-MA-001. No counterexample to L-MA-002 is possible.

## Status

proved (2026-12-01). Not yet reviewed by V.

## Dependencies

D-MA-001 (decomposition, disjointness), D-MA-002 (neighbourhoods/inclusions), L-MA-001(a)
(length/vertex accounting). Used by DR-MA-001, O-MA-001, C-MA-001.

## Implications

- Local search with the cycle-exchange neighbourhood is an exact TSP algorithm for n <= 7
  (and with 2-opt for n <= 5) — a clean, metric-free exactness statement.
- Any strictly cheaper tour than a CE-local non-optimal tour must differ in >= 2 alternating
  cycles, and at n = 8 exactly two 4-cycles: this is the precise minimal obstruction.
- Suggests a general programme: find the exact threshold function for k-opt and cycle-
  exchange exactness (n >= 8 already forces superposition obstructions).

## Open Questions

1. Is the 2-opt threshold exactly n=6 (does a 2-opt-local non-optimal tour exist at n=6)?
   Counting says it can only be a single 6-cycle (a 3-opt move).
2. Is the 3-opt / CE threshold exactly n=8? (C-MA-001: need the two-4-cycle obstruction
   realized; see DR-MA-001.)
3. Does CE-local = optimal hold for all n (then the threshold is "never")?

## Review Notes

(empty — not yet reviewed)
