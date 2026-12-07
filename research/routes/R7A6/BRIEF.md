# R7A6 — Separators, tree decomposition, boundary-state DP

Read `research/ROUND7_CHARTER.md` (§1, §3, §6). Foundation:
`tsp/routes/r7_common/tourlib.py`. Path: `tsp/routes/r7_a6/`.

## Inherited
`E5-A6-002`: at n ≤ 12, treewidth was 0 in 82/90 and no instance had a cut
vertex — i.e. the *tour* graph. That measurement is about optimal tours at tiny
n. The open question here: does the tour's own structure admit a **small vertex
separator** at n = 100…1000, and if it does, does a boundary-state DP over the
separator buy search-space reduction at equal quality?

## Deliverable (code)
`tsp/routes/r7_a6/separators.py` with `--selftest`:

```python
exact_optimum(inst) -> dict            # Held-Karp O(n^2 2^n), n <= 14; returns cost, tour
separator_profile(inst, tour, k=3) -> dict   # cut vertices, size-2/3 separators on the tour's kNN graph
boundary_dp(inst, tour, sep, frags) -> dict  # exact best pairing of boundary ports across components
```
Selftest: `exact_optimum` vs brute force for n = 6…10 (independent); the
separator search validated on a hand-built graph with a known separator; the
boundary DP validated by brute force on a 4-component toy instance where the
components' internal arrangements are all enumerated.

## First experiment (≤ 30 CPU-min)
1. `exact_optimum` at n = 8…14 (20 instances each) to establish the small-n
   ground truth the other routes can cite (`tsp/runs/r7_a6/exact/`).
2. `separator_profile` on eil101, u1k, c1k, pr1002 for LKH tours (10 s): does a
   separator of size ≤ 2 or ≤ 3 exist that splits the tour graph into ≥ 2 parts
   of size ≥ n/10? Report the fraction of instances and the separator sizes.
3. If separators exist: boundary DP on the largest one; report the reduction in
   arrangements searched and whether the exact boundary optimum differs from the
   tour's own pairing. If no separators exist at n ≥ 100, that is the finding.

## Records
`E7-A6-001` (small-n exact ground truth) and `X7-A6-001` or `E7-A6-002`
(separators at scale: present or absent, and whether they buy anything).

## Kill criterion
If `exact_optimum` disagrees with brute force at n ≤ 10, fix before reporting.
