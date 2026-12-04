# K6-B1-003 — Space-filling-curve tour order (Hilbert/Morton key as a 1-D index of position and of tour slot)

- **Domain:** spatial databases / locality-preserving orders (combinatorial geometry)
- **Route:** B1
- **Owner:** b1-geometry
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production
- **Modules:** INIT, MERGE, RESTORE, MEMORY
- **Scores:** gain=3 match=4 scope=5 overhead=1 difficulty=2 maturity=4 novelty=2 cheap=5 → priority=3+4+4+5+2−1−2=+15
- **Sources:**
  - https://en.wikipedia.org/wiki/Z-order_curve — Morton/Z-order = bit interleaving, depth-first quadtree order, points of a quadtree square form a contiguous interval in sorted order; compact comparison rule via most-significant differing bit (`less_msb(x,y) = x < y and x < (x ^ y)`); incremental updates; "Hilbert suggested as better order-preserving behaviour".
  - https://en.wikipedia.org/wiki/Hilbert_curve — locality preservation; "two data points close in 1-D are also close after folding. The converse is not always true."; L-system production rules; Skilling's method for index ↔ coordinates; used for R-tree compression.
  - https://en.wikipedia.org/wiki/Space-filling_curve — Peano/Hilbert history; Hausdorff dimension; FASS (finite approximations).

## 1. Origin problem and history
Multi-dimensional data has no linear order that preserves locality exactly; the Z
and Hilbert curves are the two industrial answers. [LIT] Z-order indexes shipped
in commercial database systems and survives as *linear quadtrees* [LIT]; Hilbert
order replaced Z-order inside Hilbert R-trees because of better locality [LIT].
In TSP the same object already exists under another name: the **sort-by-Hilbert-
then-2-opt** construction is a standard instance generator heuristic; LKH ships
`INITIAL_TOUR_ALGORITHM = MOORE` and `SIERPINSKI` next to `GREEDY` and
`NEAREST-NEIGHBOR` (`vendor/lkh3-official/SRC/ReadParameters.c`). [DOMAIN]

## 2. Core mechanism and data structure
**Key.** Quantise coordinates to an m-bit integer grid (m = 16–31) covering the
instance box; interleave x and y bits (Morton) or use the Hilbert d2xy/xy2d pair
(Skilling). The key k(p) ∈ [0, 4^m) is order-preserving in the quadtree sense:
every quadtree cell is a *contiguous* key interval, and every key interval is
union of O(1) cells per level. [LIT]

**Two distinct uses in a TSP solver.**

(a) **Position order** k(p): the sequence of points sorted by k is the classic
Hilbert tour. Its quality is a known weak start; its value is that it is O(n log n)
and needs 32 bits per point. Not worth a profile on its own — INIT constructions
are already covered by LKH's own menu. [DOMAIN]

(b) **Tour-slot order** — the novel part. Take the current tour and define for
each tour edge (a,b) the *Hilbert bundle* h(a,b) = longest common key prefix of
a and b, i.e. the level at which the edge jumps between quadtree cells. Then:
- the tour edges with long common prefixes are the *local* edges, automatically
  and in O(n);
- the tour edges with short common prefixes are the *long* edges, and the set of
  long edges with prefix length ≤ ℓ is exactly a set of "bridges between quadtree
  cells of size 2^{−ℓ}";
- a patch that removes all long edges and adds new long edges is a *rearrangement
  of the cell visitation order*, keeping the within-cell paths fixed. This is a
  recombination operator whose move space is orderings of 4^ℓ cells — and its cost
  vector depends only on the endpoints of the cells' in/out ports (4 ports per
  cell), i.e. it is an **Asymmetric TSP over cells with at most 4 boundary
  points each**, solvable by DP over cell visits if the cell graph is a path.

**Update rule.** k(p) never changes (points are static); the halfedge → bundle
mapping is maintained incrementally: on a 2-opt that replaces (a,b),(c,d) with
(a,c),(b,d), recompute two prefix lengths — O(1) 64-bit operations each. So a
tour-slot index under k costs one `__builtin_clzll(a ^ b)` per edge change.

The invariant that makes (b) safe: a tour is non-crossing at large scale (uncrossing
is proved, `L-MB-001-A`), so its long edges form a *planar-ish* set that crosses
quadtree cells in a structured way; if they did not, the Hilbert bundle
decomposition would not isolate anything.

## 3. Why it wins
The locality statement is one-directional and precise: close in 1-D ⇒ close in 2-D,
**not** the converse. [LIT] This is exactly the direction TSP needs for *merge*:
two tour fragments whose cells are adjacent in key are guaranteed to be
spatially adjacent, so a merge decision made on keys is never made on a lie; the
converse failure (two spatially adjacent points can be far in key, at the cell
boundaries) is the known defect of Z-order — it is what Hilbert's better locality
reduces but does not remove. [LIT]

## 4. Complexity
Key computation O(n) (bit interleave) or O(n log n) (Hilbert, Skilling). Sorting
O(n log n). Bundle recomputation per move O(1). DP over c cell visits with
boundary ≤ B: O(c · 2^B · B), which is polynomial in c and exponential only in B —
this is the only place a space-filling curve gives a *contraction with a proved
boundary* (B = number of tour edges crossing a cell, ≤ 4 for a non-crossing tour
in general position, larger in clusters). Memory: 8 bytes/point.

## 5. Implementations
- **Morton / Z-order**: the fetched Z-order page gives the exact comparison (`less_msb(x,y) = x < y and x < (x ^ y)`)
  and the coordinate-neighbour bit tricks — enough to implement the key with no library.
  No licence issue: it is a description, not code we copy.
- **Hilbert**: the fetched Hilbert_curve page names *Skilling's method* for the index↔coordinate
  map but does not give it; the L-system rules are given. Searched for an implementation
  repo and licence: **not retrieved** this session.
- **In this repo**: LKH-3 already ships `MOORE` and `SIERPINSKI` initial-tour algorithms
  (`vendor/lkh3-official/SRC/ReadParameters.c`, initial-tour menu read this session) — the
  INIT role is therefore already provided by existing code, no vendoring needed.
- Python: no space-filling-curve package used in the probe; the Hilbert key in this profile
  is a proposal, not measured.

## 6. Preconditions and known limitations
- **Coordinate extent must be square-ish or normalised.** A 16-bit grid on a
  stretched instance wastes resolution. [LIT]
- **Rounding destroys locality at fine scale.** EUC_2D rounds distances to
  integers, so on n = 50k in a 10⁵ box consecutive Hilbert keys may be 1 unit
  apart while a "locally" better point is 3 units away in another cell; the
  order is a heuristic at that resolution.
- **Clustered instances** put most points in few cells → keys over-represent the
  within-cluster order and the between-cluster order gets few bits.
- EXPLICIT matrices and GEO/ATT: no coordinates or a meaningless metric on the
  integer lattice; only usable after an MDS/embedding, which B1 does not endorse
  (no guarantee that the embedding preserves tour structure).
- The DP is exponential in B; B is small only for near-optimal (non-crossing) tours.

## 7. TSP sub-problem match
**INIT** (Hilbert tour — closed, LKH has it). **MERGE/RESTORE** — the bundle
decomposition is a merge schedule over cells. **MEMORY** — the key is a *stable
coordinate* that survives restarts, so a history of "which cells transitioned
when" can be indexed by key rather than by node id.

## 8. Transfer: mechanism
`mechanism`: the 1-D index and, decisively, the *contraction to cells* with a
boundary set. `whole` is wrong — treating Hilbert order as an answer gives a poor
tour; LKH already has better constructions.

## 9. Target instance families
Uniform (best), grid (degenerate but harmless: cells map 1-1 to grid blocks),
clustered (worst: cells hold whole clusters and the bundle structure degenerates
to the cluster order). Multi-scale/mixed: the *level* of the bundle must be chosen
per instance — this is where an S1 feature is needed.

## 10. Integration with LKH or our stack
A `PATCH` generator: given the incumbent tour and a level ℓ, output a set of
removed edges (all with prefix < ℓ) and let LKH's patching/LK re-link; or a
standalone wrapper that runs LKH on each cell interior as a `FIX` sub-problem and
merges via DP. Interface: tour file in, edge list out; no LKH source change for
the wrapper route.

## 11. Expected gain and its source
`[HYP]` Gain source: *cheaper trial* and *different basin*. Predicted 0–0.5 %
steady-state on uniform instances (the space is already local), but 0.5–2 % on
clustered/mixed, where the cell-boundary DP can move entire cluster interleavings
that 2-opt cannot. Falsified if < 0.1 % on c5k and the S1-chosen mixed dev instance.

## 12. Expected cost
Key + sort ≈ 0.1 s at 50k in C and ~1 s in Python (estimates, not measured). Per-move bundle update is one `__builtin_clzll`, i.e. a handful of cycles. DP cost
is per-merge, O(c·2^B·B): for c = 256 cells and B = 4, 8k operations — negligible.
Fully amortised.

## 13. Minimal falsifiable experiment
Instances: **c5k, u5k** + one S1-chosen mixed dev instance (`m5k` is val-split). Control: same budget, no bundle patch, only
random 4-opt kicks of matched count.
- E1 (diagnostic, no LKH run): on the incumbent after 10 s, compute the prefix-
  length distribution of tour edges and the number of cells at each level. If no
  level produces cells with B ≤ 6 boundary edges at c ≥ 32 cells, the DP is not
  available.
- E2: bundle-patch LNS vs. random-kick LNS at equal trial count.
- Pre-registered: ≥ 0.3 % mean gain over 5 seeds on ≥ 2 of 3 instances.
- Artifact: `tsp/routes/r6_b1/exp_sfc/`. Cost ~20 CPU-min.

## 14. Prior TSP attempts
Hilbert-order initial tours are standard and LKH ships Moore/Sierpiński variants;
the *initial construction* role is therefore closed by redundancy. [DOMAIN] The
*bundle-level contraction* has not been tried here; searched notes for "Hilbert",
"space-filling", "Morton"; found none. Round-4's "coarse reordering as a move
space" is **CLOSED** (`E5-A5-001`: 0/17, p = 1.14e-12) — the mechanism-level
difference must be stated: that experiment reordered *coarse supernodes* with the
between-block permutation free, whereas the bundle contraction keeps every
within-cell path fixed and moves only cell-entry/exit ports, and the move space is
an **asymmetric** TSP over ports, not a symmetric reordering. If E1 shows B > 6 in
practice, this collapses back onto the closed line and must be abandoned.

## 15. Risks and kill criteria
1. **B is not small** — clustered instances have many crossing edges per cell.
2. **The gain is only in init** — the bundle patch may never beat a kick; then the
   profile is INIT-only and closed with LKH's existing menu.
3. **It is Round-4 coarse reordering in disguise** — see §14. Stop the moment the
   port-fixing is dropped "for convenience".
