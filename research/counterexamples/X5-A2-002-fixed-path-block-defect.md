# X5-A2-002 — The "fixed-path block" defect (AUD-V-5-001) and its two descendants

- **Type:** Counterexample (Negative Result)
- **Route:** A2
- **Owner:** a2
- **Date:** 2026-12-03
- **Status:** proved
- **Strength:** proved (exhaustive)
- **Provenance:** [ORIGINAL], AUD-V-5-001 instance supplied by the auditor
- **Review:** unreviewed
- **Dependencies:** T5-A2-001, AUD-V-5-001

## Statement

**(a) The AUD-V-5-001 defect.** Blocks `A = {0,1,2}`, `B = {3,4,5}`,

```
C = [[0,5,1,13,12,8],
     [5,0,4,14,13,9],
     [1,4,0,12,11,7],
     [13,14,12,0,7,5],
     [12,13,11,7,0,10],
     [8,9,7,5,10,0]]
```

The tour `0-1-4-3-5-2` visits each block in exactly one contiguous run and
costs **38**. The compressed space "one fixed internal spanning path per block,
both directions, blocks permuted" has optimum **46**. The gap 8 arises because
the `B`-run is `4-3-5` (cost 12 = `M_B(4,5)`, the optimal interface value) and
**not** the fixed order `3-4-5` or `5-4-3` (cost `15` and `17`).
The repair is the interface matrix: `M_A(0,1)+c(1,4)+M_B(4,5)+c(5,0) = 6+13+12+7 = 38`.

**(b) The DP without the entrance port.** The subset DP over blocks with state
`(visited set, last block, entry port, exit port)` but *without* carrying the
first block's entrance port returns **25** on the same instance — smaller than
every tour (38) because it drops the closing connector into the first block; it
is the Hamilton-path value, not a cycle value.

**(c) The static block DP under free ports.** With the interface matrices as
state and the entrance port carried, the DP (and the explicit order/port
enumeration) returns **38** = the brute-force S1 optimum (T5-A2-001).

## Assumptions

None beyond symmetric `C`; the matrix **is metric** (`core.check_metric` returns
True: no triangle violation among all `6³` triples). The defect is purely a
representation defect, not a metric artefact.

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a2.audit_repair
.venv/bin/python -m tsp.routes.r5_a2.compute s11
```

| quantity | value |
|---|---|
| tour `0-1-4-3-5-2` | 38, runs `(1,1)` |
| `M_A` | `M_A(0,1)=5, M_A(1,2)=6, M_A(0,2)=9` |
| `M_B` | `M_B(4,5)=12, M_B(3,4)=15, M_B(3,5)=17` |
| fixed-path classes (optimal internal order, both directions) | **46** |
| min-plus cyclic composition (order `(A,B)`, ports `(0,1)/(4,5)`) | **38** |
| DP with first entrance port (`cyclic_dp_firstport`) | 38 |
| DP without first entrance port (`cyclic_dp`) | 25 |
| brute force over all tours | 38 |

## Status

proved 2026-12-03.

## Dependencies

`audit_repair.report`, `cycles.cyclic_dp`, `cycles.cyclic_dp_firstport`.

## Implications

Any compressor that stores a *path* per block (as `coarsen.py`'s `blocks_from_tour`
does) must instead store the interface matrix `(i,j) → M_S(i,j)`; and the port
DP must carry the entrance port.
