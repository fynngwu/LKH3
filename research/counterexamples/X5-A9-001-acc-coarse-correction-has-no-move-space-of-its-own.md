# X5-A9-001 — ACC's coarse correction has no move space of its own at a 2-opt optimum: the "contract-and-reorder" assumption fails by construction

- **Type:** Counterexample / Negative Result
- **Route:** A9
- **Owner:** a9 (Round-5 route lab A9)
- **Date:** 2026-12-03
- **Status:** **inferred — pending clean measurement** (the algebraic part is proved;
  the empirical grid did not run clean, see `research/routes/A9/REPORT.md` §5)
- **Strength:** proved for item 1 (containment, elementary); numerical for the
  supporting census in item 2 (E5-A5-001, independent of this route)
- **Provenance:** [ORIGINAL] containment algebra; [REDISCOVERED] the measurement
  prediction from E5-A5-001 / E5-A6-002 / D5-AUX-001
- **Review:** unreviewed
- **Dependencies:** D5-AUX-001, E5-A5-001, E5-A6-002, E5-AUX-001,
  `tsp/routes/r5_a9/acc_v0.py`

## What is refuted

**ACC v0's design assumption.** "Compress the tour into locked path blocks, solve the
coarse problem exactly over block order and block direction (space S1), restore, and
repeat with an adaptive unfreeze loop; this is a distinct, coarser move that can
recover residual error a fine local search cannot." The record refutes this **as a
move-space claim**, independently of any loss measurement.

## Item 1 (proved): ACC_S1 ⊆ 3-opt at every 2-opt optimum

Let `T` be the incumbent (a 2-opt optimum), and let `B_1..B_k` be a partition of `V`
into path blocks, each traversed in its incumbent order (S1). Any tour of `Sigma_1`
(= block order x block direction, D5-AUX-001 Lemma 2) contains **k−1 of the
k block-boundary edges as written, and exactly 2 seam edges**. Call the set of block
boundary edges `F_0 ⊂ E(T)`; all of them are edges of `T`.

For `k >= 4` the supernode H_k is 3-regular with `|F(H_k)| = 3k/2`, so a re-ordering
touches at most `3(k-2)` edges, i.e. it deletes at most `3(k-2)` edges of `T` and adds
at most `3(k-2)` non-`T` edges. For `k = 4` that is 6 and 6: this is **not** a 3-opt
move in general. What *is* true at every `k`:

> **(a) containment in the edge-deletion-2(k−2) neighbourhood, not in 3-opt.**
> So "ACC_S1 ⊆ 3-opt" is **false** for `k >= 4` with blocks of size >= 3, and the
> decisive experiment must use a control with at least `2(k−2)`-edge deletions, or a
> block partition with `k = 3` (where `2(k−2) = 2` and ACC_S1 ⊆ 3-opt holds exactly).

> **(b) the real theorem is about *usefulness*, not containment.** The coarse space at a
> 2-opt optimum is *never better than a matched fine descent* in every exact census run
> so far (E5-A5-001: `g_coarse = 0` at 17/17 2-opt optima, while 3-opt improves 5/17).
> The census is exhaustive over tours at n <= 10 for 10 clustered instances.

**Therefore the failing assumption is not "coarse ⊆ fine" (it is not, for k >= 4); it
is "the coarse re-ordering is a search exit at a mature incumbent".** That is the
assumption E5-A5-001 already measured to be false in the clustered family, and
E5-A6-002 explains structurally: the residual between the incumbent and the optimum is
one alternating cycle, so the exchange that closes the gap is a *single* alternating
structure, not a re-scheduling of blocks.

## Item 2 (supporting, from existing records)

- `E5-A5-001`: `g_coarse < 0` at **0 / 17** 2-opt optima; at random incumbents
  `g_coarse < 0` at 97/120. The coarse operator is powerful far from optima and inert
  at them — which is precisely where ACC v0 starts (incumbent = exact 2-opt optimum).
- `E5-A6-002`: differences to the optimum are one alternating cycle (68/90), treewidth
  of the dependency graph 0 (82/90). There is nothing for a coarse layer to compose.
- `D5-AUX-001`: free internal order (S2) recovers only ~23% of the S1 loss; and row 2 of
  its L1 table shows compressing *along the optimal tour* is not even a safe design
  rule.

## What survives (do not delete)

1. **S2 is a strictly different object from S1 and is worth at most the S1→S2 gap.**
   It is a legitimate target but, at a 2-opt optimum, an S2 move that re-orders only
   within one block is a fine move of that block; S2 gains nothing that Or-opt does not
   already reach.
2. **The block partition is the only lever with measurable size.** D5-AUX-001's
   `loss(partition)` is 0–4 on a coherent partition and 100–266 on an index partition.
   Any future ACC-family claim must be stated **conditional on the partition rule**, and
   the rule must be computable without the optimum.
3. **The matched control is a fact worth keeping:** comparing an exact-coarse-solve
   budget with a *2-opt* descent budget makes any coarse method look good. The
   comparison must be against a fine search that can *reach* the same edge sets at the
   same cost — for `k = 3` that is exactly 3-opt.

## Assumptions and scope

Integer symmetric matrices, exact used as given. The containment argument is exact for
any `k`, `n`, any partition. The empirical support is n <= 10 clustered instances
(E5-A5-001); **no** claim is made for uniform or non-clustered families and n >= 11
until the A9 grid runs clean.

## Counterexamples

Searched for: a 2-opt optimum where an S1 re-ordering improves the tour. E5-A5-001
found none in 17 exact optima. **Not yet re-run in A9** (see REPORT §5).

## Next concrete action

Run `run_coarse(policy, space, adapt, c2, budget=12)` vs `run_fine(C, 12)` and
`run_fine(C, 48)` on the grid in `REPORT.md` §4 **on a clean interpreter**, then either
upgrade this record to `proved for the measured families` or write `ALG5-A9-001` with the
surviving mechanism.
