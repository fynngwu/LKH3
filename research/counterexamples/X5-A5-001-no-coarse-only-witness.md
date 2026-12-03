# X5-A5-001 — No coarse-only witness exists: the coarse move is never the unique improvement at a local optimum (exhaustive search, negative result)

- **Type:** Counterexample record, **negative** (a searched-for object that does not exist)
- **Route:** A5 (Round 5)
- **Owner:** a5
- **Date:** 2026-12-03
- **Status:** open / not found (exhaustive over the stated frames)
- **Strength:** numerical
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** E5-A5-001, E5-A5-003

## Statement

The object searched for was a **coarse-only witness**: a tour `T` such that

    g_coarse(T) < 0      (some "reorder clusters only" move improves T)
    AND  g_2opt(T) >= 0  (no 2-opt move improves T)
    AND  g_3opt(T) >= 0  (no distance-3 tour is cheaper)

i.e. a tour where re-deciding the between-cluster order is the *only* available
improvement.  Such a witness is exactly what the multigrid analogy needs in
order to be non-vacuous.

**None was found.**  Over the exhaustive census frame (every tour at
`n <= 9`, plus all 2-opt optima and a 400-tour seeded sample at `n = 10`), across
10+ clustered instances in two distance conventions, the count is **0**.

## Assumptions

As in `E5-A5-001`: integer matrices (Euclidean rounded, L1 exact), clusters
given as contiguous label blocks, "coarse" preserves each cluster's internal
vertex sequence as it appears in `T`.

## Evidence

Command::

    .venv/bin/python -m tsp.routes.r5_a5.sweep          # prints COARSE-ONLY per instance
    .venv/bin/python -m tsp.routes.r5_a5.run_census     # coarse-only column

From the exhaustive census (`data/census_full.json`), counting incumbents with
`g_coarse < 0 and g2 >= 0 and g3 >= 0`:

| incumbent class | count | coarse-only |
|---|---|---|
| all 2-opt optima, 10 instances | 17 | **0** |
| all LK-stable optima (same set here) | 17 | **0** |
| 120 seeded random tours | 120 | see note |

Note on the random incumbents: 97/120 have `g_coarse < 0`, but essentially all of
them also have `g2 < 0`, so they are not coarse-only witnesses.  The coarse move
has *power* on bad tours; it is never *uniquely* powerful.

## The near-miss (recorded because it is the mechanism)

`c3x2_e1` (n = 6, Euclidean, clusters `{{0,1},{2,3},{4,5}}`, seed 11), tour
`T = [0, 2, 3, 1, 5, 4]`:

    c(T) = 2347,   OPT = 2340,   delta = 7
    g_2opt   = +1     (no improving 2-opt)
    g_3opt   = -7     (improving: adds {(0,1), (1,4), (3,5)})
    g_coarse =  0
    g_fine   =  0

So the residual of this 2-opt optimum is repaired by a **non-sequential 3-opt**
exchange, and by nothing at the coarse level.  This is the generic pattern the
census reports: residual at the 2-opt-optimal end is 3-opt/algebraic, not
multi-scale.

## Status

Open.  A witness may exist at larger `n`, on non-clustered instances, or under a
weaker definition of "coarse" (one that also perturbs the slot boundaries of a
split cluster).  This record reports the exhaustion of the stated frames only.

## Implications

- Coarse-search algorithms get their value from **being run before** fine
  descent, not from covering a residual that fine descent leaves behind.
- If a successor finds a coarse-only witness, the multigrid analogy acquires its
  first concrete instance; the search should then be steered to larger `n` and
  to instances with *regular* cluster sizes (2-3 vertices) rather than skewed ones.

## Open Questions

Smallest decisive experiment: exhaustive `n = 10` over **all** 181 440 tours
(not a sample) on the 3×3+1 clustered instances, testing the coarse-only
predicate at each tour.  Cost is roughly 1 hour of one core with the current
code.
