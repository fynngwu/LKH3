# K6-B12-012 — Streaming heavy hitters / space–time trade-off sketches over the tour's edge-length distribution

- **Domain:** data streams (heavy hitters, Misra–Gries, Space-Saving, Misra–Gries-style turnstile sketches)
- **Route:** B12
- **Owner:** b12-hpc
- **Date:** 2026-12-04
- **Status:** profiled — **unassigned field** (see §0)
- **Maturity:** production in databases / monitoring (top-k over streams)
- **Modules:** CLASSIFY, MEMORY
- **Scores:** gain=2 match=3 scope=4 overhead=1 difficulty=1 maturity=5 novelty=3 cheap=4 → priority=2+3+5+3+4−1−1=**15**
- **Sources:**
  - https://api.crossref.org/works?query.bibliographic=exact+heavy+hitters+succinct+data+structures+Cormode — the query returned **no** record for the intended paper; the nearest titles returned were unrelated ("Finding Hierarchical Heavy Hitters in Data Streams", VLDB 2003 — DOI 10.1016/b978-012722442-8/50048-3; "Finding interesting correlations with conditional heavy hitters", ICDE 2013 — DOI 10.1109/icde.2013.6544898). **Neither was read.** Listed only to record what the search returned and what it did not.
  - No fetched source supports any heavy-hitter statement below. Everything is `[LIT-UNVERIFIED]` (Misra–Gries 1982; Metwally–Agrawal–El Abbadi Space-Saving 2005; Cormode–Muthukrishnan "What's Hot and What's Not" 2005; Cormode–Hadjieleftheriou space-efficient heavy hitters). **This record is therefore not counted as a fetched-source deep dive.**

## 0. Unassigned field — why no route owns this

**Field: streaming sketches / heavy hitters.** Streaming is a seed in the B12 brief but only
as *sketches* in the abstract; no other route owns it (B9 has probability but not streams).
The TSP-side object that is genuinely under-explored is that a tour **is** an edge-length
*stream* of length n: its heavy hitters (the few very long edges), its quantiles, and its
Gini/entropy are one-pass statistics that LKH never computes and the programme has only
computed offline. Whether a *streaming* maintenance (O(1) memory, constant time per
2-opt move) of these statistics gives a usable control signal during the run is untested.

## 1. Origin problem and history

`[LIT-UNVERIFIED]` Monitoring telemetry: find the top-k frequent items in one pass with
bounded memory (Misra–Gries; Space-Saving; count-min sketch). The guarantee that matters
here is the `ε·N` error bound with `O(1/ε)` space: any quantity up to `ε` of the stream
mass can be missed, but no heavy item above `ε·N` is missed.

## 2. Core mechanism and data structure

Maintain for the current tour:
- a Space-Saving counter table of `k'` entries over *edge-length buckets* (e.g. 64 log
  buckets), each entry `(count, error)`; update on every tour mutation: decrement the
  old edge's bucket, increment the new edge's bucket;
- a Misra–Gries variant for *cities*: which cities appear most often at the end of a long
  edge (the "unhappy city" list). Update O(1) per move (each 2-opt changes 2 edges).

The table is the search-state summary: "this tour's mass is concentrated in 7 edges
buckets and 23 unhappy cities". It is exactly the kind of statistic a *restart/perturb*
policy needs and a *stop* rule wants.

## 3. Why it wins

Constant-memory, constant-time per move, and the `ε·N` guarantee means the heavy tail of
a tour (the edges > ε·average length) is *never* missed. The r2 control already found that
improvable windows have max edges 12–18× the non-improved mean — a heavy-tail fact. A
streaming tracker would maintain that signal *during* the search instead of after.

## 4. Complexity

O(1) time per move, `O(k')` memory with `k'` = 64 buckets; at 10⁶ moves that is ≤ 10⁶ ×
few ns = a few ms total. Memory: kilobytes — nothing on this host. (The host constraint
is irrelevant here; *this* is the one B12 technique that is free in memory.)

## 5. Implementations

In-tree (≈80 lines C); no library needed. `COUNT-MIN` variants exist in many libraries
but are not needed. Nothing vendored.

## 6. Preconditions and known limitations

1. Edge lengths are **real numbers**, not items: bucketing must be fixed before the run or
   the heavy hitters are bucketing artefacts. LKH's use of integer-rounded costs (`D`
   as integers) helps.
2. `ε·N` guarantee is worst-case-miss for *small* items — irrelevant if we only need
   the top-k.
3. The signal must *drive* something: a statistic with no policy is not a technique. The
   policy candidates are: kick site recycling (complements K6-B12-008), stop/restart
   (killed by r1), and move-family switching (K6-B12-003).

## 7. TSP sub-problem match

`CLASSIFY` (per-instance / per-tour-regime features computed streaming) and `MEMORY`
(search-history summary). Concretely: a 256-entry feature vector maintained in O(1) per
move, usable by any budget rule.

## 8. Transfer: whole algorithm or mechanism only

**mechanism** — streaming maintenance of the edge-length spectrum and unhappy-city list.

## 9. Target instance families

All; most informative on clustered (heavy tail from inter-cluster edges) and large-n
uniform (many near-equal edges ⇒ flat spectrum, which itself classifies).

## 10. Integration with LKH or our stack

Hook the two tour-mutation primitives: `Swap1(t1,t2,t3)` (used in `SRC/Make2OptMove.c:14`,
~15 macros) and `Reverse(i,j)` (`SRC/MakeKOptMove.c:32,58,71`) — every accepting move
removes and adds edges only there. Update two buckets per move. Log at `TRACE_LEVEL` 2.
Interface: one CSV column per trial with top-5 buckets.

## 11. Expected gain and its source

`[HYP]` No direct ppm. Gain comes only through the policies it drives (K6-B12-003,
K6-B12-008). Predicted indirect: +0…+100 ppm with a policy; 0 ppm alone. Falsified if
the streaming spectrum does not separate improvable from non-improvable trials with
AUC ≥ 0.6 on the r2 kick control.

## 12. Expected cost

< 0.1 % of trial time, KB of memory.

## 13. Minimal falsifiable experiment

Compute the spectrum offline from the r2 kick-control segments (already existing), then
check AUC ≥ 0.6 for improvable windows; only then implement streaming. Cost ≤ 5 CPU-min,
memory trivial.

## 14. Prior TSP attempts

Searched for "heavy hitter", "sketch", "count-min", "entropy" in knowledge base: the
programme keeps numerous mathematical notebooks in `research/notes/`; `research/notes/md-dyn.md`
("dynamics & topology of TSP solution space") had its header read only and is **not**
otherwise read this session, so no claim is made about its content. No streaming record.

## 15. Risks and kill criteria

1. No policy: kill if no AUC ≥ 0.6.
2. Bucketing artefact: kill if results are sensitive to bucket boundaries on any dev
   instance.
3. Overlap: if K6-B12-008's RMQ selector already gives the same signal in O(1), this
   is redundant — kill.
