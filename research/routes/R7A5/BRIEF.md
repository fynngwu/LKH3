# R7A5 — Exact fragment order + orientation by DP (Prototype B)

Read `research/ROUND7_CHARTER.md` (§1, §2, §3, §4, §6). Foundation:
`tsp/routes/r7_common/tourlib.py`. Path: `tsp/routes/r7_a5/`.

This is the round's load-bearing instrument. It must be correct before it is fast.

## Deliverable (code)
`tsp/routes/r7_a5/segdp.py` with `--selftest`:

```python
solve_exact(inst, frags, time_limit=None) -> dict   # cost, order, orient, dp_nodes, dp_transitions, ms
solve_bruteforce(inst, frags) -> dict               # m! * 2^m, m <= 8 only
solve_relax(inst, frags, repair="greedy") -> dict   # supernode TSP (exact at m<=10 by brute force) + repair
complexity_table() -> list[dict]                    # measured ms for m = 4,6,8,10,12,14,16
```
DP: state `(mask, last fragment, last orientation)`, value = min path cost from a
fixed start fragment; close the cycle at the end. `O(m^2 2^m)` states×transitions.
Must handle m up to **16** within a few seconds and 16 GB-free-safe memory
(`numpy int64 (2^16 * 16 * 2)` = 16 MB — fine; guard m > 18 with a clear error).

Selftest (independent): for m = 3…8 on 30 random systems from three instances,
`solve_exact` == `solve_bruteforce` (all m!·2^m arrangements), and the returned
arrangement passes `tourlib.arrangement_is_valid`; `solve_relax`'s value ≤ exact
(relaxation lower bound). Print the comparison count.

## First experiment (the decisive one for the round)
For each of eil101, u1k, c1k, pr1002: LKH tour at 10 s seed 1. Cut into
**`inc`** fragments of target size 4, 8, 16, 32 → m fragments (cap m at 16 by
choosing size = n/16). Report: gain over the incumbent in ppm and absolute,
where the gain is the exact fragment-system optimum minus incumbent cost, plus
`m`, `dp_ms`, and whether the DP's optimum differs from the incumbent's own
arrangement. **Prediction: 0 or negative on `inc` — that is the R2/E5 mechanism
and the calibration arm.** Then the arms that matter:
`rand` (size-matched random fragment system from the same tour — the ablation),
and `disp` if you can build it (fragments = chains of the incumbent that are
locally optimal, re-cut by *breaking* the tour at its 4 longest edges and taking
the resulting blocks — this is not the same class as `inc`). Report all arms.
Tables → `tsp/runs/r7_a5/results/` with the regenerating command.

## Records
`research/algorithms/R7A5-001-segment-dp.md` (ALG7-A5-001) + `E7-A5-001`
(yield by fragment source). If `inc` is 0 ppm and `rand`/`disp` are also ≤ 0,
mint `X7-A5-001` (the negative, with the mechanism named).

## Kill criterion
If `solve_exact` disagrees with brute force at any m ≤ 8, fix the DP before any
real-instance number is reported.
