# R6 notebook — Held–Karp duals, α-nearness, candidate-file injection (instrument)

**Status: wrapped up 2026-12-01 ~17:25; route demoted to aux/instrument by the
mathematics pivot. KEYS BELOW ARE VERIFIED FACTS USED BY M-E (task-15), keep intact.**

Owner: dual-lab. Write scope: `tsp/routes/r6_dual/**`, `tsp/runs/r6dual/**`,
this file, `research/findings/F6-*` (legacy numbering; new KB uses `*-ME-*`).
LKH binary: `vendor/lkh3-official/LKH` (LKH-3.0.6, unpatched). Instances:
`tsp/instances/generated/*` (EUC_2D), `data/raw/instances/TSP-*/` (TSPLIB).
All runs: one fresh LKH process, `taskset` pinned, wall+CPU recorded via `wait4`.

## 0. Tooling delivered (kept working for later use as an ablation instrument)

| file | purpose |
|---|---|
| `common.py` | LKH runner (params→process→verified tour, wait4 CPU/wall/RSS), log parser, **candidate-file read/write**, **pi-file read/write**, kNN / quadrant candidate constructions, vectorized TSPLIB distances, **`mst_path_max_alpha`** (LKH-exact α computation from any π / MST dad, binary-lifting path max) |
| `control_roundtrip.py` | the fidelity control below |
| `probe_preproc.sh`, `probe_variants.sh`, `parse_probe2.py`, `consolidate.py` | preprocessing decomposition / variant probes; produce `tsp/runs/r6dual/summary_probe.csv` |
| `exp_budget.py` | equal-total-CPU-budget equal comparison driver (budget model below) |

Run artifacts: `tsp/runs/r6dual/{probe,probe2,controls}/`; lock-free scratch in `/tmp/r6`.
Candidate/pi dumps for dev instances: `tsp/runs/r6dual/probe2/<inst>_default/{cand.txt,pi.txt}`.

## 1. VERIFIED injection semantics (source-verified + controlled)

LKH candidate-file format (WriteCandidates.c / ReadCandidates.c): line 1 `n`;
per node `id dad ncand (to alpha)*`; terminator `-1\nEOF`. α is an integer.

**Fact 1.1 (default params: injection is INERT).** With `CANDIDATE_SET_TYPE=ALPHA`
(default), CreateCandidateSet.c does: `if (!ReadPenalties()) { Pi=0; ReadCandidates();
Cost=Ascent(); WritePenalties() }`; `Ascent()` then calls `GenerateCandidates()`
which starts with `FreeCandidateSets()` and regenerates the sets from its own π.
So an existing CANDIDATE_FILE is read but then thrown away; the ascent still
runs at full cost. ⇒ the Lead's brief ("reads and uses instead of generating")
holds only under the hooks below.

**Fact 1.2 (hooks that SKIP the ascent and really use the file).**
(a) `PI_FILE=<existing valid pi file>` **and** `CANDIDATE_FILE=<existing file>`:
ReadPenalties()+ReadCandidates() both succeed → `goto End` (no Ascent, no
GenerateCandidates; π and α from files are used verbatim).
(b) `CANDIDATE_SET_TYPE=QUADRANT` (or `NEAREST-NEIGHBOR`) + existing
`CANDIDATE_FILE`: the QUADRANT/NN branch reads candidates directly and never
runs the ascent (π stays 0).
In both cases `TrimCandidateSet(MAX_CANDIDATES)` trims each node to
`MAX_CANDIDATES` (default 5) after sorting by (α, cost), so extra file edges
survive only if their α is competitive.

**Fact 1.3 (round-trip control: bit-identical).** `control_roundtrip.py`:
run A = default params with `PI_FILE`/`CANDIDATE_FILE` paths non-existent
(LKH writes both after the ascent); run B = same params, both files now exist
(ascent skipped). Result on u1k, c1k, g1k, pr1002 (SEED=1, TIME_LIMIT=10,
TRACE_LEVEL=2): **trial-by-trial cost trajectory identical**
(`seq_same=true`, max |Δt| ≤ 0.04 s), final cost identical (2282108 / 1123516 /
2887040 / 259045), preprocessing 1.1 s → 0.0 s. ⇒ the hook is a faithful
instrument: same π, same candidate sets, same search; only preprocessing CPU is
removed. (Ascent consumes no RNG, so trajectories match exactly.)
Artifact: `tsp/runs/r6dual/controls/roundtrip/`.

**Fact 1.4 (budget accounting) — CORRECTED 2026-12-01 after verifier FAIL.**
LKH `GetTime()` = `getrusage(RUSAGE_SELF)` **user CPU time**
(vendor/.../SRC/GetTime.c). `StartTime` is set in `LKHmain.c` **before**
`ReadProblem()`/`CreateCandidateSet()`; `TIME_LIMIT` is compared to
`GetTime() − StartTime` before each Run (LKHmain.c:73) and before each trial
(FindTour.c:52). Therefore **TIME_LIMIT includes preprocessing** and is only
*checked* between trials: preprocessing CPU comes out of the same budget, and a
run whose preprocessing alone exceeds TIME_LIMIT stops immediately after
preprocessing with zero trials (observed: u5k TIME_LIMIT=1, preproc ~50 s,
`*** Time limit exceeded ***`, 0 trials / no tour).
⇒ CORRECT equal-budget protocol: `TIME_LIMIT = B` for **every** variant and
measure the process's total CPU and wall time; variants differ only in how much
of B is spent before the first trial. The earlier rule
`TIME_LIMIT = B − preproc` (in an earlier version of this § and in
`exp_budget.py`) is **WRONG and invalidates any equal-CPU comparison built on
it**; `exp_budget.py` has been corrected (mode `equal_cpu` removed/disabled).
Initial tour cost ≈ 0.02 s (u1k) … 0.06 s (u5k).

## 2. Preprocessing decomposition of default LKH-3 (measured)

Probe: `TRACE_LEVEL=2`, `TIME_LIMIT=1`, `SEED=1`, pinned core; "preproc" is
LKH-reported CreateCandidateSet CPU; ascent = subgradient part. Raw:
`tsp/runs/r6dual/summary_probe.csv`, per-cell `probe.json`/`probe.log`.

| instance | n | default preproc (s CPU) | ascent (s) | ascent BestW (LB) | pub. opt | gap LB/opt |
|---|---|---|---|---|---|---|
| eil101 | 101 | 0.02 | 0.02 | 627.3 | 629 | 0.27% |
| u1k | 1000 | 1.06 | 1.06 | 2267418.7 | — | — |
| c1k | 1000 | 1.05 | ~1.0 | 1089310.8 | — | — |
| g1k | 1000 | 1.26 | ~1.2 | 2881764.3 | — | — |
| pr1002 | 1002 | 1.37 | 1.35 | 256726.9 | 259045 | 0.90% |
| pr2392 | 2392 | 6.57 | 6.5 | 373488.5 | 378032 | 1.20% |
| pcb3038 | 3038 | 10.46–11.87 | 10.3 | 136582.0 | 137694 | 0.81% |
| fnl4461 | 4461 | 23.39 | 22.6 | 181566.1 | 182566 | 0.55% |
| u5k | 5000 | 49.9–51.9 | 47.4 | 5041835.2 | — | — |
| c5k | 5000 | 33.9 | 32.2 | 3167667.4 | — | — |

Dominant cost is the subgradient ascent, ≈ O(n·INITIAL_PERIOD) =
`n·max(100,n/2)/2` 1-trees; at n=5000 it is **~50 s CPU**, i.e. at the
programme's 60 s budget default LKH gets only ~10 s (or fewer, under the kill
protocol) of trials — the regime where replacing preprocessing has value.

## 3. Cheap-dual / cheap-candidate variants (same probe protocol)

`nosub` = `SUBGRADIENT=NO` (π=0, candidates from plain α-nearness, one full-graph
1-tree + O(n²) generation); `period100/250` = partial ascent
(`INITIAL_PERIOD=100/250`); `quadrant` = `CANDIDATE_SET_TYPE=QUADRANT` (geometric
candidates, no ascent, π=0).

| instance | default pre (s) / LB | nosub pre / LB | per100 pre / LB | per250 pre / LB | quadrant pre |
|---|---|---|---|---|---|
| u1k | 1.06 / 2267418.7 | 0.04 / 2062597.0 (−9.0%) | 0.53 / 2267322.9 (−0.004%) | 0.66 / 2267392.9 | 0.01 |
| c1k | 1.05 / 1089310.8 | 0.04 / 954579.0 (−12.4%) | 0.46 / 1075379.7 (−1.28%) | 0.56 / 1081088.3 (−0.75%) | 0.01 |
| g1k | 1.26 / 2881764.3 | 0.03 / 2773306.0 (−3.8%) | 0.45 / 2881523.6 (−0.008%) | 0.66 / 2881766.9 | 0.01 |
| pr2392 | 6.57 / 373488.5 | 0.18 / 342670.0 (−8.2%) | 1.42 / 373469.8 (−0.005%) | 2.33 / 373480.7 | 0.04 |
| pcb3038 | 11.87 / 136582.0 | 0.37 / 127483.0 (−6.7%) | 2.27 / 136565.4 (−0.012%) | 3.05 / 136573.9 | 0.05 |
| u5k | 51.9 / 5041835.2 | 2.81 / 4601756.0 (−8.7%) | 12.26 / 5041389.8 (−0.009%) | 11.49 / 5041599.9 (−0.005%) | 0.11 |

Reading: (i) the subgradient π is worth ~3–12% of bound tightness vs π=0;
(ii) ~20–25% of the default ascent CPU already recovers the bound to within
0.01% on u5k/pr2392/pcb3038/g1k; clustered c1k is the exception (1.3% at 100
periods at 44% of default cost — clustered instances need deeper ascent); (iii) π=0 α-candidate sets
have some nodes with only 1–2 candidates (`cand_min` 1–2 vs 50 in the ascent's
internal sets), so cheap variants are NOT candidate-set-equivalent.
These are quantitative inputs to the M-E question "what does dual quality buy".

## 4. Caveats / what was NOT finished before the pivot

* Trial-quality comparisons at equal total CPU (default vs oracle injection vs
  nosub/period-k variants) were designed (`exp_budget.py`, `D/N/Q/O` variants,
  budget model in §1.4) and launched but **not completed** after the pivot.
  Any future performance claim must use that driver, ≥3 seeds, and report
  verified final cost + CPU.
* `probe2` c5k/fnl4461 rows were still running at wrap-up;
  `parse_probe2.py` refreshes `summary_probe.csv` when logs exist.
* Oracle pipelines (π/candidates precomputed offline) are an **upper bound**
  only; an honest mechanism must pay its preprocessing inside the budget.
* CPU-time vs wall-clock: under CPU contention LKH's `Time = ...` trace lines
  are CPU time; wall can inflate. Comparisons here were interleaved/single-core.
* Delaunay construction was unavailable in the original venv (no scipy);
  scipy is now installed — `tsp/mathtools/geometry.py` should be preferred.
* Not tested: `MAX_CANDIDATES>5` injection (set/max-size interaction), random
  extra edges, elite-tour edge injection, own subgradient implementation at
  scale (C++/numpy) — all become M-E instrument options.

## 5. Hand-off to M-E (task-15)

LKH's α is produced in `GenerateCandidates.c` from the ascent's π and the MST
`Dad`: with transformed integer cost `D(i,j)=c_ij+π_i+π_j`,
`α(i,j) = D(i,j) − max_{e∈MST path(i,j)} D(e)`. It is an ordering heuristic:
candidates are the smallest-α edges; `MAX_ALPHA = |EXCESS·Cost|` (EXCESS=0.0002
default) prunes. It carries **no exclusion certificate** — M-E must establish
what is provable (reduced-cost/forcing-edge/2-matching bounds) and find
counterexamples where low-α edges are not optimal / optimal edges have high α.
`common.mst_path_max_alpha` already reproduces LKH's α from (π, dad), which is
the exact object needed: it lets M-E quantify α vs reduced-cost scores on the
same data and test injected alternative α orderings.


---

## 6. CORRECTION LOG

* **2026-12-01 17:26 (after verifier FAIL):** §1.4 corrected — LKH `TIME_LIMIT`
  *includes* preprocessing (`StartTime` set in LKHmain before ReadProblem; the
  limit is only checked between trials/runs). Consequences: (a) the
  `TIME_LIMIT = B − preproc` equal-CPU rule previously stated in §1.4 and
  implemented in `exp_budget.py` is invalid; no equal-budget performance
  comparison from this route may be cited until re-run with `TIME_LIMIT = B`
  and total CPU/wall recorded. (b) §2's observation that at u5k a nominal 60 s
  budget leaves ~10 s of trials still holds under the correct semantics for a
  single run with TIME_LIMIT=60 (preproc ~50 s is charged against the limit),
  but the statement "default LKH gets only ~10 s" must always be read as
  TIME_LIMIT=60, not as a wall-clock kill-protocol number. (c) All probe numbers
  in §2/§3 are unaffected: they are direct `Preprocessing time`/`Ascent time`/
  `Lower bound` log readings, not budget-model outputs.
