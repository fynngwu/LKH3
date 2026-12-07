# R7A1 REPORT — Reversible path compression (Prototype A)

**Status:** complete. Instrument passes (0 failures, 20 tours × 3 instances ×
5 fragment sizes). Two records: `D7-A1-001`, `E7-A1-001`.
**Owner note:** the route subagent wrote `compress.py` and died at the context
limit before its records; the Lead fixed one defect, re-ran the selftest and the
table, and wrote the records.

## What the route delivered

`tsp/routes/r7_a1/compress.py`: `cut_contiguous`, `cut_frozen`, `supernode_matrix`,
`orientation_gap`, `write_coarse` (EXPLICIT TSPLIB instance for LKH),
`roundtrip_check`, `compress_stats`, `compress_table` + a `--selftest`.

The identity (★) of D7-A1-001 is checked three ways in the selftest: the
compression algebra, the explicit expansion, and `Instance.tour_length`; plus the
relaxation lower bound, the port-multiplicity count, and a re-parse of the coarse
instance by `harness.parse_tsplib`.

## Defect found and fixed (Lead)

`roundtrip_check`'s single-fragment branch required `len(cut_edges) == 1`, which no
single-fragment system can satisfy (a one-fragment system has no cut edge). 20 of
the selftest's cells (every `m = 1` case) failed; corrected to `== 0`, after which
the selftest is green. This is the kind of defect the route's own independent
checks were written to find, and they did.

## Numbers

See `E7-A1-001`: frozen length fraction 0.71 (k=4) → 0.98 (k=64) at n=101…1000,
arrangement-space reduction 414–8462 bits, and `orientation_gap = 0` on the
incumbent's own order in all 15 cells.

## What this route does *not* claim

That compression improves anything. `E7-A5-001` measures the class and finds no
cheaper tour in 45/45 cells.
