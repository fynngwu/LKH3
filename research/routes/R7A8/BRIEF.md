# R7A8 — Applicability: which mechanism for which instance class

Read `research/ROUND7_CHARTER.md` (§2, §4, §6). Foundation:
`tsp/routes/r7_common/tourlib.py`. Path: `tsp/routes/r7_a8/`.

## Inherited assets to REUSE, not rebuild
`tsp/features/` (44 features from Round-6 S1: `research/features/TABLE_ROUND6.md`,
179 rows), `research/features/TAXONOMY_ROUND6.md` (TSPLIB holds two classes the
harness suite lacks: lattice-aligned and sparse/holey). `K6-B10-001`: the
ideal-selector gap is 195.9 ppm, below the seed spread — **selection cannot be
validated with the current library**, so do not build a selector.

## Question (scoped accordingly)
Not "which solver should I pick" but: **for each Round-7 mechanism, what does its
yield depend on, and is that dependence visible in cheap features?** A negative
("yield is not explained by any class-A feature") is a useful result.

## Deliverable (code)
`tsp/routes/r7_a8/scope.py` with `--selftest`:

```python
features(inst) -> dict          # import tsp.features; do not re-implement
scope_table(csv_paths) -> dict  # mechanism x instance-class yield table, with CIs
predict(feats, mechanism) -> dict  # honest: may return "no signal" with evidence
```
`--selftest`: features reproduce the Round-6 values for 3 named instances within
tolerance (report which, and any drift); `scope_table` on a 10-row synthetic CSV
with a planted class effect recovers the planted effect and reports "no signal"
on a null CSV of the same shape.

## First experiment (≤ 20 CPU-min)
Run your table tool on whatever Round-7 result CSVs exist when you start
(`tsp/runs/r7_a*/results/*.csv`); if none exist yet, build the tool and a
*proxy* table from `tsp/runs/lkh/` cells (cost vs n vs family). Report the
mechanism × class table with the n it was measured at, and explicitly the cells
where the data does not support a conclusion.

## Records
`E7-A8-001` (mechanism-class applicability, with coverage caveats). The Lead
will re-run `scope.py` at integration on the full Round-7 CSV set — leave the
module CLI-ready: `python -m tsp.routes.r7_a8.scope --table <csv...> --out <md>`.

## Kill criterion
If features drift from Round 6 or a planted effect is not recovered, fix the
tool; do not report a scope conclusion from a broken extractor.
