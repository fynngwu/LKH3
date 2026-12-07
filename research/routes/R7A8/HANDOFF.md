# R7A8 — HANDOFF (route A8, applicability)

**State: instrument ready, first experiment NOT delivered.** The user capped
subagent concurrency at 3 and the Lead ordered a stop before any measurement
run. Everything below was produced by code that passes its own selftest; no
Round-7 mechanism yield number is claimed in this route.

## What exists and works (verified in this session)

| file | state |
|---|---|
| `tsp/routes/r7_a8/__init__.py` | done |
| `tsp/routes/r7_a8/scope.py` | done: `features`, `scope_table`, `predict`, `fit`, `classify`, `render_markdown`, `main`, `selftest`; CLI `--selftest`, `--table`, `--out`, `--per-csv`, `--max-instances` |
| `tsp/runs/r7_a8/selftest.log` | selftest transcript (45 PASS, 1 labelled FAIL, see §3) |
| `research/routes/R7A8/REPORT.md` | done |

## The exact command for the Lead to re-run at integration

```bash
cd /home/wufy/projects/LKH3
OMP_NUM_THREADS=1 taskset -c 9 .venv/bin/python -m tsp.routes.r7_a8.scope \
  --table 'tsp/runs/r7_a*/results/*.csv' \
  --out tsp/runs/r7_a8/results/scope_r7.md
```

Writes `tsp/runs/r7_a8/results/scope_r7.md` (report), `scope_rows.csv`
(one row per mechanism × class, with CI and verdict) and `scope_features.csv`
(instance → class). Self-check first:

```bash
OMP_NUM_THREADS=1 taskset -c 9 .venv/bin/python -m tsp.routes.r7_a8.scope --selftest
```

Exit status = number of failures (0 expected; see §3 for the one labelled
failure that is a power property, not a defect).

Harness-sweep mode (any sweep CSV with `solver,instance,budget,seed` and an
`initial_cost` column, e.g. future proxy tables):

```bash
OMP_NUM_THREADS=1 taskset -c 9 .venv/bin/python -m tsp.routes.r7_a8.scope \
  --table <sweep.csv> --per-csv --out <md>
```

## What the CLI did when probed (smoke test only, zero solver runs)

`tsp/runs/r7_a*/results/*.csv` at hand-off contained **one** CSV,
`tsp/runs/r7_a9/results/main.csv`, 37 rows, 3 instances, columns
`arm,instance,n,budget,seed,cost,cost_at_budget,verified,wall_s,m,frozen_frac,
log2_reduction,initial_cost,final_cost,stages,note`. Schema gaps it reported:

* **no `frag_source` column** — A9 encodes the fragment source inside `arm`
  (`amso_inc`, `amso_cons`, `amso_disp`, `amso_rand`, `lkh`), so A8 falls back
  to `variant:<arm>` and labels it as a *variant*, not a fragment source;
* `frozen_frac`, `log2_reduction`, `stages`, `cost`, `wall_s`, `note` present but
  not used;
* `lkh` rows have no `initial_cost` → no yield → reported as "no rows with a
  yield value" rather than silently counted as 0.

Output of that smoke test (saved: `tsp/runs/r7_a8/results/scope_smoke_r7.md`,
`scope_rows.csv`): every `variant:amso_*` cell is `0.00` over
**2 instances × 2 seeds (C0: eil101 n=101, r7_uniform_500_s42 n=500)** or
**1 instance × 2 seeds (C1: r7_uniform_1000_s42 n=1000)** → verdict **no data**
everywhere. No conclusion is drawn from it.

## What is UNVERIFIED

1. **No mechanism × class table was measured.** The first experiment in
   `BRIEF.md` is not run. The Lead must run the command above on the full
   Round-7 CSV set.
2. **Predictive power at realistic table size.** `predict()` is exercised by
   the selftest (signal on a 0.9/0.5/0.1/0.3 planted table with 18 instances,
   "no signal" on a null table of the same shape) but **not** on real data.
   Its sign test needs ≈ +45 percentage points of accuracy over the majority
   baseline (n ≈ 15–20); a 4-class planted table with 18 instances sits at ~+30
   and correctly returns "no signal". Do not expect `predict` to say "signal"
   on small Round-7 tables — that is the intended behaviour, not a bug.
3. **The class rule is a re-implementation of TABLE_ROUND6 §5, not the
   published one.** It agrees on 29/31 labels checked; the deliberate
   differences are listed in `REPORT.md` §2 and in selftest clause 2.
4. **The A8 statistic `align_axis_dev_frac` is not in the Round-6 registry**
   (44 features remain untouched, `tsp/features/` was not modified). It is
   computed inside `scope.py` from coordinates. On a near-perfect lattice with
   integer-rounding-quantised diagonals it reads 0 (selftest indep check 5) —
   known limitation, recorded in REPORT §4.
5. **Integer-bbox quantisation.** `dns_nn_mean_raw` is, for integer-coordinate
   instances, the NN distance in integer units *and* the normalised value; a
   threshold read off TABLE_ROUND6 at a non-integer "raw" value (eil101:
   0.01327 vs 0.013479, −1.5 %) is biased. `features()` sets `_n_quant_note`
   when this fires; the classifier does not depend on it.
6. **No proxy table from `tsp/runs/lkh/`** was built (`BRIEF.md` fallback):
   those cells are old harness runs with no `initial_cost`, hence no
   `improved` semantics; a proxy table would have needed a reinterpretation of
   the data that this route did not justify. `--per-csv` mode is the supported
   path for a proxy table if the Lead wants one.

## Failures encountered (all fixed, listed so they are not rediscovered)

* `extract.ctx_from_instance` normalises by the **bbox** diameter, so
  `medianNN/diameter` for integer coordinates can sit on `k/(2·bbox)`
  (`eil101` 0.013270 vs 0.013479; `pr1002` 0.018965 vs 0.019012). Diagnostic
  only here.
* `align_axis_purity` scores a 45°-rotated 33×33 lattice at 44.7 (max 72) and
  cannot distinguish a perfect lattice from an isotropic set with all NN
  distances equal (both give purity 72, `dns_nn_cv` 0 — `ts225`). The A8
  classifier uses `align_axis_dev_frac` (> 0.5 ⇒ lattice-aligned) instead.
* `align_axis_purity_max` (rotation-invariant purity, the fix TAXONOMY §4.1
  suggests) was implemented and **rejected** as a classifier input: it relabels
  `ts225` (C2→C0) and `m5k` (C3→C0) and still gives `pcb3038` 13.3, and it is
  not what the published labels were computed with.
* A nested search over rotation angles for an "invariant purity" was tried and
  removed: it produced round-number separations that looked too clean to
  trust (0.010 vs 0.167) — reported as a rejected approach, not a result.
* `cell_stats` divided by zero on an all-zero rate cell; the clustered
  percentile interval degenerates at n_inst ≤ 6 and was replaced as a *lower*
  bound by a Wilson bound on 1-in-(n_sig+1) successes (conservative; see
  `REPORT.md` §3).

## Rules honoured

No solver run (0 CPU-min of solver time used); no BKS or optimal tour entered
anything except the eil51 independent length check (a reference tour used as a
research instrument, never as solver input); writes only under
`tsp/routes/r7_a8/`, `tsp/runs/r7_a8/`, `research/routes/R7A8/`; `tsp/features/`,
`tsp/harness.py` and other routes untouched; no record ID minted (E7-A8-001
would have required the missing measurement — **reported to the Lead rather
than manufactured**).
