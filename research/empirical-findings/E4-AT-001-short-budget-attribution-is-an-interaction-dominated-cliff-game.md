# E4-AT-001 — At 2 s on dev, 71 % of the between-configuration variance is interaction, and it is the preprocessing cliff, not search quality

- **Type:** Empirical Finding
- **Route:** AT
- **Owner:** at
- **Date:** 2026-12-02
- **Status:** numerically supported (384-cell exhaustive 2^6 factorial)
- **Strength:** 64-coalition exact Shapley + bootstrap over 6 dev instances
- **Provenance:** [ORIGINAL] measurement + D4-AT-001/T4-AT-001 machinery
- **Review:** unreviewed
- **Dependencies:** D4-AT-001, L4-AT-001, T4-AT-001, E4-LS-004, E4-RK-001

## Design

Exhaustive 2^6 factorial over six live components
(`tsp/routes/r4_at/components.py`), 6 dev TSPLIB instances (pr1002, d1291,
nrw1379, fl1400, d1655, pr2392), seed 1, `TIME_LIMIT = 2`, `MAX_TRIALS = 10^7`
(fixed protocol, see E4-AT-002), interleaved within each instance, serial, host
load 2.8–6.8 (shared with other agents). 384 runs, 21 min wall.
Value `v(S) = −mean gap_ppm` over the 6 instances; `Σφ = v(N) − v(∅)` holds
exactly (2651 ppm measured, 2651 ppm summed).

## Result 1 — Shapley values (2 s, ppm of tour length, positive = helps)

| component | φ (ppm) | 95 % CI (instance bootstrap, B=600) | Holm-significant |
|---|---:|---|---|
| CAND (ALPHA→QUADRANT) | **+1128** | [222, 2122] | no (p=0.013, thr 0.0125) |
| K (MAX_CANDIDATES 5→8) | +876 | [−94, 2152] | no |
| MOVE (5-opt→3-opt) | +818 | [−454, 2404] | no |
| KICK (KICK_TYPE 0→5) | **−931** | [−1436, −461] | **yes** (p=0.0017) |
| ASC (R4_ASCENT_FRAC 1.0→0.4) | +663 | [47, 1302] | no |
| PATCH (PATCHING_C 0→2) | +97 | [−918, 1499] | no |

Only one component survives Holm correction at 6 instances: **enabling Kicks
hurts at 2 s** (−931 ppm), consistent with R1 and M-F (perturbation buys nothing
at short budgets). CAND and ASC have CIs that exclude 0 individually but do not
survive the multiplicity correction at this instance count — the honest reading
is "suggestive, not confirmed" for both. Sign and magnitude reproduce the Lead's
probe (QUADRANT removes a 1.3 s ascent; fl1400 is where it pays).

## Result 2 — the game is not additive: 71 % interaction variance

* Additive main-effects model explains `R² = 0.295` of the 64 coalition values;
  the interaction share is **0.705**. The coalition-linear fit has `R² = 0.527`
  with residual SD 1112 ppm.
* Hence `sd` between configurations is 1321 ppm, most of which no single-component
  main effect can explain. **A one-factor-at-a-time research strategy is unsound
  at 2 s.**

## Result 3 — largest interaction, with CI

`I(MOVE, KICK) = −2133 ppm`, 95 % CI **[−4233, −616]**: the two overlap. Kicks
destroy most of their value when the move generator is already 3-opt, and 3-opt's
apparent +818 ppm is mostly a "faster first trial" effect that kicks remove.
Second: `I(K, MOVE) = −1035` [−2129, −60].

## Result 4 — the mechanism is the DNF cliff, not search quality

Cells with no trial inside the budget ("late" cells), out of 32 configurations per
instance × 6 = 192 configuration-cells per side:

| component | late cells when ON | when OFF |
|---|---:|---:|
| CAND=QUADRANT | 12 | 36 |
| MOVE=3-opt | 8 | 40 |
| K=8 | 33 | 15 |
| PATCH=2 | 29 | 19 |

The default configuration (all off) has mean gap **5935 ppm** at 2 s, essentially
all of it from pr2392 (ascent 4.1 s ≫ 2 s) and d1655. Three parameters
(CAND, MOVE, PATCH) cut it to **82 ppm** — an 0.59 % improvement at equal budget,
entirely by *avoiding the cliff*. That is a parameter effect (charter §1 excludes
parameter-only wins); it is reported as the attribution baseline, not as a solver
contribution.

## Falsifications of this route's own predictions

* **P1 falsified** (magnitude): predicted φ_CAND > 3000 ppm; measured +1128. The
  *direction* and the structural cause survive.
* **P2 falsified**: predicted |φ_K| < 300 ppm (saturation at k=5, E4-RK-001);
  measured +876 ppm (CI includes 0). At 2 s the k=5→8 change is *not* neutral: it
  raises the per-trial cost, and the DNF census shows it (33 late cells vs 15).
  E4-RK-001's saturation statement is about admission quality at fixed trials; it
  does not transfer to a fixed *wall* budget.
* **P4 falsified**: predicted the additive model would explain ≥ 80 %; measured
  29.5 %.
* **P5 partially falsified**: on the measured game, stratified sampling is *not*
  the most accurate per evaluation (see E4-AT-002 §4).

## Noise floor of the same-experiment

Sixteen pairs of configurations differ only in ASC while CAND is on — a parameter
that is never read in that branch (`CreateCandidateSet.c:47-66` skips `Ascent()`;
`R4_ASCENT_FRAC` is read only at `Ascent.c:95`). Their measured gaps differ by
mean 31.9, median 14.3, **max 141 ppm**. That is the run-to-run reproducibility
floor of a time-limited LKH run on this host, and it is the resolution limit of
any single 2 s cell.

## What this means for the programme

At the suite's short budgets the variance is in *how much search the budget buys*,
i.e. in preprocessing, and it is a threshold (DNF) phenomenon with strong
interactions. A new mechanism that matters at 2 s must act on **candidate
construction cost or the trial budget**, not on the k-opt neighbourhood or the
perturbation schedule: with `MOVE`, `KICK`, `PATCH` all live and interacting, the
best measured coalition still sits at 82 ppm of gap, i.e. the remaining variance
is dominated by whether a trial runs at all.
