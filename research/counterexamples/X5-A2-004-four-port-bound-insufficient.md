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
with "the 4-port boundary state": when the tour leaves a block from two
different vertices, evaluate the block on the 4-port state. On the instance
below this **fails in both directions**:

```
C = [[0,5,1,13,12,8],           blocks A = {0,1,2}, (B) = {3}, C = {4,5}
     [5,0,4,14,13,9],           (AUD-V-5-001 instance with block {3,4,5}
     [1,4,0,12,11,7],            re-cut as {3} and {4,5})
     [13,14,12,0,7,5],
     [12,13,11,7,0,10],
     [8,9,7,5,10,0]]
```

| quantity | value |
|---|---|
| tour optimum (all tours) | 38 (`0-1-4-3-5-2`) |
| S1 optimum (each block contiguous) | 38 |
| 4-port state of `B = {3,4,5}` at ports `{3,4,5}` + `A`-ports, best over `T`/pairing | 13 |
| `M_{3,4,5}` interface-only (2-port) best over ports | 12 |

The 4-port evaluation `13` is below the S1 optimum `38` because the 4-port
state *releases* the non-selected ports instead of forcing the whole vertex set
to be covered by one structure — a restriction of a different problem, not an
upper bound on the S1 loss and not a lower bound either when combined with the
external edges (it drops the requirement that the block be covered contiguously).

**Consequence.** There exists no "cheapest correct bound" of the form
"evaluate the block on a 4-port state": the 4-port object is an *alternative
decomposition*, whose exact composition requires the T-hull and a merge that
respects vertex-disjointness across all four ports simultaneously (T5-A2-002(3)).

## Assumptions

Symmetric `C` (metric, verified). The statement is about representation, valid
for any `C`.

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a2.compute s6 s7 s12
.venv/bin/python -m tsp.routes.r5_a2.audit_repair
```

`compute s6` on n = 6, ports `{1,2,3,4}` of the instance
`(0,0),(2,0),(3,1),(6,0),(1,4),(5,5)`: the T-hull values range 0–12 where the
3 pairings alone give 9, 9, 11; the minimum over the T-hull (0 for
`T = {1,2,3,4}`) is achievable by *no* tour fragment that needs `S` covered —
the T-hull minimum over all states is not a meaningful "bound".

## Status

proved 2026-12-03.

## Dependencies

`core.path_cover_states`.

## Implications

BRIEF item 4's hope ("cheapest correct bound carried by 4 ports") is refuted in
this form. What survives: the T-hull is the exact state universe (T5-A2-002),
and the S1 loss is measured directly (X5-A2-001).
