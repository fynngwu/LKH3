# A2 NOTES — working derivations, dead ends, hand computations

Route A2, Round 5, 2026-12-03. This file records *how* the results were found,
including the false starts, so a successor does not repeat them.

---

## 1. The BRIEF's fixture, by hand

`x = (0,2,3,6)`, `C[i][j] = |x_i − x_j|`:

```
C = [[0,2,3,6],
     [2,0,1,4],
     [3,1,0,3],
     [6,4,3,0]]
A = {0,1}, B = {2,3}
M_A(0,1) = 2, M_B(2,3) = 3
merge:
 (0,2): M_A(0,1)+c(1,2)+M_B(2,2)?  no — q != j:  M_A(0,1)+1+M_B(3,2)=2+1+3=6?
```

Careful: for `(i,j) = (0,2)` the terms are `M_A(0,1) + c(1,3) + M_B(3,2) = 2+4+3 = 9`.
For `(0,3)`: `M_A(0,1)+c(1,2)+M_B(2,3) = 2+1+3 = 6`. For `(1,2)`:
`M_A(1,0)+c(0,3)+M_B(3,2) = 2+6+3 = 11`. For `(1,3)`:
`M_A(1,0)+c(0,2)+M_B(2,3) = 2+3+3 = 8`. Matches the BRIEF (`compute s1`).

Observation for later: on this fixture the merge also equals the *unrestricted*
`M_{A∪B}`, because the two blocks are contiguous intervals on the line. That is
why the fixture "worked" — the restriction is invisible in 1-D. This is the
first trap of the block representation.

## 2. Dead ends (do not repeat)

1. **`path_cover_states` first version** required *all* ports to be matched and
   non-degenerate; it then could not express a single-vertex port and returned
   `None` for many states. Fixed by allowing degenerate ports (one-vertex
   pieces) ⇒ the T-hull.
2. **Monotonicity test "T-validity"** (a free-T state equals
   `min(k simple closed paths, the pairing alternative)`): the first version
   compared against a wrongly computed "free two" value (109 vs 11) and reported
   12 fake violations. Correct recomputation: `free T = {u,w}` costs 4–9, so
   `min(cycle_j pair, all-one-path) = min(16, 9) = 9` etc. The claim then holds
   on the instances where the states exist — but on random 6-node instances the
   free-T states exist only in degenerate form (`T = P`, value 0), so the test
   compares 0 values: **not evidence**.
3. **Exhaustive symmetric n=5 search** for a multi-entry optimum: no instance in
   the `{1..4}` value range with `c(0,1) ∈ {1,2,3}`; the n=5 witness is
   necessarily **asymmetric** (X5-A2-001).
4. **Metric multi-entry family `(0,0),(2,0),(10,0),(10,m),(12,m),(12,0)`**: the
   contiguous tour always wins (loss 0) — the block `{0,1}` is on an extremal
   face of the point set. Retired.
5. **`paren.restricted_values`**: a "merge the interface matrices of a growing
   prefix, closing the connector at each step" formulation. It is wrong (raises
   `KeyError` on the audit instance: the state `(a,f)` of a merged group does
   not carry the entrance port of the prefix). `paren.by_orders` is the correct
   independent implementation. Do not resurrect the restricted version without
   the entrance port — this is exactly the AUD-V-5-001 defect at the meta level.
6. **`algebra.error_propagation_bruteforce` (first version)** added `ε_A + ε_B`
   to *both* the upper and lower bound, which produced "worst-case increase −8"
   nonsense. The correct statement is the serial bound (L5-A2-003(1)).

## 3. The AUD-V-5-001 instance dissected

```
C = [[0,5,1,13,12,8],
     [5,0,4,14,13,9],
     [1,4,0,12,11,7],
     [13,14,12,0,7,5],
     [12,13,11,7,0,10],
     [8,9,7,5,10,0]]
A = {0,1,2}, B = {3,4,5}
```

Interface matrices:

| | values |
|---|---|
| `M_A` | `(0,1)=5, (0,2)=9, (1,2)=6` (symmetric) |
| `M_B` | `(3,4)=15, (3,5)=17, (4,5)=12` (symmetric) |

Tour `0-1-4-3-5-2`:
* edges `(0,1)=5, (1,4)=13, (4,3)=7, (3,5)=5, (5,2)=7, (2,0)=1` → total 38
* block-`A` run `0-1-2`: cost `5+4 = 9` = `M_A(0,2)` ✔
* block-`B` run `4-3-5`: cost `7+5 = 12` = `M_B(4,5)` ✔ (but `M_B(3,4)=15` and
  `M_B(5,3)=17`: the *fixed* orders `3-4-5` / `5-4-3` are worse)

So the optimal contiguous tour uses block `B` in the order `4-3-5`, which is a
*reversal of a non-optimal* path — the fixed-path class misses it. 46 vs 38.

The composition value:
`M_A(0,1) + c(1,4) + M_B(4,5) + c(5,0) = 5 + 13 + 12 + 7 = 37`? — no: the
interface pair used is `(0,1)`? Recompute: order `(A,B)`, `A` ports `(0,1)`,
`B` ports `(4,5)`: `M_A(0,1)=5`? `M_A(0,1)` is the cost of the path `0-? -1` with
`2` interior: `c(0,2)+c(2,1) = 1+4 = 5` ✔. Then
`5 + c(1,4)=13 + M_B(4,5)=12 + c(5,0)=7` → `5+13+12+7 = 37`?? The code printed
38 with witness `((0,1), ((0,1), (4,5)))`. Because the block-order tuple `(0,1)`
is the order of blocks `[0]=A, [1]=B` and the ports are `(0,1)` for `A`,
`(4,5)` for `B`. Then the closing edge is `c(5, 0) = 7`, and
`5+13+12+7 = 37`, but `M_A(0,1)` — hold on, `M_A(0,1)` is `5` only if the interior
is `2`: `c(0,2)+c(2,1) = 1 + 4 = 5` ✔. Sum = 37 ≠ 38. The discrepancy is that the
witness tuple is printed with *positions*: `witness ((0, 1), ((0, 1), (4, 5)))`
means order `[A, B]` and port pairs `A: (0, 1)`, `B: (4, 5)` — but then the
tour is `0-2-1 - 4-3-5 - 0` = `0,2,1,4,3,5` whose cost is
`1+4+13+7+5+8 = 38` — the missing `8` is `c(5,0)=8`, I misread the matrix
(`C[5][0] = 8`, row 6 is `[8,9,7,5,10,0]`). So `5+13+12+8 = 38` ✔. Lesson:
always recompute matrix entries from the printed row, not from memory — the
audit matrix's last row starts with 8, not 7.

## 4. Why the DP loses 13 (25 vs 38)

`cyclic_dp` initialises the first block's state as `(pi_, po)` — the entry port
`pi_` of the *first* block is stored, but the closing edge uses `po` of the last
block back to... nothing. In the code the closing edge is absent:
`best = min over dp[(full, b)]` without `+ c(po, f)`. Hence the DP computes a
Hamilton **path** over the blocks. On the audit instance 25 < 38 is not a
lower bound for tours (it is 38 − 13 where 13 = `c(4,3)+c(3,5)+...` — the
missing closing connector plus the freedom of the path). The repair fixes `f`,
the entrance port of block 0, in an outer loop.

## 5. Associativity probes (negative, then positive)

* `probe_assoc.py` compared `E(E(A,B),C)` and `E(A,E(B,C))` on a shared port set
  by **restricting the right operand to the external block's ports** — this
  throws away the `B`-domain, so both sides trivially agree. The probe was not
  responsive (0 discriminating patterns). Fix in `compute s4`: compare the
  left-nested min-plus chain against the **chain brute force** (the definition),
  which is responsive: on the audit instance the left-nested chain gives
  38 (`compute s4` (ii), k = 4, 40/40 endpoint pairs).
* Distributivity: verified with two cost functions on the same block
  (`F` and `F+1`), element-wise min; holds as predicted.

## 6. Numbers to quote (all from `compute.py`)

| section | content | result |
|---|---|---|
| s1 | merge == contiguous brute force | 360 port pairs, 0 mismatch |
| s1 | BRIEF literal formula strict | 9/9 pairs |
| s3 | union < merge | 4/6 cross pairs (n=7, 3+2) |
| s4 | chain parenthesisations | 96/96 = chain brute force |
| s4 | left-nested k=4 chain | 40/40 endpoint pairs |
| s5 | serial error bound | max |err| ≤ 2, 2000 perturbations |
| s6 | 4-port pairing state vs reference | 0 mismatch |
| s8 | 6-port pairing state vs reference | 0 mismatch, 15 matchings |
| s9 | n=5 multi-entry witness | 5 vs 6 |
| s11 | block solver vs brute force | 30/30 instances, k ≤ 4 |
| s11 | S1 gap to tour optimum | 7/8 instances, worst 20 |

Total: 35 CHECK lines, 0 failures.

## 7. State-space counting (for T5-A2-002)

`|𝒮(k)| = Σ_{t ≡ k (2)} C(k,t) (k−t−1)!! with (−1)!! = 0!! = 1`:
`k=2: 1+1 = 2`, `k=4: 3 + 6 + 1 = 10`, `k=6: 15 + 45 + 15 + 1 = 76`,
`k=8: 105 + 420 + 210 + 28 + 1 = 764`.
(First draft had 232 for k=8 — that was the count of *pairings-only* partitions
mis-summed; the correct value 764 is in `compute s7`.)
