# C5-A5-001 — Scale-separation conjecture: the residual of a 2-opt optimum is fine-scale (3-opt / within-cluster), and the coarse level is depleted there

- **Type:** Conjecture
- **Route:** A5 (Round 5)
- **Owner:** a5
- **Date:** 2026-12-03
- **Status:** conjecture (numerically supported on 10 instances, `n = 6..10`)
- **Strength:** numerical
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** E5-A5-001, E5-A5-002, E5-A5-003, X5-A5-001

## Statement

Fix a clustered instance (integer metric, `n <= 10`, clusters given as contiguous
groups).  Let `T` be a 2-opt optimum and let

    g_coarse(T) = best gain of "reorder clusters only" (internal cluster orders fixed)
    g_fine(T)   = best gain of "reorder inside one cluster only"
    g_3(T)      = best gain of any tour at 2-opt distance exactly 3

Then, for this family:

**(C1) Coarse depletion.**  `g_coarse(T) >= 0` for *every* 2-opt optimum, while
among all tours the probability of `g_coarse >= 0` is only
`p0 = sum over instances (share)`— measured at `p0 = 0.2529` pooled over 428 580
tours.  Exact binomial p-value for the observed 20/20: **1.1e-12**.

**(C2) Fine/3-opt repair.**  When `delta(T) > 0`, the residual is repaired by a
3-opt exchange and/or a within-cluster reorder: `g_3 < 0` at 5/17 2-opt optima
and `g_fine < 0` at 4/17; `g_coarse < 0` at 0/17.

**(C3) The separability rule (the only formally testable part).**  High- and
low-frequency residuals are separable iff the instance's cluster structure is
*visible to 2-opt descent*, i.e. iff the descent cannot change the between-cluster
order.  Operationally this happens when clusters are geometrically separated by
much more than their diameter (`sep / scale` large).  Under separation, the
between-cluster order of a 2-opt optimum is already optimal and the coarse
operator is vacuous; under mixing, coarse moves can improve bad tours (97/120
random incumbents here) but those improvements are always 2-opt-reachable in a
single move, so they are not a separate scale.

This is stated as a **conjecture about a family**, not a universal law.

## Assumptions

Integer matrices used exactly: Euclidean rounded (`np.rint`) or exact Manhattan.
Clusters fixed a priori as contiguous label blocks.  `n <= 10`.  These are the
conditions under which the census was exhaustive; nothing is claimed about
rounded-vs-float differences, about `n > 10`, or about non-metric matrices.

## Motivation

If C1–C3 hold, the multigrid analogy for TSP has a precise, testable content:
coarse corrections live in the *pre-optimal* regime and are exhausted by the time
the incumbent is 2-opt optimal.  That predicts where coarse-space algorithms can
and cannot pay, and it explains the R2 "0 ppm on mature LKH tours" negative from
a structural rather than a statistical angle.

## Derivation

Not proved.  The natural proof route for C1 would be an algebraic containment:
show that any improving coarse move at `T` implies an improving 2-opt move at
`T`.  The near-miss `X5-A5-001` shows the two move sets are not syntactically
nested, so the containment, if true, is non-trivial.  **Gap stated explicitly:
no proof, no partial proof.**

## Evidence

See `E5-A5-001` (the 10-instance table), `E5-A5-003` (the exact nulls and the
pooled p-value), `X5-A5-001` (the failed search for a coarse-only witness).
Regeneration::

    .venv/bin/python -m tsp.routes.r5_a5.run_census
    .venv/bin/python -m tsp.routes.r5_a5.nulls --quick
    .venv/bin/python -m tsp.routes.r5_a5.globalnull

## Counterexamples

None found for C1/C2 within the census scope.  C3 is *not* yet separated from C1:
the census contains only separated-ish clusters, so it cannot distinguish
"coarse is vacuous at 2-opt optima *always*" from "coarse is vacuous *because*
these clusters are well separated".  **This is the conjecture's main weakness and
the successor's first experiment.**

## Status

Conjecture, 2026-12-03.  C1/C2 are numerically supported in a narrow family; C3
is untested in the mixing regime.

## Dependencies

E5-A5-001, E5-A5-003 (evidence), X5-A5-001 (failed witness search), X5-A5-002
(instrument caveat for any 3-opt statement built on the shared tool).

## Implications

If it holds, "adaptive combinatorial coarsening" (Round-5 theme) should not be
sold as a residual-repair mechanism on mature incumbents.  It can be sold as a
**basin-selection** mechanism (which coarse order to descend from), which is a
different computational claim and the one the pre-optimal data supports.

## Open Questions

1. Does C1 survive in the *mixed* regime (clusters interleaved in space)?
   The decisive experiment: the same census with `sep/scale = 0.1` instead of 10.
2. Is C1 an algebraic consequence of 2-opt optimality for *some* class of
   partitions (e.g. clusters that are 2-opt-independent)?
3. At `n = 12` with cost-band conditioning, does the coarse-depletion effect
   persist with K in the tens (real power)?
