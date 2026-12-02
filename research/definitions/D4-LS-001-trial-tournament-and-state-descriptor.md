# D4-LS-001 — Trial tournament, causal state descriptor, and the "beyond the clock" test

- **Type:** Definition
- **Route:** LS
- **Owner:** ls
- **Date:** 2026-12-02
- **Status:** definition
- **Strength:** formal scaffold
- **Provenance:** [REDISCOVERED] record processes (L-MF-002), predictive-state
  definitions (D-MF-004); the tournament framing and the control criterion are
  [ORIGINAL] to this route
- **Review:** unreviewed
- **Dependencies:** D-MF-004, L-MF-002, E4-LS-001, E4-LS-004

## Statement

1. **Run.** An LKH-3 run with default parameters on a symmetric TSP performs
   trials `t = 1, …, T_cap` with `T_cap = MaxTrials = n` unless a wall deadline
   cuts it (E4-LS-001/004). Trial `t` draws a local-optimum cost `c_t` from the
   start-tour/sampling operator; the incumbent is `B_t = min_{s≤t} c_s`; a
   *record* is a trial with `c_t < B_{t-1}`.
2. **Trial tournament (M0).** The null model in which `c_1, …, c_T` are
   exchangeable draws from a finite outcome law `{(v_i, f_i)}`; it is not
   assumed, it is the null against which state information is defined.
3. **Causal state descriptor.** A function `S(t)` of `(t, c_1..c_t, B_t,
   engine counters available at trial t)` — in particular it never uses future
   costs, the reference optimum, or the instance name. `S` carries information
   *beyond the clock* if
   `AUC(Y | t, S(t)) > AUC(Y | t)`, where `Y_t = 1{∃ s > t : c_s < B_t}` is the
   "will the best be beaten again?" label and AUC is evaluated leave-one-
   instance-out with the model class frozen.
4. **Control.** A map from `S(t)` to an action inside a trial (skip, restart from
   the best tour, change the start-tour algorithm, stop). A control is
   *admissible* only if the same build with the switch off is the frozen
   control and the comparison is at equal wall budget, interleaved, on dev; and
   its effect must exceed 100 ppm mean gap (Round-4 bar).
5. **Universality class of the descriptors.** `(t, B_t)` are always available;
   `S` is *time-only* if `S(t) = σ(t)`; *rank-based* if `S(t) = σ(t, rank(B_t))`;
   *frequency-based* if `S` uses the multiplicities `f_i` (repeat detection);
   *feedback-based* if `S` uses engine state that depends on the candidate set
   after improvements. Under M0 only rank- and time-based descriptors are
   non-trivial and each is a deterministic function of `(t, B_t)`.

## Assumptions

Symmetric TSP; kick inactive (E4-LS-001); integer costs so that "same value"
is well defined; a fixed trial budget for the exchangeability of (2).

## Motivation

The inherited records (M-b, M-c, MF-00e) speak of "stalls" without saying what
a state is or what test a state must pass. This definition fixes the test (3)
and the admissibility of a control (4) so that "improvement stagnates" is
replaced by "the clock explains the label as well as any causal state".

## Evidence

E4-LS-001, E4-LS-004 (run structure); E4-LS-003 (the test, draft).

## Status

Definition 2026-12-02. Open: the exact M0 law (T4-LS-001) is unverified in this block.

## Implications

A control based on F4-LS-003 (`last improvement`) is *rank-based* and therefore
cannot carry information beyond `(t, B_t)`; only F4-LS-002 (frequency) and
feedback can.
