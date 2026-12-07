# R8M2 — the Suffering-TSP hard-instance library (M2)

Status: **M2 complete for 0.1/1/10 s on all 200 instances; 60 s stage on the
hard/control subset is reported in §6.** Code: `tsp/routes/r8_m2/`
(`exact_optima.py`, `campaign.py`, `classify.py`); shared runner:
`tsp/routes/r8_common/runner.py`. Raw cells:
`tsp/routes/r8_m2/data/campaign.jsonl` (ignored by git). Committed summaries:
`optima.json`, `classification_{1s,10s}.{json,md}`, `per_instance_10s.csv`,
`hard_instances_{1s,10s}.txt`.

Regenerate:

```bash
.venv/bin/python tsp/routes/r8_m2/exact_optima.py --workers 12
.venv/bin/python tsp/routes/r8_m2/campaign.py --workers 12
.venv/bin/python tsp/routes/r8_m2/classify.py --budget 10 --lkh-arm lkh3-multi
.venv/bin/python tsp/routes/r8_m2/classify.py --budget 1  --lkh-arm lkh3-multi
```

## 1. Dataset

* Source: `Suffering_TSP.tgz` (LKH-2 data release) and the identical
  `github.com/jonathan-h1/TSP-Instances` repository (commit `553b82d`).
* 200 instances, `n = 128…221`, EUC_2D, integer coordinates.  Two balanced
  families of 100: `eax_*` (designed to be hard for GA-EAX) and `lkh_*`
  (designed to be hard for LKH).  The trailing integer in each name is the
  generator parameter (35…121).
* The supplied `TOURS/` directory contains 200 LKH tours.  They are treated as
  **best-known reference solutions**, never as ground truth and never passed to
  a solver.
* Access note: the Springer chapter URL returned a client challenge on
  2026-12-07.  The hardness notion used here is the one stated in the dataset
  README and citation, and the family labels are re-derived from the measured
  anytime performance against proven optima.  No claim below depends on an
  unread section of the paper.

### Exact ground truth

Concorde 03.12.19 (QSopt 1.0 backend; provenance in `../R8M1/PROVENANCE.json`)
was run on every instance with a 300 s cap.  **All 200 instances were solved to
proven optimality**: 200/200, total 1 612 s, max 69 s.  The verified tour length
equals Concorde's reported `Optimal Solution` in every case.  The ledger is
`optima.json` (per instance: `n`, `optimum`, `proven`, `wall_s`, tour sha256).

The supplied reference tours match the proven optimum on all 199 instances for
which a tour file exists (`lkh_91_91` has no file in `TOURS/`; Concorde still
proved its optimum).  This upgrades the dataset's "optimal tours found by LKH"
from a claim to a certificate.

## 2. Campaign design

| item | setting |
|---|---|
| arms | `lkh2`, `lkh3` (single run), `lkh3-multi` (10 000 runs, no population), `lkh3-gen` (population 10, `CROSSOVER=EAX 30`, `RECOMBINATION=EAX`), `eax-restart-85` (primary EAX, 85 % wall), `eax-restart` (100 % wall, sensitivity), `eax-orig` |
| budgets | 0.1, 1, 10 s for all seed-sensitive arms; 60 s for the hard/control subset (§6) |
| seeds | 1–5; `eax-orig` is deterministic (fixed upstream seed 1111) and is run once per instance |
| cells | 18 575: 15 200 at 0.1/1/10 s for six arms, +3 000 `eax-restart-85`, +250 at 60 s (`lkh3-multi`/`eax-restart`), +125 at 60 s `eax-restart-85` |
| isolation | one fresh process per cell, a core acquired from a pool (no two active cells share one), 14 concurrent in the committed v2 run (`--workers 14`; the script default is 12), process-group kill at the budget |
| verification | every tour re-read and recomputed by `tsp.harness.check_tour`; printed solver cost stored separately |
| leakage | no `OPTIMUM`, no reference tour, no candidate file is passed to any solver |

Timing conventions:

* LKH's clock is CPU time.  To respect a wall-clock budget on a shared host,
  LKH is told to stop at 85 % of the wall budget and is allowed 0.5 s to write
  its tour.  A tour whose file mtime is later than `budget + 0.15 s` is marked
  `over_budget` and its cost is **not** used.
* The **primary EAX arm is `eax-restart-85`**, killed at the same 85 % wall
  budget; its `SIGTERM` handler prints the incumbent.  `eax-restart` (100 % of
  the wall budget) is retained as a sensitivity arm, not as the primary
  comparison.
* `eax-orig` has no cutoff and no seed argument; it is run once and stopped by
  the same wall deadline.  It is a final-quality/one-shot baseline, not a
  5-seed anytime arm.

## 3. Aggregate results

Optimal rate = fraction of cells whose verified tour equals the Concorde
optimum.  Median/p90 gaps are relative to the proven optimum; DNF counts cells
with no verifiable tour.  `optimal` below is over **all attempted cells**
(DNF and `over_budget` count as failure); `summary.md` also reports the rate
over cells with a verified tour.  At 10 s the two coincide because DNF = 0;
at 1 s the valid-denominator rate is higher (e.g. `lkh3-multi` 0.778 vs 0.722).

| arm | budget | cells | DNF | optimal | median gap % | p90 gap % |
|---|---:|---:|---:|---:|---:|---:|
| `lkh2` | 0.1 | 1000 | 79 | 0.341 | 0.0654 | 0.709 |
| `lkh2` | 1 | 1000 | 70 | 0.693 | 0 | 0.274 |
| `lkh2` | 10 | 1000 | 0 | 0.742 | 0 | 0.278 |
| `lkh3` | 0.1 | 1000 | 90 | 0.309 | 0.0900 | 0.760 |
| `lkh3` | 1 | 1000 | 90 | 0.678 | 0 | 0.274 |
| `lkh3` | 10 | 1000 | 0 | 0.742 | 0 | 0.278 |
| `lkh3-multi` | 0.1 | 1000 | 83 | 0.326 | 0.0778 | 0.782 |
| `lkh3-multi` | 1 | 1000 | 48 | 0.742 | 0 | 0.205 |
| `lkh3-multi` | 10 | 1000 | 0 | **0.912** | 0 | 0.000 |
| `lkh3-gen` | 0.1 | 1000 | 41 | 0.361 | 0.0607 | 0.613 |
| `lkh3-gen` | 1 | 1000 | 20 | 0.778 | 0 | 0.198 |
| `lkh3-gen` | 10 | 1000 | 0 | **0.913** | 0 | 0.000 |
| `eax-restart-85` (primary) | 0.1 | 1000 | 536 | 0.056 | 1.199 | 2.964 |
| `eax-restart-85` (primary) | 1 | 1000 | 0 | 0.602 | 0 | 0.176 |
| `eax-restart-85` (primary) | 10 | 1000 | 0 | 0.696 | 0 | 0.151 |
| `eax-restart` (100 %, sensitivity) | 0.1 | 1000 | 111 | 0.163 | 0.559 | 2.433 |
| `eax-restart` (100 %, sensitivity) | 1 | 1000 | 0 | 0.617 | 0 | 0.172 |
| `eax-restart` (100 %, sensitivity) | 10 | 1000 | 0 | 0.746 | 0 | 0.136 |
| `eax-orig` | 10 | 200 | 0 | 0.585 | 0 | 0.176 |

### 3.1 Budget symmetry and its calibration

LKH's own clock is CPU time (`getrusage`), while the campaign budget is wall
time.  Both primary arms therefore receive **85 % of the nominal wall budget**:
`lkh3-multi` sets LKH's internal limit to 8.5 s at a 10 s nominal cell, and
`eax-restart-85` is killed at 8.5 s (its `SIGTERM` handler prints the
incumbent).  A tour is accepted only if its file mtime is ≤ `0.85 B + 0.15 s`.

The choice was calibrated rather than assumed.  On 20 instances × 5 seeds at
10 s:

| arm | 100 % vs 85 % comparison | better | equal | worse | mean gap change |
|---|---|---:|---:|---:|---:|
| `lkh3-multi` | 100 % − 85 % | 3 | 95 | 2 | −0.00107 pp |
| `eax-restart` | 85 % − 100 % | 0 | 69 | 31 | +0.03075 pp |

So LKH gains almost nothing from the extra 15 % (it is usually already at the
optimum), while EAX loses 31/100 cells when cut to 85 %.  The symmetric
85 % protocol is if anything **conservative for EAX**; the 100 % EAX arm is
reported alongside as a sensitivity bound.  Calibration artifacts:
`budget_calibration.md`, `budget_calibration_eax.md`.

The process may run to `0.85 B + 0.5 s` for shutdown and merging, but acceptance
is by the **tour file's mtime**, not by process exit.  A cell with wall slightly
above the deadline is still `ok` if its tour was written in time;
`over_budget` is set only when the tour itself is late.

Three observations that decide the round:

1. **Restarts, not crossover, are the LKH gain.**  Single-run LKH-3 is optimal
   in 74.2 % of 10 s cells; multi-run LKH-3 is optimal in 91.2 %.  The genetic
   arm adds only 0.1 point over multi-run (91.3 %).  Yet `CROSSOVER=EAX`
   actually fired in only **113 of 3 000** `lkh3-gen` cells (3.8 %), all at
   1 s (1 cell) or 10 s (112 cells); `RECOMBINATION` merge events occurred in
   452 cells.  The December-2026 genetic machinery is implemented and executable
   (see the M1 probe: 30 crossover events), but on these n≈200 instances the
   population almost always stays at size 1 because every run reaches the same
   local optimum and duplicates are rejected.
2. **The stronger EAX arm is the restart build.**  Under the symmetric 85 %
   budget it is optimal in 69.6 % of 10 s cells; at the full 100 % wall budget
   it reaches 74.6 %, and the original GA-EAX (one seed, natural termination)
   reaches 58.5 %.  At 0.1 s the restart arm DNFs 53.6 % of cells because the
   initial population is not yet built; original GA-EAX also produces nothing
   at that scale.  Any claim that "EAX is easy" on an instance must name the
   arm and the budget convention.
3. **The dataset's family labels are real and predictive.**  At 10 s:

   | family | LKH-3 multi optimal | EAX-restart optimal |
   |---|---:|---:|
   | `eax_*` (n=100) | 0.962 | 0.392 |
   | `lkh_*` (n=100) | 0.862 | **1.000** |

   The generator produced what it claims: `eax_*` is EAX-hard and LKH-easy,
   `lkh_*` is LKH-hard and EAX-easy.  This is a stronger validation than the
   original paper's runtime curves because every target is a proven optimum.

## 4. Classification at 10 s

Definition: an arm is **hard** on an instance when its success rate over five
seeds is ≤ 0.8 or its median gap exceeds 0.05 % within the budget; a DNF counts
as failure.  LKH arm = `lkh3-multi`; EAX arm = `eax-restart`.

| category | count | composition |
|---|---:|---|
| both-easy | 102 | 77 `lkh_*`, 25 `eax_*` |
| LKH-hard / EAX-easy | 19 | 18 `lkh_*`, 1 `eax_*` |
| EAX-hard / LKH-easy | 74 | 74 `eax_*` |
| **both-hard** | **5** | **5 `eax_*`** |

The five common-failure instances at 10 s:

| instance | n | LKH median gap % | LKH success | EAX median gap % | EAX success |
|---|---:|---:|---:|---:|---:|
| `eax_70_101` | 201 | 0.289 | 0/5 | 0.289 | 0/5 |
| `eax_91_105` | 205 | 0.000 | 3/5 | 0.155 | 0/5 |
| `eax_22_90` | 190 | 0.101 | 1/5 | 0.101 | 2/5 |
| `eax_55_91` | 191 | 0.058 | 0/5 | 0.000 | 3/5 |
| `eax_6_104` | 204 | 0.000 | 3/5 | 0.320 | 1/5 |

Paired over all 1 000 (instance, seed) cells at 10 s: LKH-3 multi wins **290**,
ties **633**, loses **77**.  The median signed gap is 0 because most cells tie at
the optimum; the win/loss count is the informative statistic.

At 1 s the picture is broader: 48 both-hard (43 `eax_*`, 5 `lkh_*`), 43
LKH-hard/EAX-easy (39 `lkh_*`, 4 `eax_*`), 45 EAX-hard/LKH-easy (43 `eax_*`,
2 `lkh_*`), 64 both-easy.  Paired: LKH wins 304, ties 486, loses 210.  The 1 s list is the right reservoir for M3 mechanism work
because the 10 s core is only five instances.

## 5. What "difficulty" means here

The 10 s both-hard set is small because LKH-3 multi reaches the optimum on
91 % of cells.  The paper's hardness is a property of the **anytime curve**
(weighted runtime performance), not of eventual failure.  An instance can be
"hard" while both solvers eventually solve it.  The classification therefore
keeps two tiers:

* **failure-hard** — at least one seed misses the optimum at the budget
  (the tables above);
* **slow-hard** — all seeds reach the optimum but the median time-to-optimum is
  a large fraction of the budget.  The campaign brackets this with the
  0.1/1/10 s grid; it does not record a continuous time-to-optimum curve.

The 60 s stage changes the priority.  The 10 s failure-hard core is
budget-limited, not intrinsically co-hard: all five are solved reliably by at
least one arm at 60 s.  The primary M3 objects should therefore be the
**complementary** classes — `lkh_13_89`, `lkh_19_97`, `lkh_44_95` (LKH 0/5,
EAX 5/5) and `eax_10_101`, `eax_11_109`, `eax_12_103`, `eax_70_101` (EAX 1/5,
LKH 5/5) — with the five 10 s co-hard instances retained for the separate
question of what happens in the first ten seconds.  The 1 s failure-hard set
(48 instances) is the replication reservoir.

## 6. 60 s persistence

Twenty-five instances were run at 60 s with five seeds under `lkh3-multi`
and `eax-restart-85`: the five 10 s both-hard, ten LKH-hard/EAX-easy (`lkh_*`),
five EAX-hard/LKH-easy (`eax_*`), and five both-easy controls.  The thirteen
instances that remain hard for at least one arm (success ≤ 0.8) are:

| instance | n | LKH opt | LKH median gap % | EAX opt | EAX median gap % | 60 s class |
|---|---:|---:|---:|---:|---:|---|
| `eax_10_101` | 201 | 1.0 | 0 | 0.2 | 0.223 | EAX-hard / LKH-easy |
| `eax_11_109` | 209 | 1.0 | 0 | 0.2 | 0.176 | EAX-hard / LKH-easy |
| `eax_12_103` | 203 | 1.0 | 0 | 0.2 | 0.131 | EAX-hard / LKH-easy |
| `eax_70_101` | 201 | 1.0 | 0 | 0.6 | 0 | EAX-hard / LKH-easy |
| `eax_15_121` | 221 | 1.0 | 0 | 0.4 | 0.077 | EAX-hard / LKH-easy |
| `eax_6_104` | 204 | 1.0 | 0 | 0.8 | 0 | EAX-hard / LKH-easy |
| `eax_91_105` | 205 | 1.0 | 0 | 0.8 | 0 | EAX-hard / LKH-easy |
| `eax_55_91` | 191 | 0.6 | 0 | 1.0 | 0 | LKH-hard / EAX-easy |
| `lkh_13_89` | 189 | 0.0 | 0.320 | 1.0 | 0 | LKH-hard / EAX-easy |
| `lkh_19_97` | 197 | 0.0 | 0.414 | 1.0 | 0 | LKH-hard / EAX-easy |
| `lkh_44_95` | 195 | 0.0 | 0.274 | 1.0 | 0 | LKH-hard / EAX-easy |
| `lkh_27_102` | 202 | 0.8 | 0 | 1.0 | 0 | LKH-hard / EAX-easy |
| `lkh_48_101` | 201 | 0.6 | 0 | 1.0 | 0 | LKH-hard / EAX-easy |

The other 12 instances (including `eax_22_90`, `eax_25_97`, `lkh_17_101`,
`lkh_33_92`) are both-easy at 60 s.

**The common-failure set is empty at 60 s.**  Each of the five 10 s both-hard
instances is solved reliably by at least one arm once the budget grows:
`eax_22_90` and `eax_6_104` by LKH, `eax_55_91` by EAX, `eax_70_101` and
`eax_91_105` by LKH.  The 10 s co-hard set is therefore a **time-budget**
phenomenon, not a structural co-failure.

What persists at 60 s is **complementary** hardness, aligned with the dataset's
families:

* LKH-hard / EAX-easy: `lkh_13_89`, `lkh_19_97`, `lkh_44_95` (0/5 seeds for
  LKH, 5/5 for EAX), plus partial `lkh_27_102`, `lkh_48_101`, `eax_55_91`.
* EAX-hard / LKH-easy: `eax_10_101`, `eax_11_109`, `eax_12_103`
  (1/5 seeds), plus partial `eax_70_101` (3/5), `eax_15_121` (2/5),
  `eax_6_104` (4/5), `eax_91_105` (4/5).

This is the more valuable M3 object than a common-failure core: one solver's
success provides a verified reference path for the other's failure, so the
mechanism can be isolated by comparison rather than by guessing.  The five 10 s
co-hard instances remain the correct set for studying *budget-limited* failure
(what the solver does in the first 10 s), but not for claiming an intrinsic
common obstruction.

## 7. Threats to validity

1. **Shared host.**  Load average was ≈12 during the campaign (an unrelated
   eight-process CVRP campaign).  Every cell is pinned and the same arms are
   interleaved, but absolute wall times are noisy.  The optimal-rate and
   win/loss statistics are less sensitive than wall time.
2. **CPU-time clocks.**  LKH and GA-EAX measure CPU seconds, not wall seconds.
   The 85 % rule and the `SIGTERM` handler are explicit compensations, not
   neutral measurement.  They are applied identically to all seeds and
   instances, and the raw `wall` is stored per cell.
3. **Threshold choice.**  The 0.8 success / 0.05 % gap rule is a convention.
   The per-instance CSV contains the raw success counts and gaps, so a reader
   can reclassify without rerunning.
4. **One seed for original GA-EAX.**  Its RNG seed is hard-coded upstream; five
   identical runs would be five copies, not five samples.
5. **Concorde's LP backend.**  The QSopt archive is a third-party preservation
   copy.  The exact values do not depend on trusting it: every tour is
   re-verified from coordinates, and the reported optimum must equal the
   recomputed length.
6. **Two campaigns, one classification.**  The first full campaign (v1) assigned
   cores by job index and occasionally let two active cells share a core; the
   second (v2, committed here) uses a core pool so no two active cells share
   one.  The two campaigns produced the **identical** five-instance 10 s
   both-hard set, despite host load changing from ≈12 to ≈30 and EAX's 10 s
   optimal rate moving from 69.1 % to 74.6 %.  The v1 summaries are kept as
   `*_v1.{json,md,txt}`; the committed tables are v2.

## 8. Next (M3)

The common-failure core is five `eax_*` instances where LKH-3 multi misses at
least one seed at 10 s and EAX-restart is unreliable.  M3 should:

1. extract the geometric/structural signature of these five and of the 48
   one-second co-hard instances;
2. compare the common edges of the LKH and EAX incumbents with the proven
   optimal tour, and locate the first divergence;
3. test whether candidate-set restriction is the bottleneck by injecting the
   missing optimal edges (diagnostic only);
4. build the 10–30 node minimal reproductions required by the route briefs.

No performance claim is made in this report beyond the measured optimal rates.
