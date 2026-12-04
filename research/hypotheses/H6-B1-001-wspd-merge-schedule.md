# H6-B1-001 — WSPD-pair merge schedule beats distance-greedy IPT merging on mixed/multi-scale instances

- **Type:** transfer hypothesis
- **Route:** B1
- **Owner:** b1-geometry
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B1-001 (WSPD gateway/decomposition), K6-B1-010 (playlist),
  K6-B1-004 (measured recall of gateway graphs — the reason this is DECOMP-only)
- **Target module(s):** DECOMP, MERGE
- **Regime:** EUC_2D, n ∈ {5k, 10k, 20k}, clustered / mixed / multi-scale; budget 60–120 s
- **Priority:** 3+5+3+4+4−3−3 = +13 (gain 3, match 5, maturity 3, cheap 4, novelty 4; overhead 3, difficulty 3)

## Statement
On clustered and mixed instances, merging K sub-tours built on WSPD-defined regions
(in WSPD order, with each merge's ports chosen by exact DP over the region boundary)
reaches a shorter tour at equal wall-clock than building K sub-tours of the same
sizes and merging them with LKH's IPT, by ≥ 0.3 % mean tour length over 5 seeds on at
least 2 of the 3 dev instances {c5k, u5k, and one clustered-mixed dev instance chosen by S1
(the harness has no mixed dev instance; `m5k` is val-split and may not be tuned on)}.

## Mechanism
WSPD pairs certify that two regions are *closest at their own scale*: every pair of
points is covered once, and the separation s bounds the aspect ratio of the pair
[LIT]. A merge schedule built on those pairs therefore merges regions that a near-
optimal tour must connect anyway; IPT, in contrast, merges whatever two tours happen
to be shortest to splice, with no scale information. The invariant that makes it work
is **pair coverage**: for any two regions the schedule visits, there is a unique
certificate pair whose separation is ≥ s·max(radius), so the merged partial tour
cannot be forced to leave the pair's neighbourhood to reconnect. The redundancy
removed: IPT re-derives scale information from the current partial tour at every
merge (O(n) scan per merge, O(n log n) per schedule), whereas the WSPD computes it
once.
Direct evidence that the *edge* view of the same structure does not work: gateway
graphs at 3n–16n edges hold only 9–33 % of tour edges ([MEASURED], K6-B1-004);
therefore the transferable object is the pair/schedule, not the gateway edge.

## Prediction (pre-registered)
Metric: tour length at 120 s wall (final incumbent), per instance, paired over 5
seeds. Direction: WSPD schedule ≤ IPT schedule. Magnitude: mean relative improvement
0.3–1.5 %; on u5k improvement likely ≈ 0 (uniform data has no scale hierarchy —
predicted failure on u5k counts as *mechanism confirmation*, not falsification).
Comparison unit: per-instance paired difference.

## Falsification condition
Falsified if the mean relative improvement is < 0.15 % on both c5k and the S1-chosen
mixed dev instance, or if the paired sign test gives p > 0.2 on those two combined (10 pairs).

## Known blockers from Rounds 1–5
- `PRIOR_COVERAGE.md` §0.7 lists "hierarchical decomposition boundary cycles" as a
  standing negative. **Mechanism-level difference:** that line cut a partition and
  paid an unbounded boundary; this line merges over *separation certificates* and
  pays a boundary bounded by the WSPD pair count (O(s²n) pairs) [LIT]. If the
  experiment's own boundary (number of edges crossing region boundaries) is not
  smaller than the Round-4 partition's, the difference is not operative and the
  hypothesis must be abandoned.
- `E5-A8-003` closed multilevel coarsening *as an exact solver* in the `FIX`
  objective. This hypothesis does not claim exactness; it claims a *schedule*.
  Still, the compressed-tour machinery of `tsp/mathtools/coarsen.py` should be used
  for the merges rather than re-implemented.
- `CANDIDATE_SET_TYPE=DELAUNAY` (prior) already shows a geometric structure helps
  *candidate generation*; this hypothesis uses the structure much earlier (before
  the candidate list exists), so it is not that line.

## Minimal experiment
| item | value |
|---|---|
| instances | c5k, u5k (dev) + one S1-chosen mixed/clustered dev instance |
| control | LKH 120 s, identical seeds; K-subtour + IPT merge with the *same* region sizes but regions chosen by k-means |
| budget | 120 s per run, 5 seeds, single process (`OMP_NUM_THREADS=1`) |
| seeds | 5 (1..5) |
| success threshold | mean improvement ≥ 0.3 % on c5k and the S1 mixed dev instance (paired), u5k within ±0.2 % |
| cost estimate | 3 instances × 3 arms × 5 seeds × 120 s ≈ 90 CPU-min, < 1 GB |
| artifact path | `tsp/routes/r6_b1/exp_wspd_decomp/` |

Two controls, both needed: the k-means arm separates "WSPD schedule" from "any
hierarchical schedule"; the plain-LKH arm separates "any merge" from "merge".

## Expected payoff if true
If true, DECOMP-with-a-boundary-bound becomes the first Round-6 direction with a
*provable* decomposition property, which unblocks the exact reconnection idea
(K6-B1-002 §7) and gives B2's "partition selection is the loss driver"
(`E5-AUX-001`) a geometric selection rule rather than a learned one.

## Kill criteria
1. Boundary crossings at least as large as the Round-4 partition's (then §14's
   difference is void).
2. Uniform (u5k) improves as much as clustered — the scale mechanism would be
   unconfirmed and the result likely a generic "more sub-tours" artefact; rerun with
   the k-means control before believing it.
3. WSPD build takes > 5 % of the budget at 20k, making the schedule unaffordable.

## Dependencies and links
Competes with H6-B1-003 (MERGE ordering) and with B2's partition-selection line;
needs S1 features for the clustered/mixed distinction; populates S2 matrix rows
DECOMP×B1 and MERGE×B1.
