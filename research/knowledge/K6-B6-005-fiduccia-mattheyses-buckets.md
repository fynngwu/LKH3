# K6-B6-005 — Fiduccia–Mattheyses linear-time partitioning with gain buckets and a best-prefix pass

- **Domain:** EDA / VLSI partitioning
- **Route:** B6
- **Owner:** b6-eda
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** textbook / production (the workhorse of every hierarchical placer)
- **Modules:** DECOMP, LOCAL, CLASSIFY
- **Scores:** gain=2 match=4 scope=2 overhead=2 difficulty=3 maturity=5 novelty=2 cheap=3 → **priority=11**
  arithmetic `(gain+match+maturity+cheap+novelty) − (overhead+difficulty)` = `(2+4+5+3+2) − (2+3)` = 16 − 5 = **11** (`scope` recorded, not summed per charter §8).
- **Sources:**
  - https://en.wikipedia.org/wiki/Fiduccia%E2%80%93Mattheyses_algorithm — fetched. FM is "a linear-time heuristic for improving network partitions", extends cutsize to hypergraphs, moves a *single* vertex per move, handles weighted vertices and unbalanced partitions via a balance factor, and uses "a special data structure … to select vertices to be moved" for O(P) time (P = #pins). Cites Fiduccia & Mattheyses, 19th DAC, pp. 175–181.
  - https://en.wikipedia.org/wiki/Kernighan%E2%80%93Lin_algorithm — fetched. KL pass: per-vertex internal/external costs I_a, E_a, D_s = E_s − I_s, swap gain g = D_a + D_b − 2c(a,b); greedy selection of the best *pair* per step, then the pass keeps the *best prefix* of the sequence (find k maximising the sum of the first k gains, perform only those swaps); stops when g_max ≤ 0.
  - https://en.wikipedia.org/wiki/Placement_(electronic_design_automation) — fetched. Recursive bisection is the partitioning-based placement line (Capo named); "When IC designs grew to millions of components, placement leveraged hypergraph partitioning using nested-partitioning frameworks".
- **Not fetched:** the 1982 DAC FM paper itself; Sanchis 1989 (multiway FM) — `[LIT-UNVERIFIED]`.

## 1. Origin problem and history

[DOMAIN] Min-cut netlist partitioning: split cells into two (or k) balanced parts minimising the number of hyperedges crossing. KL (1970) gave the "best prefix of a greedy exchange sequence" idea and O(n² log n) per pass; FM (1982) made one pass linear in the number of pins by moving a single vertex at a time and maintaining the best-gain candidates in a bucketed data structure ([FM wiki] and [KL wiki], both fetched).

## 2. Core mechanism and data structure

- **Gain.** For a vertex v in part A, `gain(v) = Σ_{nets n ∋ v} [(number of cells of n in A) == 1 ? 1 : 0] − [(number of cells of n in B) == 0 ? 1 : 0]` — the cut-count change if v moves. Only nets that become runtime-critical or leave the critical set matter; that is the "critical net" bookkeeping ([FM wiki] describes cutsize and the special data structure, not the exact formula; the formula is standard `[LIT-UNVERIFIED]`).
- **Bucket array** `B[gain] → doubly linked list of vertices`, max-gain pointer maintained incrementally; a move updates the gains of at most the vertices sharing a net with v, i.e. O(net size) per move; total O(P).
- **Balance.** Constraint `area(A) ∈ [r·total − δ, r·total + δ]`; the candidate move must keep the balance feasible, or the run tracks max prefix gain subject to balance.
- **Pass.** Choose the best feasible move, *lock* the vertex for the rest of the pass, record the running gain; at the end apply the prefix with maximum cumulative gain, unlock, repeat until no improving prefix ([FM wiki]; the prefix rule is from [KL wiki]).

## 3. Why it wins

[DOMAIN] Two ideas, both structural: (i) the *best-prefix* acceptance lets a pass pass *through* a loss to reach a much better configuration, while the applied result is still non-worsening — a "free" uphill in the pass; (ii) the *lock* prevents cycling, so a pass is O(P) without termination arguments. Neither idea needs the partition to be re-evaluated globally: gains are local because moving one vertex only touches its nets.

## 4. Complexity

[DOMAIN] O(P) per pass for FM (P = total pins), per the fetched wiki statement; KL O(n² log n) per pass. Space: O(n + max-gain range) buckets plus adjacency.

## 5. Implementations

- Everything EDA-side: VPR's packing is analytic now, but partitioners live in the hierarchical placers (Capo lineage) — the *specific* implementation was not read.
- mockturtle (EPFL logic synthesis) — README fetched, no partitioning claim verified.
- Not vendorable for TSP: hypergraph → tour has no clean analogue (see §7).

## 6. Preconditions and known limitations

Requires (a) an exchangeable unit smaller than the whole problem, (b) a *balance* constraint that is itself the reason for the partition, (c) local gains. On TSP: (a) fails — a tour is 2-regular, so every vertex move destroys feasibility; (b) has no analogue: there is no "size of a part" to balance. What survives is (c) plus the *bucket* as a priority structure.

## 7. TSP sub-problem match

**DECOMP** (where to cut) and **LOCAL** (best-prefix acceptance). Honestly: the TSP analogue of FM is a *k-opt kernel with a locked-vertex sequence* and a best-prefix rule — i.e. a generalized-LK variant. LKH's own `LinKernighan` already implements the positive-gain-path prefix idea (Wikipedia LK, fetched: prune alternating trails whose gain ≤ 0, using the cyclic-prefix lemma). **This is a close existing match; do not re-propose it as new.**

## 8. Transfer: whole algorithm or mechanism only

**analogy-only** for the bucket structure (already in LKH's gain-ordered neighbour lists and the do-not-look queue); **none** for the partition itself.

## 9. Target instance families

Only via DECOMP: clustered instances are the natural partition target. Harness split: fl-type / c-type generated families are the relevant ones.

## 10. Integration with LKH or our stack

`tsp/mathtools/coarsen.py` has exact `FIX`/`CONTIG` solvers (prior-coverage note); a partitioner would feed block selection there. That is B2's territory (partition selection is B2's highest-value open item, `E5-AUX-001`).

## 11. Expected gain and its source

[HYP] Indirect: a better partition → a smaller "locked-tour loss" in the coarsen/FIX stage. But the prior record says partition *selection* dominates and local estimators are blind (`X5-A3-002`, `X5-A3-001`) — FM's cut objective is exactly a local estimator. Predicted gain 0 (screened) unless the objective is changed to one correlated with tour length.

## 12. Expected cost

O(P) per pass, cheap; the cost is in getting the *objective* right, not the algorithm.

## 13. Minimal falsifiable experiment

Skip for block 2. The decisive test belongs to B2 (partition selection): does a cut-minimising FM partition correlate with the FIX-stage loss better than a geometric partition? `E5-AUX-001` already says the partition dominates loss — so this is B2's to run.

## 14. Prior TSP attempts

- FM/KL as partitioning → B2 (boundary given in the route brief).
- `E5-A5-001` (coarse reordering empty) and `X5-A5-003` (3-NN Laplacian energy predicts worse than edge count) are the nearest negatives: the latter says a *spectral* partition objective is not predictive; FM's objective is a hypergraph cut, untested here.

## 15. Risks and kill criteria

1. The cut objective is uncorrelated with tour quality (`X5-A3-002` pattern) — likely.
2. Tour-order decomposition is already the better decomposition (formatting is trivially FM-optimal).
3. Bucket mechanics offer nothing that LKH's gain lists lack.
