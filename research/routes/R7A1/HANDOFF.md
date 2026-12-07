# R7A1 HANDOFF

## State
Complete. `tsp/routes/r7_a1/compress.py` (selftest green), records `D7-A1-001`
and `E7-A1-001`, table at `tsp/runs/r7_a1/results/compress_table.md`.

## Reproduce
```
.venv/bin/python -m tsp.routes.r7_a1.compress --selftest
OMP_NUM_THREADS=1 taskset -c 2 .venv/bin/python -m tsp.routes.r7_a1.compress --table
```

## For the next block
* `write_coarse` produces an EXPLICIT matrix instance for the supernode
  relaxation. It was written and re-parsed but **never handed to LKH** — the one
  cheap experiment left is "LKH on the coarse instance + expand + polish", which
  is the `m > 16` path of ALG7-A9-001 and was not measured.
* `orientation_gap` is measured only on the incumbent's own order. On *other*
  orders the orientation coupling can be nonzero; nobody has measured the
  distribution.
* `cut_frozen` is the primitive E7-A3-001 needed; it takes an edge set, so any
  freeze rule (consensus, certified exclusion, feature lock) can reuse it.
