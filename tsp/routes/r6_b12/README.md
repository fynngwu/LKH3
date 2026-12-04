# r6_b12 — B12 probe (Round 6)

One probe only, as the charter allows: a **layout micro-benchmark** for the tour/node
arrays a k-opt local search touches. It is NOT LKH and makes no LKH claim.

## Build and run

```
cd tsp/routes/r6_b12
gcc -O2 -march=native -Wall -Wextra probe_layout.c -o probe_layout
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
taskset -c 1 ./probe_layout 5000 10 600 11       # n deg reps seed -> one CSV row
```

Reproduce the recorded artifact (takes ~6 s, one process):

```
echo "n,deg,reps,tests,aos_ns,soa_ns,soa_tourorder_ns,soa_morton_ns,map_ms_morton,acc" > results/probe_layout_2026-12-04.csv
for pass in 1 2; do for cfg in "1000 10 2000" "5000 10 600" "5000 4 600" "5000 16 400"; do
  set -- $cfg; for s in 11 12 13; do taskset -c 1 ./probe_layout $1 $2 $3 $s | tail -1 >> results/probe_layout_2026-12-04.csv; done
done; done
/home/wufy/projects/LKH3/.venv/bin/python results/summarize.py
```

## What it measures

The 2-opt gain test over every candidate pair of every node, `reps` times, in four
layouts of the same arithmetic: AoS (LKH's `Node`), SoA, SoA renumbered by tour order,
SoA renumbered by Morton order. Output is ns per node test.

## Integrity check

A sabotaged copy (replace `Suc(t2)` by `Pred(t2)` in the kernel) must produce a different
`acc` column. Recorded: base 8.00e7 / 8.02e7 (n=20000, deg=10, 200 reps) vs sabotaged
1.11e8.

## Results

`research/knowledge/K6-B12-005-layout-soa-vs-aos-measured.md` §4.
