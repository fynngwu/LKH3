# R3 — structural & statistical laws of near-optimal tours (lab notebook)

Owner: struct-stats. Append-only. All numbers reproducible from the commands
recorded here. Code: `tsp/analysis/struct/`. Big intermediates live in `/tmp/r3/`
(tours, dumps, per-edge tables); summaries are copied into findings.

Environment: python 3.12 venv with numpy only (**no scipy**), gcc available.
LKH-3 official binary: `vendor/lkh3-official/LKH`. All LKH runs pinned to cores
12–14 (3 processes max), one process per run, wall-clock budget as in the
programme protocol.

## 0. Instrumentation (why and how)

We need (i) the exact Delaunay triangulation and (ii) LKH-3's *own* candidate
sets. scipy/qhull are absent, so an instrumented **copy** of the vendor LKH-3
source was built in `/tmp/lkhdump` (vendor tree untouched). Patch
(`/tmp/lkhdump/SRC/CreateCandidateSet.c`): two env-var-triggered dumps, default
behaviour unchanged:

* `LKH_DUMP_DT=<path>` — calls LKH's own divide-and-conquer `delaunay(n)` at the
  start of `CreateCandidateSet` and writes the exact triangulation edges (0-based).
* `LKH_DUMP_CAND=<path>` — writes the final candidate set of every node after
  `ResetCandidateSet()` (`from count to alpha ...`, 1-based).

Exact small-TSP + segment tools: `tsp/analysis/struct/hk.c` (Held–Karp exact
tour, n≤16), `segdp.c` (exact fixed-endpoint length-m segment DP), both validated
against brute force (see §3). Compiled to `/tmp/r3/bin/`.

Data acquisition (`acquire.py`): 150 jobs = tours (10 seeds for n≤1100, 8 seeds
for n≥2392) + 6 dumps/instance (dt, alpha5, alpha10, quad5, quad10, nn5).

Budgets (wall): eil101 10 s; u1k/c1k/g1k/pr1002 20 s; pr2392/pcb3038/fnl4461
60 s; u5k/c5k 90 s (LKH spends ≈22 s of preprocessing at n=5k).

## 1. Validation of the exact tools

* `hk.c` cost/permutation == brute force on 20 random instances n=5–8. OK.
* `segdp.c` == brute force over all interior permutations on 10 random segments
  m=6–9 (cost, #optimal orderings and permutation). OK.
* Brute-force Delaunay graph (exact empty-circle-through-edge linear-feasibility
  test, handles collinear/cocircular degeneracy) == LKH's `delaunay()` edge set
  on **20/20** random instances n=20–60 (`counterexamples.py validate`).
* LKH-3 reproduces published TSPLIB optima on the small dev set (eil101 629,
  pr1002 259045) — tours re-verified with our own distance code.

## 2. Tour agreement across seeds (first look, partial data)

Verified best-of-seeds costs (our own recomputation) and pairwise common-edge
statistics over the first acquired runs:

| instance | n | seeds | costs | pairwise mean symdiff | Jaccard |
|---|---|---|---|---|---|
| eil101 | 101 | 10 | all 629 (optimal) | 12.9 (max 28) | 0.881 |
| u1k | 1000 | 10 | all 2282108 | 0.00 | 1.000 |
| c1k | 1000 | 10 | all 1123516 | 0.00 | 1.000 |
| g1k (jittered grid) | 1000 | 10 | 2887040×8, 2887186, 2887275 | 35.3 (max 150) | 0.967 |
| pr1002 | 1002 | 10 | 259045×9, 259048 | 3.6 (max 18) | 0.996 |
| u5k | 5000 | 6 of 8 seen | 5077931…5079791 | 273 (max 640) | – |

Two regimes already visible: at n≈1000 default LKH-3 at ≥20 s returns **the
same tour for every seed** (full consensus), whereas at n=5000 with 90 s it does
not (≈5% of edges differ, cost spread 0.04%). eil101 is special: *all runs find
the optimum* but there are many distinct optimal tours (symdiff up to 28) —
geometric near-ties (equidistant points in eil101) split the optimum.

## 3. Counterexamples: optimal tours are NOT subgraphs of Delaunay/Gabriel/RNG

Exact Held–Karp on random integer-coordinate instances n=8–12 (300 per size),
optimal tour edges tested against the exact Delaunay graph, Gabriel graph
(β=1), β=1.5 skeleton and RNG (β=2):

| n | P(optimal tour has a non-Delaunay edge) | mean #non-DT edges/tour |
|---|---|---|
| 8 | 0.017 | 0.017 |
| 9 | 0.080 | 0.083 |
| 10 | 0.070 | 0.070 |
| 11 | 0.077 | 0.077 |
| 12 | 0.113 | 0.117 |

Whenever a non-Delaunay edge appears it is also outside Gabriel, β=1.5 and RNG
(consistent with RNG ⊆ GG ⊆ DT; so the interesting statement is the DT one).
Concrete counterexample (coordinates are 0-based node order; unique optimal tour
verified by full 7! enumeration, cost 2448):

```
P  = [[101,281],[584,801],[461,702],[800,643],[819,950],[218,433],[226,415],[2,692]]
tour = [0,7,2,1,4,3,5,6]           # cost 2448 (unique optimal cycle)
bad edge = (3,5): d(3,5)=619, NOT in Delaunay graph / Gabriel / RNG
    point 1: d(3,1)=268, d(5,1)=519 -> inside RNG lens of edge (3,5)
    point 6: d(3,6)=618, d(5,6)=20
```
So `optimal tour ⊆ DT`, `⊆ RNG` are both **false** (empirically, at small n).
Violations are rare (≈1–12% of instances) and occur with a short alternative
edge (d(3,6)=618 vs d(3,5)=619), i.e. near-ties; quantifying that is §5.

## 4. Candidate coverage (grid hypothesis) — to be filled

## 5. Local optimality structure (segment DP) — to be filled

## 6. Backbone scaling law — to be filled

## Command log

```bash
# instrumented build
cp -r vendor/lkh3-official/SRC /tmp/lkhdump/SRC   # then patch CreateCandidateSet.c
make -C /tmp/lkhdump/SRC
# acquisition (3 shards, pinned)
.venv/bin/python tsp/analysis/struct/acquire.py plan
taskset -c 12 .venv/bin/python tsp/analysis/struct/acquire.py worker 0 3   # & shards 1,2 on cores 13,14
# exact tools
cc -O2 -o /tmp/r3/bin/segdp tsp/analysis/struct/segdp.c
cc -O2 -o /tmp/r3/bin/hk   tsp/analysis/struct/hk.c
# analyses
.venv/bin/python tsp/analysis/struct/edge_laws.py
.venv/bin/python tsp/analysis/struct/local_structure.py
.venv/bin/python tsp/analysis/struct/backbone.py --set dev
.venv/bin/python tsp/analysis/struct/counterexamples.py delaunay
```
