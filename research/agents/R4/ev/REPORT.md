# R4-EV — Evaluation & adversarial review lab notebook

Route: EV (Round 4). Opened 2026-12-02 17:37 Asia/Shanghai. Charter:
`research/RESEARCH_PROMPT_ROUND4.md` (§5, §6), `AGENTS.md`,
`research/algorithm_eval_protocol.md`, `research/solver-discovery/evaluation/README.md`.

## 0. Question of this block

Build the measurement layer that every Round-4 solver claim is held to, and
establish the baseline record. Not tuning any algorithm.

## 1. Pre-registered plan (written before running anything heavy)

| # | Task | Artifact | Falsification / "done" test |
|---|------|----------|-----------------------------|
| T1 | Verify reference data: parse 111 TSPLIB instances; recompute the 22 reference tours vs `published_optima.json`; list the missing ones; generate the 8 `*_r4_*` instances | `research/agents/R4/ev/data/reference_audit.json`, `generated_ledger.json` | Any reference tour whose recomputed length ≠ published optimum is an integrity alarm (report, do not "fix"). |
| T2 | `tsp/routes/r4_ev/bench.py` measurement driver | code | Must refuse to publish a row lacking `meta.json` + a tour that passes the independent verifier. |
| T3 | Baseline record: reference LKH on the dev suite, primary budgets, seeds 1–3, serial, `taskset`-pinned | `research/agents/R4/ev/data/baseline_dev.jsonl` + markdown | Total wall time < ~40 min; drop to 2 seeds if load ≥ 4 and record the reduction. |
| T4 | `tsp/routes/r4_ev/verify.py` independent verifier (+ selftest: 22 reference tours, ≥2 corrupted tours) | code + `data/verify_selftest.json` | Selftest must catch both corruptions and pass all 22 references. |
| T5 | HANDOFF.md in charter format; append measured facts to `research/solver-discovery/evaluation/README.md` | docs | — |

## 2. Commands run

(appended as executed)

## 3. Results

## 4. Vetoes and integrity findings

## 5. Open / next

### 2026-12-02, block 1 (commands + results, in order)

1. `cat research/solver-discovery/evaluation/README.md; cat suites.json; cat INSTRUMENTS.md` —
   read. Note: README §2.1 says the reference baseline is "default parameters
   (`RUNS=1 SEED=s TIME_LIMIT=T TRACE_LEVEL=1`)"; the *implemented* meaning of
   TIME_LIMIT is checked against source below.
2. `.venv/bin/python tsp/routes/r4_ev/verify.py selftest` → first run exit 1:
   21/22 exact, `d18512` = 645244 vs published 645238 (+6). This is the
   documented state of `data/raw/tsplib/README.md` (published d18512 tour is
   not optimal), not a verifier defect; I separated "feasible" from "equals
   published" in the summary. **PASS** after the fix (research/agents/R4/ev/data/verify_selftest.json).
   4 deliberate corruptions detected: duplicate node, missing node,
   out-of-range node, and a permutation-valid but cost-inflated (reversed-half,
   279818 vs 259045) tour.
3. Cross-implementation distance check (31 820 random node pairs over all 111
   instances, harness `distances()` vs verifier `dist()`): **0 mismatches**.
   [EMPIRICAL] Both implementations agree on EUC_2D/CEIL_2D/ATT/GEO/EXPLICIT
   (all 6 EXPLICIT formats present in the library are exercised by tours/lengths).
4. `.venv/bin/python tsp/routes/r4_ev/audit_reference.py` →
   `data/reference_audit.json` + `data/generated_ledger.json`.
   * 111/111 instances parse, 0 errors; by type EUC_2D 78, GEO 10, EXPLICIT 17,
     CEIL_2D 4, ATT 2. Every instance has a published optimum.
   * 22/22 reference tours are feasible permutations; 21 match the published
     optimum exactly, `d18512` is +6 (expected, documented).
   * **89** instances have no reference tour (task statement said 92; 111−22 = 89
     — correcting the task statement, [PROVEN] by counting the files).
   * 8 generated instances written to `tsp/instances/generated/` (git-ignored),
     each regenerable from its seed (`regen_consistent: true`), ledger with
     sha256 in `data/generated_ledger.json`.
5. `tsp/routes/r4_ev/bench.py gate --solver ref=.../lkh_ref.json --core 20` →
   binary digest `a9a2d03c…`, smoke run on pr1002 (2 s) verifies (259045).
6. `bench.py run --split dev --budgets 2,10 --instances u_r4_dev1,d1291 --seeds 1,2`
   (smoke at load ≈ 6.8) → found that with *bare* TIME_LIMIT + wall kill, LKH on
   u_r4_dev1 at B=2 s is killed at 3.3 s inside preprocessing and writes **no tour** ⇒
   DNF. Source check: `vendor/lkh3-official/SRC/LKHmain.c:20` sets StartTime at
   process start, `FindTour.c:52` and `LKHmain.c:73` compare `GetTime()-StartTime`
   with TimeLimit, `LKHmain.c:73` breaks *between* runs. So LKH's own
   TIME_LIMIT *includes* preprocessing, while `harness._spawn` cuts at B+grace.
   Decision (recorded, applies to all arms equally): the baseline spec sets
   LKH TIME_LIMIT = B, giving every run at least one completed orbit and
   bounding per-run work; the external wall kill (B + 30 %) stays as a safety net.
   `cpu_limit=false` in a spec reproduces the bare configuration for control runs.
   This makes the DNF genuinely about LKH, not about the harness.

### Lead message 2026-12-02 17:59 — actions taken

Three requests; position and what I did:

**(1) DNF below preprocessing time — accepted and already mechanised, with one
correction.** My driver classifies every DNF as `DNF_preprocessing` (LKH logged
"Preprocessing time" arrival > B, i.e. no search could have started),
`DNF` + returncode −9 (externally killed), or `DNF` + rc 0 with no events
(no timed event inside B, e.g. killed first orbit whose trial file never
existed). The Peak baseline already shows preprocessing DNFs at B=2 s for
d1655, u_r4_dev1, c_r4_dev1, g_r4_dev1 and pr2392 (killed inside first orbit).
*Correction to the Lead's note:* LKH's own TIME_LIMIT is measured from
**process start** (`LKHmain.c:20 StartTime = GetTime();`), not from the start of
the trial loop, so TIMELIMIT=1 s already "counts" preprocessing. What does not
count is a **run in progress**, which is never interrupted (`FindTour.c:52`
only gates the next trial) — that is why the wall kill can land inside the first
orbit and no tour is written. Ascent is not interruptible either
(`LKHmain.c:46`). So the cliff is "budget < preprocessing + one full orbit".

**(2) CANDIDATE_SET_TYPE as a baseline dimension — accepted**, with a
qualification to carry into the record: it is a *parameter*, hence a baseline
family member, **not** a candidate mechanism; and because the Lead's own probe
is dev-only and not interleaved, I treat it as HYPOTHESIS until the interleaved
grid below is in. Baseline family now measured (instrumented build
`vendor/builds/r4-src`, `R4_TRIAL_FILE`, digest recorded per run):
`ref` (ALPHA), `ref_quad` (QUADRANT), `ref_delaunay` (DELAUNAY), `ref_nn`
(NEAREST_NEIGHBOUR, control for "cheap no-ascent construction"). The rule
"a candidate using candidate-ordering machinery must beat the **best**
baseline on the cell, not `ref`" is adopted and written into the eval README.

**(3) suites.json** — amended by appending a `policy_round4_amendments` block
(Lead's original text untouched): `minimum_meaningful_budget = 3 × measured
preprocessing` per instance, `time_to_first_tour` as a required per-run metric,
and the "beat the best baseline" rule.

Deviation on the driver: the Lead asks for interleaving "ALPHA, QUADRANT,
DELAUNAY in rotation"; with 4 arms the rotation is ref, quad, delaunay, nn per
cell, seed-major, so every arm sees the same host conditions.
