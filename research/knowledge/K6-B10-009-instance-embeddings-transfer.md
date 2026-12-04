# K6-B10-009 — Instance embeddings for cross-family transfer (and why they are unaffordable at this N)

- **Domain:** representation learning / meta-learning (instance embeddings, graph kernels)
- **Route:** B10
- **Owner:** b10-mlselect
- **Date:** 2026-12-04
- **Status:** screened-out (for this programme's N)
- **Maturity:** research-frontier
- **Modules:** CLASSIFY
- **Scores:** gain=2 match=3 scope=4 overhead=4 difficulty=4 maturity=2 novelty=3 cheap=2 → priority=4
  (gain 2 + match 3 + maturity 2 + cheap 2 + novelty 3 = 12; − overhead 4 − difficulty 4 = 4)
- **Sources:**
  - `https://arxiv.org/abs/2102.11107` — "Towards Causal Representation Learning": abstract states
    that representation learning is "the discovery of high-level causal variables from low-level
    observations" and that transfer/generalisation are "crucial open problems of machine learning".
    Supports the *qualitative* claim that learned representations are the mechanism proposed for
    transfer; supports nothing about TSP performance.
  - `https://raw.githubusercontent.com/scikit-learn/scikit-learn/main/COPYING` — BSD-3-Clause
    (whatever encoder we would train would live in scikit-learn's ecosystem).
  - `[LIT-UNVERIFIED]` graph kernels (Weisfeiler–Lehman, shortest-path kernels), autoencoder
    instance embeddings for algorithm selection, and the "learning to learn" framing — standard
    literature, not fetched, no numbers.
- **Not consulted in depth:** spectral and structural embeddings as *graph methods* belong to B2;
  this record only asks whether an embedding *helps selection*.

## 1. Origin problem and history

Problem-space representation: instead of 10 hand features, learn a vector `z(instance)` such that
`solver(z)` is predictable and transferable across families. Used in deep RL for combinatorial
optimisation and in few-shot algorithm selection. The pitch is that hand features (`K6-B10-006`)
miss interactions; the cost is that the encoder has to be trained on *instances*, of which we have 23
in the harness suite and 111 in TSPLIB.

## 2. Core mechanism and data structure

Options: (a) message-passing GNN on the k-NN graph of points; (b) WL graph kernel over the
`k`-NN graph (fixed-size feature vector by hashing subtree patterns); (c) an autoencoder on a fixed
grid rasterisation of the points (2-D images). All produce a vector `z` that feeds the selector.

## 3. Why it wins

Learns the *invariance* that matters (the cost of a configuration is a function of density and
clustering, not of absolute coordinates). A grid-raster autoencoder would learn exactly the S1
features' interactions, with no hand design.

## 4. Complexity

Training needs a dataset; inference is cheap (`O(n log n)` for the kNN graph plus `O(n)` for a GNN
forward pass). The binding constraint is **N = 23 instances in the harness suite** (`tsp/harness.py`
`SUITE`: dev 10, val 7, test 6 frozen). A GNN trained on 10 instances with a handful of labels
(entry to pick) will memorise.

## 5. Implementations

scikit-learn (BSD) for kernels/encoders; PyTorch GNNs (`[LIT-UNVERIFIED]` ecosystem). For a block-1
block-2 decision this is the heaviest dependency in the route.

## 6. Preconditions and known limitations

1. **Sample size**: representation learning beats hand features at `N ≫ 10³` labelled instances; we
   have `N ≤ 23` in the eval suite and `~120` in TSPLIB (with no per-library labels — the library
   does not exist).
2. **Label noise**: labels are solver runs at fixed budget; `σ` (seed noise) is large relative to the
   entry differences (`K6-B10-011`), so an encoder would learn the noise.
3. **Leakage**: the frozen test set must never train an embedding; with 10 dev instances a
   held-out-family evaluation leaves almost nothing.

## 7. TSP sub-problem match

`CLASSIFY` — but S1 already produces a 44-feature registry; the embedding is a *learned reparametrisation*
of the same information.

## 8. Transfer: whole algorithm or mechanism only

`analogy-only` at our N. What transfers later (when synthetic families exist in bulk) is the WL kernel
on the kNN graph — cheap, deterministic, and directly reusable from scikit-learn.

## 9. Target instance families

Would be built for the S1 synthetic families (12 families × 3 seeds), never for the frozen suite.

## 10. Integration with LKH or our stack

None proposed.

## 11. Expected gain and its source

`[HYP]` 0 % over ≤ 10 S1 features on dev — the number of training instances is below the sample
complexity at which an encoder can win. Falsified if a WL kernel on the `k=10` NN graph beats a
10-feature decision tree by ≥ 200 ppm of selector gap on leave-one-family-out with ≥ 10 families.

## 12. Expected cost

Hours of training; not justified at `N = 23`.

## 13. Minimal falsifiable experiment

Cheapest decisive test (only after S1's families exist): 12 synthetic families × 3 seeds = 36
instances; leave-one-family-out; compare a WL kernel + k-NN selector against a decision stump on
the two strongest S1 features (e.g. `occ_slot_ratio`, `dns_nn_cv`). Cost ≈ 30 CPU-minutes once
library labels exist. If the stump wins, the embedding line is closed here.

## 14. Prior TSP attempts

Searched `research/` for "embedding", "graph kernel", "GNN": none in the selection context. B2 owns
spectral embeddings as graph methods; the Round-5 result `E5-A5-001` (spectral energy is a worse
predictor than edge count) is the strongest prior warning: a richer representation did not buy a
better prediction.

## 15. Risks and kill criteria

1. `N = 23` → overfitting; the model reports a beautiful dev number and nothing transfers.
2. Label noise dominates → nothing to learn.
3. Not justified versus 10 hand features until a library with a non-trivial LOIO gap exists
   (`K6-B10-001`).
