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

### 3.1 Why the premise looked plausible

LKH only ever considers candidate edges. If α-nearness misses edges of the
optimal tour, no amount of search can find them. So: inject reference-solution
edges and see whether the search improves.

Implementation: `CANDIDATE_SET_TYPE` unchanged; extra edges are supplied
through `CANDIDATE_FILE` with α=0 so they survive `TrimCandidateSet`
(`ReadCandidates.c:64`, `TrimCandidateSet.c`). Ratios 0/25/50/75/100% of each
node's 5 slots; a **size-matched random control** draws the same number of
slots from non-reference pairs. Everything else constant.

Verified manipulation **before** reading the results:

* default candidate set already contains **2391/2392 (99.96%)** optimal-tour
  edges on pr2392;
* across four TSPs, coverage of the reference tour is **99.3–100%**, while
  candidate *purity* is only ~40% (i.e. 3 of every 5 candidate edges are not on
  the reference tour);
* the injected oracle set is 100% reference edges; the random control 0%.

### 3.2 Result: H1 is **rejected for TSP**

| instance | arm | ratio | mean cost | vs baseline |
|---|---|---:|---:|---:|
| TSP-pr2392 | none | — | 378079 | — |
| TSP-pr2392 | oracle | 25/50/75/100% | 378079 | **0** |
| TSP-pr2392 | random | 25/50/75/100% | 378079 | **0** |
| TSP-eil101 | none | — | 629 (= optimum) | — |
| TSP-eil101 | oracle / random | all | 629 | 0 |

Three seeds per cell, 50 trials. Oracle injection changes **nothing** on TSP.
That is consistent with §3.1: there is almost nothing left to cover. Note the
injection also did not *hurt* — the search is robust to extra edges.

### 3.3 Result: H1 is also **rejected for CVRP**, on the evidence available

X-n101-k25, 3 trials, seed 1: every arm (oracle and random, all ratios)
returned **identical excess 40 and cost 28073**. At 10 trials all arms again
agreed (excess 19). The injected sets genuinely differed (158 vs 504 added
slots for oracle vs random at 100%).

Weight of evidence: **single instance, one or two seeds.** This rules out a
*large* effect; it does not rule out a small one, and it says nothing about
larger CVRP instances where candidate coverage may be worse. We report it as
inconclusive-but-consistent with the TSP result.

---

## 4. What the candidate *size* experiment says instead

Since coverage is saturated but purity is 40%, the live question is set
*size*, not coverage. Direct test on rl5915 (20 trials, seed 1):

| MAX_CANDIDATES | cost | wall s | ascent s |
|---:|---:|---:|---:|
| 5 (default) | 566581 | 27.0 | 24.6 |
| 10 | 565659 | 41.1 | 24.0 |
| 20 | 565989 | 63.2 | 24.2 |

Doubling candidates buys 0.16% quality for 1.5× time; ascent is unchanged.
On CVRP the same change is catastrophic for throughput: 3 trials went from
27.3 s to 516 s (19×) for a smaller cost improvement, because every extra
candidate multiplies the number of penalty-checked tentative moves.

---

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
