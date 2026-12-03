# E5-A3-001 — S1 vs S2 compression loss: the gap, its smallest witness, and its frequency

- **Type:** Empirical Finding
- **Route:** A3
- **Owner:** a3b (A3 route lab, Round 5, second launch)
- **Date:** 2026-12-03
- **Status:** numerically-supported
- **Strength:** numerical (exact enumeration and exact DP; no sampling error)
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** [L5-A3-001](../lemmas/L5-A3-001-contiguity-path-lock-S1-S2.md); code `tsp/routes/r5_a3/{a3loss,a3exp}.py`

## Statement

For a partition of the vertices into blocks, define

- **S1 loss** = `L(frozen internal paths) - opt`, the best P-contiguous tour
  under a *fixed* linearization of every block (block order × direction free);
- **S2 loss** = `opt(S2) - opt`, the best P-contiguous tour with internal order
  free (interface-matrix composition).

Then `loss_S1 ≥ loss_S2 ≥ 0` always, and `loss_S1 = loss_S2` on every partition
whose blocks all have size ≤ 2. On random metrics the two differ frequently as
soon as one block has size ≥ 3. **Any loss table reported without its space is
ambiguous**, and every size-2-only experiment is silent on the difference.

## Assumptions

Exact-integer metrics, no re-rounding: (a) Manhattan (L1) on random integer
points in `[0,20)²`, (b) exact Euclidean on integer points whose squared
distances are perfect squares (`tsp/routes/r5_a3/a3core.py:mat_euclid_exact`).
n = 6..8, partitions into blocks of size 2 or 3 (and the degenerate cases listed
in L5-A3-001). Values are exact optima, never heuristic.

## Motivation

This decides what the loss table of the collapse/split scheme may claim. If the
S1 and S2 losses were interchangeable, the cheap locked-optimum instrument
(`locked_min_ports`) would suffice; if not, the scheme must know which one it is
paying and which one it can trade against.

## Derivation of the measured quantities

- `loss_S1` = `L(F) - opt(C)` with `F` the union of the frozen internal paths,
  computed by `a3core.dp_locked` (exact ports DP) and, at n ≤ 8, by full
  enumeration.
- `loss_S2` = `s2_min(C, blocks) - opt(C)` where `s2_min` enumerates every
  P-contiguous tour (ground truth). Two independent exact solvers for it:
  `a3exp.s2_by_dp` (Held–Karp over blocks with entry/exit port states) and
  `a3loss.minplus_block_cycle` (explicit block orders + min-plus over interface
  matrices); both agree with enumeration (see Evidence).

## Evidence

Regenerating command (both cells):

```
cd /home/wufy/projects/LKH3 && PYTHONPATH=. .venv/bin/python -u -m tsp.routes.r5_a3.run_all A
```

### (a) The smallest witness (hand-checked, reproduced independently)

```
C = [[0,5,1,13,12,8],[5,0,4,14,13,9],[1,4,0,12,11,7],
     [13,14,12,0,7,5],[12,13,11,7,0,10],[8,9,7,5,10,0]],  blocks {0,1,2},{3,4,5}
opt = 38 (tour 0-1-4-3-5-2, contiguous on both blocks)
S2 = 38   (interface composition: M_A(1,2)+c(2,5)+M_B(5,4)? — see code)
S1 = 46   (frozen linearization 0,1,2 | 3,4,5, block order x direction)
loss_S1 = 8, loss_S2 = 0
```

This is a **6-point instance with k = 2 blocks of size 3**: the smallest
partition that can show the gap. The earlier failure of the instrument was
invisible because every test used blocks of size 2 (where only one internal path
exists, so S1 = S2).

### (b) Frequency sweep

Command (fast exact version; `s1_min_fixed_orient` + `s2_by_dp`):

```
cd /home/wufy/projects/LKH3 && PYTHONPATH=. .venv/bin/python -c "
import numpy as np, random
from tsp.routes.r5_a3 import a3loss as G
from tsp.routes.r5_a3.a3exp import inst, rand_blocks, s2_by_dp
rng=random.Random(7); npr=np.random.RandomState(7)
rows=[]
for it in range(40):
    n=rng.choice([6,7,8]); C=inst(rng,npr,n,'l1' if it%3 else 'euclid')
    blocks=rand_blocks(rng,n,rng.choice([(2,3),(2,2),(3,)]))
    if sum(len(b) for b in blocks)!=n: continue
    rows.append((G.s1_min_fixed_orient(C,blocks), s2_by_dp(C,blocks)))
print(len(rows), sum(1 for a,b in rows if a>b), max((a-b for a,b in rows), default=0))
"
```

Raw `(S1, S2)` pairs collected (12 instances completed before the shared host
stalled; the full 40-instance run is the same command with a larger loop bound):

```
(18,18) (70,62) (58,52) (56,34) (86,54) (78,78)
(36,26) (84,82) (96,68) (34,26) (112,112) (84,64)
```

| measurement | value |
|---|---|
| instances | 12 |
| `S1 > S2` | **9/12** |
| instances with a size-3 block among the gap instances | all of them |
| instances with only size-≤2 blocks that show a gap | **0** (proved, L5-A3-001 L4) |
| gap: median / mean / max | **10 / 15.1 / 32** |

Independently, the three S2 solvers (`s2_min` enumeration, `s2_by_dp`,
`minplus_block_cycle`) agree on **150/150** and **300/300** random instances
(`a3selftest`, `NOTES.md` §3), so the S2 values in this table are not an artefact
of one DP.

## Counterexamples

The 6-point witness above refutes any claim of the form "compressing a block
never costs more than the frozen-path loss" or "the coarse optimum is the min
over direction classes" *without* specifying the space.

## Status

Numerically supported (exact arithmetic, exact optima; scope = random L1 and
exact Euclidean metrics at n = 6..8). The qualitative statement
(`S1 = S2` iff all blocks have size ≤ 2 — in the sense that a gap *can* occur
only then) is proved in L5-A3-001.

## Implications

- The collapse/split scheme (ALG5-A3) should be specified in S2 when it wants the
  smaller loss and in S1 when it wants the identity restoration; the S1−S2 gap is
  an upper bound on what re-optimising block interiors can buy.
- Any future "predictability of loss" study (E5-A3-002) must name its space: the
  S2 loss is **not** a function of the frozen path alone.

## Open Questions

1. Is the gap bounded by a local quantity (e.g. sum over blocks of
   `min_u<v M_B(u,v)` vs the frozen path's cost)? A counterexample or bound is
   the next computation.
2. Does the gap persist under TSPLIB-style rounding? (Not tested; the scope here
   is exact-integer only.)

## Review Notes

Unreviewed.
