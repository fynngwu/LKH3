# X5-A2-004 — The 4-port restriction is neither an approximation of S1 nor of the tour optimum

- **Type:** Counterexample (Negative Result)
- **Route:** A2
- **Owner:** a2
- **Date:** 2026-12-03
- **Status:** proved (exhaustive over all tours and all 4-port states)
- **Strength:** proved
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** T5-A2-002, L5-A2-003(5), X5-A2-003

## Statement

The BRIEF (item 4) proposes to bound the loss of the single-entry restriction
with "the 4-port boundary state": when the tour leaves a block through two
different vertices, evaluate the block on the 4-port state. Two facts:

**(1) The 4-port state minimum over its T-hull is not a bound.** On the
4-port example of `compute s6` (n = 6, ports `{1,2,3,4}`, L1 points
`(0,0),(2,0),(3,1),(6,0),(1,4),(5,5)`), the T-hull minimum is **0** (the state
`T = {1,2,3,4}`, in which no port is used at all) and the three pairing-only
values are 9, 9, 11. Neither the minimum (0) nor any single state is an upper
or lower bound on what a *tour fragment* of the block costs: the states are
alternative decompositions, not approximations.

**(2) The 4-port state and the single-entry optimum are different problems.**
On the AUD-V-5-001 instance re-cut as blocks `{0,1,2}`, `{3}`, `{4,5}` (all
metric, `test_metric` = True) the true 4-port state of the block `{3,4,5}` at
ports `{3,4,5}` + an external port is 13 (best over the T-hull), while the S1
optimum of the whole instance is 38 and the tour optimum is also 38. The two
numbers answer different questions; combining them requires a merge that keeps
all four ports simultaneously vertex-disjoint (T5-A2-002(3)), which A2 has not
closed (HANDOFF P1-1).

Consequence: there is **no** "cheapest correct bound carried by 4 ports" of the
form the BRIEF asks for. What survives: the T-hull is the exact state universe
(T5-A2-002) and the S1 loss is measured directly (X5-A2-001).

## Assumptions

Symmetric `C` (metric, verified). The statement is about representation, valid
for any `C`.

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a2.compute s6 s7
.venv/bin/python -m tsp.routes.r5_a2.audit_repair
```

n = 6, ports `{1,2,3,4}` of the instance `(0,0),(2,0),(3,1),(6,0),(1,4),(5,5)`:
T-hull values `{0, 2, 4, 4, 5, 5, 9, 9, 9, 11}` (10 states); pairing-only values
9, 9, 11.

## Status

proved 2026-12-03.

## Dependencies

`core.path_cover_states`.

## Implications

BRIEF item 4's hope ("cheapest correct bound carried by 4 ports") is refuted in
this form. What survives: the T-hull is the exact state universe (T5-A2-002),
and the S1 loss is measured directly (X5-A2-001).
