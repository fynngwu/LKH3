# R7A4 — Mature recombination: GPX2, multi-parent, EAX reuse

Read `research/ROUND7_CHARTER.md` (§1, §2, §6, §8). Foundation:
`tsp/routes/r7_common/tourlib.py`. Path: `tsp/routes/r7_a4/`.

## Question
`MERGE` is the one module with **zero** grounded records (`MATRIX_ROUND6.md` §4).
LKH already has IPT/GPX2 patching and GA-EAX already assembles alternating
cycles. So: at equal budget, does recombination of independent good tours beat
(a) the best parent, (b) the best parent after the same amount of local search,
(c) the *ideal-parent* oracle (best of the parents, which is what a merger must
beat to be worth anything)?

## Deliverable (code)
`tsp/routes/r7_a4/recombine.py` with `--selftest`:

```python
gpx2(a, b, D) -> list[int]          # greedy partition crossover, child edges from parents
multi_parent(tours, D, k=2) -> list[int]   # random k-parent, repeated GPX2 or k-way
eax_tour(inst, tours, budget) -> list[int] # wrapper over tsp/baselines/eax (or None + reason)
```
Independent checks: output is a permutation; **child edge set ⊆ union of parent
edge sets** (the defining property of GPX2 — a violation means it is not GPX2);
on n ≤ 10, `gpx2` over 200 random parent pairs never returns an invalid tour;
`multi_parent` with identical parents returns that parent.

## First experiment (≤ 30 CPU-min)
eil101, u1k, c1k; 5 seeds each (reuse `tsp/runs/r7_a3/` if A3 already wrote
them, otherwise generate your own under `tsp/runs/r7_a4/`). For all C(5,2) = 10
pairs per instance: cost(gpx2) vs max/min parents, mean improvement over the
**mean** parent (this is the honest baseline), fraction of children better than
the best parent. Then 2-opt the child (fixed 50 ms) and compare with 2-opt of
the same-duration from the best parent. Table → `tsp/runs/r7_a4/results/`.
Also report the EAX baseline row that already exists in `tsp/runs/eax/` (do not
re-run it; cite it).

## Records
`E7-A4-001` (recombination yield vs mean/best parent and the ideal-parent
oracle) — expected honest outcome is "child is between the parents"; say which.

## Kill criterion
If no child beats the best parent on any dev cell, that is the result; do not
add local search until it wins.
