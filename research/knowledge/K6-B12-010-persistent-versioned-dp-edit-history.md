# K6-B12-010 — Persistent / versioned data structures: a memo of exact DP results keyed by tour *edit history* (versioned subproblem catalogue)

- **Domain:** databases — MVCC / versioned and persistent data structures
- **Route:** B12
- **Owner:** b12-hpc
- **Date:** 2026-12-04
- **Status:** profiled — **unassigned field** (see §0)
- **Maturity:** production in databases (MVCC is how every OLTP engine works); unproven for search
- **Modules:** MEMORY, SUBSOLVE, COMPRESS
- **Scores:** gain=2 match=3 scope=3 overhead=3 difficulty=3 maturity=4 novelty=4 cheap=2 → priority=2+3+4+4+2−3−3=**9**
- **Sources:**
  - https://www.postgresql.org/docs/current/geqo-pg-intro.html — `[LIT]`, used only as the counter-lesson: a planner is made deterministic by *seeding its RNG* (`geqo_seed`) rather than by memoising history, i.e. production systems prefer reproducibility over caching search history.
  - https://www.duckdb.org/2024/11/14/optimizers.html — `[LIT]` the optimiser "will be able to inspect the statistics of the table during the optimization process and produce a new plan according to the new state of the data" — version-awareness (plan tracks data version).
  - No fetched source treats MVCC/persistent structures for combinatorial search; that transfer is `[HYP]`.

## 0. Unassigned field — why no route owns this

**Field: versioned/persistent data structures (MVCC, copy-on-write B-trees, union–find with
rollback, trystram/treaps) applied to an *iterative-improvement* search history.** B8 has
hash-consing and memoisation (`K6-B8-014`), but that is *within* a DP; the missing idea is
that a search's *sequence of incumbents* is a version history, and every exact
sub-solve (block/LNS/window) is a *query* against one version. Nothing in the programme
stores "which exact subproblem was solved on which incumbent version". B8-014 covers
memoising exchanges, not versioned tours.

## 1. Origin problem and history

`[LIT]` (DuckDB optimizers page) a planner must re-plan when *data changes*; the engine
keeps versions (MVCC) so that concurrent readers see a consistent snapshot. The lesson for
search: the analogue of a transaction is a *kick*; the analogue of a snapshot is an
*incumbent*; the analogue of re-planning is *re-solving a subproblem*.

## 2. Core mechanism and data structure

- A **tour version** = persistent linked list/tree over the tour order (path-copying or
  fat nodes), so each kick creates a new version in `O(k log n)` (k cut points) instead
  of mutating in place.
- A **subproblem key** = the canonical form of a block: the set of interior cities plus
  the ordered boundary (port) pair; canonically sorted so that equivalent blocks map to
  the same key.
- The **catalogue**: `hash(version-independent key) -> (exact cost, witness permutation,
  version list)`. A version list records that this key's exact optimum was computed on
  incumbents `v₁, v₂, …`. If the *block content* recurs (after a kick that changes
  outside the block), the answer is reusable because the exact optimum depends only on
  the content, not the version — the version list is for *audit*, not for correctness.
- Rollback: a worker can undo a kick in O(1) pointer swaps (fat-node version rollback),
  which is the data-structure half of "cost-preserving exits" that E5-A7-002 found
  inferior.

## 3. Why it wins

The redundancy removed is **recomputing exact optima for identical blocks across
versions**. After a kick, every contiguous tour segment not containing a cut is
bit-identical to a segment of the old tour. If blocks are chosen among such segments,
their keys recur and the catalogue returns in O(1). How often that happens depends on
block sampling — measurable from existing segment CSVs.

## 4. Complexity

- Path-copying version of a tour: O(k log n) per kick vs O(k) in-place; memory O(n log T)
  for T kicks unless garbage-collected; **memory is the binding constraint** — at n=5k and
  10⁴ kicks with fat nodes that is 5k × 10⁴ × 8 B = 400 MB unless old versions are
  released. A plain immutable "tour array per version" is 4 B × n × versions =
  20 MB per 1 000 versions at n=5k: acceptable only if versions are capped (e.g. ring of
  100).
- Catalogue: O(1) hash lookup; storage per entry = block size (≤50) × 4 B = 200 B.

## 5. Implementations

- No production search system found in the fetched material. Databases: every major engine
  has MVCC; we do not vendors DB code for this.
- SDSL/`BitMagic` do not provide versioning. Nothing to vendor; would be in-tree code.

## 6. Preconditions and known limitations

1. **The key must recur.** On a mature tour after a kick, only blocks *not containing
   the cuts* are unchanged; uniform random blocks hit them with probability
   `(1 − k·m/n)^m`-ish. At n=5k, m=14, 4 cuts, the chance a random block contains no
   cut is ≈ `(1−56/5000)^14 ≈ 0.85` — so catalogue hits are plausible (≈85 % of blocks
   are unchanged in *content* but not necessarily in *position*; the key is content-based,
   so position does not matter). This is an arithmetic `[HYP]` estimate; it must be
   measured on the CSVs.
2. r2 showed those unchanged blocks are exactly the 0-improvable ones: caching their
   answers saves time, not quality.
3. The kick-rollback idea (fat nodes) is redundant with simply re-loading the
   pre-kick tour (one memcpy, 20 KB at n=5k) — the persistent structure buys nothing at
   these sizes. This is the honest negative: **persistence is a memory-for-time trade in
   a regime where memory, not time, is scarce.**

## 7. TSP sub-problem match

`MEMORY` (search history exploitation), `SUBSOLVE` (exact block answers), `COMPRESS`
(canonical block keys). No module for "versioned tour" — said.

## 8. Transfer: whole algorithm or mechanism only

**mechanism** — the content-keyed exact-subproblem catalogue. Persistence itself is
**analogy-only** on this host (memcpy is cheaper than persistence).

## 9. Target instance families

Large n where block DP is expensive (n ≥ 5k, m ≥ 14); any family once a kick pipeline
exists. Memory-constrained setting is *against* it here.

## 10. Integration with LKH or our stack

`tsp/solvers/blocklns/` — add a catalogue keyed by `(interior set, ports)` persisted
across passes; no LKH change. Interface: a new `--catalogue FILE` flag, JSONL of
`key -> cost`.

## 11. Expected gain and its source

`[HYP]` Cost: SKIP rate × ms/window. If 85 % of post-kick blocks recur in content and the
catalogue has a hit, block DP cost drops ~5×. Quality: 0. Falsified if the measured
catalogue hit rate at m=14 after 4 cuts is < 50 %.

## 12. Expected cost

Catalogue storage: 200 B × number of distinct blocks evaluated. At 1 000 blocks =
200 KB — memory negligible (good). Version persistence: not worth it (§6.3).

## 13. Minimal falsifiable experiment

From `tsp/runs/blocklns/cells/**/*.segments.csv` (kick control), extract block content
keys across passes and measure the recurrence rate. Pre-register ≥ 50 % recurrence;
control = no catalogue (ordinary recompute). Cost ≤ 5 CPU-min, memory trivial.

## 14. Prior TSP attempts

Searched for "persistent", "version", "MVCC", "rollback": `K6-B8-014` (hash-consing
*builds* the hash-consed representation; dominance-pruning memoisation of partial
exchanges) is the nearest neighbour — read this session. **Difference:** B8-014 keys by
*structural state inside one DP pass*; this record keys *exact subproblem answers across
successive incumbent versions*, i.e. across kicks, and its key (interior set + ordered
ports) is version-independent so that a hit can serve a later, different incumbent. If
both survive, they share only the hash table. `[LIT-UNVERIFIED]`
Search-history caching in LNS is usually implemented as "solution pool" (as in ALNS),
not as persistent versions.

## 15. Risks and kill criteria

1. **Memory:** persistence costs memory exactly where memory is scarce — kill any
   design with O(n·versions) storage.
2. **Recurrence:** if the catalogue hit rate is < 50 % at realistic kick rates, kill.
3. **Redundancy:** if a full block-DP answer takes < 1 ms (m ≤ 12), the hash lookup is
   not worth the code — kill below m=14.
