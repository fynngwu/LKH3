# K6-B10-011 — Seed-noise floor of a per-instance selection decision (and why it decides the whole route)

- **Domain:** performance prediction / experimental design for solver evaluation
- **Route:** B10
- **Owner:** b10-mlselect
- **Date:** 2026-12-04
- **Status:** deep-dive (measured on existing data)
- **Maturity:** textbook (paired design) / under-used (per-decision noise accounting)
- **Modules:** SELECT, CLASSIFY, BUDGET
- **Scores:** gain=2 match=5 scope=5 overhead=1 difficulty=1 maturity=4 novelty=3 cheap=5 → priority=17
  (gain 2 + match 5 + maturity 4 + cheap 5 + novelty 3 = 19; − overhead 1 − difficulty 1 = 17)
- **Sources:**
  - **In-repo measurement** (no web source needed for the number; the *design* is from the eval
    protocol): `research/algorithm_eval_protocol.md` §B ("One fresh solver process per (instance,
    budget, seed)"; paired comparison by (instance, budget, seed), sign test) and §A.4 (dev → val).
    Command: `OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b10.libsel_bound`; artifact
    `tsp/routes/r6_b10/data/libsel_bound.json` (`winner_stability`, `cell_detail` fields).
  - `[LIT-UNVERIFIED]` the sign test / paired bootstrap as the appropriate statistic for solver
    comparisons (from the protocol itself, §C).
- **Downstream consumer:** `H6-B10-001` and `H6-B10-002` (both are gated on this floor).

## 1. Origin problem and history

Tuning experiments on randomised solvers routinely report the best of `k` configs on a single seed,
which is a *maximum of `k` random variables*: its expected value grows with `k` even when all configs
are identical. The standard fix — replication and paired comparison — is in every experimenter's
toolkit but is systematically skipped when the experiment is expensive, which is exactly the case
for solver benchmarking. This record measures the floor on our own data and states the decision rule.

## 2. Core mechanism and data structure

1. For each `(instance, budget)` cell and each library entry `a`, collect costs over `s ≥ 2` seeds.
2. **Winner stability**: does the per-seed argmin stay the same across seeds?
3. **Seed noise floor** `σ_cell` = max over entries of the between-seed relative range (or `max−min`
   over seeds) in that cell.
4. **Decision rule**: a selector's claimed gain in a cell is admissible only if
   `gap(cell) > σ_cell`; otherwise the claim is "tie", not a win. The LOIO oracle gap is compared
   against the median `σ_cell`.

Data: the same `meta.json` table as `K6-B10-001`; the computation is `O(#cells × s × k)`.

## 3. Why it wins

It separates *the value of perfect information* (oracle gap) from *the value obtainable* (oracle gap
minus noise). With one seed per cell — which is how most of `tsp/runs/r1sched` was produced — 100 % of
the apparent selection signal is inside the noise, and the field's own practice (racing, SMAC's
intensification, `K6-B10-004`) exists precisely to avoid that. For us the consequence is strong: the
species of result we can *honestly* claim is limited by how much replication we buy.

## 4. Complexity

Trivial arithmetic. The cost is the replication: `s` seeds multiplies the run count.

## 5. Implementations

Already in the probe (`analyse()` computes `winner_stability` and `per_cell_winners`); the
non-dominated spread table is recomputed from the same artifact (see §13's command, `cell_detail`).
`tsp/harness.py` has the paired bootstrap + sign test (`research/algorithm_eval_protocol.md` §C) —
reuse it, do not write a second statistic.

## 6. Preconditions and known limitations

1. LKH is deterministic given its seed; "seed" here is the solver seed, which changes the trial
   stream, so the noise is real.
2. Two seeds give a *range*, not a variance — the floor is estimated coarsely and must be reported as
   a range (`max−min`), not a `σ`.
3. Cross-instance variance is irrelevant to a *per-cell* selector decision; the floor is per cell.
4. Cells with one seed cannot be screened at all; that is most of `r1sched`.

## 7. TSP sub-problem match

`SELECT` (admitting a gain), `CLASSIFY` (feature-based predictions carry the same noise),
`BUDGET` (how many seeds a selector experiment must afford).

## 8. Transfer: whole algorithm or mechanism only

`mechanism`: the floor and the "gap must exceed floor" rule, applied to every selector claim.

## 9. Target instance families

All; the floor must be re-measured per family and per budget because LKH's trial variance scales with
`n` and with the budget.

## 10. Integration with LKH or our stack

A `--seeds s` requirement in any selector experiment, and a `noise_floor(instance, budget)` function
in `tsp/libsel/` that reads existing `meta.json`s.

## 11. Expected gain and its source

`[MEASURED]` Corrected 2026-12-04 (AUD-V-6-001): the original range 445–1 468 ppm was constructed
with a per-cell normaliser and included the dominated `kick` entry, so it is superseded.

On the B1 slice (10 s, 2 seeds, 5 entries): the 10 s winners flip between seeds on **2 of 4 instances**
(d1291: alpha on seed 1, quadrant on seed 2; fl1400: EAX-mixed on seed 1, quadrant on seed 2), the
other two have the same winner on both seeds (nrw1379, pr2392 → alpha). Numbers, with their
denominators:

- **Non-dominated per-cell spread** (`max/min − 1` over the entries not dominated everywhere —
  `p1_nn`, `p3_nn`, `p2_alpha_ip0_mc10`, `p2_pop_ip0`, `sd_dev_kick`, EAX `pop*_off*`): **160–4 608 ppm**
  over all 16 cells with ≥ 3 entries; **371–4 350 ppm** on the B1 cells alone.
- **Between-seed range of a single entry** (the floor itself): over the 20 entry-cells with ≥ 2 seeds,
  **0.00–1.14 %**; the largest values are the dominated `kick` (1.14 % at fl1400), then d1291 quadrant
  0.077 % vs alpha 0.266 % vs EAX-top1 0.295 %; LKH quadrant's own seed range is **784 ppm**.
  The largest gap between the leading and second entry on any instance is **2 649 ppm** (d1291,
  seed 2) — the d1291 case in which quadrant's own seed range (784 ppm) is small enough for the winner
  to be identifiable; on the four B1 instances the averaged leading gap is 987 ppm.
- **Cell spread including dominated entries**: 724–30 905 ppm (B1); up to 44 802 ppm on `u5000`
  (EAX population-size variants).

**Consequence (unchanged in direction, stronger in magnitude):** the ideal-selector gap on this
library is 196 ppm (K6-B10-001), the spread available among non-dominated entries on a given instance
is 371–4 350 ppm and the seed floor of the leading pair is up to 2 649 ppm — so a claimed selection
gain of a few hundred ppm is **5–13× below** the noise, and with `s = 2` (and `s = 1` in 23 of 24
multi-entry cells) it is not identifiable at all.

## 12. Expected cost

Each doubling of seeds doubles the run count; the floor halves in uncertainty, not in value.

## 13. Minimal falsifiable experiment

| item | value |
|---|---|
| data | existing B1 (8 cells × 2 seeds) + existing A1/A2 r1sched (1 seed, cannot be screened) |
| command | `OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b10.libsel_bound` |
| measure | winner stability per (instance, budget); non-dominated spread per cell; per-entry seed range |
| threshold | a selector is admissible iff `claimed_gain > max_σ_cell` on ≥ 4 of 6 cells (otherwise tie) |
| new runs required | none to state the rule; `s ≥ 3` on 6 instances × 2 budgets to tighten it |
| artifact | `tsp/routes/r6_b10/data/libsel_bound.json` |

## 14. Prior TSP attempts

Round 4 established the analogous fact one level down: candidate ordering is at seed-noise level
(`E4-AUX-001`), and `E4-RK-001` for admission. The Round-1 `r1sched` grid was run at seed 1 only.
The per-cell selection floor for a *library* has not been measured before this record.

## 15. Risks and kill criteria

1. Floor ≥ oracle gap → selection is unlearnable; every selector experiment is a waste; stop.
2. With `s = 1` (most of the tree) any "winner" is a tie — do not build on it.
3. The floor may be instance-specific (d1291 shows a 30 905 ppm kick outlier) — a single global floor
   would be wrong; report per family.

## Correction history

Correction 2026-12-04 (AUD-V-6-001, point 4). Status of the record: **strengthened**.

- *Quoted as first written:* "Cell spreads `[max/min − 1]` are 723 ppm (nrw1379) … 30 905 ppm (d1291,
  kick outlier) while the *LKH-only* spread (alpha/quad/kick) is 445–1 468 ppm. **Consequence:** the
  honest floor for a per-cell choice in this library is of the order of the LKH-only spread, i.e.
  ≥ ~1 000 ppm".
- *Why wrong:* the 445–1 468 ppm range mixed normalisers (each cell's range against its own minimum,
  not the same entry's across seeds) and included `kick`, an entry that is behind on every cell it
  appears in. It is therefore not a floor over the entries a selector would choose between.
- *Replaced by:* non-dominated per-cell spread **160–4 608 ppm** (B1: 371–4 350 ppm), per-entry seed
  range **0.00–1.14 %** over 20 entry-cells, leading-entry-pair floor up to **2 649 ppm** at d1291.
- The §13 table row "LKH-only spread per cell" is replaced by "non-dominated spread per cell; per-entry
  seed range".
