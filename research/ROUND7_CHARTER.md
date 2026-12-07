# Round 7 charter — Phase 2 opens: AMSO prototypes A–D and the fragment-source axis

**Round 7.** Lead: root agent. Opened 2026-12-07. Base commit `b1b3a28`.
Read with: `RESEARCH_STATE_ROUND7.md` (live state), `domains/PRIOR_COVERAGE.md`
(closed lines), `INDEX-ROUND6.md` (what Round 6 grounded and killed), and your
own `research/routes/R7<route>/BRIEF.md`.

This round is the first that owes **runnable code and measured results**, not a
knowledge map. Every route ships an instrument and a table of numbers from this
host, or it ships a measured negative.

---

## 1. The programme state this round inherits

1. Rounds 1–5 did **not** beat LKH-3.0.6 at equal budget (0-for-5). Round 6 mined
   12 other fields and grounded 9 live mechanisms but **no** merge/coarse/
   compress/restart mechanism.
2. Four results bear directly on this round's hypothesis, and are **not**
   re-litigated here:
   * **R2** (`research/notes/r2-block-lns.md`): exact Held–Karp re-optimisation
     of contiguous windows (m = 10…18) on converged LKH tours; 9,571 windows
     evaluated, **0 ppm** gain.
   * **E5-A5-001**: a coarse re-ordering never improved a 2-opt optimum, 0/17.
   * **E5-A8-003**: multilevel coarsening, as previously formulated, is exact
     containment in the fixed objective.
   * **E5-A8-002**: progressive split as a tour operator: closed.
3. Therefore: *"cut an incumbent into contiguous fragments, solve the fragment
   order exactly, expand"* is **already measured and yields exactly zero**, and
   there is a one-line proof of why — see §3.1. Re-running it as if it were new
   is forbidden.

## 2. What Round 7 asks instead

The user's hypothesis is that a high-quality tour contains stable local
structures which can be *compressed* into path fragments with explicit boundary
states, that the coarse problem is much smaller, and that mature algorithms can
jointly optimise it. The mechanism is worth building; the question that decides
it is **which fragments**.

> **Round-7 question.** Compression is exact w.r.t. the frozen internal paths
> (§3.1), so the fragment system defines a *class* of tours. Which fragment
> **source** defines a class that contains a tour cheaper than what the budget
> would otherwise find — and at what compression ratio?

Fragment sources (the experimental axis of this round):

| tag | source | prior status |
|---|---|---|
| `inc` | contiguous cuts of one incumbent tour | **closed: 0 ppm** (R2, E5-A5-001). Run once as a calibration arm, never as a hope |
| `cons` | consensus sub-paths over K independent solutions | untested (A3) |
| `disp` | locally-optimal path sets that are *not* contiguous in the incumbent | untested |
| `part` | geometric/spectral partition blocks | partition *selection* open (E5-AUX-001); block reordering closed |
| `rand` | random balanced fragmentation (size-matched control) | control only |

A result of the form "`inc` = 0 ppm, `cons` = x ppm with CI" is a **success for
this round** whatever x is, because it prices the mechanism. A single favourable
cell is not.

## 3. The mathematics this round must state once and correctly

### 3.1 Exactness of reversible compression

Let a fragment system `F = {F_1..F_m}` partition `V`, each `F_i` an ordered node
sequence with ports `(head_i, tail_i)`, internal cost `int(F_i)`. An arrangement
`(π, o)` with `π` a cyclic order and `o ∈ {±1}^m` expands to

    E(π,o) = F_{π_1}(o_π1) · F_{π_2}(o_π2) · … · F_{π_m}(o_πm)   (closed cycle)

and

    c(E(π,o)) = Σ_i int(F_i) + Σ_k d(tail_{π_k}, head_{π_{k+1}}).        (★)

This identity is implemented twice in `tsp/routes/r7_common/tourlib.py`
(`arrangement_cost_identity` and `arrangement_cost`), and checked against
`Instance.tour_length` in `tourlib.selftest()`.

**Corollary (the R2 explanation).** If `F` is cut from a tour `T`, then `T`'s own
order and orientation is feasible, so the fragment-system optimum is `≤ c(T)`.
A Prototype-B run on `inc` fragments can only win if a *strictly better*
arrangement exists, and A5 must report the fraction of instances where it does.

**Corollary (the only two loss channels).** Compressing loses nothing; the
losses are (i) the *supernode relaxation* — collapsing each fragment to one node
with `w(i,j) = min_{o_i,o_j} conn` drops orientation consistency, giving a
**lower bound** on the fragment-system optimum; and (ii) any heuristic used when
`m` exceeds the exact-DP ceiling. Both must be measured, not assumed: the
`orientation-consistency gap` (relaxation vs. exact at `m ≤ 16`) is A1/A5's
first deliverable.

### 3.2 Search-space accounting

`log2` of the arrangement space is `log2((m-1)!/2) + m·log2(2)`; the fraction of
the original tour space is `log2((m-1)!·2^m / 2) / log2((n-1)!/2)`. Report this
ratio, the fragment-size histogram, and the fraction of *frozen* tour length
(`Σ int / c(T)`) for every compression, because those three numbers are what a
reader needs to judge a compression claim.

## 4. Interface contract v1 (binding)

Shared foundation, **Lead-owned, read-only for routes**:
`tsp/routes/r7_common/tourlib.py` — `load_instance`, `small_instance`, `dmat`,
`Fragment`, `check_system`, `internal_costs`, `conn_matrix`, `expand`,
`arrangement_cost`, `arrangement_cost_identity`, `arrangement_is_valid`,
`arrangement_of_tour`, `canonical`, `edges_of`, `path_edges`, `selftest`.
Run it yourself before you start: `.venv/bin/python -m tsp.routes.r7_common.tourlib --selftest`.

Every route exposes these public callables (exact names; A9 imports them):

| route | module | public API |
|---|---|---|
| A1 | `r7_a1/compress.py` | `cut_contiguous(tour, sizes)`, `cut_frozen(tour, frozen_edges)`, `supernode_matrix(inst, frags)`, `write_coarse(inst, frags, path)`, `roundtrip_check(inst, tour, frags)`, `compress_stats(inst, frags, tour)` |
| A2 | `r7_a2/multiscale.py` | `hierarchy(inst, tour, levels, sizes)`, `vcycle(inst, tour, cfg)`, `contraction_stats(inst, frags, tour)` |
| A3 | `r7_a3/consensus.py` | `consensus_edges(tours, min_frac)`, `consensus_paths(tours, min_frac)`, `fragment_system(inst, tours, min_frac)`, `disagreement(inst, tours)`, `coverage(tours, frags, ref_tour)` |
| A4 | `r7_a4/recombine.py` | `gpx2(a, b, D)`, `multi_parent(tours, D, k)`, `eax_tour(inst, tour_in, budget)` |
| A5 | `r7_a5/segdp.py` | `solve_exact(inst, frags, time_limit=None)`, `solve_bruteforce(inst, frags)`, `solve_relax(inst, frags, repair="greedy")`, `complexity_table()` |
| A6 | `r7_a6/separators.py` | `exact_optimum(inst)` (n ≤ 14), `separator_profile(inst, tour)`, `boundary_dp(inst, sep, frags)` |
| A7 | `r7_a7/nogood.py` | `template_clauses(inst, tour, theta)`, `learn(inst, tours, theta)`, `propagate(inst, clauses, ub)` |
| A8 | `r7_a8/scope.py` | `features(inst)`, `scope_table(csv_path)`, `predict(feats, mechanism)` |
| A9 | `r7_a9/amso.py` | `run_instance(name, budget, seed, cfg) -> dict`, `RESULT_SCHEMA`, `main(argv)` |
| A10 | `r7_a10/{verify.py,bench.py,audit.py}` | `verify_run_dir(p)`, `compare(dirs, a, b)`, `audit()` |

Result dict schema (A9 produces, A10 checks, A8 consumes):

```python
{"instance": str, "n": int, "budget": float, "seed": int, "mode": str,
 "frag_source": str, "m": int, "frozen_frac": float, "log2_reduction": float,
 "initial_cost": int|None, "final_cost": int|None, "improved": bool,
 "cost_at_budget": int|None, "verified": bool, "wall_s": float,
 "stages": [{"name": str, "t_s": float, "cost": int|None}],
 "rounds": int, "dp_nodes": int, "config": dict}
```

## 5. File ownership (no two routes write the same file)

| route | may write |
|---|---|
| Lead | `research/ROUND7_CHARTER.md`, `RESEARCH_STATE_ROUND7.md`, `INDEX-ROUND7.md`, `reports/round7-*`, `tsp/routes/r7_common/**`, `tests/test_r7_*` |
| A1…A10 | `tsp/routes/r7_a<N>/**`, `tsp/runs/r7_a<N>/**`, `research/routes/R7A<N>/**`, and records `research/{definitions,empirical-findings,counterexamples,algorithms,lemmas}/R7-…` prefixed `R7A<N>` |

Record IDs: `D7-A<N>-NNN` definition, `L7-…` lemma, `T7-…` theorem,
`E7-…` empirical finding, `X7-…` counterexample/negative, `ALG7-…` algorithm.
Never reuse an ID; `ls research/*/R7*` before minting one.

## 6. Experiment rules (non-negotiable)

1. **Official TSPLIB distances** via `tsp.harness`; never re-implement.
2. Splits: `dev` = eil101, u1k, c1k, g1k, pr1002 (+ synthetic n = 8…20 for
   exactness); `val` = att532, vm1084, m5k; `test` = u10k, c10k, brd14051 is
   **frozen** — no tuning, no report this round.
3. **No BKS/optimal tour ever enters a solver.** Published optima may only be
   used to *label* a gap in a report table (`E-MC` style), never as input.
4. Fixed seeds `{1, 2, 3}` unless a scale argument says otherwise; record them.
   `OMP_NUM_THREADS=1`, `taskset -c <core>`, one fresh process per cell.
5. All preprocessing, initial-solution, compression and decompression time is
   inside the budget. Report end-to-end wall time.
6. Every tour passes `harness.check_tour` (permutation + independent length).
   A number without verification is not a result.
7. **Ablation is mandatory**: the same pipeline with the mechanism replaced by
   the size-matched control (`rand` fragment source, or DP replaced by the
   identity arrangement).
8. Report every cell you ran, wins and losses. `dev` numbers are development,
   not claims; state that.
9. Host is loaded (load 1.5–13, 1–3 GB free RAM). Single-process cells only;
   no more than 2 concurrent solver processes per route; `n ≤ 1200` unless the
   brief says otherwise.

## 7. Per-route briefs and the two waves

Wave 1: A1, A2, A3, A4, A5, A6, A7, A8. Wave 2: A9, A10 (they consume wave-1
modules; A10 also audits wave 1). Each route's `BRIEF.md` fixes its deliverable,
its first experiment, and its kill criterion.

## 8. Deliverable per route (checklist a route must satisfy to be complete)

1. `tsp/routes/r7_a<N>/` module, importable, with `--selftest` that checks it
   against an **independent** quantity (brute force, harness, or a closed form).
2. `tsp/runs/r7_a<N>/results/*.md` — the measured table(s) with the exact
   command that regenerates them.
3. One knowledge record (`E7-`, `X7-`, or `ALG7-`) with `Status`, `Review:
   unreviewed`, `Dependencies`, and an explicit **falsified/confirmed** verdict
   scoped to the instances measured.
4. `research/routes/R7A<N>/REPORT.md` (≤ 150 lines) and `HANDOFF.md` (what the
   next block must know, including what failed).
5. `git status` clean for its own scope; no edits outside its ownership row.

## 9. Failure protocol

* If your instrument cannot be made to pass its selftest against an independent
  quantity, **stop and write `HANDOFF.md` with the failing command** — do not
  report numbers from it.
* If a prior record already closes your mechanism, say so with the ID, and
  deliver the cheapest probe that extends it to the new scale; that is a valid
  route completion.
* Write every file when it is finished, not at the end of the block. Three
  routes died at startup in Round 6 and lost everything.
