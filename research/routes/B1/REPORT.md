# B1 — route report (Round 6, block 1)

- **Route:** B1 — computational geometry and spatial data structures
- **Owner:** b1-geometry
- **Date:** 2026-12-04
- **Domain report:** `research/domains/B1-computational-geometry.md` (253 lines)
- **Profiles:** 14 (`K6-B1-001` … `K6-B1-014`), deep dives: 001, 002, 003, 004, 005
- **Hypotheses:** 3 (`H6-B1-001`, `H6-B1-002`, `H6-B1-003`), all `proposed`
- **Probe:** one, ≤ 2 min, single process, 3 dev instances — see §4
- **Commit status:** not committed (per charter §10.3; the Lead commits at the block boundary)

## 1. What was produced
| deliverable | count | location |
|---|---|---|
| technique profiles | 14 (5 deep-dive, 7 profiled, 2 screened-out) | `research/knowledge/K6-B1-*.md` |
| transfer hypotheses | 3 | `research/hypotheses/H6-B1-*.md` |
| domain report | 1 | `research/domains/B1-computational-geometry.md` |
| probe code + data | 1 script, 2 artifacts | `tsp/routes/r6_b1/probe_recall.py`, `data/recall.json`, `data/SUMMARY.md` |

Status mix: 2 nominated-adjacent (K6-B1-010 `nominated`, K6-B1-004 deep-dive with measured
content), 2 screened-out (K6-B1-011 no invariant, K6-B1-013 proved unsound), 10 live.

## 2. The one thing this route measured
Recall of optimal-tour **cost** by provably-built graphs, three dev instances, n = 1000
(EUC_2D), instance-native rounded distances:

| graph | \|E\|/n | u1k | c1k | g1k |
|---|---|---|---|---|
| KNN-5 | ≈3.1 | 0.947 | 0.814 | 0.999 |
| KNN-10 | ≈6.0 | 0.997 | 0.837 | 1.000 |
| Delaunay | ≈3.0 | 0.981 | 0.966 | 0.999 |
| Yao-5 | ≈3.1 | 0.960 | 0.819 | 0.989 |
| Θ5 (union of half-fans) | ≈4.0 | 0.995 | 0.867 | 0.999 |
| WSPD gateway ≈16n | ≈16 | 0.240 | 0.334 | 0.087 |
| WSPD gateway ≈0.8n | ≈0.8 | 0.146 | 0.117 | 0.087 |

Reading: (i) Delaunay is the only O(n) graph above 96 % on clustered data; (ii) per-node
lists lose 14–19 points on clustered data and ≈ 0 on grid — a usable family signal;
(iii) Θ5 is never better than Delaunay; (iv) the WSPD's *edge* view is a poor tour-edge set,
which is what forces the pair/merge framing of K6-B1-001 instead of a candidate framing.

The second measurement in the same artifact (admission sweep over 8 × 14-point sub-instances
per instance) is **confounded and is not used as evidence**: no single geometric graph
contains the subset optimum (0/8 on all instances) and admixing KNN admits it at median k = 4–5,
identically for Delaunay and Θ5 — i.e. the number measures the KNN helper, not the graph.

## 3. Top-3 nominations
1. **H6-B1-002 — exact ball enumeration via a k-d tree / BVH arena server** (K6-B1-014,
   priority +11). Decisive test ≤ 3 CPU-min with no LKH change: count gain-positive
   reconnections whose partner is outside the k = 5 candidate list on u5k/c5k incumbents.
   Predicted 8–20 % more trials at n ≥ 10k if the count is ≥ 2 %. Not the closed admission
   line (nothing is added to the list; the truncation is replaced by an exact query), and it
   carries an explicit kill if that distinction fails.
2. **H6-B1-001 — WSPD-pair merge schedule** (K6-B1-001 + K6-B1-010, priority +13). The only
   B1 direction with a *provable* boundary bound on a decomposition (boundary ≤ WSPD pair
   count, O(s²n) in the plane), which is what the brief's Q4 asked for and what Round-4
   hierarchical decomposition lacked. First step is structural and LKH-free; decisive arm
   ~90 CPU-min with a k-means control so that "WSPD" is separated from "any hierarchy".
3. **H6-B1-003 — between-cluster tour mass as a selector feature** (K6-B1-004 + K6-B1-007,
   priority +15). Cheapest and most likely to produce a reusable artifact: either an S1
   taxonomy feature plus a provider rule, or a demonstration that the candidate-provider
   axis of the S2 matrix is empty.

Rationale for the order: 002 is first because it is the only nomination whose failure is
purchased for minutes; 001 second because it is the only one with a theorem to gain;
003 third because its downside is a (useful) negative.

## 4. Probe (evidence record)
```
OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b1/probe_recall.py \
    --instances u1k,c1k,g1k
# → tsp/routes/r6_b1/data/recall.json   (full per-graph table + admission sweep)
# wall 15.9 s (u1k) + 19.6 s (c1k) + 12.6 s (g1k) ≈ 50 s, one process, < 300 MB
```
- Instances: u1k, c1k, g1k — all dev split per `tsp/harness.py`.
- Tours used: LKH-3 incumbents taken from the Round-4 reference directory
  (`tsp/routes/r4_ge/data/ref/{u1k,c1k,g1k}_s1.tour`), used **only to measure recall**, never
  as a solver input (charter §2.5).
- It changed a ranking: it demoted the WSPD from a CAND proposal to a DECOMP proposal, removed
  Θ/Yao from consideration, and supplied the mechanism for H6-B1-003. Without it the three
  nominations would have been different.

## 5. What could not be verified
- **No original-paper fetch succeeded for four of the five deep dives.** Callahan–Kosaraju
  (WSPD), the strip-separator paper, the closed-shape separator papers and Skilling's Hilbert
  index were located only through Wikipedia reference lists; all direct PDF URLs tried
  returned 404. Everything attributed to those papers on the Wikipedia pages is marked `[LIT]`
  for the *Wikipedia page* and `[LIT-UNVERIFIED]` for the paper.
- **No CGAL package documentation for a WSPD** was found on the fetched package list; the
  WSPD implementation in K6-B1-001 §5 is therefore this route's own Python (~120 lines).
- **The separator potential-function argument (K6-B1-002 §3) is not sourced.** It requires a
  locality lemma about near-optimal tours that this route did not prove or find; the record
  says so and the experiment is designed to test the premise instead.
- **No licence read** for GUDHI, CGAL's individual CDT/Alpha-Shape package headers (only the
  package-level GPL column and the dual-licence page), or the CDT library by Artem Ogre.
- **No benchmark number from any source is used anywhere in B1**; every number in this route is
  either [MEASURED] in the probe or [DOMAIN] from a fetched page's stated theorem constant.
- The K6-B1-002 and K6-B1-003 §13 experiments are **designed but not run** (each would need
  LKH runs beyond the B1 budget).

## 6. Contradictions and reframes for other routes
- **B2**: the "partition selection is the loss driver" line should consider a *geometric*
  selection rule (WSPD pair order, strip population) before a learned one; H6-B1-001 is the
  concrete test.
- **B10**: H6-B1-003 is an instance of algorithm selection with a *geometric* feature; it is a
  ready-made selector dataset if B10 wants a two-arm library entry.
- **B11**: K6-B1-007's filtration is the single-scale version of persistence; if B11 builds
  0-/1-D persistence, the α-shape sweep is a cheap pre-filter and the two must not be run twice.
- **B5**: K6-B1-009 deliberately makes no claim about BVH build quality; that stays B5's.
- **Programme-wide**: nothing here contradicts a closed record. K6-B1-012 explicitly *warns*
  that the CDT approaches the DT near optimality (`L-MB-001-B`), which is why its cost estimate
  (per-trial O(n log n) rebuild is 5× the per-trial target) makes it a low nomination.
