# E4-SD-001 — Candidate-graph recombination at equal wall budget: the population-feasibility inequality

- **Type:** Empirical finding
- **Route:** SD (Round 4)
- **Owner:** route-sd
- **Date:** 2026-12-02
- **Status:** dev-only measurement (needs the EV queue before any claim against a baseline)
- **Strength:** EMPIRICAL (dev, 2 seeds, single host, interleaved)
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed; EV re-run required
- **Dependencies:** D4-SD-001, L4-SD-001, L4-SD-002, X4-SD-001, ALG4-SD-001

## Claim

**C1 (mechanism works).** Recombination beats a *matched* random-kick control by a
large margin at equal generation structure: −7 300 ppm on pr2392@10 s.

**C2 (architecture loses).** The same solver loses to the best LKH baseline by
+974 ppm (mean, 0/8 wins) at equal wall budget on dev n = 1291–2392, 10 s, because
the perturbation granularity is 3–6× more expensive than LKH's own trial.

**C3 (feasibility inequality).** A population solver with per-child cost `c_ch` and
`N*` offspring needed for its quality level needs `B ≥ N*·c_ch`. Measured
`c_ch = 0.074 s` at n = 2392 (0.036 s at n = 1400) ⇒ `N* ≤ 135` at 10 s, against
LKH's ~500 trials in the same budget. With the same 10 s, LKH-QUADRANT reaches
378 180 and LKH-ALPHA 378 043 on pr2392; the GA reaches 378 501.

## Setup

Instrumented LKH `vendor/builds/r4-src/LKH` (sha256 `a80e755d515c…`), SD binaries
`sd_x` sha256 `b232e6b7…`, driver `sd_ga.py`. LKH describes are
`MAX_TRIALS=1` + `INITIAL_TOUR_FILE` (one LK descent from the given tour; verified
below). Host: 24 cores shared, load 4.5–5.2 before the runs. One process at a time,
configs interleaved (A,B,A,B) within each (instance, seed). Seeds {1,2}.
Command: `.venv/bin/python tsp/routes/r4_sd/dev_run.py --instances
pr2392,fl1400,d1291,nrw1379 --budgets 10 --seeds 1,2
--configs alpha,quad,eax_top1,eax_mixed,kick`
(raw: `tsp/routes/r4_sd/data/dev10s.json`, log `dev10s.log`).

## Result 1 — dev table, 10 s, mean of 2 seeds (ppm vs published optimum)

| cell | LKH-ALPHA | LKH-QUADRANT | **sd_ga eax_top1** | sd_ga eax_mixed | sd_ga kick |
|---|---:|---:|---:|---:|---:|
| d1291 (1291) | 50 868 (+1 329) | **50 822 (+423)** | 50 949 (+2 913) | 50 958 (+3 081) | 52 153 (+26 614) |
| fl1400 (1400) | 20 166 (+1 938) | **20 127 (0)** | 20 132 (+248) | 20 132 (+248) | 20 282 (+7 701) |
| nrw1379 (1379) | **56 640 (+44)** | 56 642 (+62) | 56 664 (+450) | 56 681 (+759) | 56 707 (+1 218) |
| pr2392 (2392) | **378 043 (+29)** | 378 180 (+392) | 378 471 (+1 161) | 378 392 (+954) | 380 465 (+6 436) |

Paired against the **best** baseline per cell (per `evaluation/README.md` §2
"comparison_rule"): `eax_top1` **+974 ppm mean, 0/8 wins**; `eax_mixed` +1 041 ppm,
0/8; `kick` +10 269 ppm, 0/8. Against the matched control `kick`, `eax_top1` wins
**8/8 cells, mean −7 300 ppm**.

Reading: on the two "hard" families (circle d1291, clustered fl1400) the gap is
2–7× the Round-4 "interesting" bar (≥100 ppm); fl1400 is a near-tie (248 ppm) and
nrw1379 is within 400 ppm. No cell is won. **C1 holds, C2 holds.**

## Result 2 — cost model (the reason, not a parameter)

| quantity | n=1400 | n=2392 |
|---|---:|---:|
| LKH trial (QUADRANT, in-process, from the trace) | 8–13 ms | 14–23 ms |
| one `sd_x` crossover + repair (server mode) | ~1 ms | ~1 ms |
| one LKH warm-start descent (process) | ~36 ms | 74 ms |
| children affordable in 10 s | ~230 | 102 (measured) |
| LKH trials in 10 s | ~500 | ~500 |

The crossover itself is cheap; the *descent* dominates, and it must be paid per
child because an offspring is not a tour but a repair of an assembly. LKH's inner
loop pays no process start-up, reuses its candidate arrays and don't-look bits, and
merges each trial with the best tour (`FindTour.c:68-73`). Measured warm-start
fidelity: feeding an LKH local optimum back through
`MAX_TRIALS=1 INITIAL_TOUR_FILE` returns cost 378 288 (input 378 350, i.e. one more
descent) in **0.06–0.08 s** wall — so the warm start is faithful but the price is
fixed and large.

## Result 3 — where recombination *does* pay (and the sign flip)

`ρ(S) = c(R(Φ(S))) − c(Φ(S))` (D4-SD-001) against `Σ_{S} g`:

| parent class | |Σ g| | ρ | sign of `Σg + ρ` |
|---|---:|---:|---|
| random tour pairs, n = 8–12 (7 079 cases) | 64.9 | −8.2 | negative (recombination helps) |
| two LKH 1-trial local optima, pr2392 | 145–359 | +275…+585 | **positive (recombination hurts)** |
| two LKH 10 s tours, pr2392 | 0 (cost-identical) | — | no material to recombine |

This is the same mechanism as the RK "admission saturation" negative result seen
from the tour side: **Tours that are already LK-fixed points differ in ~11 % of
edges, and the AB-cycle gains available on that difference (380 ppm) are an order of
magnitude smaller than the repair overhead they trigger (1 300–1 800 ppm).** The
population therefore cannot be built out of good individuals; it is built out of
weak-but-diverse ones (`MAX_TRIALS=1`, different initial-tour algorithms), which is a
strictly losing trade in the regime where LKH is strong.

## What would be needed to win (falsifiable next step)

`c_ch ≤ 0.02 s` at n = 2392, i.e. a *recombination-aware incremental local search*
that repairs the assembly and re-optimises only the changed vertices inside one
process (no process per child), plus `ρ < |Σ g|` from better E-set selection. Both
are engineering-plus-mechanism steps, not parameters; the Round-4 bar should not be
spent on them before the 20–60 s / n ≥ 4000 regime is checked, where LKH's
preprocessing cliff (Lead Finding 1) leaves 5–20 s of pure search to be shared.

## Addendum (19:40) — budget scaling and population collapse

`pr2392`, seed 1, `eax_top1`: 378 501 at **10 s, 20 s and 60 s** (identical to the
unit); LKH-QUADRANT: 378 180 / 378 180 / 378 112. `fl1400` at 20 s: 20 127 for both
(= optimum). So the deficit does **not** close with budget: the population
converges, parents become edge-identical (`ncyc = 0`), every child is a copy of its
parent and the rest of the budget buys nothing. No restart is implemented. The
pre-registered P4 ("gap shrinks as c_ch·N*/B shrinks") is therefore **FALSIFIED** in
this form; the surviving form is a convergence claim (needs a restart rule, cf.
GA-EAX-restart, the vendored baseline). Sign of C2 unaffected: the plateau
378 501 already exceeds QUADRANT's 10 s value.
