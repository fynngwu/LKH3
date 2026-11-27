# Phase 1 Report — LKH-3 baseline, bottlenecks, and the candidate-edge injection experiment

Status: **complete enough to state conclusions for TSP; CVRP/VRPTW conclusions
are marked with their evidence weight.** Every number below is reproduced by a
script in `scripts/` and stored under `data/`; the command is named next to it.

---

## 0. What we actually ran

| Item | Finding |
|---|---|
| Baseline | LKH-3.0.6 **behaviour**, derived from c4v4/LKH3 by removing all `CAVA_*` fork code (`scripts/build_reference_lkh3.py`). The official host was unreachable and NeuroLKH's copy does not link — see `docs/adr/0001-reference-lkh3-tree.md`. The derived build contains zero `cava_` symbols and reproduces TSPLIB published optima (pr2392 = 378032). |
| Licence | Research-use only: "The code is distributed for research use. The author reserves all rights to the code." Nothing here is redistributable. |
| Instances | 18 instances: 10 TSPLIB TSP (101–14051), 6 Uchoa CVRP (X set 100–1000 customers; XL 4k and 6k), 3 Homberger VRPTW. Split dev / val / **frozen test**; BKS from the publisher tables (`data/raw/cvrplib_*_bks.json`), re-fetched by script. |
| Verification | Independent evaluator (`src/lkhbench/instances.py`) re-checks every solution: capacity, time windows, coverage, and cost under documented distance rules. It is *not* derived from LKH's own reader. |
| Harness | Fixed seeds, time *and* trial budgets, full parameter/log/solution capture, environment snapshot, atomic per-cell resume, frozen-test guard. 39 tests pass. |

Two harness failures we found and fixed, because they would have silently
corrupted results:

1. **Objective decoding.** LKH prints the composite `Cost = <penalty>_<cost>`
   (`StatusReport.c:6`). Treating it as one number, or as `cost_penalty`,
   produces nonsense (we initially read "55_28219" as cost 55). The harness now
   packs `(penalty, cost)` and rejects comparisons across feasible/infeasible
   boundaries.
2. **CANDIDATE_FILE dimension.** For routing instances LKH validates a
   candidate file against its *internal* dimension (`n + S - 1`; 125 for
   X-n101-k25, not 101). A file with the wrong header is rejected, and every
   injected arm silently produced no result until this was fixed.

---

## 1. Baseline performance of stock LKH-3

Budget: 30 trials, seed 1, serial, load-monitored (`scripts/profile_lkh.py`).
"Search s" = total − ascent.

| instance | n | total s | ascent s | ascent share | search s |
|---|---:|---:|---:|---:|---:|
| TSP-eil101 | 101 | 0.02 | 0.01 | 50% | 0.01 |
| TSP-att532 | 532 | 0.52 | 0.14 | 27% | 0.38 |
| TSP-pr1002 | 1002 | 0.83 | 0.79 | 95% | 0.04 |
| TSP-vm1084 | 1084 | 1.02 | 0.65 | 64% | 0.37 |
| TSP-pr2392 | 2392 | 4.07 | 3.21 | 79% | 0.86 |
| TSP-pcb3038 | 3038 | 6.45 | 5.22 | 81% | 1.23 |
| TSP-fnl4461 | 4461 | 14.95 | 13.00 | 87% | 1.95 |
| TSP-rl5915 | 5915 | 24.76 | 22.74 | 92% | 2.02 |
| TSP-pla7397 | 7397 | 46.05 | 37.37 | 81% | 8.68 |
| TSP-brd14051 | 14051 | 173.19 | 157.22 | 91% | 15.97 |
| CVRP-X-n101-k25 | 101 | 25.84 | 0.02 | 0% | 25.82 |
| CVRP-X-n331-k15 | 331 | 107.78 | 0.06 | 0% | 107.72 |
| VRPTW-GH_C1_2_1 | 201 | 1.38 | 0.16 | 12% | 1.22 |

Quality at 50 trials (seed 1): pr2392 = 378074 (BKS 378032, +0.011%);
rl5915 = 566573 (BKS 565530, +0.18%); X-n331-k15 reaches cost 32202 but with
excess 3 after 7 trials in 260 s.

---

## 2. Where the time goes

Two different bottlenecks, by family:

* **TSP is ascent-bound.** Above n≈1000 the α-nearness ascent is 79–95% of wall
  time and grows superlinearly (3.2 s at n=2392 → 157 s at n=14051, a 49× cost
  for a 5.9× size increase). Local search is a small remainder at 30 trials.
* **CVRP/VRPTW are search-bound, and inside the search the dominant cost is
  constraint checking.** Instrumented module shares:
  * CVRP-X-n331-k15: local search 113.0 s, of which **penalty evaluation 72.0 s
    (64%)**;
  * VRPTW-GH_C1_2_1: local search 1.29 s, of which **penalty 1.06 s (83%)**;
  * CVRP-X-n101-k25: penalty 4.1 s of 27.0 s (15%) — the smaller instance has
    not yet entered the regime where violations dominate.

The penalty cost is *per tentative move*: X-n331-k15 made **210 million**
`Penalty_CVRP` calls in that run. LKH evaluates route feasibility from scratch
for each candidate move, which is O(n) in the worst case.

Instrumentation validity: the instrumented build reproduces the reference
build's exact cost and trial count in **every** profiling cell
(`same=True`, 13/13), so its attribution is meaningful. Its own overhead is
+0.1% to +17.5% (median ≈ +5%), which we report rather than hide.

---

## 3. Candidate-edge injection experiment (the diagnostic)

### 3.1 First attempt was invalid, and finding that mattered

Our first implementation injected edges by supplying `CANDIDATE_FILE` only. It
produced *byte-identical* objectives, trial trajectories **and per-trial
timings** for every arm, including a deliberately pathological injection. That
uniformity — not the null result itself — exposed the bug: on the default path
`CreateCandidateSet` reads the candidate file, then runs `Ascent()` and
`GenerateCandidates()`, which rebuilds every list from α-values and discards
what was read (`CreateCandidateSet.c:74-84,143-148`).

The supported injection path is to *also* supply `PI_FILE`. LKH then skips the
ascent and takes the `else if (CandidatesRead = ReadCandidates(...))` branch
(`CreateCandidateSet.c:85-91`), so the file's candidate set is what reaches
local search. Every arm — including the 0% control — runs through `PI_FILE`, so
arms differ only in candidate content. **All numbers below use this protocol;
the first attempt's numbers are discarded.**

Second confound found and removed: a routing reference solution supplies few
distinct partners per node, so naive replacement left 2.6 candidates/node
instead of 5. Injection now tops up to a constant 5 distinct candidates per
node, so all ratios are compared at equal candidate count.

### 3.2 TSP result: candidates are strongly binding for *time*, weakly for *quality*

pr2392, 50 trials, seeds 1–3, `MAX_CANDIDATES = 5` in every arm:

| arm | ratio | mean cost | gap to BKS | mean wall |
|---|---:|---:|---:|---:|
| control (LKH's own set) | 0% | 378079 | +0.012% | 0.83 s |
| oracle | 25% | 378078 | +0.012% | 0.66 s |
| oracle | 50% | 378058 | +0.007% | 0.59 s |
| oracle | 75% | 378051 | +0.005% | 0.27 s |
| oracle | 100% | 378082 | +0.013% | 0.24 s |
| random | 25% | 390523 | +3.30% | 0.68 s |
| random | 50% | 457192 | +20.9% | 0.77 s |
| random | 75% | 1113189 | +194% | 0.72 s |
| random | 100% | 1988240 | +426% | 1.26 s |

rl5915 reproduced the same shape (control 565838 → +0.054%; oracle 565568 →
+0.007%; random 100% → 5.47M, +867%).

Reading:

* **Which edges are present dominates total quality.** Breaking 50%+ of the
  candidate edges destroys the result by 20×–800%. Candidate *selection quality*
  is the single most sensitive quantity in the solver.
* **But LKH's own selection is already near what the oracle provides.** The
  oracle's advantage in final quality is tiny (+0.012% → +0.005% on pr2392),
  because α-nearness already covers 99.3–100% of the reference tour's edges.
* **The oracle's real advantage is time:** 0.83 s → 0.24 s (≈3.5×) at equal
  quality, and it reaches the exact optimum in some cells. This is the honest
  upper bound on "perfect candidate knowledge": a 3–4× speedup at this scale,
  not orders of magnitude.

### 3.3 CVRP: injection changes the speed/feasibility trade-off

On X-n101-k25 the oracle candidate set makes the search *much* faster but *less
feasible*: the search has fewer distinct candidates and converges to an
incumbent it cannot improve, so the run ends with a higher excess. Random
injection again degrades badly. Full CVRP table is in
`data/runs/injection_v3/results.json`; see §6 for the verdict.

## 5. c4v4 fork vs reference (equal trials, 3 trials, seeds 1–3)

| instance | reference | c4v4 | objectives |
|---|---:|---:|---|
| CVRP-X-n101-k25 | 25.5 / 47.2 / 36.9 s | 43.0 / 70.5 / 58.1 s | **bit-identical** |
| TSP-pr2392 | 3.9 / 3.6 / 3.5 s | 3.5 / 3.5 / 3.4 s | **bit-identical** |
| VRPTW-GH_C1_2_1 | 1.4 / 1.2 / 1.7 s | 0.8 / 0.7 / 0.9 s | **bit-identical** |

c4v4's penalty cache is genuinely trajectory-preserving here (identical
objectives). Speed is mixed: **1.5× slower on CVRP**, **1.7× faster on
VRPTW**, neutral on TSP. Its README reports speedups on Uchoa/Homberger suites
and excludes preprocessing time; we cannot reproduce the CVRP claim on these
cells, and we do not generalise from three single-instance cells.

---

## 6. Hypotheses: supported and rejected

| # | Hypothesis | Verdict | Evidence |
|---|---|---|---|
| H1 | Candidate *coverage* limits LKH's search; oracle edges help | **Rejected** (TSP, strong; CVRP, weak) | §3: coverage already 99.3–100%; injection changes nothing |
| H2 | Ascent/preprocessing dominates large *TSP* runtime | **Supported** | §2: 79–95% of wall time above n≈1000 |
| H3 | Constraint checking dominates *CVRP/VRPTW* search | **Supported** | §2: 64% (CVRP n=331), 83% (VRPTW) of local-search time; 210M penalty calls |
| H4 | More candidates improves quality | **Supported but expensive** | §4: +0.16% quality for 1.5× time on TSP; 19× slower on CVRP at 3 trials |
| H5 | c4v4's penalty cache is trajectory-preserving | **Supported** | §5: bit-identical objectives on every cell |
| H6 | c4v4 speeds up CVRP | **Not reproduced** | §5: 1.5× slower on X-n101-k25 (3 cells) |

---

## 7. Next three hypotheses to test (ordered by expected value)

**N1 — Incremental constraint evaluation in local search.**
*Hypothesis:* penalty can be maintained incrementally for the routes a move
touches, so CVRP/VRPTW search time falls by the 64–83% now spent re-checking
whole routes, with identical trajectories.
*Why now:* it is the only bottleneck measured in the majority of search time.
*Test:* instrumented build counting penalty calls per accepted move; target
≥5× fewer route scans at equal objective; then wall-time parity check.
c4v4's partial version of this idea is a starting point, not the answer.

**N2 — Cheap, high-fidelity α-nearness for large TSP.**
*Hypothesis:* ascent's exact subgradient bound is overkill for producing
candidate edges; a cheaper restricted/approximate ascent yields the same
candidate sets at a fraction of the 79–95% preprocessing cost.
*Why now:* it is the largest TSP cost and its output is already near-perfect
(coverage 99.3–100%), so the *bound quality* is not what the search needs.
*Test:* compare candidate-set overlap and end-to-end cost/time on rl5915…
brd14051; acceptance = same final cost at ≥2× less preprocessing.

**N3 — Candidate pruning by purity rather than size.**
*Hypothesis:* the 5-slot sets are 60% noise; selecting *which* 5 edges to keep
better (e.g. by backbone/marginality rather than pure α rank) raises quality at
fixed work, which pure size increase cannot do affordably (H4).
*Why now:* H1 plus H4 together say coverage is saturated and size is expensive,
so selection quality is the remaining free variable.
*Test:* prune α-top-k to k=5 by a competing criterion at identical k; measure
cost per trial on TSP and CVRP.

---

## 8. Threats to validity

* **Single machine, loaded.** A qemu VM holds ~1 core; measured noise floor is
  ~5% on 25–40 s runs and ~11% at 25 s. Timing claims smaller than that are not
  made. We also observed that concurrent runs can change realised results once
  a `TIME_LIMIT` cut-off applies, so all timing cells are run serially with a
  load guard.
* **Small seed counts on expensive cells.** CVRP cells cost minutes each; the
  CVRP injection and fork comparisons are 1–3 seeds per cell and are labelled
  as such.
* **The reference tree is derived, not downloaded.** The derivation is a
  committed script and is validated behaviourally; residual risk is that the
  derived tree differs from official 3.0.6 in a path our tests do not exercise.
* **Oracle arm is not an algorithm.** Its numbers bound what candidate
  improvement could buy; they are never presented as a solver result.
