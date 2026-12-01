# X-MG-001 — The defect theta(T) = (n-1)c(T) − c(T)² is negative on a general metric

- **Type:** Counterexample
- **Route:** M-G
- **Owner:** math-open2
- **Date:** 2026-12-01
- **Status:** refuted (refutes the candidate statement "theta(T) >= 0 for every
  tour of every instance", which was about to become T-MG-003)
- **Strength:** proved (by explicit verification — see **Warning** about the artifact)
- **Provenance:** [ORIGINAL] (trivial construction; recorded for scope control)
- **Review:** unreviewed
- **Dependencies:** D-MG2-001

## Statement

Let `c` be a symmetric cost matrix. The claim

> (★) for every tour `T`, `theta(T) = (n-1)c(T) - c(T)^2 >= 0`

is **false** for symmetric metrics (satisfying the triangle inequality), and
even for the metric closure of a tree.

## Assumptions

`n = 4`, `V = {a,b,c,d}`, `c` the tree metric of the star with centre `a` and
three leaves at distance 1 (so `c` is a genuine metric: leaves are at distance 2
from each other, and all triangle inequalities `2 <= 1 + 1` hold with equality).

## Motivation

D-MG2-001's level `theta` must be positive for the energy `Q_theta` to be
non-trivial. Candidate T-MG-003 asserted this is automatic; it is not. This
record fixes the scope: the route's energy statements live on Euclidean point
sets, where the exhaustive small-`n` numerics never saw a violation.

## Derivation

`c_{ab} = c_{ac} = c_{ad} = 1`, `c_{bc} = c_{bd} = c_{cd} = 2`. Tour
`T = (b, a, c, d)`: `c(T) = 1 + 1 + 2 + 2 = 6`; `n - 1 = 3`, so
`theta(T) = 3*6 - 36 = -18 < 0`. Every tour here has cost 6 (all tours of the
star metric use two centre-leaves edges of weight 1 and two leaf-leaf edges of
weight 2), `(n-1) = 3 < 6` always, so on this metric **every** tour has
`-18`. The "obvious" proof idea "`c(T) <= (n-1) c_min`" fails since
`6 > 3*1 = 3`.

## Evidence

**Warning: the artifact is HAND-COMPUTED, not machine-verified.** The block was
stopped before `tsp/routes/mg_open/exp_defect.py` could be written. Successor
must run it (three lines of numpy) and paste the output here, then this record's
Evidence section is valid. The arithmetic is checkable by inspection: the matrix
is a tree metric, all four tours cost 6, `3*6 - 36 = -18`.

## Counterexamples

This record *is* the counterexample. Surviving scope: Euclidean point sets
`n <= 12` (exhaustive checks in `mgcore` self-test, n = 4..8 random, 0
violations; yet to be run at n = 9..12).

## Status

The claim (★) is **refuted** (counterexample above). 2026-12-01.

## Dependencies

D-MG2-001. Would become the counterexample field of the (permanently) retired
candidate T-MG-003.

## Implications

1. All M-G energy claims must be stated for Euclidean (or "geometric") metrics.
2. `theta` is a *scale-sensitive curvature defect*: `theta = L((n-1) - L)`
   changes sign at `L = n-1`. On a point set whose diameter is `D` and whose
   minimum distance is `delta`, `L` ranges in `[n delta, n D]`; for the unit
   square and uniformly random points, `delta -> 0` and `D -> sqrt 2`, so
   `L >= n-1` is not automatic either — the numerics say it holds for the
   optimal tour and all tours tested, but that must be *proved*, not assumed.

## Open Questions

1. For which metric spaces is `c(T) <= (n-1)c_min` for all tours `T`? (Sufficient
   condition: `max_e c_e <= ((n-2)/(n-1)) ... ` — fill in.) Is "Euclidean
   point sets in the plane" enough?
2. What is the smallest `n` and metric where (★) fails? (Here `n = 4`.)

## Review Notes

(unreviewed; artifact pending.)
