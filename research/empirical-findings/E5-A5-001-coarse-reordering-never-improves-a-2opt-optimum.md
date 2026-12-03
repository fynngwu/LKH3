# E5-A5-001 — Coarse (between-cluster) reordering is never an improvement at a 2-opt optimum: exact census, 10 clustered instances, n = 6..10

- **Type:** Empirical Finding
- **Route:** A5 (Round 5)
- **Owner:** a5
- **Date:** 2026-12-03
- **Status:** numerically-supported (exhaustive over every tour at n <= 10 for the enumerated instances)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] exhaustive census, `tsp/routes/r5_a5/census.py` + `run_census.py`.
- **Review:** unreviewed
- **Dependencies:** E-MD-001 (2-opt landscape statistics), E4-QV-001 (3-opt descent K = 1)

## Statement

For clustered instances with `n <= 10` (3–4 clusters, Euclidean integer matrices
and L1/Manhattan integer matrices), at **every 2-opt optimum**, the exact best
improvement obtainable from the move set

> **coarse** = reorder clusters only: permute the cluster occurrences and the
> direction of each cluster, keeping each cluster's internal vertex order fixed

is **0** (no improving coarse move exists), in **all 10 instances and 17 of 17
2-opt optima**.  Meanwhile the best 3-opt improvement is strictly negative at
**5 of 17** of these same 2-opt optima, and the best fine move
("reorder inside one cluster only") is strictly negative at **4 of 17**.

Consequently the residual error of a 2-opt optimum in this family is
**entirely fine-scale**: it is never repaired by re-deciding the between-cluster
order, only by a within-cluster or a genuine 3-opt exchange.  The operation that
the multigrid analogy calls "the coarse correction" is *dominated* at every local
optimum measured here.

## Assumptions

- Distances are **integer**, used exactly as generated: Euclidean rounded
  (`np.rint` of the float Euclidean distance) for `kind="euclid"`, and exact
  Manhattan for `kind="l1"`.  No float comparison enters any decision: every
  gain is an integer sum of matrix entries, so ties are exact.
- Clusters are contiguous label blocks, fixed in advance (they are *not*
  discovered by the method).  This is the generous case for the coarse operator:
  the partition is the one the analyst would hand a multigrid scheme.
- "coarse" preserves each cluster's internal order **as the vertex sequence of
  that cluster in the incumbent's own tour** (for a cluster split over several
  runs, the concatenation of those runs, either direction).  This is the
  strongest reading of "fix each cluster's internal order" that keeps the
  cluster-at-slot pattern; a *weaker* coarse that also permutes slot boundaries
  is still a subset of the cluster class and was checked to be no stronger here.
- 3-opt is the **tour set** at 2-opt distance exactly 3, enumerated exhaustively
  by delete-3/add-3 (see `census._dist3_tours`), not by a move generator.

## Motivation

Round-5 Q3 asks whether the residual error of a local optimum has an identifiable
multi-scale structure.  The multigrid analogy predicts that a coarse
(between-cluster) correction should carry part of a residual that a fine
(within-cluster) correction cannot see.  The round brief warns that coarse 2-opt
on contracted fixed paths is usually the same operation as fine 2-opt; this
record measures, exactly, whether the *strongest* coarse reading ever does
anything the fine neighbourhoods do not.

## Derivation

Not a derivation: an exhaustive census.  At a fixed tour `T`, each of the four
move sets is minimised exactly:
`g_set(T) = min_{T' in set(T)} [c(T') - c(T)]`; `g < 0` means an improving move exists.

## Evidence

Command (regenerates every number)::

    .venv/bin/python -m tsp.routes.r5_a5.census          # selftest
    .venv/bin/python -m tsp.routes.r5_a5.run_census      # census, ~2.5 min
    # writes tsp/routes/r5_a5/data/census_full.json

| instance | n | kind | tours | 2-opt optima | with g3 < 0 | with g_coarse < 0 | with g_fine < 0 |
|---|---|---|---|---|---|---|---|
| c3x2_e1   | 6 | euclid | 60 | 2 | 1 | **0** | 0 |
| c2x3_e1   | 6 | euclid | 60 | 1 | 0 | **0** | 0 |
| c3x2_l1   | 6 | l1 | 60 | 2 | 0 | **0** | 0 |
| c4x2_e1   | 8 | euclid | 2520 | 1 | 0 | **0** | 0 |
| c4x2_l1   | 8 | l1 | 2520 | 2 | 0 | **0** | 0 |
| c3x3_e1   | 9 | euclid | 20160 | 1 | 0 | **0** | 0 |
| c3x3_l1   | 9 | l1 | 20160 | 2 | 0 | **0** | 0 |
| c3x3_e2   | 9 | euclid | 20160 | 1 | 0 | **0** | 0 |
| c2x5_e1   | 10 | euclid | 181440 | 6 | 4 | **0** | 4 |
| c3x3_2_l1 | 10 | l1 | 181440 | 2 | 0 | **0** | 0 |
| **total** | | | | **17** | **5** | **0** | **4** |

Every tour of every instance with `n <= 9` was enumerated; at `n = 10` all
181 440 tours were enumerated for the optimum and the 2-opt optima.

The same statistic at *seeded random incumbents* (12 per instance, 120 total)
gives `g_coarse < 0` at 97/120 — i.e. the coarse move is perfectly capable of
improving a bad tour; it simply never survives 2-opt descent.  **This is the
key contrast:** the coarse operator has power far from local optima and zero
power at them.

`data/census_full.json` also carries every incumbent's full row
(`tour, cost, delta, g2, g3, gcoarse, gfine, macro`) so the table can be rebuilt
without the raw tours.

## Counterexamples

Searched for: a 2-opt optimum with `g_coarse < 0`.  Found in **0 of 17**
2-opt optima and in **0 of 17** LK-stable optima (the LK-stable set equals the
2-opt-optimum set here).  See `X5-A5-001` for the one *near*-miss structure:
the tour `[0,2,3,1,5,4]` in `c3x2_e1` is a 2-opt optimum with `g_coarse = 0`
but `g3 = -7`.

## Status

Numerically supported 2026-12-03, exhaustive over tours at `n <= 10` for these
instances; a conjecture about larger `n` and about non-clustered instances is
**not** claimed.

## Dependencies

- `tsp/routes/r5_a5/census.py` (move sets, selftest),
  `tsp/routes/r5_a5/run_census.py` (instances, driver).
- `tsp/mathtools/enumerate.py` (`iter_tours`, exhaustive tour enumeration).
- **Not** `tsp.mathtools.local.three_opt` — see `X5-A5-002`.

## Implications

- A multigrid-style coarse correction at a local optimum has no residual to
  work on in this family.  The "multi-scale structure" of the residual error is,
  at the 2-opt-optimal end, **one-scale**.  Q3's answer from this census is
  negative.
- Corollary for algorithm design: a coarse-space search is only worth running
  *before* descent, not after it.  That matches the standing negative list
  ("exact window/segment local optimisation on mature LKH tours has near-zero
  yield", R2 0 ppm).
- The one genuine multi-scale signal is the 3-opt one: 5/17 2-opt optima are
  improvable by 3-opt, and the 3-opt improvement is **not** in the coarse
  direction.

## Open Questions

1. Does `g_coarse = 0` at every 2-opt optimum hold for *non-clustered* (uniform)
   instances and for `n = 11..12`?  The mechanism is unclear, so this is not
   automatic.
2. The threshold: at what tour quality does the coarse move switch from "improves
   ~80% of the time" (random incumbents) to "never"?  A census of the coarse
   gain as a function of `delta` would give the boundary.
3. Is `g_coarse = 0` implied by 2-opt optimality algebraically, for *any*
   partition?  If yes it is a Lemma, not an observation: the coarse move would be
   provably contained in the 2-opt closure.

## Review Notes

Unreviewed.  The generator defect in `tsp.mathtools.local.three_opt` recorded in
`X5-A5-002` does **not** affect this record (3-opt here is the exhaustive tour
set), but any earlier Round-x record that used `local.three_opt` for a
*complete* search may.
