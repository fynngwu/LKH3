# K6-B1-006 — Greedy / WSPD geometric spanners as merge skeletons

- **Domain:** computational geometry (sparse spanners)
- **Route:** B1
- **Owner:** b1-geometry
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** textbook
- **Modules:** MERGE, DECOMP
- **Scores:** gain=2 match=3 scope=3 overhead=3 difficulty=4 maturity=3 novelty=3 cheap=3 → priority=2+3+3+3+3−3−4=+7
- **Sources:**
  - https://en.wikipedia.org/wiki/Geometric_spanner — greedy spanner: repeatedly add the closest pair without a t-path; trivially a t-spanner; asymptotically optimal edge count, weight and degree in practice; O(n² log n) time, O(n²) space.
  - https://en.wikipedia.org/wiki/Well-separated_pair_decomposition — WSPD spanner: one edge per pair, linear size, arbitrary t by choice of s, O(n log n).

## 1. Origin problem and history
The greedy spanner is the empirical benchmark for spanner quality — it is the
sparsest-by-edge-count, lightest, lowest-degree graph among standard constructions.
[LIT] Its cost is quadratic (O(n² log n) time, O(n²) space) [LIT]; the fetched
Geometric_spanner page contrasts it with the O(n log n) WSPD and Θ constructions but
does **not** say it was displaced by them — that is our inference, not the page's. [HYP]

## 2. Core mechanism and data structure
Process all pairs in increasing length order; add (p,q) unless G already contains a
path of length ≤ t·|pq|. The test is a bounded Dijkstra from p with horizon t·|pq|.
The structure is the graph itself plus a length-sorted pair stream (built from a
WSPD or a k-NN graph, else n²). [LIT]

## 3. Why it wins
Invariant: at termination every non-edge has a t-path — exactly the spanner
property by construction. [LIT] The redundancy removed is *doubled paths*: the
greedy rule never adds an edge whose detour is affordable.

## 4. Complexity
O(n² log n) time / O(n²) space for the pair stream. [LIT] At n = 5k the stream is
12.5M pairs ≈ 100 MB at 8 B/pair (arithmetic) — over the practical limit on this host at 20k
(200M pairs). This alone is the kill factor.

## 5. Implementations
Searched; no implementation read in this session. The fetched Geometric_spanner page
names no library. [LIT-UNVERIFIED]

## 6. Preconditions and known limitations
- Quadratic pair stream (unless the WSPD is used as the generator, which would make
  this K6-B1-001 with a different filter).
- The t-path test is a local Dijkstra — needs the graph to be built incrementally,
  which fights parallelism.
- No tour content is promised, exactly as in K6-B1-004.

## 7. TSP sub-problem match
**MERGE** — greedy spanner edges are, by construction, exactly the edges that
*cannot* be replaced by a short detour; a tour merge that uses them as the
"must-connect" skeleton has a point. **DECOMP** — its structure is close to the
MST (the t = ∞ limit), so as a decomposition it is the WSPD's decoction without the
hierarchy.

## 8. Transfer: mechanism
`mechanism` only; the pair stream must be generated from a WSPD for any n > 5k,
at which point the construction is a filtered K6-B1-001.

## 9. Target instance families
Uniform small n (< 5k). Clustered: the greedy rule spends its edge budget between
clusters, which is the right thing for long tour edges — but no measurement here
supports that.

## 10. Integration with LKH or our stack
Would produce a `*.skeleton` edge set used as LKH's initial patch skeleton. No
source change.

## 11. Expected gain and its source
`[HYP]` A skeleton that rules out detours should make IPT merges shorter per merge;
predicted 0–0.3 %. Falsified at < 0.1 %.

## 12. Expected cost
Pairs at n = 1k: 0.5M (4 MB) — fine; n = 5k: 100 MB; n = 20k: 1.6 GB — infeasible
on this host (the charter's memory cap is the binding constraint).

## 13. Minimal falsifiable experiment
`u1k` only (n ≤ 1k so the stream fits): merge 8 tours of 125 points each with (a)
greedy spanner skeleton as the merge order, (b) IPT on distance only. Pre-registered
≥ 0.2 % at equal wall. Cost ~10 CPU-min.

## 14. Prior TSP attempts
None found; searched "greedy spanner", "spanner merge". Note that LKH's own
candidate list is *essentially* a per-node spanner surrogate (α-nearness keeps the
minimum-detour edges), so the greedy spanner's contribution may be already inside
α. [HYP]

## 15. Risks and kill criteria
1. **Memory** — quadratic stream; stop above n = 5k without a WSPD generator.
2. **Already inside α** — if the skeleton is a subset of the α candidate list at
   the same t, the profile has no content.
3. **Merge quality is dominated by ports, not skeletons** (see K6-B1-003 §2) —
   then the skeleton choice is irrelevant noise.
