# HANDOFF — TOOL route (R2 block-LNS instrument + mathtools successor work)

> Current work: [Round 3 bounded offline refdiff](#round-3--bounded-offline-refdiff-2026-12-02).
> Earlier notes are historical; see the notebook's correction history before quoting them.

- **Route:** TOOL (auxiliary; successor of R2 exact block LNS)
- **Owner:** block-lns → next session
- **Date:** 2026-12-01
- **Status:** R2 tool DONE + measured (`research/routes/TOOL/REPORT.md`);
  `tsp/mathtools/` **paused-not-started** (shared task-13 was claimed for
  control and has been released back to pending by the outgoing agent).
- **Read first:** `research/MATHEMATICS_PROGRAM.md`,
  `research/templates/KNOWLEDGE_RECORD.md`, then
  `research/routes/TOOL/REPORT.md` and `research/notes/r2-block-lns.md`.

## What exists and works (do not rebuild)

* `tsp/solvers/blocklns/` — deterministic C++17 exact block LNS with
  fixed-outside-endpoint Held–Karp path DP; `--selftest` (DP vs brute force
  m≤10) and `--verify` pass; used to produce the segment-optimality table.
  Its `BlockSolver::solve` is a correct reference implementation for
  `mathtools/exact.py`.
* Verified LKH-3 tours, dev instances:
  `tsp/runs/blocklns/inputs/lkh/<budget>s/<inst>/seed*/tour.tsp`
  (u5k, c5k, pr2392, pcb3038, fnl4461, u1k, c1k, g1k, pr1002, eil101).
* Reusable Python utilities: `tsp/harness.py` → `parse_tsplib` (TSPLIB
  EUC_2D/CEIL_2D/ATT, nint distances; returns `.coords`, `.dist_type`,
  `distances(i,j)`, `tour_length(tour)`), `read_tour`, `write_tour`,
  `check_tour` (permutation + independent length). All .py must run with
  `.venv/bin/python` (system python3 lacks numpy). Deps present:
  numpy 2.5.5, scipy 1.18.1, networkx 3.7, Python 3.12.
* Instances: `data/raw/tsplib/instances/` (111 TSPLIB incl. berlin52, eil51,
  eil101, pr1002, att532…), `data/raw/tsplib/published_optima.json` (known
  optima; `data/raw/tsplib/tours/` currently empty), dev generated instances
  in `tsp/instances/generated/`, TSPLIB dev copies in
  `data/raw/instances/TSP-*/`. Test split: only `brd14051, u10k, c10k, g10k,
  m10k, u50k` — never tune on them.
* Existing external tools observed in `/tmp` (not inventoried, verify before
  relying): `/tmp/eax-src/` (GA-EAX source + binary path used by
  `tsp/harness.py`), `/tmp/r3/` (struct-stats route runs), `/tmp/r6/` (dual
  route logs). LKH binary: `vendor/lkh3-official/LKH` (needs a `.par` file:
  PROBLEM_FILE, OUTPUT_TOUR_FILE, RUNS=1, SEED, TIME_LIMIT, TRACE_LEVEL=1;
  preprocessing costs ~n²/… seconds, e.g. ~20 s at n=4461, so short budgets
  yield no tour at large n). `tsp/runs/blocklns/scripts/gen_lkh_inputs.py` is a
  ready LKH-run helper pattern.

## Concrete 4-step plan for the successor (build under `tsp/mathtools/`)

1. **`tourio.py` + `exact.py` (highest value, do first).** `tourio`: load
   instance by name/path (reuse `tsp.harness.parse_tsplib`), int64 distance
   matrix, tour read/write, canonical tour, LKH-run helper returning verified
   tours. `exact`: Held–Karp symmetric DP n≤20 (int32 state `2^n·n` + parent,
   ~84 MB at n=20; also `count_optimal` and all-optimal-tour enumeration n≤12),
   brute-force checker n≤9. Must cross-check vs brute force n≤8 and reproduce
   known optima berlin52=7542, eil51=426, eil101=629, pr1002=259045 (the last
   two via the LKH helper or local search, not exact DP).
2. **`local.py` + `enumerate.py`.** 2-opt, Or-opt/2.5-opt, 3-opt (exhaustive
   n≤150, candidate-list heuristic beyond), seedable ILS with double-bridge;
   move history; `is_2opt_optimal`; exhaustive enumeration of all 2-opt local
   optima n≤10; canonical tour enumeration n≤9 + tour↔index maps.
3. **`geometry.py`** (scipy.spatial): Delaunay, kNN, Gabriel, RNG, beta-skeleton,
   convex hull/layers, MST, cluster-cut statistics, geometric generators.
4. **`stats.py` and `basin.py`.** `stats`: bootstrap CIs, sign/permutation
   tests, entropy/MI with bias notes, rank correlations, edge-ensemble
   frequencies. `basin`: exhaustive basin partition n≤9, sampled basins for
   larger n, local-optimum transition graph under kicks, barrier computation.

Every module: docstrings, README with API + limits + runtime/memory, and
`python -m tsp.mathtools.selftest` (namespace package trick: `tsp` has no
`__init__.py`, run from repo root with `.venv/bin/python`). Keep CPU light:
`taskset -c 17`, ≤2 processes; write only inside `tsp/mathtools/**`.

## Immediate next action

Claim shared task-13 ("T: mathematical experiment toolkit"), confirm it is
still the right instrument spec, and deliver `tourio.py`+`exact.py`+`selftest.py`
first (MVP), message the Lead with API, then extend. Do not redo R2
experiments; `research/routes/TOOL/REPORT.md` is final for this session.

## State note 2026-12-01 21:35 (mathtools-drop1, stopped on Lead's instruction)

Shipped **syntactically valid, importable** files (all pass `py_compile`):

| file | status |
|---|---|
| `tsp/mathtools/__init__.py` | complete |
| `tsp/mathtools/tourio.py` | complete, smoke-tested: `python -m tsp.mathtools.tourio eil51` → `ok=True length=426`, matrix cost agrees with `Instance.tour_length` on all TSPLIB instances ≤3000 vertices (0 mismatches) |
| `tsp/mathtools/exact.py` | written, **NOT yet tested** — held_karp / brute_force / count / enumerate implemented; C backend (embedded source, gcc -O2 to `$TMPDIR/mathtools_hk`) untested. Known issue: C path for n>15 in `held_karp` reruns a Python DP for reconstruction (slow at n>15); pin to C or lower `C_THRESHOLD` before use. |

NOT written: `altstruct.py`, `lpmatrix.py`, `selftest.py`, `README.md`, `refdiff.py`.
No other lab should import `exact` until `selftest` exists; `tourio` is usable now.

## State note 2026-12-01 22:15 (mathtools drop2, route TOOL permanent owner)

**Green:** `taskset -c 15 .venv/bin/python -m tsp.mathtools.selftest` → `27 checks passed, 0 failed`.

| file | status |
|---|---|
| `tsp/mathtools/tourio.py` | unchanged, tested (in selftest) |
| `tsp/mathtools/exact.py` | **fixed + tested**. drop1 was broken: parent reconstruction crashed for symmetric cases (Singleton mask `rest==0` overwrote the DP base case; parent stored as vertex instead of predecessor *state*; `bp>0` guard). C backend now returns the tour itself (`lib_hk_tour`) — the "rerun Python DP for n>15" issue is gone. C == Python bit-identical (value + canonical tour) for n=5,8,11,13,16; HK == brute force n=3..8 incl. heavy ties; `all_tours_count` off-by-one fixed (`(n-1)!/2`). |
| `tsp/mathtools/selftest.py` | **new**, green, `--quick` / `--only tourio,exact` / `--list` |

Usable now: `tourio`, `exact`. Not yet: `altstruct`, `lpmatrix`, `local`, `enumerate`, `dual`, `refdiff`, `geometry`, `stats`, `basin`, `README.md`.

## State note 2026-12-01 23:05 (mathtools drop3)

**Green:** `taskset -c 15 .venv/bin/python -m tsp.mathtools.selftest` → `84 checks passed, 0 failed` (12 s).

| module | state |
|---|---|
| `exact.py` | fixed+tested (see drop2 note) |
| `altstruct.py` | **new, tested.** Transition-system decomposition (D-MA-001 (B)); 3 200 random pairs × 2 transition systems verify; reproduces the EXT1-01 5-point artifact exactly. |
| `lpmatrix.py` | **new, tested.** Σc_e=1 form; n=5,k=3,metric δ*=0 and n=6,k=3,metric δ*=0.0625, both brute-force verified. |
| `local.py` | **new, tested.** 2-opt/Or-opt/3-opt generators, O(1) gains, exhaustive `neighbours_exhaustive`, deterministic `descend` (108 s → 0.7 s at n=101), seeded ILS. |
| `enumerate.py` | **new, tested.** all tours, rank bijection, all local optima n≤10, basins, descent targets, seeded instances. |

Gaps: `dual.py`, `geometry.py`, `stats.py`, `basin.py`, `refdiff.py`, `README.md`.

## State note 2026-12-01 23:40 (mathtools drop4 — MVP COMPLETE)

**Green:** `taskset -c 15 .venv/bin/python -m tsp.mathtools.selftest` → **112 checks, 0 failed, 3.3 s**.
`--quick` → 109 checks, 2.5 s. Exit code 0 iff green.

### Usable now (API contract frozen in `tsp/mathtools/README.md`)

| module | key entry points | limits |
|---|---|---|
| `tourio` | `distance_matrix`, `canonical_tour`, `edges`, `find_reference_tour` | any n |
| `exact` | `held_karp`, `brute_force`, `count_optimal_tours`, `enumerate_optimal_tours` | HK n≤18, brute n≤9, enum n≤12 |
| `altstruct` | `decompose_alternating_trails`, `verify_decomposition`, `exchange`, `verify_symmetric_difference` | any n, O(n log n) |
| `lpmatrix` | `exists_matrix_making_tour_local`, `verify_witness` | n≤9 (practical 8) |
| `local` | `descend`, `ils`, `is_k_opt_local`, `neighbours_exhaustive`, `two_opt/or_opt/three_opt` (+O(1) gains) | 3-opt n≤150 |
| `enumerate` | `all_tours`, `tour_index`/`index_tour`, `all_local_optima`, `basin_sizes`, `random_instance` | n≤10 |
| `dual` | `one_tree`, `held_karp_bound`, `sensitivity`, `max_edge_on_path`, `certified_exclusion` | n≤5000; proofs n≤9 |
| `refdiff` | `diff_report` (EXT1-09) | O(2^trails) |

### Cross-cutting guarantees
* Determinism: every function is enumerative or seeded; tie rules stated per function.
* C and Python backends of `exact` agree bit-identically (value + canonical tour).
* §4 of `research/notes/tool-mathtools.md` documents the lpmatrix Σc=1 vs Lead's Σc≤1 rescaling.

### Known limits / warnings for consumers
1. `dual.certified_exclusion` is a **proof only for n≤9** (brute-forced). For larger n it returns
   reduced-cost *candidates*; the naive `rc > ub − LB` rule is UNSOUND (refuted by exhaustive check). Use `is_certified(n)`.
2. `local.descend(neighbour_lists=...)` is a heuristic scan, not exhaustive.
3. `enumerate.all_local_optima` on random Euclidean n=8 often yields ONE local optimum — a property of the
   instance family, not a general fact.
4. `lpmatrix` δ* is unit-sum-normalised; not comparable to raw edge weights. Always `verify_witness` before publishing.

### Not written (deferred, in priority order)
`geometry.py`, `stats.py`, `basin.py` (partial coverage exists in `enumerate.basin_sizes` / `descent_targets`).

### Reproduce
```
taskset -c 15 .venv/bin/python -m tsp.mathtools.selftest
taskset -c 15 .venv/bin/python -m tsp.mathtools.lpmatrix --n 5 6 --k 2 3 --metric --verify
taskset -c 15 .venv/bin/python -m tsp.mathtools.dual eil51 --iterations 300
```

## Round 3 — bounded offline refdiff (2026-12-02)

- **Status:** bounded instrument delivered. [AUD-V-004](../../audits/AUD-V-004-round-3-fusion-and-tool.md) passed the scoped proof, metric K5 and bounded controls; no universal toolkit or deployment claim.
- **Generation:** toolsmith / agent-14 → successor or V.
- **Last updated:** 2026-12-02 19:56 Asia/Shanghai.
- **Context trigger:** matched requested Round 3 block; recovery after interrupted session.

### Current mathematical problem

When does a two-parent overlay or a selected alternating edge-set partition
raise—or disconnect—the fixed-endpoint tour-to-tour cost bottleneck? Compare
only named graphs with identical `2≤|A\B|≤K` undirected move adjacency and
completed Hamiltonian states. A cap must not masquerade as disconnection.

### Established definitions and results

* [L-TOOL-001](../../lemmas/L-TOOL-001-scoped-minmax.md), proof-attempt / proof-sketch pending V:
  `B_G` is min of max cost including endpoints, excess relative to the higher
  endpoint. `B_all≤B_union≤B_P` under nested induced graphs. Overlay permits
  dropping common edges, unlike a fixed-partition XOR mask. `2^z` counts
  opposite-colour pairings, not necessarily distinct trail edge-set partitions.
* [X-TOOL-001](../../counterexamples/X-TOOL-001-support-is-not-global.md), proof-attempt / proof-sketch
  pending V. Metric `n=5`, 12 canonical tours: 70→71→69 global, 70→72→69 in
  the four-tour union, two-state partition disconnected (`K=2`). At `K=3`
  the jump is feasible in one arc. [Independent threshold check](../../../tsp/mathtools/tests/test_refdiff.py)
  against the [report](artifacts/round3-refdiff-metric5.json).
* [eil101 smoke](artifacts/round3-refdiff-eil101.json), single dev seed/trial
  only: distinct completed length-629 tours (`d=3`); exact union profile
  629→634→629 (three states), partition disconnected, global search capped.
  This gives `629≤B_all≤634`, no claim about the global minimum or solver quality.

### Unproven conjectures

None promoted. Test whether strict finite overlay inflation still occurs for
rounded Euclidean `n=5/6` costs; the named witness is only metric. No inference
that the blockage persists in the real LKH move graph.

### Exact position of current proof/derivation

The elementary arguments are complete as written for the named graphs: trace
opposite-colour pairings; balancing degrees gives 2-factors; keep exactly
Hamiltonian masks; prove enumeration coverage and monotone minmax relaxation.
The finite witness has a direct cost/distance table. V review and broad
implementation validation are still owed; no theorem status from green tests.

### Known counterexamples and failed methods

See the notebook's [Correction history](../../notes/tool-mathtools.md#correction-history-2026-12-02-tool-baseline-instrument-no-pre-existing-tool-id):
old test counted both tour directions and treated `2^z` as an edge-set count.
Balanced colour totals do not validate cyclic alternation. The n=9 composite
has two favourable but disconnected singleton arithmetic flips, and a feasible
joint +5 atomic arc only with sufficient exchange budget. A cost profile is
not a transcript through 2-factors, open paths, or LKH transient structures.

### Main mathematical obstacle

Exponential candidate enumeration (global `n≤8`, path cap 4096; structural
masks and compounds separately capped). An exact supported answer justifies an
upper bound, not equality with global. No reduced-cost or α heuristic has been
converted to a certificate.

### Next concrete mathematical questions

1. V: re-enumerate the 12 tours and audit cap/disconnect logic and the exact
   support candidate count. Confirm the two mask-3 singleton structures at n=6.
2. Independence check on all ordered pairs of one tie-heavy n=6 matrix. Compare
   threshold BFS and minimax heights; any asymmetric result is a falsifier.
3. Test small predeclared rounded Euclidean instances for strict scope inflation
   before proposing any statement or algorithm mechanism.

### Must-read files and knowledge IDs

[L-TOOL-001](../../lemmas/L-TOOL-001-scoped-minmax.md), [X-TOOL-001](../../counterexamples/X-TOOL-001-support-is-not-global.md),
[refdiff contract](../../../tsp/mathtools/README.md#refdiff--offline-comparison-of-completed-tours-ext1-09),
[AUD-V-001](../../audits/AUD-V-001-round-2-baseline.md) §A/E, and the [bounded
notebook entry](../../notes/tool-mathtools.md#7-2026-12-02-asiashanghai--round-3-bounded-offline-refdiff-recovery).
Compare MA's trail gain with opposite sign, MD's undirected 2-opt fixed-endpoint
heights with raw excess not a kick count, and ME's rooted 1-tree/LP claims only
with their own certified conventions (this block used no dual data).

### Running experiments and how to resume

None running. The synthetic CLI command and tests are listed in
[X-TOOL-001](../../counterexamples/X-TOOL-001-support-is-not-global.md#evidence). The optional dev
fixture requires the named LKH build; compare stdout to its compact report:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
taskset -c 15 .venv/bin/python -m tsp.mathtools.selftest
taskset -c 15 .venv/bin/python research/routes/TOOL/replay_eil101_refdiff.py
```

### Resource / coordination notes

CPU 15, thread vars 1. Started at `eea38e6`, parser and base tests inherited on
resume from `0ca96e3`; current `2026e75` compatibility only, no R4 paths edited.
No shared edits, staging or commits; no solver received the reference/optimum.
The [replay script](replay_eil101_refdiff.py) builds one ephemeral parameter file,
then performs the comparison only after the solver returns. No benchmark.

### Recommendation to successor

Hand the named graphs, witness, and proof to V; continue only with an independent
scope/cap check or the Euclidean falsifier. Do not broaden a restricted
bottleneck into a landscape or performance conclusion.
