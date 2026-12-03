# X5-A5-002 — `tsp.mathtools.local.three_opt` omits 16.7% of the 3-opt tour set (80/96 at n = 8) but no missed *improvement* was found in this route's census

- **Type:** Counterexample (instrument defect; **Integrity-Alarm H — reported, not fixed**)
- **Route:** A5 (Round 5)
- **Owner:** a5
- **Date:** 2026-12-03
- **Status:** refuted (the tool's docstring claim "enumerates 3-opt moves" as a complete
  neighbourhood is false); impact on *improvement detection* measured as zero in
  the tested range
- **Strength:** proved (finite exhaustive count) / numerical (impact)
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed — **the Lead / tool owner (`AUX`) must reproduce this on a
  second host before it is propagated** (AGENTS.md §3: an integrity alarm must be
  reproduced by a second party).

## Statement

`tsp.mathtools.local.three_opt_moves(T)` × `local.three_opt(T, move)` does **not**
enumerate the complete 3-opt neighbourhood of `T`.

With `T` the identity tour on `n` vertices, counting distinct neighbour *tours*
(edge sets), and comparing against the exhaustive set `{T' : |T \ T'| = 3}`
enumerated independently by delete-3/add-3:

| n | descriptors emitted | distinct neighbours | distance-3 tours emitted | true distance-3 tours | **missing** |
|---|---|---|---|---|---|
| 6 | 140 | 28 | 18 | 20 | 2 (10%) |
| 7 | 245 | 57 | 42 | 49 | 7 (14%) |
| 8 | 392 | 101 | 80 | 96 | **16 (16.7%)** |
| 9 | 588 | 163 | 135 | 165 | 30 (18.2%) |

The missing tours are the ones not expressible as "cut three edges at positions
`i<j<k` and re-concatenate the three blocks".  A concrete n = 7 witness with
`T = [0,4,2,1,3,6,5]`, cut edges `{(5,6), (1,3), (0,4)}`: the tour with edges
`{(0,1),(0,5),(1,2),(2,4),(3,5),(3,6),(4,6)}` is at distance exactly 3 from `T`,
is a single Hamiltonian cycle, and is emitted by no `(i,j,k,kind)` descriptor.

Note the descriptor count also **over**-counts: 392 descriptors at n = 8 produce
only 101 distinct tours, and `kind = 1` returns the identity tour.  The
docstring's "three of which are 2-opt moves in disguise" is therefore a
mis-description of the multiplicity, not of the coverage.

## Assumptions

Identity tour; undirected edge sets; "distance 3" = `|T \ T'| = 3` (2-opt
distance).  The count is a property of the generator, independent of any matrix.

## Evidence

Command::

    .venv/bin/python -m tsp.routes.r5_a5.census      # selftest item 5 prints 80/96 at n=8

Reproduction snippet used for the table::

    from tsp.mathtools import local, enumerate as en
    from tsp.routes.r5_a5 import census as C
    T = list(range(8)); ET = C.edges_of(T)
    got = {C.edges_of(tp) for tp in (local.three_opt(T, m) for m in local.three_opt_moves(T)) if tp}
    true = {C.edges_of(S) for S in en.iter_tours(8) if len(ET - C.edges_of(S)) == 3}
    len({e for e in got if len(e - ET) == 3}), len(true)      # -> 80, 96

## Impact measured (the important part)

**No missed improvement was found.**  Over 102 2-opt optima from 78 clustered
instances (n = 7, 8; seeds 1..39), comparing

    min gain over local.improving_moves(D, T, families=("3opt",))   vs   census.best_3opt(D, T)

the shared tool never failed to detect an improving 3-opt move: **0 misses in
102**.  Reason: at a 2-opt optimum the improving moves in this instance family
were, in every case tested, also sequential-LK-expressible, and those forms are
inside the generator's coverage.  The defect is a **coverage** defect that has
not (yet) translated into a **false-negative improvement test**.

This record does **not** say the tool is safe.  It says the defect is real and
the impact is unmeasured outside n <= 9 clustered instances; in particular
`local.is_k_opt_local(D, T, 3)` and `local.neighbours_exhaustive` are *different*
functions (the latter is independent and correct), but any caller using
`improving_moves(families=("3opt",))` or `descend(families=("3opt",))` to claim
"no improving 3-opt move exists" is relying on an incomplete neighbourhood.

## Recommendation to the Lead

1. Fix in `tsp/mathtools/local.py` (A5 must not edit it): enumerate the
   distance-exactly-3 tour set directly (delete 3, add 3, single-cycle check, as
   in `tsp/routes/r5_a5/census._dist3_tours`), or enumerate reconnection
   patterns over *all* partitions of the three paths into arcs rather than only
   block concatenations.
2. Until fixed, prefer `local.neighbours_exhaustive(D, T, 3)` for complete 3-opt
   statements at small n, or `census.best_3opt`.
3. A successor should re-run the 0/102 impact measurement at n = 10 and on
   non-clustered instances before declaring the impact benign.

## Status

Defect: proved.  Impact: 0 misses in 102 checks (n <= 8, clustered only), so
"benign in the tested range", not "benign".

## Implications

- Any Round-x conclusion of the form "complete 3-opt descent" that was
  implemented with `local.descend(families=("3opt",))` is a statement about a
  *restricted* 3-opt set, not the full one.  Check before reuse.
- A5's own records are unaffected: `census.best_3opt` is the exhaustive tour set.

## Open Questions

Is there an instance where the omitted 16.7% contains the *only* improving 3-opt
move?  The class is non-empty at n = 7 (`X5-A5-001` shows 2-opt optima improvable
by 3-opt exist), so the question is whether any such optimum's improving move is
of the omitted form.  A targeted search over 3-regular matrices at n = 7, 8 is
the smallest decisive experiment.

## Lead reproduction (second party, 2026-12-03)

Reproduced independently with a different code path (own edge-set builder,
`en.iter_tours` for ground truth, no use of `r5_a5.census`):

| n | distinct 3-opt tours emitted | distance-3 tours | missing |
|---|---|---|---|
| 6 | 28 | 20 | 2 (10.0 %) |
| 7 | 57 | 49 | 7 (14.3 %) |
| 8 | 101 | 96 | 16 (16.7 %) |
| 9 | 163 | 165 | 30 (18.2 %) |

Identical to the author's table, so the alarm is **confirmed** and is now
propagated (see `research/notes/tool-mathtools.md` and the warning added to
`tsp/mathtools/local.py`).

**Impact correction — the miss is NOT improvement-neutral.** The record's
headline says "no missed *improvement* was found in this route's census"; that
holds for the census instances (clustered L1 at 2-opt optima) but not in general.
Using the identity tour and 40 random L1 matrices per `n`, the best 3-opt
improvement available in the true distance-3 set is strictly better than the best
improvement the generator can reach in **3/40 (n=6), 3/40 (n=7), 5/40 (n=8),
4/40 (n=9)** instances, i.e. roughly 8–12 %. Any earlier statement of the form
"best 3-opt improvement = X" computed with this instrument is therefore a
*lower bound* on the true best 3-opt improvement, never an equality. The
direction of the error is safe for A5's own negative conclusion (coarse
reordering ≤ 3-opt still holds a fortiori), but unsafe for any claim of the form
"3-opt finds nothing here".
