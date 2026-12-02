# D4-QV-001 — State, action, immediate gain g, and future value Q_H of a search decision

- **Type:** Definition
- **Route:** QV (Round 4, MF-05)
- **Owner:** qv
- **Date:** 2026-12-02
- **Status:** active (definitions only; no claim)
- **Strength:** n/a
- **Provenance:** [REDISCOVERED] standard iterated-local-search vocabulary
  (proposal kernel, pushforward of the terminal map) with the QV conventions;
  related to D-MD-006/D-MD-007 (kick conventions, perturbation destination law)
  but stated in cost/dynamics terms because QV needs numeric future values, not
  destination probabilities.
- **Review:** unreviewed
- **Dependencies:** D-MD-002 (descent map / attractors), E4-LS-001 (what an LKH
  run actually does)

## Statement

Let `X` be a finite set of tours of one instance, `c : X -> R` the tour cost,
`N : X -> 2^X` a *move set* (the actions available in one descent step), and
`f : X -> X` the deterministic best-improvement descent map over `N` with the
convention `f(x) = x` iff no move strictly improves (tolerance `eps = 0` for
integer costs, `1e-12` for float costs).  `R(x) := f^inf(x)` is the attractor of
`x` and `c*(x) := c(R(x))`.

**Decisions.**  A *decision* is a pair `(s, a)` with state `s in X` and action
`a in X` (the successor tour the action produces: a descending move, a
perturbation outcome, or a trial start).  Define

    g(s, a) = c(s) - c(a)                 immediate gain (negative for kicks)
    Q(s, a) = c(a) - c*(a)  >= 0          future value of *reaching* a
    plateau(s, a) = max{ c(s) - c*(a), 0 } = max{ g(s,a), Q(s,a) }
    slack(s, a) = Q(s,a) - g(s,a)          = c(s) - c*(a), signed

`Q` is the part of the future improvement that is already *committed by the
destiny of a*; `slack` is the part that is *still available for the search* once
a has been reached.  In an equal-budget ILS with accept-if-better,

    a from s strictly improves the incumbent  <=>  c(s) > c*(a)
                                              <=>  slack(s,a) < 0,

so action choice is exactly a decision on `slack`, not on `g`.  This is the QV
"state-vs-action" object; `Q_H` in the task statement is `Q` at horizon
`H = infinity` (full descent), and `Q_H` for finite `H` is defined as
`c(a) - min_{0<=tau<=H} c(x_tau)` along the descent path `x_0 = a`.

**Restriction to the action set.**  Metrics about "whether a solver needs to know
`Q`" must be evaluated on moves the solver can *choose between*, i.e. on `a` with
`a in N(s)`, not on arbitrary tours; evaluating them on arbitrary `a` measures the
landscape, not a decision problem (see E4-QV-002, counterexample record).

## Assumptions

Finite `X`; deterministic descent; strict-improvement tolerance; `N` may be the
complete k-opt neighbourhood or a candidate-restricted move set.  No claim about
stochastic tie-breaking or about stochastic kicks (raise the state to include
the RNG).

## Motivation

Separate (a) the value already banked by reaching a tour, (b) the value still
available, and (c) the value the *choice* can add, because rounds 1-3 repeatedly
conflated these three.

## Derivation

`c(a) - c*(a) >= 0` because `c*` is the cost of a descent endpoint and descent
never increases cost; `plateau` is the identity `max(g, Q) = c(s) - min(c(a),
c*(a)) = c(s) - c*(a)` (since `c*(a) <= c(a)`), and the accept-if-better
equivalence follows from the same identity.

## Evidence

Not applicable (definition).  Used by E4-QV-001..003, X4-QV-001, F4-QV-001..002.

## Counterexamples

In an *augmenting* ILS that accepts worse tours, `Q` is not sufficient; the
acceptance rule changes the state.  See D-MD-007.

## Status

Active, covering only cost-based decisions; not valid for penalty/cost compound
formats.

## Open Questions

Whether `Q` is predictable from observable features at `n >= 300` (open;
positive scaling evidence is unavailable at this date).
