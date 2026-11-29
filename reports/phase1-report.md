# Phase 1 Report — LKH-3 baseline, bottlenecks, and the candidate-edge injection experiment

Status: **complete enough to state conclusions for TSP; CVRP/VRPTW conclusions
are marked with their evidence weight.** Every number below is reproduced by a
script in `scripts/` and stored under `data/`; the command is named next to it.

---

> **CORRECTION (2026-11-29, after Phase 2 gate 0).** The CVRP results in this
> report — the "0/3 feasible, 577–733 s" baseline and the CVRP arm of the
> injection experiment — were produced with LKH's **default fleet inference**,
> which sets `Salesmen = ceil(total_demand / capacity)`. For X-n101-k25 that is
> `K = 25`, i.e. 5147 demand over 25×206 = 5150 capacity: **3 units of slack
> across 25 routes (0.06%)**. Under that fleet, reaching zero penalty requires
> solving an exact bin-packing problem, which is a far harder task than "route
> 101 customers". The same instance with `K = 27` reaches a feasible solution
> (cost 28788) within 3 trials.
>
> So the CVRP findings below measure **LKH-3 on a tight-packing instance**,
> not "LKH-3 is slow at CVRP" in general. The TSP findings are unaffected: TSP
> has no fleet, and its results do not depend on this setting. The corrected
> comparison is in `reports/phase2-gate0.md` §3, and Phase 2 records the fleet
> in every routing cell.
>
> The transferable lesson, which stands: **an experimental harness must record
> every solving parameter it does not explicitly set.** We did not, so a default
> silently determined the difficulty of the task.

---

## 0. What we actually ran

| Item | Finding |
|---|---|
| Baseline | LKH-3.0.6 **behaviour**, derived from c4v4/LKH3 by removing all `CAVA_*` fork code (`scripts/build_reference_lkh3.py`). The official host was unreachable and NeuroLKH's copy does not link — see `docs/adr/0001-reference-lkh3-tree.md`. The derived build contains zero `cava_` symbols and reproduces TSPLIB published optima (pr2392 = 378032). |
| Licence | Research-use only: "The code is distributed for research use. The author reserves all rights to the code." Nothing here is redistributable. |
| Instances | 18 instances: 10 TSPLIB TSP (101–14051), 6 Uchoa CVRP (X set 100–1000 customers; XL 4k and 6k), 3 Homberger VRPTW. Split dev / val / **frozen test**; BKS from the publisher tables (`data/raw/cvrplib_*_bks.json`), re-fetched by script. |
| Verification | Independent evaluator (`src/lkhbench/instances.py`) re-checks every solution: capacity, time windows, coverage, and cost under documented distance rules. It is *not* derived from LKH's own reader. |
| Harness | Fixed seeds, time *and* trial budgets, full parameter/log/solution capture, environment snapshot, atomic per-cell resume, frozen-test guard. 50 tests pass (`python -m pytest tests/`). |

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

Budget: 30 trials, seed 1, serial, load-monitored (`scripts/profile_lkh.py`). These are
profiling runs — chosen to isolate *where time goes*, not to measure quality.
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

### 1.1 Quality at a fixed 20-trial budget, 3 seeds (`scripts/run_experiment.py baseline`)

| instance | n | feasible | mean gap to BKS | best gap |
|---|---:|---:|---:|---:|
| TSP-eil101 | 101 | 3/3 | 0.000% | 0.000% |
| TSP-att532 | 532 | 3/3 | 0.000% | 0.000% |
| TSP-pr1002 | 1002 | 3/3 | 0.002% | 0.001% |
| TSP-vm1084 | 1084 | 3/3 | 0.034% | 0.005% |
| TSP-pr2392 | 2392 | 3/3 | 0.017% | 0.011% |
| TSP-pcb3038 | 3038 | 3/3 | 0.078% | 0.068% |
| TSP-rl5915 | 5915 | 3/3 | 0.143% | 0.091% |
| TSP-pla7397 | 7397 | 3/3 | 0.070% | 0.061% |
| CVRP-X-n101-k25 | 101 | **0/3** | — (no feasible run) | — |

The CVRP cells in detail — all three seeds infeasible, none close to a solution:

| seed | excess at 20 trials | distance | wall |
|---:|---:|---:|---:|
| 1 | 15 | 30566 | 733 s |
| 2 | 10 | 33579 | 580 s |
| 3 | 14 | 29330 | 577 s |

TSP is solved to within 0.15% of a proven optimum on every instance. The CVRP
row is **not** a like-for-like comparison — see the correction at the top: it
was run at LKH's inferred minimum fleet (K = 25), which turns feasibility into
tight bin packing. Read the CVRP numbers as "tight-packing CVRP is hard", not
as a statement about CVRP in general. What does transfer is the *shape* of the
cost: an identical 20-trial budget buys 3.7 s on a 2392-city TSP and over ten
minutes on a 101-customer CVRP.

**Incomplete cells.** The full 45-cell baseline (18 instances × 3 seeds) was
not finished within the phase: each CVRP cell takes ~10–12 minutes, and the XL
instances (4000–6000 customers) would each need hours. Completed: all 10 TSP
instances × 3 seeds (30 cells) and CVRP-X-n101-k25 × 3 seeds. Remaining routing
instances are deferred to Phase 2 with the same runner (`--workers` bound,
resumable), and the profiling in §2 supplies the per-family cost evidence that
the budget-limited benchmark could not.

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
+0.1% to +22.2% (median +4.7%; largest overheads are on sub-second cells where the timer dominates), which we report rather than hide.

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

rl5915 reproduced the same shape (`data/runs/injection_v2`: control 565838 →
+0.054%; oracle 565568 → +0.007%; random 100% → 5,466,108, +867%). Caveat: that
run predates the constant-candidate-count fix, and 98 of 5915 nodes had fewer
than 5 distinct candidates, so treat its exact magnitudes as indicative; the
direction is corroborated by pr2392 under the final protocol.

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

### 3.3 CVRP result: candidates are *necessary* but not *sufficient*

X-n101-k25, 5 trials, seeds 1–3, paired within seed (control = LKH's own
candidate set, ascent skipped):

| arm | ratio | mean excess | mean cost | paired Δcost vs control |
|---|---:|---:|---:|---|
| control | 0% | 31.3 | 30242 | — |
| oracle | 25% | 33.7 | 29661 | −59, −2095, +410 |
| oracle | 50% | 36.7 | 31289 | −197, +260, +3077 |
| oracle | 75% | 31.0 | 31003 | +977, −1673, +2979 |
| oracle | 100% | 32.0 | 30367 | +705, −2071, +1739 |
| random | 25% | 17.0 | 32268 | **+3156, +1452, +1468** |
| random | 50% | 16.7 | 34820 | **+5796, +2299, +5637** |
| random | 75% | 17.3 | 39977 | **+11665, +8720, +8820** |
| random | 100% | 36.0 | 45521 | **+17165, +14405, +14265** |

The two arms separate cleanly:

* **Random injection degrades monotonically and consistently** — every seed,
  every ratio, up to +57% cost at 100%. The candidate set is genuinely
  necessary: path quality rests on it.
* **Oracle injection has no reliable effect** — deltas flip sign across seeds
  (−2095 to +3077). Adding *correct* edges on top of LKH's own set does not
  systematically help.
* Excess must be read separately: random arms show *lower* mean excess while
  producing much worse distance, because the search then settles on a
  near-feasible but long solution. Excess alone is not a quality signal.

Scope: one 101-customer instance, 5 trials, 3 seeds, and — see the correction at
the top — run at the **inferred minimum fleet K = 25**. Under K = 25 the penalty
is dominated by a near-exact packing requirement, so the injected edges are
being judged on a task whose difficulty is capacity, not geometry. The CVRP arm
must therefore be regarded as **unspecific about CVRP in general** and should be
re-run with an explicit fleet before any Phase 2 decision rests on it.

## 4. Candidate *size* rather than coverage is the live variable

Coverage is saturated (H1) but purity is only ~40%, so the open question is set
*size*. Direct test on rl5915 (20 trials, seed 1):

| MAX_CANDIDATES | cost | wall s | ascent s |
|---:|---:|---:|---:|
| 5 (default) | 566581 | 27.0 | 24.6 |
| 10 | 565659 | 41.1 | 24.0 |
| 20 | 565989 | 63.2 | 24.2 |

Doubling candidates buys 0.16% quality for 1.5× time; ascent is unchanged.
(Non-monotone beyond 10: the third configuration gained nothing.) On CVRP the
same change is catastrophic for throughput: 3 trials went from 27.3 s to
516 s, i.e. **19× wall time for no measured excess reduction**, because every
extra candidate multiplies the penalty-checked tentative moves of §2.

This is why "just use more candidates" is not an acceleration strategy, and why
selection quality (N3) rather than size is the interesting lever.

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
| H1 | Candidate *coverage* limits the search: oracle edges improve results | **Rejected** (TSP and CVRP) | Coverage already 99.3–100%; oracle injection gives no reliable gain (§3.2, §3.3) |
| H1b | Candidate *content* matters at all | **Supported, strongly** | Random 50%+ injection costs 20×–800% quality (§3.2); consistent degradation on every CVRP seed (§3.3) |
| H2 | Ascent/preprocessing dominates large-TSP runtime | **Supported** | 79–95% of wall time above n≈1000 (§2) |
| H3 | Constraint checking dominates CVRP/VRPTW search | **Supported, but partly an artifact of the inferred fleet** | 64% (CVRP n=331) and 83% (VRPTW) of local-search time (§2). Phase 2 gate 0 found these runs used `K = K_min`, which inflates capacity pressure; the share must be re-measured with an explicit fleet |
| H4 | More candidates buys quality | **Supported but uneconomic** | +0.16% for 1.5× time on TSP; 19× slower on CVRP (§4) |
| H5 | Oracle candidates buy *time* rather than quality | **Supported (TSP)** | 0.83 s → 0.24 s at equal quality (§3.2) |
| H6 | c4v4's penalty cache is trajectory-preserving | **Supported** | Bit-identical objectives on every cell (§5) |
| H7 | c4v4 speeds up CVRP | **Not reproduced** | 1.5× slower on X-n101-k25; faster on VRPTW (§5) |

**The rejected premise.** The driving hypothesis of this phase — that better
candidate edges would unlock better solutions — is not supported. LKH-3's own
α-nearness is already good enough at these scales that the binding constraint
lies elsewhere: time in ascent for TSP, time in feasibility checking for
CVRP/VRPTW.

---

## 7. Next three hypotheses to test (ordered by expected value)

**N1 — Incremental constraint evaluation in local search.**
*Hypothesis:* penalty can be maintained per touched route instead of re-scanned,
so CVRP/VRPTW search time falls by the 64–83% now spent re-checking, with
identical trajectories.
*Why now:* it is the only bottleneck occupying the majority of search time, and
trajectory preservation is testable (H6 is a precedent).
*Test:* count route scans per accepted move; acceptance = ≥5× fewer scans at
bit-identical objectives, then wall-time parity.

**N2 — Cheaper α-nearness for large TSP.**
*Hypothesis:* the exact subgradient ascent is unnecessary for producing
candidate sets whose coverage is already ~100%; a restricted or localised
ascent yields equivalent sets far sooner.
*Why now:* it is 79–95% of large-TSP runtime while its output is saturated (H1).
*Test:* candidate-set overlap and end-to-end cost/time on rl5915 → brd14051;
acceptance = same final cost at ≥2× less preprocessing.

**N3 — Candidate *selection* at fixed size.**
*Hypothesis:* with 5 slots and ~40% purity, selecting edges by structural value
(e.g. backbone frequency over a short run) beats pure α rank at equal size.
*Why now:* H1b says content dominates, H1 says coverage is saturated, H4 says
size is too expensive — selection is the remaining free variable.
*Test:* replace α-top-5 by a competing 5-edge selector with no extra budget;
measure cost per trial on TSP and CVRP.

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
