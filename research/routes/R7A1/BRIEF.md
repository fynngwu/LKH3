# R7A1 — Reversible path compression: algebra, ports, cost accounting

Read `research/ROUND7_CHARTER.md` (§3.1, §4, §6, §8) first. Foundation:
`tsp/routes/r7_common/tourlib.py` (Lead-owned, read-only). Path: `tsp/routes/r7_a1/`.

## Question
What exactly does compressing a tour into ported path fragments preserve, what
does it lose, and how much does the answer depend on fragment size and on the
instance family?

## Deliverable (code)
`tsp/routes/r7_a1/compress.py`, importable, with `--selftest`:

```python
cut_contiguous(tour, sizes) -> list[Fragment]      # sizes: cycle of ints or int target size
cut_frozen(tour, frozen_edges) -> list[Fragment]   # maximal runs of frozen edges; singletons elsewhere
supernode_matrix(inst, frags) -> np.ndarray        # m x m, min over the 4 orientation pairs
orientation_gap(inst, frags, order, orient) -> int # relaxed-supernode cost - exact cost (>= 0 expected)
write_coarse(inst, frags, path)                    # EXPLICIT TSPLIB matrix instance for LKH
roundtrip_check(inst, tour, frags) -> dict         # identity + expand + verify + monotonicity
compress_stats(inst, frags, tour) -> dict          # m, n/m, frozen_frac, log2_reduction
```
Selftest must check, against quantities computed **without** your code:
1. round-trip cost identity (★) on 20 random tours, sizes 4…64, three instances;
2. `write_coarse` output re-parsed by `harness.parse_tsplib` gives an `m x m`
   symmetric explicit matrix equal to `supernode_matrix`;
3. expanding `arrangement_of_tour(frags, tour)` returns the original tour cost;
4. `supernode_matrix` value ≤ exact arrangement cost on every pair (relaxation
   is a lower bound) — that is the property, so a violation is a bug.

## First experiment (≤ 25 CPU-min, single core, `taskset -c 2`)
eil101, u1k, c1k; LKH tours at 10 s/seed 1 (via `tsp.harness.run_lkh`, or reuse
`tsp/runs/lkh/` if present); fragment targets 4, 8, 16, 32, 64 (cycle-of-sizes to
hit n exactly; last fragment absorbs the remainder). Table: n, m, n/m,
frozen_frac, log2_reduction, roundtrip ok, `orientation_gap` of the tour's own
arrangement. Write it to `tsp/runs/r7_a1/results/compress_table.md` with the
command that regenerates it.

## Records
`research/definitions/R7A1-001-fragment-system.md` (D7-A1-001: fragment system,
arrangement, ports, exactness identity, both corollaries of §3.1 stated as your
own — check the algebra, do not copy blindly) and
`research/empirical-findings/R7A1-001-compression-accounting.md` (E7-A1-001).

## Kill criterion
If the identity fails on any cell, stop, write `HANDOFF.md` with the failing
command and the smallest reproducing example. Do not tune the test to pass.

## Report
`research/routes/R7A1/REPORT.md` ≤ 120 lines: what is preserved, what is lost,
the measured compression accounting, and the one number you would quote.
