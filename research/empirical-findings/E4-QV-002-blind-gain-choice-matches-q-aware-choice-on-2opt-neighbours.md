# E4-QV-002 — On the solver's own action set, immediate gain matches Q-aware choice exactly; Q-dependent action choice is exploitable only by *adding* actions, never by ranking existing ones

- **Type:** Empirical Finding
- **Route:** QV (Round 4, MF-05)
- **Owner:** qv
- **Date:** 2026-12-02
- **Status:** numerically supported (exhaustive, finite suite: 12 n=7 + 8 n=8 instances)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] mechanism measurement; related [REDISCOVERED] to
  the standard "eschew the choice" argument in local search (Lin-Kernighan
  1965; Johnson & McGeoch 1997 chapter on LK).
- **Review:** unreviewed
- **Dependencies:** D4-QV-001, E4-QV-001, X-MD-002

## Statement

Instances: 12 x n=7 and 8 x n=8 Euclidean instances selected to have 2-4
attractors under *complete 2-opt* best-improvement descent (`gen_instances.py`;
`data/inst_*.json`), every tour enumerated.  For every source `s` with
`Q(s) > 0` (i.e. `s` not already at its 2-opt attractor) and its three chosen
actions "one 2-opt neighbour" (`a in N_2opt(s)`):

1. **No arbitrage on the action set.**  Choosing the neighbour `a` that maximises
   the immediate gain `g(s,a)` never leads to a worse root than choosing the
   neighbour that minimises `c*(a)`: `blind_bad = 0.00` in **20/20** instances
   (2,518 tested sources per n=8 instance).  So a Q-aware *ranking* of the
   available moves is worth exactly 0.
2. **Q runs opposite to gain.**  Per-source Spearman correlation between `Q(a)`
   and `g(s,a)` over the neighbours of `s` is -0.94 .. -1.00 (mean -0.99, 12/12
   n=7 instances): larger immediate gain means smaller remaining future value,
   because a strong 2-opt neighbour descends straight back into `s`'s own basin.
   This is the *same* sign as the trivial decomposition `g + Q = c(s) - c*(a)`
   and carries no extra information about `Q`.
3. **Where Q actually differs.**  The realised amplitude of a *trial* (kick,
   then descent) and its theoretical maximum differ by a decaying amount: with
   the complete 3-opt descent and horizon `H` (descent steps), the mean
   un-realised amplitude `sep(H) = Q - (c(s) - min_{tau<H} c)` is
   - n=7: sep(1) = 0.17 (range 0.06-0.36), sep(2) = 0.011, sep(3) = 0.0002;
   - n=8: sep(1) = 0.295 (range 0.16-0.48), sep(2) = 0.040, sep(3) = 0.003;
   i.e. the gap between "future value" and "value already realised" shrinks by a
   factor ~7-14 per descent step.  A kick that lands near a basin's ridge has
   value only if the descent takes the *right* first step, which greedy 2-opt
   takes in all measured multi-attractor instances (item 1).

## Assumptions

Complete 2-opt move set for the ranking statement (so the solver can see every
move); complete 3-opt descent for `sep` (E4-QV-001 guarantees a single attractor
there, so `Q` is a pure landscape quantity); float distances; ties by generator
order.

## Motivation

The Round-4 question was "is Q_H predicted by anything other than g, and is the
difference exploitable?".  Item 1 answers the exploitability half for the action
a descent can choose; item 3 says where a genuine residual lives (the first
descent step after a perturbation).

## Derivation

Item 1 is measured, not proved; the mechanism is: from a 2-opt neighbour of `s`
the best-improvement descent returns to `c*(s)` unless the neighbour sits in
another basin, and whenever it does, its `g` is also the largest available.

## Evidence

`tsp/routes/r4_qv/data/e2_summary.json`, `e2b_inst_*_n7_all.json`,
`e2c_n8.json`; code `tsp/routes/r4_qv/src/e2.py`, `e2b.py`, `e2c.py`.

## Counterexamples

The statement is restricted to 2-opt moves at n=7,8 and complete neighbourhoods.
For a *restricted* move set (LKH candidate lists) a move with small `g` may be
the only route into another basin; that case is not covered here (the n=7,8
candidate-restricted landscapes still had K=1 in a pilot, see REPORT).

## Status

Numerically supported; no asymptotic claim, no claim for n >= 9.

## Implications

- "Rank moves by predicted future value" (MF-05 as posed) is **not** a viable
  mechanism on complete move sets: it duplicates immediate gain.
- The only exploitable form of Q is **action generation**: making available an
  action (candidate edge, kick) whose `c*(a)` is low while `g` is small or
  negative.  That is exactly what LKH's candidate lists and alpha-nearness do.

## Open Questions

Whether restricted move sets at n >= 9 (where the descent can be stuck outside
the candidate neighbourhood) create Q-arbitrage.
