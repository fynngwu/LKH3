# R7A9 HANDOFF

## State
Complete: `amso.py` (selftest 0 failures), `run_main.py`, `analyze.py`,
`dp_ceiling.py`, `consensus_census.py`; results in `tsp/runs/r7_a9/results/`
(`main.csv`, `main_table.md`, `dp_ceiling.md`, `positive_control.txt`,
`dp_complexity.txt`, `consensus_census.md`).

## Reproduce the whole chain
```
.venv/bin/python -m tsp.routes.r7_common.tourlib --selftest
.venv/bin/python -m tsp.routes.r7_common.reference --selftest
.venv/bin/python -m tsp.routes.r7_a1.compress --selftest
.venv/bin/python -m tsp.routes.r7_a9.amso --selftest
OMP_NUM_THREADS=1 taskset -c 18 .venv/bin/python -m tsp.routes.r7_a9.dp_ceiling
OMP_NUM_THREADS=1 taskset -c 17 .venv/bin/python tsp/runs/r7_a9/run_main.py
.venv/bin/python -m tsp.routes.r7_a9.analyze
```

## Exact next steps (in order)
1. **Kick + exact-DP repair at scale.** `double bridge → cut at k longest edges
   (k = 4…8) → exact DP → accept if better`, iterated inside a budget, against
   LKH at the same budget, on n = 1000–5000. The positive control says this
   operator *works*; nobody has measured whether it beats LKH's own kick +
   local search. This is the highest-value unmeasured cell of the round.
2. **The `m > 16` path.** `write_coarse` + LKH on the coarse instance + expand +
   polish, at n = 5000–20000 where `m = 16` fragments of ~1000 nodes each is a
   genuinely small problem. Memory is the binding constraint (1–3 GB free).
3. **Fix `tsp/routes/r7_a5/segdp.py`'s reconstruction** (see its REPORT) and
   re-run its selftest; do not quote it before then.
4. If a consensus arm is retried, charge the ensemble explicitly and report DNFs
   as DNFs — `run_main.py` already does.
