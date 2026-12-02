# E4-RK-001 — Candidate-set admission is saturated: a learned admission rule has no headroom at k >= 5

- **Type:** Empirical Finding
- **Route:** RK
- **Owner:** rk
- **Date:** 2026-12-02
- **Status:** numerically-supported
- **Strength:** numerical
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** E-MC-001 (edge-rank law), MF-01 (feature-guided candidate ordering)

## Statement

For the Round-4 dev instances (n = 1002–2392), take as candidate list of a node
the edges from that node that are in the rank-stratified row set (positive tour
edges plus non-tour edges sampled with endpoint rank <= 4, negatives ~1 per
rank bucket), and let an ordering *admit* the k lowest-scored edges. Then

  admitted / min(2, #tour edges of that node present)  >=  0.988  at k = 5,
                                                    =   1.000  at k = 10,

for **every** ordering tried, including a uniformly random score
(0.997–1.000 at k = 5). Because tour edges have degree 2, the denominator
min(2, ·) is the exact per-node ceiling, so admission at k >= 5 is not
measurably below its maximum for any score.

## Assumptions

EUC_2D and integer TSPLIB distances; reference tours are TSPLIB tours where
present and LKH near-optimal tours otherwise (labelled); the row set is built by
endpoint-rank stratification up to rank 4. The statement is about *this row
construction*, which is what an LKH-size (5–10) candidate list sees after its
own construction; it is not a statement about sets smaller than 2 edges/node.

## Motivation

A learned candidate-admission rule ("replace the dual with a classifier") was the
Lead's proposed deployment target for the RK route. Before training anything we
measured how much room such a rule has. The answer decides whether the route can
produce a solver mechanism at all.

## Derivation

Degree-2 ceiling: in any tour each node has exactly two incident tour edges, so a
node's candidate list can hold at most 2 tour edges regardless of k. Admission
quality is therefore bounded by min(2, available) at the numerator and saturates
as soon as k >= 2 and the list contains both tour edges. With a rank-stratified
list the two tour edges of a node are present with high probability (E-MC-001:
> 0.91 of tour edges have minrank <= 2), so the bound is reached almost always.

## Evidence

- Code: `tsp/routes/r4_rk/src/rkadmit.py` (metric) over
  `tsp/routes/r4_rk/src/rkbuild.py` rows (`--tag g0`, dev, 9 instances).
- Command: `.venv/bin/python tsp/routes/r4_rk/src/rkadmit.py`
- Per instance admission/ceiling at k=5 with rank-ordering:
  pr1002 0.988, fl1400 0.998, nrw1379 0.998, c_r4_dev1 0.998, d1291 0.996,
  d1655 0.998, g_r4_dev1 0.998, u_r4_dev1 0.999, pr2392 1.000.
  Random control at k=5: 0.997–1.000. k=10: 1.000 in all cases.
- Data: `tsp/routes/r4_rk/data/ds_g0_*.npz`, `manifest_g0.json`.

## Counterexamples

The statement is a *negative* result; the obvious objection is that
stratification inflates admission. It does, and that is the point: any set that
already contains the tour edges cannot be improved by re-scoring. A regime with
headroom is k = 1–2 edges/node (not measured here).

## Status

numerically-supported, 2026-12-02; scope = 9 dev instances, n=1002–2392, k=5 and
10, rank-stratified row construction.

## Dependencies

E-MC-001 supplies the rank distribution that makes both tour edges nearly always
present; MF-01 is the method family.

## Implications

- A learned admission/ordering score cannot be expected to beat alpha *at equal
  candidate count* when the count is 5–10 and the pool already contains the tour
  edges. Consistent with the Lead's measurement that a (deliberately wrong)
  ordering on pr2392 changed the 100-trial result by about one seed's noise.
- The only membership regime with headroom is a *compressed* set (1–2 edges per
  node). Whether a learned rule beats alpha there is open.
- For the RK loop this means the deliverable must be judged end-to-end
  (gap at equal budget), never by ranking metrics — the ranking metrics are
  saturated by construction.

## Open Questions

1. At k = 1 and k = 2 edges/node, what fraction of tour edges does an alpha
   order keep vs a learned score? (Cheap, offline, decisive for the route.)
2. Does a compressed candidate set with a learned admission change LKH end-to-end
   at equal budget, or does LKH's own repair (AddCandidate/ResetCandidateSet)
   neutralise it?

## Review Notes

(vacant — for V)
