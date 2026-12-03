# X5-A2-005 — The n=5 "zoo" matrix: every other claim about it is false

- **Type:** Counterexample (Negative Result / bookkeeping)
- **Route:** A2
- **Owner:** a2
- **Date:** 2026-12-03
- **Status:** proved (exhaustive)
- **Strength:** proved
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** X5-A2-001

## Statement

The symmetric 5-node matrix

```
C = [[0,1,5,5,5],
     [1,0,1,5,5],
     [5,1,0,1,5],
     [5,5,1,0,1],
     [5,5,5,1,1]]
```

was computed as a candidate for X5-A2-001 (multi-entry optimum). It is **not**
one: optimum **9** (`0-1-2-3-4`, single entry), best twice-entered tour
`0-2-1-3-4` costs **17**. Recorded so that no successor quotes the wrong
matrix: the only n=5 witness is the asymmetric one in X5-A2-001.

## Assumptions

Symmetric integer matrix as given (not metric: `c(0,2)=5 > c(0,1)+c(1,2)=2`).

## Derivation

Exhaustive enumeration of all 12 undirected 5-node tours
(`witness.best_tour_with_block_visits`); the result is the printed table in
`compute s9`'s sibling if re-run.

## Evidence

```
.venv/bin/python -c "
import sys; sys.path.insert(0,'.')
import numpy as np
from tsp.routes.r5_a2 import core, witness
C=np.array([[0,1,5,5,5],[1,0,1,5,5],[5,1,0,1,5],[5,5,1,0,1],[5,5,5,1,1]],dtype=np.int64)
print(core.opt_tour(C)); print(witness.best_tour_with_block_visits(C,[0,1]))"
```

## Status

proved 2026-12-03.

## Implications

Keeps the counterexample ledger honest; the asymmetric n=5 witness stands.
