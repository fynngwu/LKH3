# L-MA-002 — Exactness thresholds of 2-opt / 3-opt / cycle exchange (REFUTED; superseded by L-MA-003)

- **Type:** Lemma
- **Route:** M-A
- **Owner:** math-graph (original); route-ma (refutation + supersession, 2026-12-02)
- **Date:** 2026-12-02 (original 2026-12-01)
- **Status:** **refuted** — clauses (i) and (iii) are false as stated (and (ii) only "true by
  accident at too small a scale": it is true for `n ≤ 5`, false for `n ≥ 6`, so the claimed
  bound `n ≤ 7` is also false). Superseded by **L-MA-003** (correct thresholds, proved).
- **Strength:** proved false (the refutation is proved)
- **Provenance:** [ORIGINAL]
- **Review:** refutation internally checked 2026-12-02 (exact rational LP witnesses, brute-force
  re-verified); formal `AUD-V-*` owed
- **Dependencies:** D-MA-001 (the error was here), D-MA-002 (refuted inclusion), X-MA-001

## Statement (original, now refuted)

> (i) `n ≤ 5`: every 2-opt-local tour is optimal;
> (ii) `n ≤ 7`: every 3-opt-local tour is optimal;
> (iii) `n ≤ 7`: every CE-local tour (D-MA-002) is optimal.

**Status of each clause (2026-12-02):**

| clause | as stated | true range | decisive witness |
|---|---|---|---|
| (i) 2-opt-local ⇒ optimal, `n ≤ 5` | **false at `n = 5`** | `n ≤ 4` (vacuous: there is no tour at distance `> 2` from T, L-MA-003 §1) | X-MA-001: `c(T)=60`, every 2-opt neighbour `≥ 60`, `c(T*)=50`, **metric** |
| (ii) at-most-3-local ⇒ optimal, `n ≤ 7` | **false at `n = 6, 7`** | `n ≤ 5` | [L-MA-003](L-MA-003-exact-thresholds-delta-star.md): K6 has 12 separable at-most-3 far targets, with positive metric witnesses |
| (iii) CE-local (strict `N_cyc`) ⇒ optimal, `n ≤ 7` | **false at `n = 5`** | through `n = 4` (vacuous) | [X-MA-001](../counterexamples/X-MA-001-n5-metric-2opt-local-nonoptimal.md) at `n=5` because `N_cyc(5) = N_{≤2}(5)` |

For the *single-trail* reading `N_trail` (D-MA-002 corrected) the exactness threshold is larger;
see L-MA-003 §2 for the exact `(n, N_trail)` table.

## Assumptions

Symmetric costs, no metric assumption (and the refutations hold even for **metric** costs).

## Derivation (the original proof, with the fatal steps marked)

The original argument was: `D = T△T*` is a disjoint union of alternating **cycles**, which are
**vertex-disjoint** and of length `≥ 4`; hence "`c ≥ 2` components ⇒ `n ≥ 8`", "so for `n ≤ 7`
there is one cycle", "for `n ≤ 5` the cycle must be a 4-cycle" (`⇒ N_2`), "for `n ≤ 7` length
`≤ 6` (`⇒ N_3`)". The two invalid steps are:

* *vertex-disjointness step*: `D` is an Eulerian graph of **maximum degree 4**, not 2-regular
  (D-MA-001 corrected). A degree-4 vertex makes `D` a single *trail* that revisits it, and the
  two "components" `D` is split into by a transition system need not be vertex-disjoint — the
  correct resource count is the trail length (`2k` half-edges of each colour), not `4` per
  component.
* *"one component ⇒ one simple cycle"* step (D-MA-002 corrected): a single component can be a
  closed trail that revisits a vertex, which is not in the strict `N_cyc`.

At `n = 5` the alternating substructure of X-MA-001 has `z(D) = 1`, exactly one trail, and
`|D| = 6 > n`: the "`n ≥ 4 + 4`" count is simply the wrong count.

## Evidence

Refutations are exact (integer/rational) and brute-force verified — see L-MA-003 `## Evidence`
and `tsp/routes/ma_graph/exactlp.py --all` (`exactlp.json`): every claimed failure has
(a) an integer cost matrix `c`, (b) the explicit tour `T*`, (c) a complete enumeration of every
neighbour tour `T' ∈ N_X(T)` with `c(T') ≥ c(T)`, and (d) `c(T*) < c(T)`. The `(5,2)`
refutation additionally satisfies all triangle inequalities, so even the metric reading of (i) is
false.

## Counterexamples

X-MA-001 (§2), and the `(6,3)`, `(7,3)` witnesses of L-MA-003.

## Status

refuted (2026-12-02). Clauses (i),(iii) refuted; clause (ii) refuted as stated (its claimed range
`n ≤ 7` is wrong — the true range is `n ≤ 5`). Superseded by L-MA-003.

## Dependencies

D-MA-001, D-MA-002 (both corrected), X-MA-001, L-MA-003 (successor).

## Implications

- "Small-n local search is exact" is a *false* belief from `n = 5` (2-opt and strict cycle
  exchange) and `n = 6` (3-opt); this also kills the n=8 "two vertex-disjoint 4-cycles"
  obstruction story (DR-MA-001).
- The exact thresholds are in L-MA-003 and depend on the *reading* of the move family.

## Correction history

Round 3 removes the intermediate claim “metric version `δ* = 1/17` also exists” as a purported table value; use the verified normalization, exact extrema and witness table in [L-MA-003](L-MA-003-exact-thresholds-delta-star.md). This historical refutation's headline thresholds remain false as originally stated.

**Wrong sentences, quoted verbatim from the 2026-12-01 record:**

> (i) n <= 5: every 2-opt-local tour is optimal;
> (ii) n <= 7: every 3-opt-local tour is optimal;
> (iii) n <= 7: every CE-local tour (D-MA-002) is optimal.

> By D-MA-001, D is a disjoint union of alternating cycles C_1,...,C_c, each of length >= 4, and
> the components are **vertex-disjoint**.

> *Counting step.* If c >= 2 then n >= 4+4 = 8 (two vertex-disjoint even cycles of length at least
> 4). Hence for n <= 7, c = 1: D is a single alternating cycle C and, since T* is a tour,
> T* = T△C.

and the "no counterexample possible" claim

> None can exist in the stated n-ranges (proved).

**Verdict.** All three scored clauses are false (see the table above). The record's own
statement "the components are vertex-disjoint" is the vertex-disjointness step; it fails because
`D` may have degree-4 vertices (D-MA-001 corrected). The "no counterexample possible" sentence is
false: X-MA-001 is one, in a metric instance, at `n = 5`.

## Open Questions

See L-MA-003 (successor) and O-MA-001 (rewritten).

## Review Notes

(empty)
