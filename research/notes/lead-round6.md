# Lead notebook — Round 6

Append-only. Instruments, corrections to inherited claims, and decisions that a
successor must not have to re-derive.

## 2026-12-04 — correction to the inherited "LKH reactivates all nodes every trial" claim

The Round-4 handoff (and therefore `research/routes/B7/BRIEF.md` and
`B12/BRIEF.md`) states that `LinKernighan.c:60-70` "reactivates **all** nodes
every trial". Checked in `vendor/lkh3-official/SRC/LinKernighan.c` this session.

**What the code actually does** (source, `LinKernighan.c` around lines 70–87):

```
if (KickType == 0 || Kicks == 0 || Trial == 1 ||
    !InBestTour(t1, t1->Pred) || !InBestTour(t1, t1->Suc))
    Activate(t1);
```

with `#define InBestTour(a, b) ((a)->BestSuc == (b) || (b)->BestSuc == (a))`
(`SRC/INCLUDE/LKH.h:29`). So a node is **not** activated when *both* its current
incident edges are in the best tour, provided `KickType != 0`, `Kicks > 0` and
`Trial > 1`.

**Consequence for Round 6.** LKH already has a *best-tour-mask* at trial start.
The untested lever is therefore narrower and sharper than the inherited phrasing:

> persist the **final don't-look state of trial t−1** (and its segment-list
> structure) into trial t, instead of resetting to the best-tour mask.

That is a genuinely different mechanism: the mask is computed from the incumbent,
not from the search history. Any hypothesis claiming "LKH does no state reuse"
is overstated and must be re-worded before it is measured. Flagged to B7.

Status: `[MEASURED]`-grade source reading (exact file + line). Not a solver
measurement.

## 2026-12-04 — what run data exists for the portfolio upper bound

`tsp/runs/` holds 195 `meta.json` files (41 MB) from Rounds 1–4, including
`tsp/runs/lkh/<instance>/<budget>/seed<k>/meta.json` with `cost_at_budget`,
`verified`, `wall_s`, and `tsp/runs/r1sched/<config>/<instance>/<budget>/seed1/`
for the candidate-set configurations (`p1_default`, `p2_delau`, `p3_alpha_ip100`,
…). This is enough for an **ideal-selector upper bound over the existing
{config, budget} library on dev/val instances** without touching the frozen test
set. Handed to S2 (`research/transfer/PORTFOLIO_ROUND6.md`), with the caveat that
different budgets are not comparable cells and the bound must be computed
*within* a fixed budget.

## 2026-12-04 — integrity alarm from B7 on `d1291.tour` REFUTED (Lead, second party)

B7's `REPORT.md` §"Not verified" claims `data/raw/tsplib/tours/d1291.tour` is
"inconsistent with its coordinates (band tour, all edges 25 units; coordinates
imply 1 272/2 038-unit edges)" and asks whether other reference tours are
inconsistent. Per `AGENTS.md` §3 an integrity alarm must be reproduced by a second
party before it is propagated. **It does not reproduce.**

Command: `.venv/bin/python scripts/verify_reference_tours.py` (new instrument,
committed with this note).

- `d1291`: tour is a permutation of 1..1291, recomputed length **50 801**, which
  equals both the file's declared `Length = 50801` and the published optimum
  (`published_optima.json` → `values.d1291._plain = 50801`). The tour has **46
  distinct edge lengths**, of which 970 are 25 units (the grid spacing) and the
  rest are 35…2 038. So "all edges 25" is false; the tour is a valid optimal
  tour of a serpentine drilling instance.
- All **22** tour files pass: permutation check, declared-length check, and
  published-optimum check, with one disclosed exception already documented in
  `data/raw/tsplib/README.md:15` — `d18512` computes 645 244 against a published
  optimum of 645 238 (+6, 9.3 ppm, "Found by tmerging 40 LKH tours"), kept
  deliberately as a high-quality reference and labelled NOT optimal.

**Consequence:** no prior cell needs re-checking on this ground; B7's exclusion of
`d1291` from its probe cost it one instance but did not corrupt its result. The
alarm is retracted, not propagated. A successor that wants a tour-consistency
gate should run `scripts/verify_reference_tours.py`, not re-derive one.
