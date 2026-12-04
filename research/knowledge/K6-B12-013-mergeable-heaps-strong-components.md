# K6-B12-013 — Mergeable heaps and tournament trees: O(1)-to-O(log n) handle-merge inside the local search (4-heaps, pairing heaps, strong components)

- **Domain:** data structures / HPC — priority queues under merge and decrease-key
- **Route:** B12
- **Owner:** b12-hpc
- **Date:** 2026-12-04
- **Status:** profiled — **unassigned field** (see §0)
- **Maturity:** textbook (binary heaps), research (4-heaps, pairing-heap amortised bounds)
- **Modules:** LOCAL, BUDGET
- **Scores:** gain=2 match=3 scope=4 overhead=1 difficulty=3 maturity=4 novelty=3 cheap=3 → priority=2+3+4+3+3−1−3=**11**
- **Sources:**
  - Local source reading `[MEASURED]`: `vendor/lkh3-official/SRC/Heap.c` (comment: "A binary heap is used to implement a priority queue … useful in order to speed up the computations of minimum spanning trees. The elements of the heap are the nodes, and the priorities (ranks) are their associated costs"); callers `GreedyTour.c:131,137,203,215`, `MinimumSpanningTree.c:56`, `MTSP_InitialTour.c:53`, `AdjustClusters.c:35-36`, `STTSP2TSP.c:93`, `HeapMake` in `AllocateStructures.c:33`, `ReadProblem.c:506`, `MTSP2TSP.c:78`. Supported: LKH uses a *single global* binary heap for Prim-style MST/greedy, not one per frontier.
  - `[LIT-UNVERIFIED]` 4-heaps (Chazelle), pairing heaps (Fredman–Sedgewick–Sleator), tournament trees / strong components, and the "mergeable heap with decrease-key in O(1) amortised" folklore are standard references not fetched this session.

## 0. Unassigned field — why no route owns this

**Field: priority-queue data structures under merge in local search.** B8 owns
*analysis* data structures (watched literals, clause DB); B2 owns dynamic connectivity
under 2-opt (`K6-B2-002`); B7 owns incremental search state. Nobody owns the question
"which heap, with which merge/decrease-key bound, should hold the *candidate frontier*
of a k-opt search, and does the choice change the trial cost?" LKH's answer is a single
scalar array with sift-up (`Heap.c`); an implementation that must merge frontiers (e.g.
one heap per don't-look segment, merged on segment adjacency) has different bounds.

## 1. Origin problem and history

`[LIT-UNVERIFIED]` Chazelle's soft heaps / 4-mergeable heaps and the pairing-heap
decrease-key bound exist because Prim/Dijkstra variants need `merge` when their residual
graph changes. Every such structure answers: which of `insert`, `delete-min`,
`decrease-key`, `merge` is the bottleneck.

## 2. Core mechanism and data structure

- **Binary heap (LKH)**: array + `Loc` index in the node for decrease-key; `merge` is
  O(n) (re-heapify) — fine when there is one heap and its content is rebuilt (MST on a
  candidate subgraph).
- **Tournament tree**: a complete binary tree of winners over a static key array;
  `decrease` O(log n) by re-running the path; **`merge` of two trees by simply
  concatenating the leaves** and rebuilding bottom-up in O(n) — but for *disjoint*
  frontiers a "strong component" of trees merges in O(1) and only the top path matters.
- **Pairing heap**: `merge` O(1) (link the two roots), `decrease-key` O(log n) amortised
  (`[LIT-UNVERIFIED]` the strict bound is a famous open point — do not assert it).
- **4-heap**: 4-ary layout; fewer levels, better cache behaviour for large frontiers.

Translated: the frontier of a k-opt search at level `i` is a set of candidate "next
cities with gain estimates". LKH does not maintain such a heap at all — it scans
`Candidate[]` linearly (degree ≤ 10) and recurses. So the transfer is *adding* a frontier
representation, and the data-structure question is whether a heap beats a 10-element scan.
**At degree ≤ 10, a scan beats any heap** (constant 10 vs log). Only when the frontier is
large (e.g. the union of candidates over an active segment, or a bucket queue over gains)
does a heap pay.

## 3. Why it wins

Not by asymptotics on small degree but by **(i) bucket queues on integer gains** (LKH
costs are integer after scaling!) — a bucket queue gives O(1) insert/decrease and O(1)
extract-min when gain range is bounded, the classic HPC trick for bounded-integer
Dijkstra; **(ii) 4-ary layout** reduces cache misses on the one place a heap does appear
(MST over candidate subgraphs, `MinimumSpanningTree.c:56`).

## 4. Complexity

Bucket queue: O(1) per op, O(max_gain/8) bytes — LKH's gain range at n=5k is O(cost) ≈
10⁷ units ⇒ 1.25 MB per bucket array at 1-byte buckets, or 10 MB at uint64 — **memory
matters here** and 1.25 MB is acceptable while 10 MB per worker is not in a portfolio.
Binary heap: O(log n) with 8–16 B/node ⇒ 5k nodes = 80 KB. Pairing heap: 3 pointers/node.
All well within budget; **none of these is memory-binding**, which is why cost rather than
memory decides this record.

## 5. Implementations

In-tree (`Heap.c` is 100 lines). No library. Bring-your-own bucket queue (20 lines).

## 6. Preconditions and known limitations

1. Gain-based search is *not* a shortest-path problem: gains at level `i+1` depend on the
   path taken (the k-opt move tree), so a global bucket queue does not apply naively.
2. LKH's candidate degree (10) already makes scans unbeatable; the win requires a larger
   frontier (≥ 50) which the programme does not currently have.
3. Integer gains require exact integer distances (LKH rounds; a bucket queue is exact
   only up to rounding).

## 7. TSP sub-problem match

`LOCAL` (the breadth-first beam over k-opt moves) and `BUDGET` (bounding the frontier
size). Concretely: a *beam k-opt* that keeps the best `B` gain-partial nodes per level in
a bucket queue — a well-defined algorithm the programme has not run.

## 8. Transfer: whole algorithm or mechanism only

**mechanism** (frontier representation). A whole-algorithm transfer does not exist.

## 9. Target instance families

Any; beam k-opt would matter on large n where the candidate scan dominates a trial.

## 10. Integration with LKH or our stack

Replace the linear `Candidate[]` scan in `SRC/LinKernighan.c`'s recursion by a bounded
bucket-queue beam — a substantial change to move generation (`Best2OptMove.c`,
`Gain23`). Higher risk than K6-B12-005. Alternative: use it only in
`MinimumSpanningTree.c` (4-ary heap) — a 10-line change with a measurable but small
effect.

## 11. Expected gain and its source

`[HYP]` −100…+150 ppm at fixed budget: the beam may lose moves that a full scan finds
(falsified if < +50 ppm on ≥6/10 dev instances); the MST heap change: < 1 % trial time
(falsified if > 2 %). Honest expectation: this is a *tool*, not a result.

## 12. Expected cost

Code 1–2 weeks for beam k-opt; days for the MST heap change. Memory ≤ 2 MB/worker.
No preprocessing.

## 13. Minimal falsifiable experiment

MST heap variant (4-ary vs binary): time `MinimumSpanningTree` over all nodes at u1k,
pr2392, u5k; pre-register ≥ 15 % wall reduction of the MST phase AND ≥ 1 % of total
preprocessing. Cost ≤ 2 CPU-min, memory trivial, no LKH full runs (a micro-driver).

## 14. Prior TSP attempts

Searched for "heap", "bucket", "beam", "priority queue" in knowledge base: none.
`[LIT-UNVERIFIED]` Beam search over k-opt is known in the TSP metaheuristic literature;
no fetched source, no numbers claimed.

## 15. Risks and kill criteria

1. Degree-10 scans dominate: beam overhead without gain — kill if frontier size stays
   ≤ 10.
2. Move generation rewrite risk: incorrect moves are silent — kill on any verification
   failure.
3. Memory: bucket arrays over large gain ranges grow with total cost, not n — at n=50k
   total cost ≈ 5e6 ⇒ 5 MB/worker; kill if > 2 MB.
