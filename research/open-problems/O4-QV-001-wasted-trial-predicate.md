# O4-QV-001 — A Q-blind, cheap predicate for *wasted trials* (`c*(a) >= c(s)`), at the sizes where LKH actually runs

- **Type:** Open Problem
- **Route:** QV (Round 4, MF-05)
- **Owner:** qv
- **Date:** 2026-12-02
- **Status:** open
- **Provenance:** [ORIGINAL] formulation follows from T4-QV-001(iii) and
  X4-QV-001.

## Statement

By T4-QV-001 a trial from incumbent `s` returning successor `a` is worth
`c(s) - c*(a)`: it is *wasted* iff `c*(a) >= c(s)`.  Since evaluating `c*` costs
the descent itself (90% of LKH's trial time at n ~ 1k), the problem is:

> Find a predicate `pi(a, s)` computable in O(n) or less (no descent), using the
> post-kick tour `a` and the incumbent `s`, that has precision
> `P(c*(a) >= c(s) | pi = 1) >= 1 - delta` with `delta` small, and recall large
> enough to skip >= 20 % of trials at equal wall time, at n = 300-2400.

Candidate features (from K=1 pilot and geometry): distance of `a` to `s` in
`d_inf` (edges changed by the kick), the *candidate coverage deficit* of `a`
(fraction of `a`'s edges that are non-candidate, i.e. that the descent cannot
remove), and the "closure" of the kick: `c*(a) >= c(s)` is *guaranteed* whenever
every improving move from `a` is invisible to the candidate list — this is a
checkable sufficient condition, computable in O(n·K) with no ascent.

## Why it matters

It is the only surviving form of MF-05 after X4-QV-001: the value of a trial is
`c(s) - c*(a)`, so a solver can win only by *not paying* for trials whose
descent provably cannot pay, or by making such trials cheap.

## What would settle it

A patched LKH that evaluates the sufficient condition above on each trial's
post-kick tour (O(nK) with K = candidate size) and logs (predicted wasted,
actual improvement).  Pre-registered: precision >= 0.95, recall >= 0.3, and at
equal wall time >= 100 ppm mean gap improvement on dev (Round-4 bar).

## Obstacle

At n ~ 1k the post-kick tour is produced inside `Kicks`/`MergeWithTour` and the
O(nK) check costs ~1 % of a trial; the condition is a *sufficient* one, so its
recall may be small.  Needs a patched build (Lead's instrument).
