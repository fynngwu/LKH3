# DR-MA-001 — Obstruction analysis for cycle-exchange local optima (**VOID — superseded**)

**Round 3 archive note.** The prior version's assignment of “superposition” to `L-MA-004` and its purported `n=6` two-negative-piece result are withdrawn. [L-MA-004](../lemmas/L-MA-004-padding-locality.md) is the corrected padding lemma. The K6 [X-MA-002](../counterexamples/X-MA-002-neighbour-cone-distinguishers.md) witness has one negative subtour piece and one legal tie, and is not unrestricted-trail-local. For two individually infeasible negative pieces and the sharp **unrestricted cyclic-trail** first failure, use [L-MA-005](../lemmas/L-MA-005-cyclic-trail-threshold.md); strict simple cycles first fail at `n=5`, already with a single repeated-vertex trail.

- **Type:** Derivation
- **Route:** M-A
- **Owner:** math-graph (original); route-ma (void-ing, 2026-12-02)
- **Date:** 2026-12-02 (original 2026-12-01)
- **Status:** **superseded** — void. Its conclusion P1 ("`c ≥ 2` cycles") and the n=8
  specialisation depend on the vertex-disjointness step of old D-MA-001 and on L-MA-002 (refuted).
  The genuine local-search-barrier question it was trying to pose is now X-MA-002 / L-MA-004.
- **Strength:** (formerly) proof-sketch; now refuted in its premises
- **Provenance:** [ORIGINAL]
- **Review:** voided internally 2026-12-02 (EXT1-01/02); formal `AUD-V-*` owed
- **Dependencies:** D-MA-001 (was wrong), D-MA-002 (was wrong), L-MA-001 (survives), L-MA-002 (refuted), X-MA-001

## Statement (original)

> P1. `c ≥ 2` (two or more alternating cycles);
> P2. every cycle with negative gain is of *disconnected type*;
> P3. at least one negative-gain cycle exists; consequently every CE-local non-optimal tour has
> `≥ 2` cycles whose negative gains are carried only by disconnected-type exchanges;
> n = 8: `T△T*` must be exactly two 4-cycles `C_1, C_2`, both disconnected type.

**Status of each part (2026-12-02):**

| part | verdict | reason |
|---|---|---|
| P1 | **false** | At `n = 5` (X-MA-001) `D` is a *single* alternating closed trail (one component, `z(D)=1`); "`c ≥ 2`" is not implied by anything. The correct statement is: if a non-optimal CE-local tour exists then `D` has at least … see below; at `n = 5` the proof's own P2 is what holds. |
| P2 | **true but trivial in the needed direction** | A *strict-simple-cycle* exchange with negative gain is exactly a cheaper member of `N_cyc`, so it is excluded by CE-locality. But "disconnected-type" is not an obstruction: the exchange along a single *trail* may still produce a tour (X-MA-001's `D`) and that is what escapes the strict neighbourhood. |
| P3 | **false** | In X-MA-001 the single trail has gain `−10 = c(T*) − c(T)`; "at least one negative-gain cycle" plus "`≥ 2` cycles" is vacuous/false. |
| n = 8 specialisation | **void** | inherits the vertex-disjointness step. |

## Why void (one paragraph naming the vertex-disjointness step)

The argument begins "by D-MA-001 the cycles `C_i` are vertex-disjoint and have length `≥ 4`, so
two cycles occupy `≥ 8` vertices" — that is the **vertex-disjointness step**, and it is invalid:
`D = T△T'` has `deg_D(v) = 4 − 2m(v) ∈ {0,2,4}` (D-MA-001 corrected), so `D` is an Eulerian
graph of maximum degree 4 whose parts (for any transition system) are *edge-disjoint closed
trails* that may share vertices and whose total length is only `2k = |D|`, i.e. no vertex count of
the form "`4` per part" is available. With the step removed, P1 fails at the smallest scale
(`n = 5`, X-MA-001: one trail, `z(D) = 1`, gain `−10`), and therefore P3 and the n=8
two-4-cycle conclusion have no warrant. **Consequently there is no "n ≥ 8 superposition of ≥ 2
vertex-disjoint cycles" barrier at all**; the real question — can several negative-gain pieces
coexist while every single connected exchange is non-negative — is posed afresh in X-MA-002 /
L-MA-004 (it is answered there for the two-piece case in the `z(D) = 2` setting, and at `n = 6`
the strict-neighbourhood failure `(6,3)` of L-MA-003 is exactly such a two-piece superposition).

## What survives

- The elementary observation that a single strict-simple-cycle exchange with negative gain is a
  cheaper `N_cyc`-neighbour (P2's content), which is true by definition and is used in the proof
  of `δ* = 0 ⟺ exactness` (L-MA-003).
- The general shape "CE-local non-optimality is invisible to single simple cycles" — now stated
  as: the obstruction lives in `N_trail ∖ N_cyc` (L-MA-003 §2 gives `δ*(5,N_cyc) = 1/9 > 0`).

## Correction history

> the strict-neighbourhood failure `(6,3)` of L-MA-003 is exactly such a two-piece superposition

Round 3 withdraws this intermediate wording. The two-negative-piece obstruction to *unrestricted one-trail* search is [L-MA-005](../lemmas/L-MA-005-cyclic-trail-threshold.md). The K6 [X-MA-002](../counterexamples/X-MA-002-neighbour-cone-distinguishers.md) witness has a connected difference and only one negative piece in its two-piece support partition.

**Wrong sentences, quoted verbatim:**

> P1. c >= 2 (two or more alternating cycles);

> n=8 specialisation: by D-MA-001 the cycles C_i are vertex-disjoint and have length >= 4,
> so two cycles occupy >= 8 vertices; c >= 2 therefore forces c = 2, |C_1| = |C_2| = 4, and
> n = 8.

> - Any failure of cycle-exchange local search is necessarily a >= 2-cycle superposition with
>   all negative cycles individually move-infeasible. This sharply narrows counterexample
>   search: at n=8 there is exactly one combinatorial wiring type to test.

**Verdict.** Void; see "Why void" above. The claimed "sharply narrowed" search space is empty at
n=8 because the failure already exists at n=5.

## Open Questions

Moved to X-MA-002 / L-MA-004 (superposition), L-MA-003 (thresholds), O-MA-001 (rewritten).

## Review Notes

(empty)
