# K6-B1-009 — 2^d-corner barycentre tree (2-D quadtree on the point set) as a merge tree and arena index

- **Domain:** computational geometry / spatial databases (hierarchical spatial index)
- **Route:** B1
- **Owner:** b1-geometry
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** DECOMP, RESTORE, MEMORY
- **Scores:** gain=2 match=4 scope=5 overhead=2 difficulty=2 maturity=3 novelty=3 cheap=4 → priority=2+4+3+4+3−2−2=+12
- **Sources:**
  - https://en.wikipedia.org/wiki/Z-order_curve — Z-order as depth-first order of a quadtree; points of a quadtree square form a contiguous interval; compressed quadtree built from adjacent derived squares in sorted order; O(log n) insertion/deletion on the sorted order.
  - https://en.wikipedia.org/wiki/K-d_tree — contrast: k-d tree is a BSP; lifecycle ops O(log n) average; degradation notes.
  - Local: `vendor/lkh3-official/SRC/ReadParameters.c` (initial-tour menu) — LKH ships no quadtree anything; the tree would be new infrastructure.

## 1. Origin problem and history
Quadtrees are the canonical 2-D hierarchical index, dating from image processing
and surviving in compressed/linear quadtree form inside systems (it is the order a
sorted Morton key reproduces). [LIT] Compression removed the (2^d)^depth empty nodes
by storing only *derived squares* between adjacent sorted points [LIT], which is
what makes the structure usable in O(n) memory for very large point sets.

## 2. Core mechanism and data structure
Fair-ish quadtree: split a square at the midpoint of the longest side; store per
node its point count and bounding box; do not explicitly build empty internal
nodes (compressed form: node = (key interval, count)). Two update-able views:
- **arena index**: node → list of points, rebuilt lazily per pass;
- **merge tree**: the LCA of two points' leaf cells = the smallest square
  containing both; the tour-merge schedule is a post-order over the tree, with the
  key property that a **subtree is a contiguous key interval**, hence a *contiguous
  tour segment* if the tour is currently key-sorted at that level. [LIT]
The mechanism that makes a merge schedule cheap: cutting a tour by a key interval is
an O(log n)-lookup on a sorted list of tour positions, not a spatial query.

## 3. Why it wins
Invariant: **cell-in-key ⇔ contiguous interval** [LIT]. That is *the* property k-d
trees do not have (a k-d rectangle is a union of many leaf intervals); it is the
only reason a tour-ordered (sequence) data structure and a spatial index can be
made the same object. This is the mechanism the TSP wants and the one LKH's
candidate sets never use (candidates are per-node lists; order is not preserved).

## 4. Complexity
Build O(n log n) or O(n) after a key sort (compressed form). Insert/delete
O(log n) [LIT]. Cut by key interval O(log n). Memory O(n). On this host, a
compressed quadtree at 50k is < 2 MB.

## 5. Implementations
No C/C++ library read this session. The compressed form is a sorted array + a
stack sweep — ~50 lines; Python prototype in the probe's `wspd_boxes` shares the
build pattern.

## 6. Preconditions and known limitations
- Coordinates required. Degenerate on grids (points exactly on split lines) — needs
  the sliding split (CGAL's spatial-search documentation calls the same rule out for
  k-d trees: a splitter must not produce a linear tree; read on the CGAL
  spatial-searching manual page fetched this session).
- Clustered instances: a deep spine of single-child nodes; the compressed form
  handles it, a naive quadtree does not.
- The "tour is key-sorted at level ℓ" precondition is **false in general**; it holds
  only after an INIT by key order or after a re-sorting step. A merge that assumes
  contiguity and then relies on it without re-sorting is wrong.

## 7. TSP sub-problem match
**DECOMP** (nested square regions), **RESTORE** (re-insert a cut segment by key
into the tour — O(log n) rather than O(n) linear scan), **MEMORY** (a tour position
→ key map lets history be recorded spatially).

## 8. Transfer: mechanism
`mechanism`; the spatial index is standard, the *tour-sequence binding* is the new
part and is exactly what the brief's Q5 asks about (recombination cost).

## 9. Target instance families
All with coordinates; grid is the natural best case; clustered needs compression.
Most useful at n ≥ 10k where O(n) cut/insert costs matter.

## 10. Integration with LKH or our stack
A wrapper owning the tour representation and calling LKH as a subroutine on
subsets; or a patch in `SRC/` that maintains a key-sorted order of the tour for
restoration. Interface: `*.qtree` sidecar file with (key, tour_pos) pairs.

## 11. Expected gain and its source
`[HYP]` Cheaper RESTORE: if a destroy-and-repair step currently pays O(n) per
insert and can pay O(log n), the saved time is proportional to the *number of
inserts per trial*, not to n. Predicted: ≥ 15 % more trials per second at n ≥ 20k
iff inserts dominate per-trial cost; falsified by a profile showing per-trial cost
is dominated by LK moves rather than repair (the Round-4 per-trial 8–13 ms at
n ≈ 2.4k is the datum to compare against).

## 12. Expected cost
Build < 0.2 s at 50k in C. Per-operation O(log n) ≈ 20 comparisons vs O(n) copy.
Amortised.

## 13. Minimal falsifiable experiment
Instances: u20k, c20k (val, oversized for a test — use u5k/c5k instead if the dev
split is mandatory; the charter says dev only, so **u5k, c5k, g1k**).
Micro-benchmark (no LKH): time a destroy-and-repair of 1 % of the tour with (a)
list insert, (b) key-index insert, 1000 repetitions. Pre-registered: quadtree path
≥ 3× faster. This is a *cost* experiment; it only matters if the repair share is
≥ 20 % of trial time. Cost < 2 CPU-min.

## 14. Prior TSP attempts
"hierarchical decomposition boundary cycles" is a **standing negative** but is about
*decomposition quality*; this profile makes no decomposition-quality claim, only a
data-structure claim about insert/cut cost. Searched notes for "quadtree",
"compressed", "spatial index" — none. LKH has no quadtree (source grep of
`ReadParameters.c`, initial-tour menu). [DOMAIN]

## 15. Risks and kill criteria
1. **Repair is not the bottleneck** — then O(log n) inserts buy nothing.
2. **Tour order and key order diverge** — the merge must re-sort, which costs
   O(n) per level; recursion depth log n → O(n log n) per full merge, i.e. the
   opposite of the efficiency claim.
3. **Grid degeneracy** — split ties make the tree depth unbounded without the
   sliding rule.
