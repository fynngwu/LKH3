# T4-QV-001 — In a cost-only ILS that accepts iff the incumbent improves, a trial's realised gain is `max(0, -slack)`; no kick can ever be worth more than `max(0, -slack)`, and the horizon-decay of trial value is bounded by the *first* descent step

- **Type:** Theorem (exact, elementary; stated for the cost-only model of D4-QV-001)
- **Route:** QV (Round 4, MF-05)
- **Owner:** qv
- **Date:** 2026-12-02
- **Status:** draft, awaiting AUD-V4
- **Strength:** proof (short, complete)
- **Provenance:** [REDISCOVERED] consequences of the descent identity
  `g + Q = c(s) - c*(a)` and of the "eschew the choice" argument of
  Lin-Kernighan (1965) / Johnson-McGeoch (1997).
- **Review:** unreviewed
- **Dependencies:** D4-QV-001; D-MD-002 (descent maps/attractors)

## Statement

Setting.  Finite tour set `X`, cost `c`, deterministic descent map `f` (any
strictly cost-decreasing map, e.g. best-improvement over any fixed move set),
`R(x) = f^inf(x)`, `c*(x) = c(R(x))`, `Q(a) = c(a) - c*(a) >= 0`.  A *trial from
incumbent s producing successor a* costs the search one descent (cost
proportional to the descent length) and returns `s' = R(a)`.

**(i) Trial gain identity.**  The cost change contributed by the trial is
`s' `-cost minus s-cost` = `c*(a) - c(s) = -(g(s,a) + Q(a))`, i.e.
`realised gain = g(s,a) + Q(a) = c(s) - c*(a)`.

**(ii) No-free-future bound.**  For every action `a` (any tour, not only
descendants of permitted moves) the *improvement of the incumbent* is
`max(0, g(s,a) + Q(a)) = max(0, c(s) - c*(a)) <= max(0, Q(a) + g(s,a))`
and, in particular, if `c*(a) >= c(s)` the trial is worthless *however large its
immediate gain*: `g(s,a) > 0` alone never guarantees an improving trial.

**(iii) Q-cost separation.**  The quantity that decides whether a trial pays is
`c*(a)`; it is computable only by running the descent (which is the cost being
spent).  Any *offline* ranking of actions can use only quantities independent of
`c*(a)`; a ranking function `r(s,a)` that ignores `c*(a)` is `Q`-blind.

**(iv) First-step concentration (quantitative, needs one extra fact).**  Let the
descent from `a` be `a = x_0, x_1, ..., x_L = R(a)`.  Then
`Q(a) = sum_{t=0}^{L-1} (c(x_t) - c(x_{t+1}))`, so the horizon-`H` future value
`Q_H(a) = sum_{t<H} (c(x_t) - c(x_{t+1}))`; in particular `Q - Q_1(a) =
sum_{t>=1}` is the value that survives only if the descent takes *every*
remaining step, and if the first-step gain is `rho = c(x_0) - c(x_1)` then
`Q - Q_1 <= Q * (1 - rho/Q)` — i.e. the un-realised part is bounded by the ratio
of the first gain to the total.  (No distributional assumption; this is exact.)

## Assumptions

Deterministic descent, accept-if-better, cost-only objective, one descent per
trial.  Stochastic tie-breaking or a candidate-set feedback loop makes `c*` a
random variable and the state must be extended.

## Motivation

The Round-4 QV question "is Q_H predictable beyond g and exploitable?" needs to
be answered at the level of *what a trial can return*.  (i)-(iii) show the return
is `c(s) - c*(a)` exactly, so "ranking by predicted Q" and "ranking by
immediate gain" differ only through `c*`, which is the descent's own output.

## Derivation

(i) is `c*(a) - c(s) = (c*(a) - c(a)) + (c(a) - c(s)) = -Q + g`.  (ii) is
monotonicity of `max(0, .)`.  (iii) is the definition of `Q`-blind (an action
ranking that does not evaluate `c*` at all).  (iv) is the telescoping identity
`c(x_0) - c(x_L) = sum_t (c(x_t) - c(x_{t+1}))` plus `Q_1 = c(x_0) - c(x_1)`.

## Evidence

The identities are checked numerically by `tsp/routes/r4_qv/src/e2b.py`
(`excess` column equals `c_kick - c_dest` in `ils.py`) and by the consistency
assertion `c_kick - c_dest = kick_loss - slack` in the ILS logs.

## Counterexamples

(i)-(iii) are identities and have no counterexample within the assumptions.
Variants that break them: accepting worse tours (state changes), penalised /
compound objectives, or a solver whose descent is interrupted by a budget (then
`c*` is replaced by a random variable).

## Status

Draft theorem for AUD-V4; the elementary parts (i)-(iii) are complete proofs;
(iv) is an identity plus elementary inequality.

## Dependencies

D4-QV-001 gives the objects; D-MD-002 gives `R` for deterministic maps.

## Implications

- A "Q-aware" trial selector can only win by skipping trials whose *descent* is
  predicted cheap-or-worthless (`c*(a) >= c(s)`), i.e. by a predicate on *wasted
  budget*, never by re-ranking equal-cost trials (their value is `c*(a)` alone).
- Any measured advantage of a Q-model must therefore be reported as *budget
  reallocation* (trials per second × value per trial), with the trial count held
  at equal wall time.

## Open Questions

Busy-beaver version: for candidate-restricted descents, is `c*(a)` predictable
from `a`'s local structure better than from `c(a)` alone (initial K=1 pilot
suggests the descent's output is far more uniform than its input)?
