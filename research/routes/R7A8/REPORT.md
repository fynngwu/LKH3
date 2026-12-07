# R7 A8 — REPORT: applicability (which mechanism for which instance class)

- Route A8, Round 7. Instrument: `tsp/routes/r7_a8/scope.py`.
- **Status: instrument complete and self-tested; the mechanism × class table is
  NOT measured** (the Lead stopped new runs; the CLI is ready to be re-run at
  integration — see `HANDOFF.md`).
- Headline honest result of this block: *a yield table at Round-7 scale will
  almost certainly say "no data", not "signal"* — the verdicts below quantify
  what "measured at n instances" can and cannot establish, and the smoke test
  on the only available CSV (`r7_a9`, 3 instances) shows exactly that.

---

## 1. Question, scoped

Not "which solver should I pick" (`K6-B10-001`: ideal-selector gap **195.9 ppm**,
below the seed spread 371–4 350 ppm → a selector cannot be validated with this
library, and none is built). Instead: **for each Round-7 mechanism, what does its
yield depend on, and is that dependence visible in the Round-6 cheap features?**
A "no signal" answer is a result.

## 2. The class axis: reuse of the Round-6 taxonomy

Classes are the Round-6 TSPLIB structure classes (C0 uniform-like, C1 clustered,
C2 lattice-aligned, C3 mixed, C4 elongated, C8 boundary-rich), assigned by a
deterministic rule derived from `research/features/TAXONOMY_ROUND6.md` §5 with
one substitution and one guard:

| published rule (TABLE_ROUND6 §5) | implemented in `scope.classify` |
|---|---|
| `align_axis_purity > 10` ⇒ lattice-aligned | `align_axis_dev_frac > 0.5` ⇒ lattice-aligned (same `align_mode_frac > 0.25` split C2/C8) |
| C2/C8 tested only via purity | same, but the dev statistic is an A8 addition computed in `scope.py` |
| order C2→C8→C4→C1→C0 | unchanged |

Why the substitution (all `[MEASURED]` this session):

* a 33×33 unit lattice rotated by 45° scores `align_axis_purity` **44.7**, not 72;
* a perfect lattice and an isotropic set whose NN distances are all equal both
  score purity **72.00** and `dns_nn_cv` **0.000** (`ts225`, `pr107`, `pr136`,
  `pr144`, `u1817`) — purity cannot separate them;
* `align_axis_dev_frac` (fraction of NN vectors within 0.15 rad of the nearest of
  the four signed axes) reads 1.00 on a lattice of any rotation, 0.12–0.25 on
  isotropic sets.

Agreement with the published labels on the 31 TABLE_ROUND6 instances checked:
**29/31**. The two deliberate disagreements are `m5k: C0 (published C3)` and
`pr1002: C1 (published C8)`; both are reached by the documented rule, whose
`n >= 300` guard on the purity test (TAXONOMY §8.4) the published assignment
violated for `m5k` (purity 1.38). The object built by the rejected fragment of
the rule pair — `align_axis_purity_max`, a rotation-invariant purity — was
implemented, measured, and **not used**: it moves `ts225` (C2→C0) and `m5k`
(C3→C0) and still gives `pcb3038` 13.3.

## 3. The table instrument

For every `(mechanism, class)` cell: mean yield rate, a 95 % interval clustered
on instance (B = 2 000, seed 20261207), the number of **instances** and
**seeds** the cell was measured at, the n range, and a verdict:

* `signal` — lower CI bound ≥ 0.50 **and** ≥ 5 instances **and** ≥ 2 seeds;
* `weak` — lower bound ≥ 0.35;
* `no signal` — lower bound < 0.35 or CI including 0;
* `no data` — < 5 instances or < 2 seeds (K6-B10-011: one seed cannot separate a
  winner from a runner-up).

The lower bound is the **more conservative** of two: the clustered percentile
bootstrap (upper bound only — it degenerates at ≤ 6 instances) and a Wilson
bound on "every instance agrees", i.e. `n_sig` successes out of `n_sig+1`. That
bound is 0.44 / 0.51 / 0.62 / 0.77 at 5 / 6 / 10 / 20 instances: **a class with
five instances all at yield 1.0 cannot reach `signal`.** This is deliberate: a
Round-7 table with 5–10 instances per class should report "no data" or "weak".

Yield is taken from `improved`, else `yield > 0`, else `initial_cost >
final_cost` **only when an initial cost is recorded**. Rows without an
initial cost are counted as "no value", never as yield 0.

## 4. Selftest — what is checked against what

`OMP_NUM_THREADS=1 taskset -c 9 .venv/bin/python -m tsp.routes.r7_a8.scope --selftest`
→ 45 PASS, 1 labelled FAIL, 17 s, exit 1 (log: `tsp/runs/r7_a8/selftest.log`).

| clause | check | independent quantity |
|---|---|---|
| 1 | `pr1002`, `pcb3038`, `u1k` reproduce 24 Round-6 values | transcription of TABLE_ROUND6 §4.1–4.2; max relative drift **0.35 %** (`pcb3038.hier_gini_knn`), `mst_max_over_nn` 1.15 % (`u1k`, printed to 2 s.f.) |
| 2 | class rule vs published labels | 29/31; disagreements printed |
| 3 | planted 0.9/0.5/0.1/0.3 class effect on an 18-instance CSV | recovered 0.8/0.4/0.2/0.33 (all within 0.15) |
| 3 | null CSV of the same shape | `predict` → "no signal", rates 0.40–0.60 |
| 3 | `predict` → "signal" on the planted table | **FAIL, labelled**: the design sits ~30 pts above the majority baseline, the sign test needs ~45 |
| 4 | lattice NN distance; eil51 reference tour length = 426; `pr2392` distance = direct `hypot` | hand/analytic, published optimum, independent recomputation |
| 5 | CSV with missing columns, missing file, file without a yield column | no crash; every skip printed |

Drift list (clause 1, complete): all 24 values inside tolerance; largest
`u1k.mst_max_over_nn +1.15 %`, `pcb3038.mst_max_over_nn +0.89 %` (both printed
at 2 significant figures in the Round-6 table), everything else ≤ 0.35 %.

## 5. The only measurement available at hand-off

`tsp/runs/r7_a9/results/main.csv` (44 rows, 3 instances, 2 seeds; no
`frag_source` column — the variant is in `arm`). Saved:
`tsp/runs/r7_a8/results/scope_smoke_r7.md` + `scope_rows.csv`.

| mechanism (as reported) | C0 uniform-like | C1 clustered | verdict |
|---|---|---|---|
| `variant:amso_inc` | 0.00, 2i/2s, n=101–500 | 0.00, 1i/2s, n=1000 | no data |
| `variant:amso_cons` | 0.00, 2i/2s | 0.00, 1i/2s | no data |
| `variant:amso_disp` | 0.00, 2i/2s | 0.00, 1i/2s | no data |
| `variant:amso_rand` | 0.00, 2i/2s | 0.00, 1i/2s | no data |
| `variant:lkh` | no `initial_cost` → no yield value | — | no data |

**No scope conclusion is drawn from this.** It is a smoke test of the CLI.

## 6. What the next block must know

1. Run `HANDOFF.md`'s command on the full Round-7 CSV set. `frag_source` is the
   mechanism column the schema promises; A9's current `arm` column is read as
   `variant:<arm>` (honesty gate — it is not relabelled as a fragment source).
2. Expect `no data` until each class has ≥ 5 instances and ≥ 2 seeds. A table
   with 4 fragment sources × 3 classes on 5 dev instances is **6 cells of
   no data**; that is the honest answer, not a failure of the tool.
3. `predict` needs ≈ +45 pts of held-out accuracy over the 2/3-degenerate
   check; it is a *ceiling test*, not a classifier to deploy.
4. Unverifiable here: whether any Round-7 mechanism's yield is explained by a
   class-A feature. That is the measurement the Lead will run.

## 7. Files

`tsp/routes/r7_a8/{__init__.py,scope.py}`, `tsp/runs/r7_a8/{results/,selftest.log}`,
`research/routes/R7A8/{REPORT.md,HANDOFF.md,NOTES.md}`. No record ID was minted:
`E7-A8-001` would have to state a mechanism–class applicability, and no such
measurement exists yet.
