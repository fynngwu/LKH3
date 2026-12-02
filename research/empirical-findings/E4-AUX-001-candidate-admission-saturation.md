# E4-AUX-001 — Candidate admission at k nearest neighbours is near-saturated for k ≥ 5, and coordinate-based geometry is invalid on EXPLICIT instances

- **Type:** Empirical Finding
- **Route:** AUX (Lead)
- **Owner:** lead
- **Date:** 2026-12-02
- **Status:** numerically-supported
- **Strength:** numerical
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed (Lead's own independent check of a claim by route RK; RK's
  original is E4-RK-001, X4-RK-001)
- **Dependencies:** E4-RK-001, X4-RK-001, `tsp/harness.py` (`read_tour` returns
  1-based ids; positions must be mapped before adjacency), reference tours in
  `data/raw/tsplib/tours/`

## Statement

For a TSPLIB instance with coordinates and a reference optimal tour `T`, let
`N_k(v)` be the `k` nearest vertices to `v` by Euclidean distance. Then, at
`k = 5`:

| instance | n | per-vertex ceiling (tour-neighbour in `N_5`) | tour edges kept by `N_5` (either side) |
|---|---:|---:|---:|
| a280 | 280 | 553/560 = 0.988 | 280/280 = 1.000 |
| att532 | 532 | 995/1064 = 0.935 | 523/532 = 0.983 |
| pr1002 | 1002 | 1895/2004 = 0.946 | 985/1002 = 0.983 |
| d1291 | 1291 | 2448/2582 = 0.948 | 1235/1291 = 0.957 |
| fnl4461 | 4461 | 8731/8922 = 0.979 | 4426/4461 = 0.992 |

and the rank of a tour edge among its endpoint's neighbours is tiny
(median 1, 90th percentile 2–4). Lowering `k` creates real losses
(pr1002: ceiling 0.715 at k=2, 0.831 at k=3; d1291: 0.857 at k=2), and raising
it saturates (pr1002: 0.980 at k=8, 0.986 at k=10).

**Consequence.** Any *admission* rule that selects `k ≥ 5` candidates per node
from a pool that contains the tour edges has essentially no headroom: plain
distance ranking already attains 94–100 % of the achievable ceiling. This
corroborates route RK's counting argument (E4-RK-001) by an independent
measurement, and explains why the Lead's candidate-reordering probe
(`research/notes/lead-round4-candidates.md`) found ordering effects at the noise
level.

**Corollary (new, and a warning for every geometry route).** `pa561` is an
`EXPLICIT` (full matrix) instance: coordinates in the file are labels, not
positions. Coordinate-based kNN attains 7/1122 = 0.006 on it — i.e. the
measurement is meaningless, not the instance. `si535`, `si1032`, `pa561` and
`si175` in the frozen test suite are EXPLICIT; **no geometric feature may be
computed from their coordinates.** They must either be excluded from
geometry-feature experiments or handled through the distance matrix.

## Assumptions

Euclidean coordinates (EUC_2D / ATT / GEO as parsed by the harness), the
published reference tours in `data/raw/tsplib/tours/` (all 22 verified as
permutations with recomputed lengths equal to the published optima), ties broken
arbitrarily by `np.argsort`. `att532` and `a280` are pseudo-Euclidean/ATT; the
rank statistics are reported under the harness's own distance definition only
for the length check, not for kNN.

## Motivation

The Round-4 programme's most obvious lever was "learn a better candidate score".
This finding bounds that lever from above before any model is trained, and
redirects effort: the only remaining headroom at the candidate level is
*compressed* sets (k = 1–2), where a score must beat plain distance ranking by
keeping tour edges that kNN drops.

## Evidence

One script, deterministic, no random seeds:

```python
t = [v-1 for v in read_tour(tour_path)]           # positions: t[i] is the vertex at slot i
pos_of = {v: i for i, v in enumerate(t)}
# neighbours of v are t[pos_of[v]-1] and t[pos_of[v]+1]  (NOT t[v±1])
```

The first version of this check indexed the tour array by vertex id rather than
by position and produced containment ≈ 0.01–0.02 everywhere; it was discarded.
This is recorded because the same off-by-mapping error would corrupt any
tour-adjacency statistic computed from these files.

## Counterexamples

None found for the statement as scoped. The `pa561` row is a counterexample to
the *applicability* of coordinate geometry, not to the saturation statement.

## Status

numerically-supported (2026-12-02). Verified against RK's independent counting
argument; not yet promoted to `proved` (it is a finite measurement over six
instances, not a theorem).

## Implications

- Learned candidate admission at k ≥ 5 is a dead end; do not spend compute on it.
- Geometric features must be validated on EUC_2D/ATT/GEO instances only, and the
  four EXPLICIT instances in the test suite need a separate feature path.
- The live candidate question is compressed sets (k = 1–2) — and there the
  question is whether *any* score keeps more tour edges than distance ranking,
  which is a well-posed ranking problem with a hard ceiling to beat.

## Open Questions

1. At k = 2, can a score that uses the α/dual information keep more tour edges
   than plain distance ranking (pr1002 ceiling 0.715)? That is a clean target.
2. Does the compressed-set regime help end-to-end (2× cheaper trials, ~15 % of
   optimal edges unreachable), or is the loss fatal? One pre-registered run.
