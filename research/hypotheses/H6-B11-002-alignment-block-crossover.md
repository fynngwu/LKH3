# H6-B11-002 — Alignment-defined block crossover beats edge-set symmetric-difference recombination at matched kicks, ON INSTANCES WITH MANY BLOCKS

- **Type:** transfer hypothesis
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** proposed (partially tested: the 6-pair probe on eil101 found **no** advantage; see §"Probe result")
- **Derived from:** K6-B11-004 (banded tour alignment), K6-B11-005 (parasail), K6-B11-006
- **Target module(s):** MERGE
- **Regime:** EUC_2D Euclidean, n = 100–2 400, two parents in *different basins* (independent ILS chains), descent budget matched (deterministic first-improvement 2-opt + Or-opt)
- **Priority:** gain=3 + match=4 + maturity=4 + cheap=4 + novelty=3 − overhead=2 − difficulty=2 = **+14**

## Statement

When two tours `A`, `B` (both local optima, reached from different basins) are split into blocks by a tour alignment (maximal runs of `B` that appear in increasing cyclic order in `A`) and recombined by alternately taking blocks from `A` and `B`, the resulting child after an equal descent is **strictly cheaper than the best of `k` random block assignments** (same blocks, same number of blocks, same descent) on at least 6 of 10 pairs **when the alignment yields ≥ 10 blocks**, and there is **no** detectable difference when it yields ≤ 2 blocks. Threshold statement: median `d(C_align) − min_k d(C_rand) < −0.1 %` of cost on high-block pairs.

## Mechanism

The claim is *not* that alignment finds a good merge (the probe shows it does not); it is that **the regime in which blocks matter is the regime in which there are many of them**, and that eil101 (n = 101) is not that regime. The mechanism, if any: 2-opt + Or-opt descent from an NN tour on a small instance is already close to the optimum for both parents, so both parents converge to nearly the same local optimum and the only informative pair count is the one in which the parents differ in *many* small blocks. At n ≈ 1 000 the descent is far from convergence, the parents differ in large contiguous blocks, and the aligned blocks coincide with the economically meaningful units.

## Prediction (pre-registered)

- Metric: `teeth_align = d(C_align) − min_{k=1..8} d(C_rand,k)`, per pair; report median over pairs, stratified by block count.
- Direction: `< 0` (alignment wins) for pairs with ≥ 10 blocks; `≈ 0` for pairs with ≤ 2 blocks.
- Magnitude: median improvement **0.1–1 %** of the child cost on high-block pairs; falsified if median ≥ 0.
- Comparison unit: per pair, paired; 10 pairs per instance; instances `c1k`, `pr1002` (dev).
- Seeds: chain seeds 1000–1009; RNG for random block assignments from seed = pair index.

## Probe result (eil101, measured this session — read before spending anything)

Command `OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b11/probe_alignment_merge.py`, artefact `tsp/routes/r6_b11/data/raw/probe_alignment_merge.json`.

| pair | blocks | cA | cB | d_align | min d_rand | align − randmin |
|---|---|---|---|---|---|---|
| 0 | 32 | 651 | 634 | 634 | 634 | 0 |
| 1 | 92 | 651 | 629 | 629 | 629 | 0 |
| 2 | 50 | 651 | 641 | 649 | 641 | +8 |
| 3 | 36 | 651 | 633 | 633 | 632 | +1 |
| 4 | 48 | 651 | 640 | 640 | 640 | 0 |
| 5 | 91 | 651 | 635 | 635 | 635 | 0 |

The alignment merge **never beat** the best random assignment (worst case +8 on a 634-unit tour, ≈ 1.3 % the wrong way); in 4/6 pairs the descent erased all differences and the child equalled the better parent. Control passed: aligning `A` with its own rotation returns "identical" (0 blocks), so the block finder is not degenerate-constant. **Interpretation: at n = 101 the merge regime is saturated.** This does not falsify the stated (block-count-conditioned) prediction, but it removes the easy case and makes the prediction rest entirely on n ≈ 1 000, where a second probe was not affordable within the route's probe budget.

## Falsification condition

Median `teeth_align ≥ 0` on pairs with ≥ 10 blocks at n ≈ 1 000 ⇒ the parent records the negative and the line is archived. A second, cheaper falsifier: the number of alignment blocks equals the number of connected components of `A Δ B` on ≥ 9/10 pairs (i.e. the alignment carries no information beyond the symmetric difference).

## Known blockers from Rounds 1–5

- `E4-RE-002`: OPT Δ LKH is "a bundle of 3–6 small-gain cycles, one large cycle, or hundreds of edges at near-zero cost". If two *good* tours are in the same basin, the alignment has 3–6 blocks and the hypothesis predicts no gain — consistent with the probe.
- `E5-A6-002`: differences are a single alternating cycle in 76 % of tiny-n cases, treewidth 0 or 1. Again: the block structure is trivial, so alignment cannot help. The hypothesis must be tested where these two records' regime does not hold — i.e. n in the thousands, independent basins.
- `X5-A3-002`: local loss estimators are blind; this hypothesis does not use a local estimator, it uses the *actual child cost*, so it is not that line.
- Denoising note: the alignment merge as implemented here *includes a descent*, which erases differences (4/6 pairs identical to the better parent). Any future experiment must fix the descent to the **same number of accepted moves**, not "to a local optimum", or it will keep measuring the descent rather than the merge.

## Minimal experiment

| item | value |
|---|---|
| instances | `c1k`, `pr1002` (dev), 10 pairs each |
| control | (i) 8 random block assignments with the same blocks; (ii) the better parent descended with the same *number of accepted moves* as the aligned child |
| budget | ≤ 40 CPU-minutes (n = 1 002 descents are the cost; the first probe spent 21 s for 6 pairs at n = 101) |
| seeds | chains 1000–1009 |
| success threshold | median align − randmin < 0 on pairs with ≥ 10 blocks, ≥ 6/10 |
| cost estimate | 25–40 CPU-min, ≤ 8 MB matrix |
| artifact path | `tsp/routes/r6_b11/data/raw/probe_alignment_merge.json` (extend, do not overwrite) |

## Expected payoff if true

A merge primitive whose cost is `O(n·k)` and whose structure (contiguous blocks) is exactly what the programme's `COMPRESS`/`restore` machinery (S1's exact `FIX`/`CONTIG` solvers) can act on — an alignment merge produces children that are already in the block form the compressed pipeline understands. That is the only route in this round that would make `MERGE` and `COMPRESS` speak the same language.

## Kill criteria

1. Median `teeth_align ≥ 0` on ≥ 10-block pairs at n ≈ 1 000.
2. Alignment blocks = symmetric-difference components on ≥ 9/10 pairs.
3. Descent erasure: even with matched accepted-move counts, ≥ 8/10 pairs give identical children ⇒ the merge output is dominated by the descent and there is nothing to exploit.

## Dependencies and links

Competes with H6-B5-003 (ICP-style tour alignment, another alignment-of-tours idea with a different objective — coordinate alignment, not string alignment) and with EAX-style MERGE work (S3). Composes with H6-B11-001 (alignment blocks that change the winding profile would be the strongest version). Needs no S1 feature.
