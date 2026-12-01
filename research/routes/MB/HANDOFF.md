# HANDOFF — MB (math-geom) — generation 2 → successor

**Status:** launched, then STOPPED by Lead after ~20 min (first work block only
partly executed). No KB records written yet. So far ONLY the geometry toolkit
exists and is partially debugged.
**Generation:** gen-2 (this session; gen-1 = never started) → successor
**Last updated:** 2026-12-01 21:35
**Context trigger:** Lead ordered STOP mid-block (before experiments ran).

## What exists on disk (exact state)
- `tsp/routes/mb_geom/mbgeom.py` — exact-predicate geometry toolkit. NO
  `--selftest` yet (unfinished bullet from the task). Contents:
  - `parse_tsplib` (EUC_2D/CEIL_2D, keeps float coords), `dist_matrix` (nint),
    `tour_cost`, `tour_edges` (canonical (min,max)).
  - `Grid`, `pair_list(C,R)`, `nearest_neighbour_dists(C)` (grid doubling,
    O(n) fallback).
  - `lune_blocked_pairs(C,ii,jj,beta,closed=True)`: exact integer test of
    "third point in the closed beta-lune" via
    `(2-beta) d(a,c)^2 + beta d(b,c)^2 <= beta(2-beta) d(a,b)^2` (and the
    symmetric inequality); beta = round(beta*1e6).
  - `beta_skeleton(C,beta,Rmax=None)` (Rmax default = max nearest-neighbour
    distance), `in_lens_flags`, `lens_contains`, `lens_crowding`,
    `exclusions_from_blocker`.
  - `delaunay_graph(C)` via scipy Delaunay on an exactly-jittered integer copy
    (1e-6-unit id-dependent offsets; union of all triangulations semantics
    only approximate — see BUGS).
  - `delaunay_order_k(C, k)` — brute-force O(n^. ) min-#interior-points witness
    per edge (n ≲ 150 only).
- **Known bugs / unfinished:**
  1. `beta_skeleton` returns ~0 edges for random n=20 point sets even though
     `lens_contains` alone is correct on a unit test and `delaunay_graph`
     works → the integrated ballistic/blocked path still has a bug. Debug
     `lune_blocked_pairs` on a 4-point case next: `lens_contains(P,0,1,3)`
     verified True, so check the object-dtype comparison arithmetic
     (`x[a:a+1]` slicing fix was applied but never re-verified end to end).
  2. `delaunay_graph` uses QJ jitter (not exact cocircular handling) — must be
     replaced by the exact empty-circle feasibility test used in
     `tsp/analysis/struct/counterexamples.py:delaunay_graph` before any record
     claims exactness.
  3. `pair_list` / `Grid` "Rmax subset" check was FAILING in the last run
     (`DT subset Rmax: False`) — likely Rmax from nearest-neighbour distance is
     NOT a superset of all Delaunay edges (expected: a Lune-empty (Gabriel)
     edge has both endpoints connected, but a DT edge only has empty lune w.r.t.
     the DT constraint, so this is a *statement about the candidate filter*, not
     a bug: Rmax filter is over the *blocking* argument, not over DT).

## Mathematical work done (in-head, NOT yet written to a record)
Complete proofs sketched for L-MB-001 (see REPORT.md stub for the statements):
uncrossing (on optima, not all tours), swap-argument for the sharp lens/β
condition (β* = √2, conditional on the optimal tour containing that edge), the
2-opt failure ⇒ non-Delaunay edge ⇒ lens-crowded set, the convex-position
theorem, and the two V^4(exact-integer)-vs-V^4(boolean-membership) codes of
X-MC-001. All of this is in `research/notes/mb-geom.md` (lab notebook, written
at STOP) — reproduce from there.

## Next concrete mathematical questions (unchanged priority order)
1. Write L-MB-001 (D-MB-001/002 definitions) verbatim from the notebook proofs
   and get an AUD-V review; the sharp-β lemma needs the grader check on
   "the lens argument only applies IF the optimal tour contains the edge".
2. Order-k Delaunay exhaustively at n ≤ 12 (Held–Karp) — **must** be run;
   current guess: DT ⊆ order-2 and β* = √2-lune ON = order-2 (Oleg Musin /
   "order-k Delaunay" chain), so the test is really "≤" vs "=" plus the
   counterexample at k=1.
3. K-skeletons (KK- and OGK-skeleton have degree ≤ K → do not contain the
   optimal tour for n > K); Yao graph (k-direction cones) — counterexample
   easy; find the minimal k where 😊 (probably none: adaptive cones needed).
4. Filter table (E-MB-001): non-crossing, β=√2-lune, order-2 DT, hull-layer,
   cluster-cut on the 10 dev instances (+pla7397/vm1084 for CEIL_2D); use
   `/tmp/r3/tours/<inst>/seed*.tour` (LKH tours persist there).
5. Trap-rate experiment (C-MB-001): build lens-crowded instances
   (`lens_crowding` helper) and measure 2-opt/3-opt trap rate exactly at n≤12.

## Must-read files and knowledge IDs
`research/MATHEMATICS_PROGRAM.md` §2; `research/audits/EXT-2026-12-02-external-review-1.md`
(EXT1-07 = launch M-B; last paragraph of EXT1-04 = M-C hands M-B the
non-Delaunay *mechanism* question); `research/counterexamples/X-MC-001*.md`
(8-point instance, non-DT optimal edge); `research/empirical-findings/E-MC-001*.md`
(edge-rank law); `research/notes/mb-geom.md` (this session's proofs).

## Resource / coordination notes
Pin to core 13 (`taskset -c 13`); ≤2 processes; ~3 GB RAM. Use
`/home/wufy/projects/LKH3/.venv/bin/python` (numpy 2.5.5, scipy 1.18.1).
`tsp/mathtools/` does NOT exist (lack of it is a blocker for exact Held–Karp:
the only exact solver present is `/tmp/r3/bin/hk` (C helper) and
`tsp/analysis/struct/allopt.c`/`enumtours.c`; check they still exist before
relying on them).
