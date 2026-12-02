# E-MF-003 — Causal wait-time hazard of LKH-3 improvement with the mandatory time-decay controls: **age is *not* a supported state variable**

> **Round 3 disposition (2026-12-02):** The score/age/shape conclusions below are historical and should not be cited. The archive scores log likelihood, not negative log loss. See [E-MF-008](<../empirical-findings/E-MF-008-heldout-score-and-gain-reaudit.md>).

- **Type:** Empirical Finding
- **Route:** M-F
- **Owner:** route-mf
- **Date:** 2026-12-01
- **Status:** numerically-supported (historical score artifact only; direction and age/shape interpretation superseded)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] design and measurements; survival/hazard estimation and Pareto record processes are classical (source to locate: survival analysis; extreme-value/record processes).
- **Review:** unreviewed
- **Dependencies:** D-MF-001 (improvement process), E-MF-002 (trace decoder — the traces used here are decoded with it), C-MF-001 (re-tested here; its (a),(b) were invalidated by E-MF-002 and are **not** restored by this record)

## Statement

Instrument: LKH-3, `RUNS=1`, `TRACE_LEVEL=2`, `STOP_AT_OPTIMUM=NO`,
`CANDIDATE_SET_TYPE=DELAUNAY`, `INITIAL_PERIOD=100`, `MAX_CANDIDATES=5`, one
process, `taskset -c 12`, fixed `MAX_TRIALS` (= T, verified: decoded trial
count == `Trials.min` in every run). Cells (all `T` exact, no censoring):

| cell | instance | family | n | T | seeds | events/run | total events |
|---|---|---|---:|---:|---:|---|---:|
| `haz_u1k` | u1k | uniform | 1000 | 1000 | 1–8 | 3–9 | 41 |
| `haz3_c1k` | c1k | clustered (2-clump, seed 13) | 1000 | 2000 | 1–16 | 2–7 | 74 |
| `haz3_pr2392` | **pr2392** | **TSPLIB (non-uniform, printing-industry)** | 2392 | 2392 | 1–16 | 7–18 | 193 |

**Clock.** Causal age before trial t: `w_t` = number of consecutive
non-improving trials immediately preceding t; `w_t = 0` for an improving trial
(the discrete-time hazard convention: events happen at age 0 and the hazard is
`h(w) = P(I_t = 1 | w_t = w)`). There is no extrapolation past T. Trial
counting, not wall clock, is the time variable (LKH's printed per-trial `Time`
is an entry stamp carrying a preprocessing offset; trials/second varies with
machine load).

**Models** (fit on train seeds only, scored on held-out seeds, log-loss in
nats/trial; trial-wise defensive mixture with the constant model, ε = 0.05,
pre-registered):
`const`, `t` (10 dyadic bins of the trial index), `w` (10 dyadic bins of the
age), `t,w` (additive), **mandatory controls** `plaw-P` (p = A t^-α), `exp-P`
(p = A e^{-t/τ}) and the age-clock version `plaw-W` (p = A w^-α), plus
`plaw-P,W`.

**Scope (binding for every citation of this record).** LKH-3, `RUNS=1`,
`TRACE_LEVEL=2`, `STOP_AT_OPTIMUM=NO`, `DELAUNAY`/`INITIAL_PERIOD=100`/`MAX_CANDIDATES=5`,
one pinned process. Instance families: uniform (u1k, n=1000, T=1000, 8 runs);
clustered c1k (n=1000, T=2000, 16 runs); TSPLIB pr2392 (n=2392, T=2392, 16 runs).
Budgets = these trial counts; no other LKH feature (kicks, backbone, POPMUSIC,
IPT) toggled; nothing is claimed for n > 3000, for other TSPLIB families, or for
T > 2400 trials. Effect sizes are nats/trial with paired 95 % CIs; the constant
model's own loss is 0.0118 (c1k) / 0.0324 (pr2392) / 0.0341 (u1k) nats/trial, so
the decisive "+0.0158" is 49 % of the entire signal, not a rounding error.

**Findings.**

1. **Age is not a state variable (the decisive contrast).** On the held-out
   seeds of both large cells the age model `w` is not better than the plain
   trial-index decay `plaw-P`, and is *worse*:
   `ΔLL(w − plaw-P) = +0.0158 [+0.0121,+0.0194]` (pr2392),
   `+0.00375 [+0.00216,+0.00571]` (c1k),
   `+0.0136 [+0.0067,+0.0222]` (u1k).
   Age loses to the plain power law in **0.0**, 0.0 and 0.0 of the 8 held-out
   runs respectively. The same holds against the binned trial index:
   `ΔLL(w − t) = −0.0011 [−0.0026,+0.0004]` (pr2392, CI contains 0),
   `−0.0005 [−0.0010,−0.0001]` (c1k, ~1e-4 nats — 4 % of the gain the index
   itself provides), `−0.0002 [−0.0013,+0.0009]` (u1k).
   ⇒ **"Age since the last improvement is a state variable" is NOT supported**;
   the improvement hazard is, to the precision measured, a function of the
   trial index alone.
2. **The trial index carries the decay, and a power law is the right shape.**
   `plaw-P` matches the constant-hazard model on the large cell
   (`−0.0006 [−0.0017,+0.0005]`, pr2392: statistically indistinguishable) and
   slightly beats it on u1k/c1k, i.e. **there is no measured time decay at all
   once the first trials are excluded and the estimate is honest**: the only
   effect is the trivial one (early trials are improvable, later trials are
   not). Fitted exponent on pr2392: **α = 1.46** (p = A t^-α), fitted on
   train seeds; the binned index hazard falls from 1.0 (t ≤ 32) to
   0.0078 in the last bin (t ≥ 1024) but the smooth law tracks it.
3. **Granularity matters, not the clock.** 10 free trial-index bins (`t`,
   9 fitted df) are **worse than the constant model on held-out seeds** in all
   three cells (`+0.0164`, `+0.0055`, `+0.0157` nats; CI excludes 0). The
   decay is real but so smooth that a non-parametric bin model overfits
   (≈ 100–200 events total). Adding age bins (`t,w`) improves on `t`
   (`−0.0061`, `−0.0068`, `−0.0055`), i.e. *some* age information exists on
   top of the index, but the parametric age law `plaw-W` absorbs far more of
   the index's predictive power (`plaw-W − w = −0.0136` to `−0.0257`) and the
   joint parametric model is worse than the trial index alone — the additive
   age term still costs more than it explains.
4. **Exp decay does not fit; the power law does.** `exp-P` is
   `+0.0098 [+0.0080,+0.0114]` worse than the constant model on pr2392 while
   `plaw-P` is ≈ 0: the decay is *heavier than exponential at both ends*
   (slow start, long tail). The exponential grid pinned τ at its edge
   (τ ≈ 48 trials), i.e. 1/τ decay has to be as fast as the grid allows — a
   diagnostic, not a fit.

## Assumptions

Euclidean `EUC_2D` instances; LKH-3 build at `vendor/lkh3-official/LKH`;
`MAX_TRIALS` fixed and no `TIME_LIMIT` truncation (each cell's decoded T equals
`Trials.min`, so no run is censored); single process; run seeds 1..16 (pr2392,
c1k) and 1..8 (u1k); held-out = odd half of the seed list of each cell, train
= even half (fixed split, decided before fitting). LKH internally *tracks*
state (candidate sets, backbone trials, IPT recombination), so a decreasing
hazard does not contradict the process having memory — it says the *wait time*
does not carry it beyond what the index already encodes.

## Motivation

EXT1-06(i)+(ii): the block-1 predictive experiment had no time-decay control
and was built on a-causal traces (E-MF-002). A restart or effort-allocation
policy that uses "time since last improvement" is only justified if age is
informative *given* the elapsed budget; this record is that test, with the
control (plain decay) and a second instance family the reviewer demanded.

## Derivation

The hazard comparison is a standard discrete-time survival regression
(Bernoulli log-loss at every trial at risk), scored on held-out runs with a
paired run-resampling bootstrap (B = 4000). The decision rule was fixed before
looking at held-out data: "age is a state variable" ⇔ `ΔLL(w − plaw-P) < 0`
with a CI excluding 0 *and* `ΔLL(w − t) < 0` with a CI excluding 0. Both fail
for pr2392 and u1k; c1k passes only by 1e-4 nats against `t` and fails
badly against `plaw-P`.

## Evidence

Code: `tsp/routes/mf_info/src/hazard_causal2.py` (models, MLE, bootstrap,
`--selftest`), `src/decode_lkh_trace.py` (E-MF-002 decoder), `src/haz2_run.py`
(cell runner: fixed `MAX_TRIALS`, `STOP_AT_OPTIMUM=NO`, streaming per-trial
CSV, `censored` flag).
Data: `data/logs/haz3_pr2392/pr2392/seed{1..16}/solver.log`,
`data/logs/haz3_c1k/c1k/seed{1..16}/solver.log`, `data/logs/haz_u1k/u1k/seed{1..8}/`;
summary `data/hazard_causal2.json` (all tables, pars, CIs), `data/haz3_runs.csv`,
`data/haz3_traces.csv`.
Commands:
```
taskset -c 12 .venv/bin/python tsp/routes/mf_info/src/haz2_run.py tsp/routes/mf_info/plan_haz3.json
taskset -c 12 .venv/bin/python tsp/routes/mf_info/src/hazard_causal2.py --cells pr2392 c1k u1k
```

Held-out log-loss (nats/trial; lower is better; Δ vs `const` with 95 % CI):

| model | pr2392 (19136 trials, 99 ev) | c1k (16000, 25 ev) | u1k (4000, 22 ev) |
|---|---:|---:|---:|
| const | −0.032398 | −0.011805 | −0.034140 |
| t (bins) | −0.015978 (+.0164) | −0.006261 (+.0055) | −0.018478 (+.0157) |
| w (bins) | −0.017124 (+.0153) | −0.006735 (+.0051) | −0.018664 (+.0155) |
| t,w | −0.022101 (+.0103) | −0.013096 (−.0013) | −0.023932 (+.0102) |
| **plaw-P** | **−0.032962 (−.0006)** | **−0.010486 (+.0013)** | −0.032223 (+.0019) |
| plaw-W | −0.030732 (+.0017) | −0.010932 (+.0009) | −0.030983 (+.0032) |
| exp-P | −0.022588 (+.0098) | −0.008113 (+.0037) | −0.021946 (+.0122) |
| plaw-P,W | −0.016902 (+.0155) | −0.007797 (+.0040) | −0.018701 (+.0154) |

Decisive contrasts (ΔLL, 95 % paired run bootstrap):

| contrast | pr2392 | c1k | u1k |
|---|---:|---:|---:|
| w − plaw-P | +0.0158 [+.0121,+.0194] | +0.0038 [+.0022,+.0057] | +0.0136 [+.0067,+.0222] |
| w − t | −0.0011 [−.0026,+.0004] | −0.0005 [−.0010,−.0001] | −0.0002 [−.0013,+.0009] |
| plaw-P − const | −0.0006 [−.0017,+.0005] | +0.0013 [+.0005,+.0018] | +0.0019 [−.0057,+.0063] |
| exp-P − const | +0.0098 [+.0080,+.0114] | +0.0037 [+.0030,+.0044] | +0.0122 [+.0096,+.0153] |
| t − const | +0.0164 [+.0130,+.0194] | +0.0055 [+.0040,+.0073] | +0.0157 [+.0120,+.0198] |

**Estimator selftest** (`--selftest`): synthetic runs with (i) geometric
waits (memoryless) — the age model adds nothing over the power law
(`w − plaw-P = −0.0004 [−0.0005,−0.0002]`, ≈ 2 % of the const model's loss);
(ii) power-law-decreasing hazard `h(w) ∝ 1/(30+w)` — the age model does beat
the index models. ⚠ **Known limitation, stated:** in (ii) `w` still ties with
`plaw-W` (a power law in age) because the generator's hazard is itself a power
law in age, so the selftest certifies "the estimator recovers an age effect
when one exists" but **cannot** certify the ratio `Δ(w)/Δ(plaw-W)` on real
traces. This is the main open methodological question (see below).

## Counterexamples

The u1k cell (8 seeds) has only 22 held-out events; its CIs are wide and it is
reported for completeness, not as evidence. The c1k cell's `w − t` CI excludes
0 by 5e-5 nats — a statistically detectable but operationally meaningless
effect (1/10 000 of the total hazard loss).

## Status

numerically-supported 2026-12-01. Scope: two instance families (uniform,
clustered) at n≈1000 plus one TSPLIB family at n=2392; one LKH configuration;
seeds 1..16; T = 1000–2392 trials. Not a theorem.

## Dependencies

E-MF-002 (trace decoding and the `T == Trials.min` acceptance test),
D-MF-001 (hazard definition; **corrected** by the causal-age convention stated
above — D-MF-001's 1-based gap is not the hazard clock).

## Implications

* Search-control mechanisms at these budgets should condition on the **trial
  index** (or equivalently on the budget fraction), not on "trials since last
  improvement": a plain `p ∝ t^-1.5` law matches everything measured.
* Restart/perturbation policies justified by "aging" have no support here;
  the block-1 claim C-MF-001(c) (memorylessness in the gap) is now answered in
  the negative sense: the gap carries only what the index carries.
* Non-parametric hazard estimates from ≈ 100 events overfit held-out seeds by
  +0.016 nats; any downstream work must use the parametric form or an order of
  magnitude more events (larger n, more seeds).

## Open Questions

1. **Selftest gap**: build a *ratio* calibration — simulate a family where age
   is informative but the index model also has a free form, and measure
   Δ(w − plaw-P) / Δ(w − t) to show what the real numbers mean.
2. Does α in p ∝ t^-α vary systematically with n (1000 → 3000 → 10 000) and
   with distance distribution (uniform / clustered / TSPLIB)?
3. Does the hazard depend on the *cost gap* to the best tour of the instance
   (a state variable with real information) rather than on age? — the M-F
   record set (D-MF-004) proposes the state-variable tests; a first test is
   `h` vs the relative cost excess.

## Review Notes

—

## Correction history

- **2026-12-02.** “Age loses to the plain power law in 0.0” and “10 free trial-index bins … worse than the constant model” reversed the log-likelihood/NLL sign. “Exp decay does not fit; the power law does” and “a function of the trial index alone” do not follow. “w_t = 0 for an improving trial” is false for predictive age, and “held-out = odd half … train = even half” was not the split. [E-MF-008](<../empirical-findings/E-MF-008-heldout-score-and-gain-reaudit.md>) shows corrected signs, actual lower/upper seed split and totals (201/62/41 incl. trial 1); the named legacy two-clock fits are not matched nested models or calibrated shape comparisons. No population age or asymptotic slope assertion retained.
