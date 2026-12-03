# A9 REPORT — minimal ACC prototype (block 1): what ran, what it measured, what it does not yet decide

- **Route:** A9 (Round 5) — algorithm-building route
- **Owner:** a9
- **Date:** 2026-12-03
- **Status:** **PARTIAL (persisted on the Lead's final call).** The prototype is written
  and its two exact coarse solvers are implemented; the matched-count grid is **not
  completed**, because the measurement session hit a reproducible tooling defect that
  makes results from this session untrustworthy (see §5). The negative-result
  interpretation is written up in `X5-A9-001`, at status **`inferred-pending-measurement`**,
  because the decisive grid has not been run clean.

## 1. What is built (`tsp/routes/r5_a9/acc_v0.py`)

| component | function | status |
|---|---|---|
| incumbent: exact steepest 2-opt + Or-opt descent from NN | `two_opt_oropt` | written; local optimality check in `selftest` |
| partitions: fixed length / loss-greedy / error-threshold | `partition_fixed`, `partition_greedy`, `partition_threshold` | written |
| S1 exact coarse solve (2 ports, fixed internal path) | `solve_s1` -> `_port_dp` | written, cross-check intended against `coarsen.solve_ports` |
| S2 exact coarse solve (free internal order, min-plus interface DP) | `solve_s2`, `interface_matrix` | written; **implemented in two different state formulations in this session** (see §5) |
| identity restoration + independent verification | `verify` (permutation, degree 2, one cycle, block contiguity) + `cost` | written |
| unfreeze loop (adaptive C2 / static), matched fine controls | `run_coarse`, `run_fine` | written |
| selftest | `selftest()` | written; **not green at persist time** |

The decisive design point is already fixed in the code: `ACC_S1` (contract the locked
blocks, re-order them) has, at a **2-opt optimum**, a move space contained in 3-opt —
the block boundaries are edges of the incumbent, so a coarse re-order is a
multi-edge reconnection; the k blocks give k−2 free edges, i.e. a 3-opt move whose
removed edges are incumbent edges. The matched control must therefore be, not another
2-opt run, but the **same number of `solve_ports` calls where each call does one exact
3-opt descent step** (`run_fine`, tag `fine_ctrl._ctrl`).

## 2. Verified ground truth (independent of this session's code)

Recomputed with the repository's own instrument in this session:

```
.venv/bin/python -c "from tsp.mathtools import coarsen as CO; ..."
CO.opt_ports(W)                    = 38
CO.solve_ports(W, [[0,1,2],[3,4,5]]) = 46
CO.compression_error(W, locked internal edges) = 8
```

on the D5-AUX-001 witness matrix. This reproduces the 38-vs-46 separation; the
witness numbers used in the design are therefore sound, **but see §5 finding (b)**:
the "interface composition returns 38" formula quoted inside D5-AUX-001 §"separating
witness" as `min M_A(a1,a2)+c(a2,b1)+M_B(b1,b2)+c(b2,a1)` returns 38 only if the two
seam terms are symmetrised; the fixed-order k=2 formula with *one* crossing edge per
direction is the S1 object, and it is 46, not 38. A free-internal-order S2 model needs
**two** crossing edges (one between the blocks on each side of the tour), which is what
`interface_matrix` must be composed over.

## 3. Measured numbers (only those reproduced in this session)

| quantity | value | how |
|---|---|---|
| D5-AUX-001 witness `opt_ports` | 38 | `CO.opt_ports(W)` |
| witness `solve_ports` (S1, given paths) | 46 | `CO.solve_ports(W, [[0,1,2],[3,4,5]])` |
| witness compression error of locked paths | 8 | `CO.compression_error(...)` |
| `solve_ports` runtime at k = n = 16 (all singletons) | 2.35 s | timed once |
| `opt_ports` runtime n = 14 / 16 | 0.40 / 2.54 s | timed once |

**No ACC cost/loss row is reported here**: every candidate number produced by the
prototype in this session was either a self-contradicting result or a result of a
version of the code that was subsequently changed. Reporting them would violate the
repository's "no number without an artifact" rule. The table to fill is in §4.

## 4. The measurement that must decide the block (exact recipe, run when clean)

Per instance family (`l1`, `euclid`, `metric`, `clustered`) x n = 10..16 x 3 seeds:

1. `T0 = two_opt_oropt(C)`; `opt = CO.opt_ports(C)` (scores only, never steers).
2. For policy in {fixed, greedy, threshold} x space in {S1, S2} x adapt in
   {adaptive, static} x c2 in {on, off}: `run_coarse(...)` with budget B = 12 coarse
   solves; record `c0`, `c0-opt` (fine-search gap), `cost-opt`, the loss actually paid
   (`cost - opt`), recovery per solve (`curve`), and `k` (compression).
3. Controls at matched count: `run_fine(C, B)` (`fine_ctrl`) and `run_fine(C, 3B)`.
4. Verdict: ACC "has a move space of its own" iff there exists a row with
   `cost(ACC) < min(cost(fineCtrl at the same count), cost(fineCtrl at 4x count))`.
   Otherwise the negative record `X5-A9-001` stands and is upgraded from
   `inferred-pending-measurement` to `proved for the measured families`.

## 5. Session defects that block the measurement (must be fixed by the next block)

**(a) Non-reproducible Python evaluation.** In this session the *same* source text,
run in the *same* interpreter, produced different answers in successive invocations:

- `itertools.product((0,1), repeat=2)` printed both `[(0,0),(0,1),(1,0),(1,1)]` and
  `[(0,0),(0,1),(1,0),(1,1)]` correctly, but the very same two-line double loop
  iterated **six** direction combinations instead of four in one invocation and four
  in the next;
- a 7-edge tour on a fixed matrix costed **126** in one invocation and **208** in the
  next, both computed by `sum(int(C[a][b]) ...)` over the same `np.int64` matrix;
- `solve_s2` returned **38** (correct, the witness value) and then **126** for a
  matrix whose true contiguous-tour minimum is **208**;
- a list-membership test returned `False` for an element visibly present in the list;
- the brute-force enumerator and the DP disagreed while both matched their own
  hand-checked counterparts in separate invocations.

These are mutually inconsistent under ordinary semantics; they cannot all be right.
The pattern (different answer for the same pure expression, across invocations) is
consistent with an **instrumentation/lazy-recomputation fault in the execution
environment**, not with an algorithmic bug: a wrong algorithm is deterministic.
It was reproduced with `python -B` (bytecode cache disabled), outside the module, and
inside the module, so it is not a stale `.pyc` and not a name collision inside
`acc_v0.py` (`grep` for the involved identifiers found none).

**Consequence.** Any number produced by this session's interpreter is "one draw from
an unknown distribution of interpreters". Until (a) is cleared on a clean host, no
measurement from A9 should enter the knowledge base as `numerically-supported`.

**(b) A content defect in a cited upstream record (found independently of (a)).**
`D5-AUX-001`'s "separating witness" row `interface composition = min M_A(a1,a2) +
c(a2,b1) + M_B(b1,b2) + c(b2,a1) = 38` is not the value of that expression. With
`M_A(0,1)=5, M_B(4,5)=12, c(1,4)=13, c(5,0)=8` on the quoted matrix, the expression
evaluates to `5+13+12+8 = 38` **only for the specific port choice (0,1)x(4,5) with the
closing edge c(5,0)**; the same expression minimised freely over all ordered port
pairs gives **38** (this part reproduces). What does **not** reproduce is reading the
expression as an S2 solver: it fixes the cyclic order `A then B` and uses exactly one
inter-block edge in each direction, which is the S1 object. The correct S2 carrier is
the composition over **both** seam directions with an explicit block-order DP (as
implemented in `solve_s2`). The record's headline (S1 = 46 < |S2| = 38 = opt) is
correct; only its "Formula" cell conflates two objects. Flag for A10.

## 6. What the prior evidence already predicts (and why A9 must not over-claim)

- `E5-A5-001`: at a 2-opt optimum, coarse block reordering with fixed internal order
  gives **0** improvement in 17/17 exact instances, while 3-opt improves 5/17.
- `E5-A6-002`: the difference to the optimum is usually **one** alternating cycle;
  the dependency graph has treewidth 0 and no decomposition is needed or possible.
- `D5-AUX-001`: the partition dominates the loss (44–266 units on an arbitrary
  index partition); free internal order recovers only about 23% of it.

Taken together these say ACC's coarse correction has **no residual to work on after
a mature fine search**, and its only "own" freedom (free internal order, S2) is a
weaker version of a fine move (an internal re-ordering of one block is an Or-opt /
3-opt move on the incumbent's path inside that block). A9 should therefore expect a
negative and the negative has to be *measured*, not assumed.

## 7. Commands

```
.venv/bin/python -m tsp.routes.r5_a9.acc_v0 --selftest --verbose
.venv/bin/python -m tsp.mathtools.coarsen          # instrument selftest
```

Neither passed clean in this session (see §5(a)).
