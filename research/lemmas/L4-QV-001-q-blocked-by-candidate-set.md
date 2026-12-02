# L4-QV-001 — The trial that a candidate page cannot improve is *certifiably* wasted (a checkable sufficient condition, no ascent needed)

- **Type:** Lemma (elementary, exact)
- **Route:** QV (Round 4, MF-05)
- **Owner:** qv
- **Date:** 2026-12-02
- **Status:** draft, awaiting AUD-V4
- **Provenance:** [ORIGINAL] elementary; it is the candidate-set form of the
  descent identity in T4-QV-001.
- **Dependencies:** D4-QV-001 (T4-QV-001), D-MD-002

## Statement

Let `N_c(a)` be the move set a solver may use at tour `a` (e.g. LKH's candidate
pages), and `c >= c(s)` such that `a` is the post-kick tour of a trial from
incumbent `s` with `c(a) >= c(s)`.  If

  (C)  every move in `N_c(a)` is non-improving at `a`  (an O(|N_c(a)|) local check),

then `R(a) = a`, hence `c*(a) = c(a) >= c(s)`, hence the trial is worth
`c(s) - c*(a) <= 0`: it cannot improve the incumbent, and its descent costs zero
moves but one full pass over `N_c(a)`.

Proof.  (C) says no element of `N_c(a)` strictly improves, so `f(a) = a` by
definition of the descent map; therefore the descent terminates immediately and
`c* = c(a)`.  The trial value follows from T4-QV-001(i).

## Assumptions

The descent uses exactly `N_c`; `c(a) >= c(s)` must hold (otherwise the trial is
already known to be useful and the check is unnecessary — LKH's kicks are
accepted only when `c(a) < c(s)`? No: LKH applies the kick and descends from it
without comparing `c(a)` to `c(s)` beforehand, so the check applies to exactly
the trials where `c(a) >= c(s)`).

## Motivation

Gives the solver a sound way to *skip a descent pass* (a different resource from
ascent), which is a pure budget-reallocation lever (T4-QV-001 implications).

## Derivation

As above.

## Evidence

Not measured at n >= 300; at n <= 8 on complete move sets condition (C) holds
only at attractors, so the lemma is inert there (Q-triviality).

## Counterexamples

None within the assumptions.  With `N_c` dependent on the *best tour* (LKH's
candidate-set adjustment, `AdjustCandidateSet`) the lemma still holds for the
current `N_c`, but `N_c` changes after improvements, so the check must be made
against the live set.

## Status

Draft lemma; usefulness at real n is exactly O4-QV-001.
