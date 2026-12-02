# ALG4-DU-001 — Candidate multiset from α, ordering from distance (and why it is nearly free)

- **Type:** Algorithm
- **Route:** R4-DU. **Date:** 2026-12-02.
- **Status:** proposed + smoke-tested; not benchmarked under the EV protocol.
- **Evidence:** E4-DU-001 (the multiset is 93 % inside the 8-NN ball),
  T4-DU-001 (no distance-monotone rule can reproduce α's ordering),
  the probe in `research/agents/R4/du/REPORT.md` §D3 (DIST-order vs ALPHA vs
  QUADRANT, 2 instances × 2 budgets × 1 seed: neutral within noise on d1291,
  +0.1 % better on fl1400 2 s).
- **Dependencies:** `vendor/builds/r4-src` (`R4_CAND_ORDER`,
  `R4_ASCENT_FRAC`, `R4_TRIAL_FILE`), `make_dist_order.py`.

## Idea

1. Run preprocessing **with** the ascent (`R4_ASCENT_FRAC = 1`) so the
   candidate *multiset* is unchanged (this is the part that decides which edges
   the search can use).
2. Re-order every node's candidate array by **distance** (`R4_CAND_ORDER`).
3. Nothing else changes: the trial schedule, kicks, `AdjustCandidateSet` and the
   α values themselves are untouched (the α value is only used as an ordering
   key inside `GenerateCandidates`).

## Why (mathematically)

LKH's candidate ordering uses α, a tree-relative quantity
(`L4-DU-001`): α(e) + maxpath(e) = r^π(e).  It is *anti*-correlated with
distance on clustered/circle instances (ρ = −0.30 on fl1400).  LKH's search only
consumes the list, so the only question is whether the dual ordering is better
for the search than the distance ordering on the same set.  E4-DU-001 shows the
distance ordering recovers 94 % of LKH's list membership (more than the α values
themselves predict), so this is a *near-zero-cost* decision to test.

## Result (probe, not a benchmark)

Ordering is nearly neutral (−0.03 % on d1291 2 s, +0.02 % on d1291 10 s,
+0.1 % on fl1400 2 s), so the α-ordering is **not** a lever at these budgets.
The same measurement also shows the hypothesis behind it was wrong in an
important way: the *ascent* (not the ordering) is the 1.5–2× cost.

## Status

"Nearly free to test, nearly zero effect measured."  It is not a mechanism claim
and should not be queued ahead of the ascent-fraction experiments.

## Recommendation to the Lead

Do not prioritise.  If a cell is needed for the record, run DIST-order on the
Lead's existing 12-cell manifest (2 instances × 2 budgets × 3 seeds) with
`vendor/builds/r4-src`; expected effect < 100 ppm.
