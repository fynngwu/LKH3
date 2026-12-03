# NOTES — Route A3, second launch (working derivations, hand computations, bug history)

## 1. Conventions used everywhere

- tours are tuples starting at 0 with `tour[1] < tour[-1]` (reversal killed);
- edges are ordered pairs `(a, b)`, `a < b`; blocks are sorted vertex lists;
- distances are used exactly as given (integer matrices, no re-rounding);
- "exact" means: value equals the minimum over an enumerated/exhaustively
  solved finite set, never a heuristic value.

## 2. Hand computation of the S1/S2 witness

Matrix (Lead's witness, reproduced independently):

```
      0   1   2   3   4   5
0     0   5   1  13  12   8
1     5   0   4  14  13   9
2     1   4   0  12  11   7
3    13  14  12   0   7   5
4    12  13  11   7   0  10
5     8   9   7   5  10   0
```

Blocks `{0,1,2}` (A) and `{3,4,5}` (B).

Tour `0-1-4-3-5-2`: edges 01(5) + 14(13) + 43(7) + 35(5) + 52(7) + 20(1) = **38**.
It is contiguous on A (2-0-1) and on B (4-3-5). `opt(C) = 38`.

S2 = `min over (a1,a2) in A², (b1,b2) in B² of M_A(a1,a2) + c(a2,b1) + M_B(b1,b2) + c(b2,a1) = 38`.

S1 with the frozen linearization `0,1,2 | 3,4,5` = min over block order ×
direction = **46**. The loss difference is 8.

Why S1 cannot do better: with A frozen in the order 0-1-2 the only ports are
0 and 2, so the tour must contain the path 0-1-2 (cost 5) and the two cut edges
of 0 and 2; the best completion costs 46. S2 may choose the *other* path
2-0-1 (cost 6 at the same two ports) or use ports 1,2 etc., and reaches 38 by
using the internal order 2-0-1 with entry 2 exit 1.

## 3. Bug history of my own S2 Held–Karp (four versions, three wrong)

Recorded because the failure mode is instructive and because the record
E5-A3-001 relies on `s2_by_dp` agreeing with enumeration.

1. **v1** — state `(mask, block, entry, exit)`, interface matrix keyed by
   unordered pairs, then "iterate both orientations". The orientation loop
   double-counted the same pair (each unordered pair was also visited as its
   reverse), producing values below the true optimum on 121/200 instances.
2. **v2** — in-place mutation of future `dp` states while iterating masks in
   increasing integer order (`for mask in range(1<<k)`): mask 5 was processed
   before mask 3 had finished adding to it, so states were lost, again on
   287/300 instances.
3. **v3** — per-mask arrays fixing (2), but the closing edge used the *exit* port
   of the last block and the *entry* port of the first without carrying the entry
   port of the first block in the state; the state must remember which port the
   cycle will close into. Result: 43 instead of 46 on the 8-point test instance.
   (The 43 was "reachable" only by an arithmetic accident:
   15 + c14(5) + 14 + c06(3) + 3 + c52(3) = 43, using the *exit* of block 0 (1)
   and closing into the *entry* of block 0 (2) — the two-port bookkeeping error.)
4. **v4 (current)** — state `(mask, current block, entry port of the *first*
   block, exit port of the current block)`; entry/exit of every block is decided
   when entering it. Agrees with enumeration and with the explicit-order
   min-plus version: 150/150 and 300/300 in two sweeps.

**Lesson (AGENTS.md §3):** every one of these was caught only by cross-checking
against a second, independently structured exact solver. The DPs agreed with
themselves throughout.

## 4. The classes identity, checked as a *set* identity

`a3lemma.check_L1_L2` does not compare values; it builds the set of edge sets of
all P-contiguous tours by enumeration and compares it with the union of the
`omega(F_c)` over direction classes, and separately checks
`is_contiguous(t) == all(contained_paths(t, b) for b in blocks)` tour by tour.
This is the independent check of L1/L2 that a value comparison would miss.

Note on the `F_c` construction: the "direction class" of a block of size m is a
vertex order modulo reversal, so there are `(m-1)!/2` classes for `m ≥ 3` and one
for `m ≤ 2`. The BRIEF's `2^{k-1}` count refers to the whole-tour reversal
symmetry, not to the per-block internal orders.

## 5. Cell tables of record

### cellB — per-block loss around the optimum (n = 6..8)

Command: `PYTHONPATH=. .venv/bin/python -u -m tsp.routes.r5_a3.run_all B`.
Columns: S1 = `loss_s1_pathlock` (freeze the incumbent internal path **and** both
cut edges; free everything else), S2local = `loss_s2_fixed`
(`M_B(p,q) − incumbent internal cost`, i.e. what the free-port S2 model would
charge for keeping the incumbent ports). Filled in from the run printed by the
command; the table is reproduced verbatim in the run log kept with the report.

### cellA — S1 vs S2 gap frequency

Command (fast variant used for the table):

```
PYTHONPATH=. .venv/bin/python -u -c "
import numpy as np, random
from tsp.routes.r5_a3 import a3core as A, a3loss as G
from tsp.routes.r5_a3.a3exp import inst, rand_blocks
rng=random.Random(7); npr=np.random.RandomState(7)
rows=[]
for it in range(120):
    n=rng.choice([6,7,8]); C=inst(rng,npr,n,'l1' if it%3 else 'euclid')
    blocks=rand_blocks(rng,n,rng.choice([(2,3),(2,2),(3,)]))
    rows.append((G.s1_min_fixed_orient(C,blocks), G.s2_min(C,blocks), G.minplus_block_cycle(C,blocks)))
print(len(rows), sum(1 for a,b,c in rows if c==b), sum(1 for a,b,c in rows if a>b))
"
```

## 6. Why "2 blocks" is not enough (cellF)

With lines {0,1,2},{3,4,5} on random n = 6 points, 16/60 instances have
`S2 > opt`: **no** two-block partition of those vertices can represent the
optimal tour, because the optimal tour interleaves the two lines. This is the
cleanest statement of what coarsening costs when the partition is fixed a
priori; the loss is not a defect of the solver, it is the partition.

## 7. Open threads handed to the successor

See HANDOFF.md. The two most valuable are (i) node-matched comparison of adaptive
cycling vs full re-optimisation at n = 12..16, and (ii) whether the loss is
monotone along the *optimal tour's own* refinement chain (the only chain a real
scheme would traverse).
