# B1 — handoff (Round 6, block 1 → block 2)

- **Route:** B1 — computational geometry and spatial data structures
- **Owner:** b1-geometry (block 1)
- **Date:** 2026-12-04
- **State:** deliverables complete, block-1 budget closed. Nothing committed (Lead commits at
  the block boundary per charter §10.3).

## 1. State line
14 profiles (5 deep dives), 3 hypotheses, 1 domain report, 1 probe run to completion. B1 has
no recommendation for a *tour-quality* mechanism that survives its own measurements; its
recommendations are (a) one cheapest-first cost experiment (H6-B1-002), (b) one
theorem-bearing decomposition experiment (H6-B1-001), (c) one feature/selector experiment
(H6-B1-003).

## 2. Next actions, in priority order
1. **H6-B1-002 step 0** (≤ 3 CPU-min, no LKH change). Write `tsp/routes/r6_b1/ball_diag.py`:
   load a 60-s incumbent of u5k and c5k, load the candidate file LKH used, for every tour edge
   enumerate the exact ball B(a, |ab|) with `cKDTree.query_ball_point`, count improving 2-opt
   exchanges whose partner is outside the candidate list. Pass: ≥ 2 % on both. This decides
   whether B1 has any per-trial cost lever at all.
2. **H6-B1-001 E1** (≤ 5 CPU-min, no LKH): WSPD at s = 2 on u5k/c5k, count how many tour
   edges of a 10-s incumbent are gateway edges. Pass: ≥ 35 %. This is a *gate*, not the
   experiment — if it fails, only the DECOMP/merge arm remains and the CAND arm is closed.
3. **H6-B1-003 feature** (≤ 1 CPU-min): α-complex union–find to get r_fill and the
   inter-cluster MST mass on the six dev instances; Spearman against measured between-cluster
   tour mass. Pass: ρ ≥ 0.7.
4. Only then: the decisive arms (001 ≈ 90 CPU-min, 003 ≈ 24 CPU-min). Do not start an arm
   before its gate.

## 3. Open questions (ordered by how much they would change the map)
- **Does LKH's per-trial time actually go into reactivation or into candidate access?** Every
  B1 cost claim depends on this and none of them can answer it (no timing runs allowed here).
  Whoever profiles next should attribute per-trial time to
  {initialisation/reactivation (`LinKernighan.c` lines 50–70 activate all nodes),
  candidate access, move search, tour update} on u5k and c5k.
- **Is the candidate *provider* axis of the S2 matrix empty?** The prior record says DELAUNAY
  and α give dual bounds within ≤ 0.001 % at 5k; if tour length at 60 s is also within noise,
  the CAND×B1 row should be zeroed for every route, not just B1.
- **Is there a *locality lemma* for near-optimal tours** (needed by K6-B1-002 §3)? Without it,
  the strip separator's potential argument has a hole; with it, K6-B1-002 becomes a bound
  generator and the B1 priority order changes.
- **How does the harness generate `m5k` (mixed)?** No mixed dev instance exists, so every
  hypothesis involving mixed instances has to name one from S1. Fix this at the S1 boundary.

## 4. Do not repeat
- **Lens/β/RNG/Gabriel filters as candidate scores** — proved unsound (`X4-GE-001`,
  `X-MC-001`) and re-measured as inferior in K6-B1-013.
- **Θ/Yao as candidate generators** — dominated by Delaunay in all three measured families
  (K6-B1-005).
- **Greedy spanner at n > 1k** — 1.6 GB pair stream at 20k (K6-B1-006), above the host's free
  memory.
- **WSPD gateway as a candidate graph** — 9–33 % edge recall ([MEASURED]); use the *pairs*.
- **Point-set medial axis as a decomposition** — noisy, needs a hand-tuned scale (K6-B1-008).
- **Parameter-space/4-D Delaunay sweep** — no invariant sourced (K6-B1-011, screened-out).

## 5. Files
| path | role |
|---|---|
| `research/domains/B1-computational-geometry.md` | domain report; §8 = the 18 fetched URLs; §9 = unverified background |
| `research/knowledge/K6-B1-001-wspd-gateway-decomposition.md` | WSPD deep dive (DECOMP) |
| `research/knowledge/K6-B1-002-geometric-separators.md` | separators deep dive (DECOMP/BUDGET) |
| `research/knowledge/K6-B1-003-space-filling-curve-order.md` | SFC deep dive (MERGE/RESTORE) |
| `research/knowledge/K6-B1-004-candidate-graph-recall-spectrum.md` | measured recall deep dive (CAND/CLASSIFY) |
| `research/knowledge/K6-B1-005-theta-graph-candidates.md` | Θ deep dive (CAND) |
| `research/knowledge/K6-B1-006-greedy-spanner-skeleton.md` … `K6-B1-014-kdtree-arena-server.md` | 9 further profiles |
| `research/hypotheses/H6-B1-001-wspd-merge-schedule.md` | DECOMP/MERGE, priority +13 |
| `research/hypotheses/H6-B1-002-exact-ball-enumeration.md` | LOCAL/BUDGET, priority +11 |
| `research/hypotheses/H6-B1-003-intercluster-mass-selector.md` | CLASSIFY/SELECT, priority +15 |
| `tsp/routes/r6_b1/probe_recall.py` | the block probe (graphs, recall, admission sweep, Held–Karp check) |
| `tsp/routes/r6_b1/data/recall.json` | probe artifact (full JSON) |
| `tsp/routes/r6_b1/data/SUMMARY.md` | probe summary tables |
| `research/routes/B1/REPORT.md` | this round's report |

## 6. Notes on the probe code for a successor
- `probe_recall.py` implements: `knn_edges`, `delaunay_edges`, `yao_edges(k, rotated)`,
  `wspd_boxes` (fair split + find), `gateway_edges`, `low_cost_cycles` (admission sweep with
  graph-restricted Held–Karp), and `held_karp` (verified against brute force on a random 9×9
  matrix: both 3.053855).
- Known defect: the admission sweep (§13 of K6-B1-004) is confounded — 14-point subsets almost
  never contain an edge of the base graph, so `adm_k` measures the KNN helper. If it is reused,
  enlarge the subset to ≥ 40 points and restrict the DP to edges present in both graphs, or
  drop it.
- The gateway `s` ↔ size relation is steep (bisection produced ≈0.45n or ≈16n, never 9n) — two
  different `s` values gave the same 446 pairs on g1k. Treat the "≈9n" target as unreachable.
- `WSPD` per-pair cost is a full cross product on ≤ 8-point boxes; a range-searching version
  is needed before anything at n ≥ 20k.
