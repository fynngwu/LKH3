# E7-A1-001 — Compression accounting: what a fragment system freezes, and how many bits it removes

- **Type:** Empirical Finding
- **Route:** R7A1
- **Owner:** route A1 (Lead-reproduced)
- **Date:** 2026-12-07
- **Status:** numerically-supported (15 cells, one seed, dev instances)
- **Strength:** numerical
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** D7-A1-001

## Statement

For an LKH-3.0.6 tour at `TIME_LIMIT = 10 s`, seed 1, cut into contiguous
fragments of target size `k`, the **frozen fraction** `Σ int(F_i)/c(T)` and the
**arrangement-space reduction** `log2((n−1)!/2) − log2((m−1)!·2^m/2)` are:

| instance | n | k | m | n/m | c(T) | frozen_frac | log2 reduction | orientation gap of T's own order |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| eil101 | 101 | 4 | 26 | 3.9 | 629 | 0.7107 | 414.1 | 0 |
| eil101 | 101 | 8 | 13 | 7.8 | 629 | 0.8680 | 481.9 | 0 |
| eil101 | 101 | 16 | 7 | 14.4 | 629 | 0.9221 | 507.3 | 0 |
| eil101 | 101 | 32 | 4 | 25.3 | 629 | 0.9459 | 517.2 | 0 |
| eil101 | 101 | 64 | 2 | 50.5 | 629 | 0.9793 | 521.8 | 0 |
| u1k | 1000 | 4 | 250 | 4.0 | 2 282 108 | 0.7625 | 6640.3 | 0 |
| u1k | 1000 | 8 | 125 | 8.0 | 2 282 108 | 0.8823 | 7705.2 | 0 |
| u1k | 1000 | 16 | 63 | 15.9 | 2 282 108 | 0.9389 | 8171.4 | 0 |
| u1k | 1000 | 32 | 32 | 31.3 | 2 282 108 | 0.9694 | 8373.8 | 0 |
| u1k | 1000 | 64 | 16 | 62.5 | 2 282 108 | 0.9822 | 8462.2 | 0 |
| c1k | 1000 | 4 | 250 | 4.0 | 1 123 516 | 0.7550 | 6640.3 | 0 |
| c1k | 1000 | 8 | 125 | 8.0 | 1 123 516 | 0.8758 | 7705.2 | 0 |
| c1k | 1000 | 16 | 63 | 15.9 | 1 123 516 | 0.9231 | 8171.4 | 0 |
| c1k | 1000 | 32 | 32 | 31.3 | 1 123 516 | 0.9699 | 8373.8 | 0 |
| c1k | 1000 | 64 | 16 | 62.5 | 1 123 516 | 0.9878 | 8462.2 | 0 |

Three properties hold in every cell: `frozen_frac` increases monotonically in
`k`; the *arrangement* space collapses by ≥ 414 bits even at the coarsest
fragmentation that keeps `m ≥ 2`; and the supernode relaxation is **tight**
(`orientation_gap = 0`) along the incumbent's own order, so the orientation
coupling that the relaxation drops costs nothing *on the incumbent's order*
(it does cost something in general — A5/S5 measure the gap on other orders).

The load-bearing negative is in E7-A5-001: none of these compressions, however
much of the tour they freeze, admits a cheaper arrangement.

## Assumptions

`inc` source = contiguous cuts at `ceil`-balanced sizes; LKH tour at 10 s/seed 1;
single core. The `frozen_frac` is measured against the *incumbent's* cost, not
against the optimum.

## Motivation

A compression claim is unreadable without these three numbers: how much length is
frozen, how many bits of the search space disappear, and what the relaxation
costs. Round 6's transfer matrix had no such accounting for `COMPRESS`.

## Evidence

```
OMP_NUM_THREADS=1 taskset -c 2 .venv/bin/python -m tsp.routes.r7_a1.compress --table
```
writes `tsp/runs/r7_a1/results/compress_table.md`. Every tour passes
`harness.check_tour`. `roundtrip = ok` in all 15 cells.

## Limitations

One seed; three instances (two families); `k` is a target size, so `m` differs
between instances at fixed `k`. The gap column is measured only on the
incumbent's own order.
