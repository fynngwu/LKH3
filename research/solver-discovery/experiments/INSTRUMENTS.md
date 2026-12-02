# Shared Round-4 instruments — compute, builds, waypoints

Written by the Lead at dispatch (2026-12-02). Agents must not duplicate these
infrastructure facts; ask the Lead to extend them.

## 1. Patched LKH for trials-traces / mechanism toggles

The stock binary prints one `* trial: cost` line per *improvement*
(`TRACE_LEVEL=1`, `FindTour.c:99-103`). Round-4 needs per-trial records, kicks,
move counts and AB-toggles. **Standard build command** (copy, never modify the
reference tree):

```bash
cp -r vendor/lkh3-official vendor/builds/r4-src
cd vendor/builds/r4-src && make clean && make
# binary: vendor/builds/r4-src/LKH   (record `sha256sum` in every manifest)
```

Patch conventions (Lead will provide `vendor/builds/r4-src` in the first
hours; until it exists, work on copies under `tsp/routes/r4_<route>/src`):
- New output goes to **stderr** or to files named by a new parameter, never to
  stdout between `T` lines, so `tsp/harness.py` anytime parsing is unaffected.
- Any mechanism toggle is a new parameter (`R4_*`) whose default disables the
  mechanism, and the disabled build must be *behaviourally identical* to the
  reference: same best tour on a 5-instance × 2-seed check (EV gate).
- VRP/other problem types that Round 4 does not test must still compile and pass
  a smoke test; do not delete existing code paths.

## 2. Measurement discipline on this host

- 24 cores, ~1–3 GB free RAM, shared with a VM and other agents; load 1.5–8.
  `uptime` is recorded in every benchmark meta file.
- Timing benchmarks: one process, `taskset -c <core>`, serial, A/B/A/B
  interleaved, same seed set. Never benchmark while your own training or sweeps
  run.
- Anywhere a route measures a *ratio* of times (`time-to-quality`), it must also
  report the absolute times and the load.

## 3. Instance access

- TSPLIB: `data/raw/tsplib/instances/<name>.tsp`, `parse_tsplib` in
  `tsp/harness.py` handles all Round-4 formats (EUC_2D, CEIL_2D, ATT, GEO,
  EXPLICIT).
- Reference tours (offline research only): `data/raw/tsplib/tours/<name>.tour`
  — 22 present (a280, ali535, att48, att532, bayg29, bays29, berlin52, bier127,
  brazil58, brg180, burma14, ch128?/ch130, ch150, d1291, d18512, eil101, eil51,
  fnl4461, gr96, pa561, pla85900, pr1002). For dev/val instances without a tour,
  an LKH run with a long budget gives a near-optimal reference — **labelled as
  such**, and only for offline feature/label studies, never for evaluation.

## 4. Python environment

`.venv/bin/python` with numpy, networkx, xgboost 3.4.1, shap 0.54.1,
scikit-learn 1.9.1. Example:

```python
import xgboost as xgb, shap
```

Large training jobs (> 2 min) go to the Lead's queue.

## 5. Known harness caveats (do not "fix" silently; report to Lead)

- `run_eax` accepts the final cost as `cost_at_budget` when the process respected
  the budget and no timed event was seen — not a true anytime value. Flagged in
  the Round-3 gates; EV must audit before any EAX comparison is published.
- `run_lkh` kills at `budget + max(2, 0.3·budget)`; LKH writes `best.tour` after
  every improvement, so `final_cost` can include post-budget improvements if the
  overshoot is large. Use `cost_at_budget` from the timestamped trace for claims.

## 6. Ready-made instrument: instrumented LKH (Lead-built, 2026-12-02 17:45)

`vendor/builds/r4-src/LKH` (sha256 `cb9f62d1e8c0db…`) is the reference tree plus
patch [0001-r4-instrumentation.diff](patches/0001-r4-instrumentation.diff),
which adds three default-off parameters:

| parameter | effect |
|---|---|
| `R4_TRIAL_FILE = path` | CSV, one row per completed trial: `trial,time_s,cost,penalty,improved,prec`. `cost` is LKH's raw internal cost (the same number `StatusReport` prints), `improved` is 1 when the trial beat the previous best. |
| `R4_CAND_FILE = path` | reserved (candidate-list dump); not yet implemented — ask the Lead if you need it |
| `R4_TRIAL_TOURS = 1` | reserved; not yet implemented |

Identity evidence: with `MAX_TRIALS` fixed and no time limit, the instrumented
build reproduces the reference build's tour **exactly** on pr1002 seed 7
(`mx_lkh3-official.tour` vs `mx_r4-src.tour`, 259051, same vertex order) and on
pr1002 seed 1 with `TIME_LIMIT` (259045). Time-limited runs are *not* bit-stable
across builds because the number of trials depends on machine speed; compare
costs, not trial counts, when a TIME_LIMIT is used.

Driver: `research/solver-discovery/experiments/run_trials.py`
(per-cell `run.par`, `trials.csv`, `solver.log`, `tour.tsp`, `meta.json` with
binary digest, load average, verified cost).

Rebuild after editing: `cd vendor/builds/r4-src/SRC && make` (2 s), then
re-export the diff against `vendor/lkh3-official/SRC`. **Never edit
`vendor/lkh3-official`.** If you need your own experimental patch, copy
`vendor/builds/r4-src` to `vendor/builds/r4-<route>` and export your diff to
`research/solver-discovery/experiments/patches/`.
